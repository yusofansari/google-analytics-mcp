"""Write tools for the Google Analytics 4 connector with write access (/mcp/ga4-full).
Same two-step guard as the Search Console and Google Ads write tools:

  1. Without confirm_token: read the live state of the property, check the inputs,
     return a preview and a one-time confirm_token (10 min, bound to this connection
     and the exact arguments). Nothing is changed.
  2. With that token, after the user said yes: re-read the state, refuse if it
     changed since the preview, then make the change once.

Every preview and change is kept in ga4_changes. At most 25 changes per connection
per 24 h. Only configuration of GA4 properties is changed (key events, custom
dimensions and metrics, data retention, web data streams, Google Ads links, new
properties) through the Google Analytics Admin API. Nothing here deletes a
property, an account or a data stream, and no collected data is edited.
"""

import json
import re
import secrets
import time
import urllib.parse
from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal
from zoneinfo import available_timezones

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.types import ToolAnnotations
from pydantic import Field

from shared import database as db
from shared.config import GOOGLE_SCOPES
from shared.user_creds import get_current_google_credentials

SERVICE = "ga4-full"
CONFIRM_TTL_SECONDS = 600
MAX_CHANGES_PER_DAY = 25

WRITE_ANNOTATIONS = ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                                    idempotentHint=False, openWorldHint=True)
READ_ANNOTATIONS = ToolAnnotations(readOnlyHint=True, openWorldHint=True)

WRITE_DOC = (
    "WRITE TOOL: changes the user's Google Analytics 4 configuration. Works in two steps. "
    "Step 1: call it WITHOUT confirm_token; nothing is changed, you get a preview and a "
    "confirm_token. Show the preview to the user in plain words and ask for an explicit "
    "yes. Step 2: only after the user clearly approves, call it again with exactly the "
    "same arguments plus confirm_token. Never confirm on the user's behalf, never confirm "
    "in the same turn as the preview, and never reuse a token."
)

# ── parameter types (descriptions go into each tool's JSON schema) ────────────

PropertyId = Annotated[str, Field(description=(
    "Numeric GA4 property ID such as '123456789' (not the G- measurement ID). "
    "list_ga4_properties returns it."))]
ConfirmToken = Annotated[str, Field(description=(
    "Leave empty for the preview. After the user approved the preview, pass the "
    "confirm_token it returned, with exactly the same other arguments."))]
ParamName = Annotated[str, Field(description=(
    "Event parameter (or user property for scope USER) as sent by the site's tagging, "
    "e.g. 'plan_type'. Letters, digits and underscores, starting with a letter."))]
DisplayName = Annotated[str, Field(description=(
    "Name shown in GA4 reports, e.g. 'Plan type'. Up to 82 characters: letters, digits, "
    "spaces and underscores, starting with a letter."))]
Description = Annotated[str, Field(description="Optional description shown in GA4 (up to 150 characters).")]
DimScope = Annotated[Literal["EVENT", "USER", "ITEM"], Field(description=(
    "'EVENT' (event parameter, default), 'USER' (user property) or 'ITEM' (e-commerce item "
    "parameter). Cannot be changed later."))]
DimScopeOpt = Annotated[Literal["", "EVENT", "USER", "ITEM"], Field(description=(
    "Scope of the existing custom dimension; needed only when the same parameter name "
    "exists in two scopes. Empty = find it by parameter name."))]
Unit = Literal["STANDARD", "CURRENCY", "FEET", "METERS", "KILOMETERS", "MILES",
               "MILLISECONDS", "SECONDS", "MINUTES", "HOURS"]
Retention = Literal["", "TWO_MONTHS", "FOURTEEN_MONTHS", "TWENTY_SIX_MONTHS",
                    "THIRTY_EIGHT_MONTHS", "FIFTY_MONTHS"]


class Refuse(Exception):
    """A change we will not make; the message is shown to the assistant."""


# ── change log + guard ────────────────────────────────────────────────────────

def _table():
    with db.db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS ga4_changes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, confirm_token TEXT UNIQUE,
            mcp_client_id TEXT, user_email TEXT, property TEXT, tool_name TEXT,
            arguments TEXT, before_json TEXT, after_json TEXT, fingerprint TEXT,
            status TEXT, error TEXT, result_json TEXT,
            created_at REAL DEFAULT (unixepoch()), expires_at REAL, executed_at REAL)""")


def _owner():
    at = get_access_token()
    if not at:
        raise PermissionError("Not authenticated. Please reconnect the MCP server to authorize.")
    row = db.get_mcp_token(at.token) or {}
    return row.get("mcp_client_id") or "", row.get("user_email") or ""


def _set(row_id, status, **cols):
    fields = ", ".join(["status = ?"] + [f"{k} = ?" for k in cols])
    with db.db() as conn:
        conn.execute(f"UPDATE ga4_changes SET {fields} WHERE id = ?", (status, *cols.values(), row_id))


def _not_executed(reason):
    return {"status": "not_executed", "reason": reason,
            "next_step": "Nothing was changed. Call the tool again without confirm_token for a "
                         "fresh preview, show it to the user and ask again."}


def _http_error(e: HttpError) -> str:
    try:
        return json.loads(e.content)["error"]["message"]
    except Exception:
        return str(e)[:300]


def _status(e: HttpError) -> int:
    return getattr(e, "status_code", None) or getattr(getattr(e, "resp", None), "status", 0) or 0


def run_guarded(tool, args, label, confirm_token, plan_fn) -> dict:
    """plan_fn() → dict: summary, before, after, warnings, fingerprint,
    execute() → dict, undo; or noop=True with summary."""
    try:
        _table()
        client_id, email = _owner()
        args_json = json.dumps(args, sort_keys=True)
        token = (confirm_token or "").strip()
        row = None
        if token:
            with db.db() as conn:
                r = conn.execute("SELECT * FROM ga4_changes WHERE confirm_token = ?", (token,)).fetchone()
            row = dict(r) if r else None
            if not row or row["mcp_client_id"] != client_id:
                return _not_executed("Unknown confirm_token.")
            if row["status"] != "pending":
                return _not_executed(f"This confirm_token was already used ({row['status']}).")
            if row["tool_name"] != tool or row["arguments"] != args_json:
                return _not_executed("The arguments differ from the preview this token belongs to.")
            if row["expires_at"] < time.time():
                _set(row["id"], "expired")
                return _not_executed("The confirm_token expired (10 minutes).")
        with db.db() as conn:
            done = conn.execute("SELECT COUNT(*) FROM ga4_changes WHERE mcp_client_id = ? AND "
                                "status = 'done' AND executed_at >= ?",
                                (client_id, time.time() - 86400)).fetchone()[0]
        if done >= MAX_CHANGES_PER_DAY:
            raise Refuse(f"Safety limit: at most {MAX_CHANGES_PER_DAY} changes per connection in "
                         "24 hours. Please continue in Google Analytics (Admin).")

        plan = plan_fn()
        if plan.get("noop"):
            if row:
                _set(row["id"], "stale", error="already in the requested state")
            return {"status": "no_change_needed", "summary": plan["summary"],
                    **({"current": plan["current"]} if plan.get("current") else {})}
        fp = json.dumps(plan["fingerprint"], sort_keys=True, default=str)

        if not row:
            new = secrets.token_urlsafe(18)
            with db.db() as conn:
                conn.execute("""INSERT INTO ga4_changes (confirm_token, mcp_client_id, user_email,
                    property, tool_name, arguments, before_json, after_json, fingerprint, status,
                    expires_at) VALUES (?,?,?,?,?,?,?,?,?, 'pending', ?)""",
                    (new, client_id, email, label, tool, args_json,
                     json.dumps(plan["before"], default=str), json.dumps(plan["after"], default=str),
                     fp, time.time() + CONFIRM_TTL_SECONDS))
            return {"status": "confirmation_required", "nothing_changed_yet": True,
                    "summary": plan["summary"], "before": plan["before"], "after": plan["after"],
                    "warnings": plan.get("warnings", []), "confirm_token": new,
                    "expires_in_seconds": CONFIRM_TTL_SECONDS,
                    "instructions": "Show the summary, before/after and warnings to the user and ask "
                                    "for an explicit yes. Only after they approve, call this tool again "
                                    "with the same arguments and this confirm_token."}

        if fp != row["fingerprint"]:
            _set(row["id"], "stale", error="state changed since preview")
            return _not_executed("The property changed since the preview.")
        with db.db() as conn:
            claimed = conn.execute("UPDATE ga4_changes SET status = 'executing' WHERE id = ? AND "
                                   "status = 'pending'", (row["id"],)).rowcount == 1
        if not claimed:
            return _not_executed("This confirm_token was already used.")
        try:
            result = plan["execute"]()
        except HttpError as e:
            _set(row["id"], "failed", error=_http_error(e)[:1000], executed_at=time.time())
            return {"status": "error", "nothing_changed": True, "error": _http_error(e)}
        _set(row["id"], "done", executed_at=time.time(),
             result_json=json.dumps({"result": result, "undo": plan.get("undo")}, default=str))
        return {"status": "done", "summary": plan["summary"], "before": plan["before"],
                "after": plan["after"], "result": result, "undo": plan.get("undo")}
    except Refuse as e:
        return {"status": "refused", "nothing_changed": True, "reason": str(e)}
    except HttpError as e:
        return {"status": "error", "nothing_changed": True, "error": _http_error(e)}


# ── Google clients and lookups ────────────────────────────────────────────────

def _admin():
    creds = get_current_google_credentials(GOOGLE_SCOPES[SERVICE])
    return build("analyticsadmin", "v1beta", credentials=creds, cache_discovery=False)


def _data():
    creds = get_current_google_credentials(GOOGLE_SCOPES[SERVICE])
    return build("analyticsdata", "v1beta", credentials=creds, cache_discovery=False)


def clean_property(property_id: str) -> str:
    s = (property_id or "").strip()
    if s.startswith("properties/"):
        s = s[len("properties/"):]
    if not s.isdigit():
        if s.upper().startswith("G-"):
            raise Refuse("That is a measurement ID (G-...). Pass the numeric property ID from "
                         "list_ga4_properties.")
        raise Refuse("property_id must be the numeric GA4 property ID, e.g. '123456789'. "
                     "Use list_ga4_properties.")
    return "properties/" + s


def get_property(adm, prop: str) -> dict:
    try:
        return adm.properties().get(name=prop).execute()
    except HttpError as e:
        if _status(e) in (403, 404):
            raise Refuse(f"{prop} is not accessible with this Google account. Use "
                         "list_ga4_properties to see the properties it can open.")
        raise


def _list(call, key) -> list:
    out, token = [], None
    while True:
        resp = call(pageToken=token).execute() if token else call().execute()
        out += resp.get(key, [])
        token = resp.get("nextPageToken")
        if not token:
            return out


def _tail(name: str) -> str:
    return (name or "").rsplit("/", 1)[-1]


def admin_link(prop: str, section: str = "") -> str:
    pid = _tail(prop)
    return f"https://analytics.google.com/analytics/web/#/p{pid}/admin" + (f"/{section}" if section else "")


# ── input checks (GA4's own naming rules) ─────────────────────────────────────

_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
_DISPLAY = re.compile(r"^[A-Za-z][A-Za-z0-9_ ]*$")
_RESERVED_PREFIX = ("_", "firebase_", "ga_", "google_", "gtag.")


def check_event_name(name: str) -> str:
    n = (name or "").strip()
    if not n or len(n) > 40 or not _NAME.match(n):
        raise Refuse("event_name must be 1-40 letters, digits or underscores, starting with a letter.")
    if n.lower().startswith(_RESERVED_PREFIX):
        raise Refuse("Event names starting with _, firebase_, ga_, google_ or gtag. are reserved by Google.")
    return n


def check_param(name: str, scope: str) -> str:
    n = (name or "").strip()
    limit = 24 if scope == "USER" else 40
    if not n or len(n) > limit or not _NAME.match(n):
        raise Refuse(f"parameter_name must be 1-{limit} letters, digits or underscores, starting "
                     "with a letter.")
    if scope != "USER" and n.lower().startswith(_RESERVED_PREFIX):
        raise Refuse("Parameter names starting with _, firebase_, ga_, google_ or gtag. are reserved.")
    return n


def check_display(name: str) -> str:
    n = " ".join((name or "").split())
    if not n or len(n) > 82 or not _DISPLAY.match(n):
        raise Refuse("display_name must be 1-82 letters, digits, spaces or underscores, starting "
                     "with a letter.")
    return n


def check_description(text: str) -> str:
    t = (text or "").strip()
    if len(t) > 150:
        raise Refuse("description can have at most 150 characters.")
    return t


def check_url(url: str) -> str:
    u = urllib.parse.urlparse((url or "").strip())
    if u.scheme not in ("http", "https") or not u.hostname or "." not in u.hostname:
        raise Refuse("website_url must be a full URL such as https://www.example.com")
    return f"{u.scheme}://{u.netloc.lower()}"


def event_seen(prop: str, event_name: str) -> int | None:
    """Events of this name in the last 28 days (None when the check itself fails)."""
    try:
        resp = _data().properties().runReport(property=prop, body={
            "dateRanges": [{"startDate": "28daysAgo", "endDate": "today"}],
            "dimensions": [{"name": "eventName"}], "metrics": [{"name": "eventCount"}],
            "dimensionFilter": {"filter": {"fieldName": "eventName",
                                           "stringFilter": {"matchType": "EXACT", "value": event_name}}},
        }).execute()
        rows = resp.get("rows", [])
        return int(rows[0]["metricValues"][0]["value"]) if rows else 0
    except Exception:  # noqa: BLE001
        return None


_STANDARD_LIMITS = {"EVENT": 50, "USER": 25, "ITEM": 10}

# ── tools ─────────────────────────────────────────────────────────────────────


def register(mcp):
    tools = []

    # ── key events ──
    def mark_key_event(
        property_id: PropertyId,
        event_name: Annotated[str, Field(description=(
            "Name of the GA4 event to count as a key event (conversion), e.g. 'generate_lead' "
            "or 'sign_up'. get_event_breakdown or get_all_events list the property's events."))],
        counting_method: Annotated[Literal["ONCE_PER_EVENT", "ONCE_PER_SESSION"], Field(description=(
            "'ONCE_PER_EVENT' (default: every event counts) or 'ONCE_PER_SESSION' (at most one per "
            "session)."))] = "ONCE_PER_EVENT",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Mark an event as a key event (GA4's name for a conversion), so GA4 reports count it
        as a key event from now on."""
        args = {"property_id": property_id, "event_name": event_name,
                "counting_method": counting_method}

        def plan():
            prop = clean_property(property_id)
            ev = check_event_name(event_name)
            adm = _admin()
            get_property(adm, prop)
            current = _list(lambda **k: adm.properties().keyEvents().list(parent=prop, pageSize=200, **k),
                            "keyEvents")
            names = sorted(k.get("eventName") for k in current)
            if ev in names:
                return {"noop": True, "summary": f"'{ev}' is already a key event of {prop}."}
            warnings = ["GA4 counts the key event from now on; past events are not recounted."]
            seen = event_seen(prop, ev)
            if seen == 0:
                warnings.append(f"No '{ev}' events were recorded in the last 28 days. Check the "
                                "spelling, or that the site sends this event.")
            return {
                "summary": f"Mark '{ev}' as a key event of {prop} ({counting_method}).",
                "before": {"key_event": False, "events_last_28_days": seen},
                "after": {"key_event": True, "counting_method": counting_method},
                "warnings": warnings,
                "fingerprint": {"key_events": names},
                "execute": lambda: (adm.properties().keyEvents().create(
                    parent=prop, body={"eventName": ev, "countingMethod": counting_method}).execute(),
                    {"key_event": ev, "admin": admin_link(prop, "key-events")})[1],
                "undo": {"tool": "unmark_key_event", "arguments": {"property_id": _tail(prop),
                                                                   "event_name": ev},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("mark_key_event", args, property_id, confirm_token, plan)

    def unmark_key_event(
        property_id: PropertyId,
        event_name: Annotated[str, Field(description="The key event to unmark, e.g. 'generate_lead'.")],
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Stop counting an event as a key event (conversion). The event itself keeps being
        collected; past key-event numbers in reports stay as they were."""
        args = {"property_id": property_id, "event_name": event_name}

        def plan():
            prop = clean_property(property_id)
            ev = (event_name or "").strip()
            adm = _admin()
            get_property(adm, prop)
            current = _list(lambda **k: adm.properties().keyEvents().list(parent=prop, pageSize=200, **k),
                            "keyEvents")
            match = next((k for k in current if k.get("eventName") == ev), None)
            if not match:
                return {"noop": True, "summary": f"'{ev}' is not a key event of {prop}."}
            if match.get("deletable") is False:
                raise Refuse(f"Google does not allow unmarking '{ev}' (a built-in key event).")
            return {
                "summary": f"Stop counting '{ev}' as a key event of {prop}.",
                "before": {"key_event": True, "counting_method": match.get("countingMethod")},
                "after": {"key_event": False},
                "warnings": ["Reports stop counting new key events of this event. Google Ads "
                             "conversions imported from it stop receiving data."],
                "fingerprint": {"key_events": sorted(k.get("eventName") for k in current)},
                "execute": lambda: (adm.properties().keyEvents().delete(name=match["name"]).execute(),
                                    {"unmarked": ev})[1],
                "undo": {"tool": "mark_key_event",
                         "arguments": {"property_id": _tail(prop), "event_name": ev,
                                       "counting_method": match.get("countingMethod") or "ONCE_PER_EVENT"},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("unmark_key_event", args, property_id, confirm_token, plan)

    # ── custom dimensions ──
    def _dims(adm, prop):
        return _list(lambda **k: adm.properties().customDimensions().list(parent=prop, pageSize=200, **k),
                     "customDimensions")

    def _find_dim(dims, param, scope):
        hits = [d for d in dims if d.get("parameterName") == param and (not scope or d.get("scope") == scope)]
        if len(hits) > 1:
            raise Refuse(f"'{param}' exists in more than one scope; pass scope.")
        return hits[0] if hits else None

    def create_custom_dimension(
        property_id: PropertyId,
        parameter_name: ParamName,
        display_name: DisplayName,
        scope: DimScope = "EVENT",
        description: Description = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Create a custom dimension, so an event parameter, user property or item parameter
        the site already sends becomes available in GA4 reports and explorations."""
        args = {"property_id": property_id, "parameter_name": parameter_name,
                "display_name": display_name, "scope": scope, "description": description}

        def plan():
            prop = clean_property(property_id)
            sc = scope or "EVENT"
            param = check_param(parameter_name, sc)
            disp = check_display(display_name)
            desc = check_description(description)
            adm = _admin()
            p = get_property(adm, prop)
            dims = _dims(adm, prop)
            same = _find_dim(dims, param, sc)
            if same:
                return {"noop": True, "summary": f"A {sc} custom dimension for '{param}' already exists "
                                                 f"('{same.get('displayName')}').",
                        "current": same}
            if any(d.get("displayName", "").lower() == disp.lower() for d in dims):
                raise Refuse(f"Another custom dimension is already called '{disp}'. Pick another display name.")
            used = sum(1 for d in dims if d.get("scope") == sc)
            warnings = ["Data appears from now on; GA4 does not fill the dimension for past events.",
                        "The site must send this parameter; otherwise the dimension stays '(not set)'."]
            if p.get("serviceLevel") != "GOOGLE_ANALYTICS_360" and used >= _STANDARD_LIMITS[sc] - 2:
                warnings.append(f"{used} of {_STANDARD_LIMITS[sc]} {sc}-scoped custom dimensions "
                                "of a standard property are in use.")
            body = {"parameterName": param, "displayName": disp, "scope": sc}
            if desc:
                body["description"] = desc
            return {
                "summary": f"Create the {sc}-scoped custom dimension '{disp}' (parameter '{param}') in {prop}.",
                "before": {"exists": False, f"{sc.lower()}_dimensions_in_use": used},
                "after": {"exists": True, **body},
                "warnings": warnings,
                "fingerprint": {"dims": sorted((d.get("parameterName"), d.get("scope")) for d in dims)},
                "execute": lambda: {"created": adm.properties().customDimensions().create(
                    parent=prop, body=body).execute(), "admin": admin_link(prop, "custom-definitions")},
                "undo": {"tool": "archive_custom_dimension",
                         "arguments": {"property_id": _tail(prop), "parameter_name": param, "scope": sc},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("create_custom_dimension", args, property_id, confirm_token, plan)

    def update_custom_dimension(
        property_id: PropertyId,
        parameter_name: Annotated[str, Field(description="Parameter name of the existing custom dimension.")],
        display_name: Annotated[str, Field(description="New display name; empty = keep.")] = "",
        description: Annotated[str, Field(description="New description; empty = keep.")] = "",
        scope: DimScopeOpt = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Rename a custom dimension or change its description. Its parameter and scope
        cannot be changed (create a new one for that)."""
        args = {"property_id": property_id, "parameter_name": parameter_name,
                "display_name": display_name, "description": description, "scope": scope}

        def plan():
            prop = clean_property(property_id)
            adm = _admin()
            get_property(adm, prop)
            dims = _dims(adm, prop)
            cur = _find_dim(dims, (parameter_name or "").strip(), scope)
            if not cur:
                raise Refuse(f"No active custom dimension for '{parameter_name}' in {prop}. "
                             "get_property_settings lists them.")
            body, mask = {}, []
            if display_name:
                disp = check_display(display_name)
                if disp != cur.get("displayName"):
                    if any(d is not cur and d.get("displayName", "").lower() == disp.lower() for d in dims):
                        raise Refuse(f"Another custom dimension is already called '{disp}'.")
                    body["displayName"], mask = disp, mask + ["displayName"]
            if description:
                desc = check_description(description)
                if desc != cur.get("description", ""):
                    body["description"], mask = desc, mask + ["description"]
            if not mask:
                return {"noop": True, "summary": "The custom dimension already has these values.",
                        "current": cur}
            before = {k: cur.get(k, "") for k in mask}
            return {
                "summary": f"Update custom dimension '{cur.get('displayName')}' ({cur.get('parameterName')}) "
                           f"in {prop}: {', '.join(mask)}.",
                "before": before, "after": body, "warnings": [],
                "fingerprint": {k: cur.get(k, "") for k in ("displayName", "description")},
                "execute": lambda: {"updated": adm.properties().customDimensions().patch(
                    name=cur["name"], updateMask=",".join(mask), body=body).execute()},
                "undo": {"tool": "update_custom_dimension",
                         "arguments": {"property_id": _tail(prop), "parameter_name": cur["parameterName"],
                                       "scope": cur.get("scope", ""),
                                       "display_name": before.get("displayName", ""),
                                       "description": before.get("description", "")},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("update_custom_dimension", args, property_id, confirm_token, plan)

    def archive_custom_dimension(
        property_id: PropertyId,
        parameter_name: Annotated[str, Field(description="Parameter name of the custom dimension to archive.")],
        scope: DimScopeOpt = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Archive a custom dimension: it leaves reports and explorations and frees its slot."""
        args = {"property_id": property_id, "parameter_name": parameter_name, "scope": scope}

        def plan():
            prop = clean_property(property_id)
            adm = _admin()
            get_property(adm, prop)
            dims = _dims(adm, prop)
            cur = _find_dim(dims, (parameter_name or "").strip(), scope)
            if not cur:
                return {"noop": True, "summary": f"No active custom dimension for '{parameter_name}' in {prop}."}
            return {
                "summary": f"Archive the custom dimension '{cur.get('displayName')}' "
                           f"({cur.get('parameterName')}, {cur.get('scope')}) in {prop}.",
                "before": {"active": True, "display_name": cur.get("displayName")},
                "after": {"active": False},
                "warnings": ["Archiving cannot be reversed: the dimension and its report data are no "
                             "longer available. A new dimension for the same parameter starts empty.",
                             "Reports, explorations and audiences that use it lose it."],
                "fingerprint": {"name": cur["name"], "displayName": cur.get("displayName")},
                "execute": lambda: (adm.properties().customDimensions().archive(name=cur["name"], body={}).execute(),
                                    {"archived": cur.get("displayName")})[1],
                "undo": {"tool": "create_custom_dimension",
                         "arguments": {"property_id": _tail(prop), "parameter_name": cur["parameterName"],
                                       "display_name": cur.get("displayName"), "scope": cur.get("scope")},
                         "note": "Only a new, empty dimension; the archived data does not come back."},
            }
        return run_guarded("archive_custom_dimension", args, property_id, confirm_token, plan)

    # ── custom metrics ──
    def _metrics(adm, prop):
        return _list(lambda **k: adm.properties().customMetrics().list(parent=prop, pageSize=200, **k),
                     "customMetrics")

    def _find_metric(metrics, param):
        return next((m for m in metrics if m.get("parameterName") == param), None)

    def create_custom_metric(
        property_id: PropertyId,
        parameter_name: Annotated[str, Field(description=(
            "Numeric event parameter as sent by the site's tagging, e.g. 'video_seconds'."))],
        display_name: DisplayName,
        measurement_unit: Annotated[Unit, Field(description=(
            "Unit of the value: 'STANDARD' (plain number, default), 'CURRENCY', a distance "
            "(FEET, METERS, KILOMETERS, MILES) or a time (MILLISECONDS, SECONDS, MINUTES, HOURS)."))] = "STANDARD",
        description: Description = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Create an event-scoped custom metric from a numeric event parameter, so GA4 reports
        can sum it."""
        args = {"property_id": property_id, "parameter_name": parameter_name,
                "display_name": display_name, "measurement_unit": measurement_unit,
                "description": description}

        def plan():
            prop = clean_property(property_id)
            param = check_param(parameter_name, "EVENT")
            disp = check_display(display_name)
            desc = check_description(description)
            adm = _admin()
            p = get_property(adm, prop)
            metrics = _metrics(adm, prop)
            same = _find_metric(metrics, param)
            if same:
                return {"noop": True, "summary": f"A custom metric for '{param}' already exists "
                                                 f"('{same.get('displayName')}').", "current": same}
            if any(m.get("displayName", "").lower() == disp.lower() for m in metrics):
                raise Refuse(f"Another custom metric is already called '{disp}'.")
            warnings = ["Data appears from now on; GA4 does not fill the metric for past events.",
                        "The parameter must carry a number; text values are ignored."]
            if p.get("serviceLevel") != "GOOGLE_ANALYTICS_360" and len(metrics) >= 48:
                warnings.append(f"{len(metrics)} of 50 custom metrics of a standard property are in use.")
            body = {"parameterName": param, "displayName": disp, "scope": "EVENT",
                    "measurementUnit": measurement_unit or "STANDARD"}
            if desc:
                body["description"] = desc
            return {
                "summary": f"Create the custom metric '{disp}' (parameter '{param}', "
                           f"{body['measurementUnit']}) in {prop}.",
                "before": {"exists": False, "metrics_in_use": len(metrics)},
                "after": {"exists": True, **body},
                "warnings": warnings,
                "fingerprint": {"metrics": sorted(m.get("parameterName") for m in metrics)},
                "execute": lambda: {"created": adm.properties().customMetrics().create(
                    parent=prop, body=body).execute(), "admin": admin_link(prop, "custom-definitions")},
                "undo": {"tool": "archive_custom_metric",
                         "arguments": {"property_id": _tail(prop), "parameter_name": param},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("create_custom_metric", args, property_id, confirm_token, plan)

    def update_custom_metric(
        property_id: PropertyId,
        parameter_name: Annotated[str, Field(description="Parameter name of the existing custom metric.")],
        display_name: Annotated[str, Field(description="New display name; empty = keep.")] = "",
        description: Annotated[str, Field(description="New description; empty = keep.")] = "",
        measurement_unit: Annotated[Literal["", "STANDARD", "CURRENCY", "FEET", "METERS", "KILOMETERS",
                                            "MILES", "MILLISECONDS", "SECONDS", "MINUTES", "HOURS"],
                                    Field(description="New unit; empty = keep.")] = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Rename a custom metric or change its description or unit. Its parameter cannot be
        changed (create a new one for that)."""
        args = {"property_id": property_id, "parameter_name": parameter_name,
                "display_name": display_name, "description": description,
                "measurement_unit": measurement_unit}

        def plan():
            prop = clean_property(property_id)
            adm = _admin()
            get_property(adm, prop)
            metrics = _metrics(adm, prop)
            cur = _find_metric(metrics, (parameter_name or "").strip())
            if not cur:
                raise Refuse(f"No active custom metric for '{parameter_name}' in {prop}. "
                             "get_property_settings lists them.")
            body, mask = {}, []
            if display_name:
                disp = check_display(display_name)
                if disp != cur.get("displayName"):
                    if any(m is not cur and m.get("displayName", "").lower() == disp.lower() for m in metrics):
                        raise Refuse(f"Another custom metric is already called '{disp}'.")
                    body["displayName"], mask = disp, mask + ["displayName"]
            if description:
                desc = check_description(description)
                if desc != cur.get("description", ""):
                    body["description"], mask = desc, mask + ["description"]
            if measurement_unit and measurement_unit != cur.get("measurementUnit"):
                body["measurementUnit"], mask = measurement_unit, mask + ["measurementUnit"]
            if not mask:
                return {"noop": True, "summary": "The custom metric already has these values.", "current": cur}
            before = {k: cur.get(k, "") for k in mask}
            return {
                "summary": f"Update custom metric '{cur.get('displayName')}' ({cur.get('parameterName')}) "
                           f"in {prop}: {', '.join(mask)}.",
                "before": before, "after": body,
                "warnings": (["A new unit changes how GA4 shows the existing values too."]
                             if "measurementUnit" in mask else []),
                "fingerprint": {k: cur.get(k, "") for k in ("displayName", "description", "measurementUnit")},
                "execute": lambda: {"updated": adm.properties().customMetrics().patch(
                    name=cur["name"], updateMask=",".join(mask), body=body).execute()},
                "undo": {"tool": "update_custom_metric",
                         "arguments": {"property_id": _tail(prop), "parameter_name": cur["parameterName"],
                                       "display_name": before.get("displayName", ""),
                                       "description": before.get("description", ""),
                                       "measurement_unit": before.get("measurementUnit", "")},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("update_custom_metric", args, property_id, confirm_token, plan)

    def archive_custom_metric(
        property_id: PropertyId,
        parameter_name: Annotated[str, Field(description="Parameter name of the custom metric to archive.")],
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Archive a custom metric: it leaves reports and explorations and frees its slot."""
        args = {"property_id": property_id, "parameter_name": parameter_name}

        def plan():
            prop = clean_property(property_id)
            adm = _admin()
            get_property(adm, prop)
            cur = _find_metric(_metrics(adm, prop), (parameter_name or "").strip())
            if not cur:
                return {"noop": True, "summary": f"No active custom metric for '{parameter_name}' in {prop}."}
            return {
                "summary": f"Archive the custom metric '{cur.get('displayName')}' ({cur.get('parameterName')}) in {prop}.",
                "before": {"active": True, "display_name": cur.get("displayName")},
                "after": {"active": False},
                "warnings": ["Archiving cannot be reversed: the metric and its report data are no longer "
                             "available. A new metric for the same parameter starts empty."],
                "fingerprint": {"name": cur["name"], "displayName": cur.get("displayName")},
                "execute": lambda: (adm.properties().customMetrics().archive(name=cur["name"], body={}).execute(),
                                    {"archived": cur.get("displayName")})[1],
                "undo": {"tool": "create_custom_metric",
                         "arguments": {"property_id": _tail(prop), "parameter_name": cur["parameterName"],
                                       "display_name": cur.get("displayName"),
                                       "measurement_unit": cur.get("measurementUnit", "STANDARD")},
                         "note": "Only a new, empty metric; the archived data does not come back."},
            }
        return run_guarded("archive_custom_metric", args, property_id, confirm_token, plan)

    # ── data retention ──
    _ORDER = ["TWO_MONTHS", "FOURTEEN_MONTHS", "TWENTY_SIX_MONTHS", "THIRTY_EIGHT_MONTHS", "FIFTY_MONTHS"]

    def update_data_retention(
        property_id: PropertyId,
        event_data_retention: Annotated[Retention, Field(description=(
            "How long GA4 keeps event-level data for explorations: 'TWO_MONTHS' or 'FOURTEEN_MONTHS' "
            "(standard properties); 26, 38 and 50 months need GA4 360. Empty = keep."))] = "",
        user_data_retention: Annotated[Retention, Field(description=(
            "Same choices for user-level data; empty = keep."))] = "",
        reset_user_data_on_new_activity: Annotated[str, Field(description=(
            "'true' or 'false': restart a user's retention period on each new visit. Empty = keep."))] = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Change how long GA4 keeps event-level and user-level data (the data behind
        explorations). Standard aggregated reports are not affected."""
        args = {"property_id": property_id, "event_data_retention": event_data_retention,
                "user_data_retention": user_data_retention,
                "reset_user_data_on_new_activity": reset_user_data_on_new_activity}

        def plan():
            prop = clean_property(property_id)
            adm = _admin()
            p = get_property(adm, prop)
            cur = adm.properties().getDataRetentionSettings(name=f"{prop}/dataRetentionSettings").execute()
            is360 = p.get("serviceLevel") == "GOOGLE_ANALYTICS_360"
            body, mask, warnings = {}, [], []
            for field, value in (("eventDataRetention", event_data_retention),
                                 ("userDataRetention", user_data_retention)):
                if not value or value == cur.get(field):
                    continue
                if not is360 and value not in ("TWO_MONTHS", "FOURTEEN_MONTHS"):
                    raise Refuse(f"{value} needs a GA4 360 property; standard properties allow "
                                 "TWO_MONTHS or FOURTEEN_MONTHS.")
                old = cur.get(field)
                if old in _ORDER and _ORDER.index(value) < _ORDER.index(old):
                    warnings.append(f"Shorter {field}: Google deletes the data older than the new period "
                                    "and it cannot be restored. Explorations lose that history; standard "
                                    "reports keep their aggregated numbers.")
                body[field], mask = value, mask + [field]
            r = (reset_user_data_on_new_activity or "").strip().lower()
            if r:
                if r not in ("true", "false"):
                    raise Refuse("reset_user_data_on_new_activity must be 'true', 'false' or empty.")
                if (r == "true") != bool(cur.get("resetUserDataOnNewActivity")):
                    body["resetUserDataOnNewActivity"] = r == "true"
                    mask.append("resetUserDataOnNewActivity")
            if not mask:
                return {"noop": True, "summary": "Data retention already has these values.", "current": cur}
            before = {k: cur.get(k) for k in mask}
            return {
                "summary": f"Change data retention of {prop}: " +
                           ", ".join(f"{k} {before[k]} → {body[k]}" for k in mask) + ".",
                "before": before, "after": body, "warnings": warnings,
                "fingerprint": {k: cur.get(k) for k in ("eventDataRetention", "userDataRetention",
                                                         "resetUserDataOnNewActivity")},
                "execute": lambda: {"updated": adm.properties().updateDataRetentionSettings(
                    name=f"{prop}/dataRetentionSettings", updateMask=",".join(mask), body=body).execute()},
                "undo": {"tool": "update_data_retention",
                         "arguments": {"property_id": _tail(prop),
                                       "event_data_retention": before.get("eventDataRetention") or "",
                                       "user_data_retention": before.get("userDataRetention") or "",
                                       "reset_user_data_on_new_activity":
                                           (str(before["resetUserDataOnNewActivity"]).lower()
                                            if "resetUserDataOnNewActivity" in before else "")},
                         "note": "Restores the setting only; data already deleted does not come back."},
            }
        return run_guarded("update_data_retention", args, property_id, confirm_token, plan)

    # ── data streams ──
    def _streams(adm, prop):
        return _list(lambda **k: adm.properties().dataStreams().list(parent=prop, pageSize=200, **k),
                     "dataStreams")

    def create_web_stream(
        property_id: PropertyId,
        website_url: Annotated[str, Field(description="The site's address, e.g. 'https://www.example.com'.")],
        display_name: Annotated[str, Field(description="Stream name shown in GA4; empty = the site's host name.")] = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Create a web data stream in a property and return its measurement ID (G-...), which
        the site's Google tag needs to send data."""
        args = {"property_id": property_id, "website_url": website_url, "display_name": display_name}

        def plan():
            prop = clean_property(property_id)
            url = check_url(website_url)
            host = urllib.parse.urlparse(url).hostname
            name = " ".join((display_name or "").split()) or host
            if len(name) > 255:
                raise Refuse("display_name is too long.")
            adm = _admin()
            get_property(adm, prop)
            streams = _streams(adm, prop)
            for s in streams:
                w = s.get("webStreamData") or {}
                if w.get("defaultUri") and urllib.parse.urlparse(w["defaultUri"]).hostname == host:
                    return {"noop": True, "summary": f"{prop} already has a web stream for {host}: "
                                                     f"'{s.get('displayName')}' ({w.get('measurementId')}).",
                            "current": {"stream_id": _tail(s["name"]), "measurement_id": w.get("measurementId")}}
            return {
                "summary": f"Create the web data stream '{name}' for {url} in {prop}.",
                "before": {"web_streams": len([s for s in streams if s.get("type") == "WEB_DATA_STREAM"])},
                "after": {"new_stream": {"display_name": name, "default_uri": url}},
                "warnings": ["No data arrives until the site loads the Google tag with the new "
                             "measurement ID.",
                             "This connector cannot delete streams; remove one in GA4 Admin → Data streams."],
                "fingerprint": {"streams": sorted(s["name"] for s in streams)},
                "execute": lambda: (lambda s: {"stream_id": _tail(s["name"]),
                                               "measurement_id": (s.get("webStreamData") or {}).get("measurementId"),
                                               "admin": admin_link(prop, "streams")})(
                    adm.properties().dataStreams().create(parent=prop, body={
                        "type": "WEB_DATA_STREAM", "displayName": name,
                        "webStreamData": {"defaultUri": url}}).execute()),
                "undo": {"manual": "GA4 Admin → Data streams → the stream → Delete stream "
                                   "(this connector does not delete streams)."},
            }
        return run_guarded("create_web_stream", args, property_id, confirm_token, plan)

    def rename_data_stream(
        property_id: PropertyId,
        stream_id: Annotated[str, Field(description="Numeric data stream ID; get_property_settings lists the streams.")],
        display_name: Annotated[str, Field(description="New stream name.")],
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Rename a data stream of a property."""
        args = {"property_id": property_id, "stream_id": stream_id, "display_name": display_name}

        def plan():
            prop = clean_property(property_id)
            sid = (stream_id or "").strip().rsplit("/", 1)[-1]
            if not sid.isdigit():
                raise Refuse("stream_id must be the numeric data stream ID (get_property_settings).")
            name = " ".join((display_name or "").split())
            if not name or len(name) > 255:
                raise Refuse("display_name must be 1-255 characters.")
            adm = _admin()
            get_property(adm, prop)
            try:
                cur = adm.properties().dataStreams().get(name=f"{prop}/dataStreams/{sid}").execute()
            except HttpError as e:
                if _status(e) == 404:
                    raise Refuse(f"Stream {sid} is not in {prop}.")
                raise
            if cur.get("displayName") == name:
                return {"noop": True, "summary": f"The stream is already called '{name}'."}
            return {
                "summary": f"Rename data stream {sid} of {prop} from '{cur.get('displayName')}' to '{name}'.",
                "before": {"display_name": cur.get("displayName")}, "after": {"display_name": name},
                "warnings": [],
                "fingerprint": {"displayName": cur.get("displayName")},
                "execute": lambda: {"updated": adm.properties().dataStreams().patch(
                    name=cur["name"], updateMask="displayName", body={"displayName": name}).execute()},
                "undo": {"tool": "rename_data_stream",
                         "arguments": {"property_id": _tail(prop), "stream_id": sid,
                                       "display_name": cur.get("displayName")},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("rename_data_stream", args, property_id, confirm_token, plan)

    # ── Google Ads links ──
    def _cid(customer_id: str) -> str:
        d = re.sub(r"\D", "", customer_id or "")
        if len(d) != 10:
            raise Refuse("customer_id must be the 10-digit Google Ads customer ID, e.g. 123-456-7890.")
        return d

    def _links(adm, prop):
        return _list(lambda **k: adm.properties().googleAdsLinks().list(parent=prop, pageSize=200, **k),
                     "googleAdsLinks")

    def link_google_ads(
        property_id: PropertyId,
        customer_id: Annotated[str, Field(description="Google Ads customer ID, e.g. '123-456-7890'.")],
        ads_personalization: Annotated[bool, Field(description=(
            "Allow GA4 audiences and key events for ads personalization (default true)."))] = True,
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Link a Google Ads account to a GA4 property, so key events and audiences can be
        shared with Google Ads and Ads data shows in GA4."""
        args = {"property_id": property_id, "customer_id": customer_id,
                "ads_personalization": ads_personalization}

        def plan():
            prop = clean_property(property_id)
            cid = _cid(customer_id)
            adm = _admin()
            get_property(adm, prop)
            links = _links(adm, prop)
            if any(l.get("customerId") == cid for l in links):
                return {"noop": True, "summary": f"Google Ads {cid} is already linked to {prop}."}
            return {
                "summary": f"Link Google Ads account {cid[:3]}-{cid[3:6]}-{cid[6:]} to {prop} "
                           f"(ads personalization {'on' if ads_personalization else 'off'}).",
                "before": {"linked_ads_accounts": [l.get("customerId") for l in links]},
                "after": {"linked": cid, "ads_personalization": ads_personalization},
                "warnings": ["The signed-in Google account needs edit access to the property and "
                             "admin access to the Google Ads account; otherwise Google refuses the link."],
                "fingerprint": {"links": sorted(l.get("customerId") for l in links)},
                "execute": lambda: {"link": adm.properties().googleAdsLinks().create(
                    parent=prop, body={"customerId": cid, "adsPersonalizationEnabled": ads_personalization}
                ).execute(), "admin": admin_link(prop, "integrations/google-ads")},
                "undo": {"tool": "unlink_google_ads", "arguments": {"property_id": _tail(prop), "customer_id": cid},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("link_google_ads", args, property_id, confirm_token, plan)

    def unlink_google_ads(
        property_id: PropertyId,
        customer_id: Annotated[str, Field(description="Google Ads customer ID of the link to remove.")],
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Remove the link between a Google Ads account and a GA4 property."""
        args = {"property_id": property_id, "customer_id": customer_id}

        def plan():
            prop = clean_property(property_id)
            cid = _cid(customer_id)
            adm = _admin()
            get_property(adm, prop)
            links = _links(adm, prop)
            match = next((l for l in links if l.get("customerId") == cid), None)
            if not match:
                return {"noop": True, "summary": f"Google Ads {cid} is not linked to {prop}."}
            return {
                "summary": f"Unlink Google Ads account {cid[:3]}-{cid[3:6]}-{cid[6:]} from {prop}.",
                "before": {"linked": True, "ads_personalization": match.get("adsPersonalizationEnabled")},
                "after": {"linked": False},
                "warnings": ["Google Ads stops receiving GA4 key events and audiences from this property; "
                             "conversions imported from GA4 stop updating. GA4 stops showing this Ads account's cost data."],
                "fingerprint": {"link": match["name"]},
                "execute": lambda: (adm.properties().googleAdsLinks().delete(name=match["name"]).execute(),
                                    {"unlinked": cid})[1],
                "undo": {"tool": "link_google_ads",
                         "arguments": {"property_id": _tail(prop), "customer_id": cid,
                                       "ads_personalization": bool(match.get("adsPersonalizationEnabled", True))},
                         "note": "Undo also needs the two-step confirmation."},
            }
        return run_guarded("unlink_google_ads", args, property_id, confirm_token, plan)

    # ── new property ──
    _TZ = None

    def create_property(
        account_id: Annotated[str, Field(description="Numeric GA4 account ID (list_ga4_properties shows account_id).")],
        display_name: Annotated[str, Field(description="Property name, e.g. 'example.com'.")],
        time_zone: Annotated[str, Field(description="Reporting time zone, e.g. 'America/New_York' or 'Asia/Tehran'.")],
        currency_code: Annotated[str, Field(description="Reporting currency, ISO 4217, e.g. 'USD' (default).")] = "USD",
        industry_category: Annotated[str, Field(description=(
            "Optional industry, e.g. 'TECHNOLOGY', 'SHOPPING', 'HEALTHCARE', 'TRAVEL'. Empty = none."))] = "",
        confirm_token: ConfirmToken = "",
    ) -> dict:
        """Create a new GA4 property in an account (e.g. for a new website). Next step:
        create_web_stream for its site."""
        args = {"account_id": account_id, "display_name": display_name, "time_zone": time_zone,
                "currency_code": currency_code, "industry_category": industry_category}

        def plan():
            nonlocal _TZ
            acc = (account_id or "").strip().removeprefix("accounts/")
            if not acc.isdigit():
                raise Refuse("account_id must be the numeric GA4 account ID (list_ga4_properties).")
            name = " ".join((display_name or "").split())
            if not name or len(name) > 100:
                raise Refuse("display_name must be 1-100 characters.")
            _TZ = _TZ or available_timezones()
            if time_zone not in _TZ:
                raise Refuse("time_zone must be an IANA time zone such as 'America/New_York'.")
            cur = (currency_code or "USD").strip().upper()
            if not re.fullmatch(r"[A-Z]{3}", cur):
                raise Refuse("currency_code must be a 3-letter ISO 4217 code such as 'USD'.")
            ind = (industry_category or "").strip().upper()
            adm = _admin()
            summaries = _list(lambda **k: adm.accountSummaries().list(pageSize=200, **k), "accountSummaries")
            account = next((a for a in summaries if a.get("account") == f"accounts/{acc}"), None)
            if not account:
                raise Refuse(f"Account {acc} is not accessible with this Google account (list_ga4_properties).")
            props = account.get("propertySummaries", [])
            same = next((p for p in props if p.get("displayName", "").strip().lower() == name.lower()), None)
            if same:
                return {"noop": True, "summary": f"Account {acc} already has a property called '{name}' "
                                                 f"({_tail(same['property'])}).",
                        "current": {"property_id": _tail(same["property"])}}
            body = {"parent": f"accounts/{acc}", "displayName": name, "timeZone": time_zone,
                    "currencyCode": cur, "propertyType": "PROPERTY_TYPE_ORDINARY"}
            if ind:
                body["industryCategory"] = ind
            return {
                "summary": f"Create the GA4 property '{name}' in account '{account.get('displayName')}' "
                           f"({acc}), time zone {time_zone}, currency {cur}.",
                "before": {"properties_in_account": len(props)},
                "after": {"new_property": body},
                "warnings": ["The property collects nothing until it has a data stream and the site "
                             "loads its Google tag (next: create_web_stream).",
                             "This connector cannot delete properties; remove one in GA4 Admin → Property "
                             "settings (Google keeps it in the trash for 35 days)."],
                "fingerprint": {"props": sorted(p.get("property") for p in props)},
                "execute": lambda: (lambda p: {"property_id": _tail(p["name"]), "display_name": p.get("displayName"),
                                               "next_step": "create_web_stream"})(
                    adm.properties().create(body=body).execute()),
                "undo": {"manual": "GA4 Admin → Property settings → Move to trash "
                                   "(this connector does not delete properties)."},
            }
        return run_guarded("create_property", args, f"accounts/{account_id}", confirm_token, plan)

    tools += [mark_key_event, unmark_key_event, create_custom_dimension, update_custom_dimension,
              archive_custom_dimension, create_custom_metric, update_custom_metric, archive_custom_metric,
              update_data_retention, create_web_stream, rename_data_stream, link_google_ads,
              unlink_google_ads, create_property]
    for fn in tools:
        fn.__doc__ = (fn.__doc__ or "").strip() + "\n\n" + WRITE_DOC
        mcp.tool(name=fn.__name__, annotations=WRITE_ANNOTATIONS)(fn)

    # ── read tools that belong to the configuration ──
    def get_property_settings(property_id: PropertyId) -> dict:
        """Configuration of one GA4 property in a single call: name, time zone, currency,
        service level, key events, active custom dimensions and metrics, data streams (with
        stream IDs and measurement IDs), linked Google Ads accounts and data retention. Use it
        before any change, to find the IDs and names the write tools need. For report data
        use the report tools; for who changed what use get_change_history."""
        prop = clean_property(property_id)
        adm = _admin()
        p = get_property(adm, prop)
        out = {"property_id": _tail(prop), "display_name": p.get("displayName"),
               "account_id": _tail(p.get("account") or p.get("parent", "")),
               "time_zone": p.get("timeZone"), "currency_code": p.get("currencyCode"),
               "industry_category": p.get("industryCategory"), "service_level": p.get("serviceLevel"),
               "created": p.get("createTime"), "admin": admin_link(prop)}

        def part(key, fn):
            try:
                out[key] = fn()
            except HttpError as e:
                out[key] = {"error": _http_error(e)}

        part("key_events", lambda: [{"event_name": k.get("eventName"), "counting_method": k.get("countingMethod"),
                                     "removable": k.get("deletable"), "custom": k.get("custom")}
                                    for k in _list(lambda **kw: adm.properties().keyEvents().list(
                                        parent=prop, pageSize=200, **kw), "keyEvents")])
        part("custom_dimensions", lambda: [{"parameter_name": d.get("parameterName"), "display_name": d.get("displayName"),
                                            "scope": d.get("scope"), "description": d.get("description", "")}
                                           for d in _dims(adm, prop)])
        part("custom_metrics", lambda: [{"parameter_name": m.get("parameterName"), "display_name": m.get("displayName"),
                                         "measurement_unit": m.get("measurementUnit"), "description": m.get("description", "")}
                                        for m in _metrics(adm, prop)])
        part("data_streams", lambda: [{"stream_id": _tail(s["name"]), "display_name": s.get("displayName"),
                                       "type": s.get("type"),
                                       "measurement_id": (s.get("webStreamData") or {}).get("measurementId"),
                                       "website": (s.get("webStreamData") or {}).get("defaultUri")}
                                      for s in _streams(adm, prop)])
        part("google_ads_links", lambda: [{"customer_id": l.get("customerId"),
                                           "ads_personalization": l.get("adsPersonalizationEnabled"),
                                           "created": l.get("createTime")} for l in _links(adm, prop)])
        part("data_retention", lambda: {k: v for k, v in adm.properties().getDataRetentionSettings(
            name=f"{prop}/dataRetentionSettings").execute().items() if k != "name"})
        return out

    def get_change_history(
        property_id: PropertyId,
        days: Annotated[int, Field(description="How many days back to look (1-90, default 30).")] = 30,
        limit: Annotated[int, Field(description="Maximum change events (1-200, default 50).")] = 50,
    ) -> dict:
        """Recent configuration changes of a GA4 property from Google's change history: when,
        who (user, system or support), and which settings were created, updated or deleted
        (key events, custom definitions, streams, links, retention, property settings). Use it
        to audit changes or to check that a change made here was applied. Newest first."""
        prop = clean_property(property_id)
        days = max(1, min(int(days or 30), 90))
        limit = max(1, min(int(limit or 50), 200))
        adm = _admin()
        p = get_property(adm, prop)
        account = p.get("account") or p.get("parent")
        since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        resp = adm.accounts().searchChangeHistoryEvents(account=account, body={
            "property": prop, "earliestChangeTime": since, "pageSize": limit}).execute()
        events = []
        for ev in resp.get("changeHistoryEvents", [])[:limit]:
            changes = []
            for c in ev.get("changes", []):
                after = c.get("resourceAfterChange") or {}
                before = c.get("resourceBeforeChange") or {}
                kind = next(iter(after or before), "")
                changes.append({"action": c.get("action"), "resource": c.get("resource"), "type": kind})
            events.append({"time": ev.get("changeTime"), "actor": ev.get("actorType"),
                           "user": ev.get("userActorEmail"), "changes": changes})
        return {"property_id": _tail(prop), "since": since, "events": events, "count": len(events)}

    mcp.tool(name="get_property_settings", annotations=READ_ANNOTATIONS)(get_property_settings)
    mcp.tool(name="get_change_history", annotations=READ_ANNOTATIONS)(get_change_history)

    # everything else on this connector only reads
    for t in mcp._tool_manager.list_tools():
        if t.annotations is None:
            t.annotations = READ_ANNOTATIONS

    return [fn.__name__ for fn in tools]
