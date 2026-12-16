"""Isolated test of the GA4 write tools (ga4_full/writes.py).

Run from the project folder:   python tests/test_ga4_full_writes.py
Temporary database, fake Google Analytics Admin API (no network, no Google account).
Exit code 0 = all passed.
"""

import os
import sys
import tempfile
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from shared import database as db  # noqa: E402

db.DB_PATH = os.path.join(tempfile.mkdtemp(), "t.db")
db.init_db()
with db.db() as c:
    for tok, cl in (("tok", "cl1"), ("tok2", "cl2")):
        c.execute("INSERT INTO mcp_tokens(token,mcp_client_id,user_email,google_refresh_token,scopes,service) "
                  "VALUES(?,?,?,?,?,?)", (tok, cl, f"{cl}@x", "r", "[]", "ga4-full"))

from googleapiclient.errors import HttpError  # noqa: E402

from ga4_full import writes as W  # noqa: E402

CUR = {"t": "tok"}
W.get_access_token = lambda: NS(token=CUR["t"])
SEEN = {"n": 12}
W.event_seen = lambda prop, ev: SEEN["n"]

ST, CALLS = {}, []
P = "properties/111"


def reset(level="GOOGLE_ANALYTICS_STANDARD"):
    ST.clear()
    CALLS.clear()
    ST.update(
        prop={"name": P, "displayName": "Demo", "account": "accounts/9", "parent": "accounts/9",
              "timeZone": "UTC", "currencyCode": "USD", "serviceLevel": level},
        key=[{"name": f"{P}/keyEvents/1", "eventName": "purchase", "deletable": False,
              "countingMethod": "ONCE_PER_EVENT"},
             {"name": f"{P}/keyEvents/2", "eventName": "sign_up", "deletable": True,
              "countingMethod": "ONCE_PER_SESSION"}],
        dims=[{"name": f"{P}/customDimensions/5", "parameterName": "plan_type", "displayName": "Plan type",
               "scope": "EVENT"}],
        mets=[{"name": f"{P}/customMetrics/6", "parameterName": "video_seconds", "displayName": "Video seconds",
               "measurementUnit": "SECONDS", "scope": "EVENT"}],
        ret={"name": f"{P}/dataRetentionSettings", "eventDataRetention": "FOURTEEN_MONTHS",
             "userDataRetention": "FOURTEEN_MONTHS", "resetUserDataOnNewActivity": True},
        streams=[{"name": f"{P}/dataStreams/77", "displayName": "Main", "type": "WEB_DATA_STREAM",
                  "webStreamData": {"defaultUri": "https://www.example.com", "measurementId": "G-AAA"}}],
        links=[],
        accounts=[{"account": "accounts/9", "displayName": "Acc",
                   "propertySummaries": [{"property": P, "displayName": "Demo"}]}],
    )


class Ex:
    def __init__(self, f):
        self.f = f

    def execute(self):
        return self.f()


def e(code):
    raise HttpError(NS(status=code, reason="x"), b'{"error":{"message":"boom %d"}}' % code)


def lst(key, items):
    return lambda **k: Ex(lambda: {key: list(items())})


class Coll:
    def __init__(self, key, stkey):
        self.key, self.stkey = key, stkey

    def list(self, parent, pageSize=200, pageToken=None):
        return Ex(lambda: {self.key: list(ST[self.stkey])})

    def create(self, parent, body):
        CALLS.append(("create", self.key, body))
        new = dict(body, name=f"{parent}/{self.key}/{900 + len(CALLS)}")
        if self.key == "dataStreams":
            new["webStreamData"] = dict(body["webStreamData"], measurementId="G-NEW")
        return Ex(lambda: (ST[self.stkey].append(new), new)[1])

    def delete(self, name):
        CALLS.append(("delete", self.key, name))
        return Ex(lambda: ST.__setitem__(self.stkey, [x for x in ST[self.stkey] if x["name"] != name]))

    def patch(self, name, updateMask, body):
        CALLS.append(("patch", self.key, name, updateMask, body))

        def go():
            for x in ST[self.stkey]:
                if x["name"] == name:
                    x.update(body)
                    return x
        return Ex(go)

    def archive(self, name, body):
        CALLS.append(("archive", self.key, name))
        return Ex(lambda: ST.__setitem__(self.stkey, [x for x in ST[self.stkey] if x["name"] != name]))

    def get(self, name):
        hit = next((x for x in ST[self.stkey] if x["name"] == name), None)
        return Ex(lambda: hit if hit else e(404))


class Props:
    def get(self, name):
        return Ex(lambda: ST["prop"] if name == P else e(403))

    def create(self, body):
        CALLS.append(("create", "property", body))
        return Ex(lambda: dict(body, name="properties/222"))

    def keyEvents(self):
        return Coll("keyEvents", "key")

    def customDimensions(self):
        return Coll("customDimensions", "dims")

    def customMetrics(self):
        return Coll("customMetrics", "mets")

    def dataStreams(self):
        return Coll("dataStreams", "streams")

    def googleAdsLinks(self):
        return Coll("googleAdsLinks", "links")

    def getDataRetentionSettings(self, name):
        return Ex(lambda: dict(ST["ret"]))

    def updateDataRetentionSettings(self, name, updateMask, body):
        CALLS.append(("retention", updateMask, body))
        return Ex(lambda: (ST["ret"].update(body), ST["ret"])[1])


class Summ:
    def list(self, pageSize=200, pageToken=None):
        return Ex(lambda: {"accountSummaries": ST["accounts"]})


class Accts:
    def searchChangeHistoryEvents(self, account, body):
        CALLS.append(("history", account, body["property"]))
        return Ex(lambda: {"changeHistoryEvents": [{"changeTime": "2026-12-14T10:00:00Z", "actorType": "USER",
                                                    "userActorEmail": "a@x", "changes": [
                                                        {"action": "CREATED", "resource": f"{P}/keyEvents/2",
                                                         "resourceAfterChange": {"keyEvent": {}}}]}]})


ADM = NS(properties=lambda: Props(), accountSummaries=lambda: Summ(), accounts=lambda: Accts())
W._admin = lambda: ADM

from mcp.server.fastmcp import FastMCP  # noqa: E402

m = FastMCP("t")


@m.tool()
def list_ga4_properties() -> dict:
    return {}


names = W.register(m)
T = {t.name: t for t in m._tool_manager.list_tools()}
fn = {n: T[n].fn for n in T}
R = []


def ok(name, cond, info=""):
    R.append((name, bool(cond), info))


def two_step(tool, **kw):
    p = fn[tool](**kw)
    if p.get("status") != "confirmation_required":
        return p, None
    return p, fn[tool](**kw, confirm_token=p["confirm_token"])


ok("14 write tools", len(names) == 14 and all(T[n].annotations.destructiveHint for n in names), names)
ok("reads annotated", T["list_ga4_properties"].annotations.readOnlyHint
   and T["get_property_settings"].annotations.readOnlyHint and T["get_change_history"].annotations.readOnlyHint)
ok("confirm_token documented", all("description" in T[n].parameters["properties"]["confirm_token"] for n in names))

# key events
reset()
p, d = two_step("mark_key_event", property_id="111", event_name="generate_lead")
ok("mark preview changes nothing", p["status"] == "confirmation_required" and p["nothing_changed_yet"]
   and len([c for c in CALLS if c[0] == "create"]) == 1, p)
ok("mark done", d["status"] == "done" and CALLS[0][2] == {"eventName": "generate_lead",
                                                          "countingMethod": "ONCE_PER_EVENT"}
   and d["undo"]["tool"] == "unmark_key_event", d)
ok("token reuse refused", fn["mark_key_event"](property_id="111", event_name="generate_lead",
                                               confirm_token=p["confirm_token"])["status"] == "not_executed")
reset()
ok("mark existing = noop", fn["mark_key_event"](property_id="111", event_name="sign_up")["status"] == "no_change_needed")
SEEN["n"] = 0
ok("unseen event warned", any("No 'lead_x'" in w for w in
                              fn["mark_key_event"](property_id="111", event_name="lead_x")["warnings"]))
SEEN["n"] = 12
ok("reserved name refused", fn["mark_key_event"](property_id="111", event_name="google_x")["status"] == "refused")
ok("measurement id refused", "measurement ID" in fn["mark_key_event"](property_id="G-ABC", event_name="x").get("reason", ""))
ok("no access refused", "not accessible" in fn["mark_key_event"](property_id="333", event_name="abc").get("reason", ""))
p, d = two_step("unmark_key_event", property_id="111", event_name="sign_up")
ok("unmark done", d["status"] == "done" and ("delete", "keyEvents", f"{P}/keyEvents/2") in CALLS
   and d["undo"]["arguments"]["counting_method"] == "ONCE_PER_SESSION", d)
ok("built-in refused", fn["unmark_key_event"](property_id="111", event_name="purchase")["status"] == "refused")
ok("unmark missing noop", fn["unmark_key_event"](property_id="111", event_name="nope")["status"] == "no_change_needed")

# stale preview
reset()
p = fn["mark_key_event"](property_id="111", event_name="generate_lead")
ST["key"].append({"name": f"{P}/keyEvents/3", "eventName": "other", "deletable": True})
s = fn["mark_key_event"](property_id="111", event_name="generate_lead", confirm_token=p["confirm_token"])
ok("stale refused", s["status"] == "not_executed" and not any(c[0] == "create" for c in CALLS), s)
p = fn["mark_key_event"](property_id="111", event_name="generate_lead")
CUR["t"] = "tok2"
ok("other connection refused", fn["mark_key_event"](property_id="111", event_name="generate_lead",
                                                    confirm_token=p["confirm_token"])["status"] == "not_executed")
CUR["t"] = "tok"
ok("args differ refused", fn["mark_key_event"](property_id="111", event_name="generate_leads",
                                               confirm_token=p["confirm_token"])["status"] == "not_executed")

# custom dimensions
reset()
p, d = two_step("create_custom_dimension", property_id="111", parameter_name="author",
                display_name="Author", scope="EVENT", description="Post author")
ok("dim create", d["status"] == "done" and CALLS[-1][2]["parameterName"] == "author", d)
ok("dim dup noop", fn["create_custom_dimension"](property_id="111", parameter_name="plan_type",
                                                 display_name="X")["status"] == "no_change_needed")
ok("dim display clash", fn["create_custom_dimension"](property_id="111", parameter_name="plan2",
                                                      display_name="plan TYPE")["status"] == "refused")
ok("user param length", fn["create_custom_dimension"](property_id="111", parameter_name="a" * 25,
                                                      display_name="Long", scope="USER")["status"] == "refused")
ok("bad display", fn["create_custom_dimension"](property_id="111", parameter_name="ok1",
                                                display_name="1abc")["status"] == "refused")
p, d = two_step("update_custom_dimension", property_id="111", parameter_name="plan_type", display_name="Plan")
ok("dim update", d["status"] == "done" and CALLS[-1][3] == "displayName"
   and d["undo"]["arguments"]["display_name"] == "Plan type", d)
ok("dim update same noop", fn["update_custom_dimension"](property_id="111", parameter_name="plan_type",
                                                         display_name="Plan")["status"] == "no_change_needed")
ok("dim update missing", fn["update_custom_dimension"](property_id="111", parameter_name="zzz",
                                                       display_name="Q")["status"] == "refused")
p, d = two_step("archive_custom_dimension", property_id="111", parameter_name="plan_type")
ok("dim archive", d["status"] == "done" and CALLS[-1][0] == "archive"
   and any("cannot be reversed" in w for w in p["warnings"]), d)

# custom metrics
reset()
p, d = two_step("create_custom_metric", property_id="111", parameter_name="read_time",
                display_name="Read time", measurement_unit="SECONDS")
ok("metric create", d["status"] == "done" and CALLS[-1][2]["measurementUnit"] == "SECONDS", d)
p, d = two_step("update_custom_metric", property_id="111", parameter_name="video_seconds",
                measurement_unit="MINUTES")
ok("metric update unit", d["status"] == "done" and CALLS[-1][3] == "measurementUnit"
   and p["warnings"], d)
p, d = two_step("archive_custom_metric", property_id="111", parameter_name="video_seconds")
ok("metric archive", d["status"] == "done", d)

# data retention
reset()
p, d = two_step("update_data_retention", property_id="111", event_data_retention="TWO_MONTHS")
ok("retention shorten warned", d["status"] == "done" and any("cannot be restored" in w for w in p["warnings"])
   and CALLS[-1] == ("retention", "eventDataRetention", {"eventDataRetention": "TWO_MONTHS"}), (p, d))
ok("retention 360 only", fn["update_data_retention"](property_id="111",
                                                     event_data_retention="FIFTY_MONTHS")["status"] == "refused")
reset("GOOGLE_ANALYTICS_360")
ok("retention 360 ok", fn["update_data_retention"](property_id="111",
                                                   event_data_retention="FIFTY_MONTHS")["status"] == "confirmation_required")
reset()
ok("retention same noop", fn["update_data_retention"](property_id="111",
                                                      event_data_retention="FOURTEEN_MONTHS")["status"] == "no_change_needed")
p, d = two_step("update_data_retention", property_id="111", reset_user_data_on_new_activity="false")
ok("retention reset flag", d["status"] == "done" and CALLS[-1][2] == {"resetUserDataOnNewActivity": False}
   and d["undo"]["arguments"]["reset_user_data_on_new_activity"] == "true", d)

# streams
reset()
ok("stream same host noop", fn["create_web_stream"](property_id="111",
                                                    website_url="https://www.example.com/x")["status"] == "no_change_needed")
p, d = two_step("create_web_stream", property_id="111", website_url="https://shop.example.com")
ok("stream create", d["status"] == "done" and d["result"]["measurement_id"] == "G-NEW", d)
ok("stream bad url", fn["create_web_stream"](property_id="111", website_url="example")["status"] == "refused")
p, d = two_step("rename_data_stream", property_id="111", stream_id="77", display_name="Website")
ok("stream rename", d["status"] == "done" and d["undo"]["arguments"]["display_name"] == "Main", d)
ok("stream missing", fn["rename_data_stream"](property_id="111", stream_id="5", display_name="Q")["status"] == "refused")

# Google Ads links
reset()
p, d = two_step("link_google_ads", property_id="111", customer_id="123-456-7890")
ok("ads link", d["status"] == "done" and CALLS[-1][2] == {"customerId": "1234567890",
                                                          "adsPersonalizationEnabled": True}, d)
ok("ads link dup noop", fn["link_google_ads"](property_id="111", customer_id="1234567890")["status"] == "no_change_needed")
p, d = two_step("unlink_google_ads", property_id="111", customer_id="123-456-7890")
ok("ads unlink", d["status"] == "done" and CALLS[-1][0] == "delete", d)
ok("ads bad id", fn["link_google_ads"](property_id="111", customer_id="12345")["status"] == "refused")

# new property
reset()
p, d = two_step("create_property", account_id="9", display_name="New site", time_zone="Asia/Tehran",
                currency_code="usd")
ok("property create", d["status"] == "done" and d["result"]["property_id"] == "222"
   and CALLS[-1][2]["currencyCode"] == "USD", d)
ok("property dup noop", fn["create_property"](account_id="9", display_name="demo",
                                              time_zone="UTC")["status"] == "no_change_needed")
ok("bad tz", fn["create_property"](account_id="9", display_name="X", time_zone="Mars/Base")["status"] == "refused")
ok("unknown account", fn["create_property"](account_id="8", display_name="X", time_zone="UTC")["status"] == "refused")

# reads
reset()
s = fn["get_property_settings"](property_id="111")
ok("settings", s["account_id"] == "9" and len(s["key_events"]) == 2 and s["data_streams"][0]["measurement_id"] == "G-AAA"
   and s["data_retention"]["eventDataRetention"] == "FOURTEEN_MONTHS", s)
h = fn["get_change_history"](property_id="111", days=500)
ok("history", h["count"] == 1 and CALLS[-1] == ("history", "accounts/9", P) and h["events"][0]["changes"][0]["type"] == "keyEvent", h)

# daily cap
reset()
with db.db() as c:
    for i in range(W.MAX_CHANGES_PER_DAY):
        c.execute("INSERT INTO ga4_changes(confirm_token,mcp_client_id,status,executed_at) VALUES(?,?, 'done', unixepoch())",
                  (f"x{i}", "cl1"))
ok("daily cap", "Safety limit" in fn["mark_key_event"](property_id="111", event_name="abc").get("reason", ""))
CUR["t"] = "tok2"
ok("cap per connection", fn["mark_key_event"](property_id="111", event_name="abc")["status"] == "confirmation_required")
CUR["t"] = "tok"

# Google error on execute
reset()
with db.db() as c:
    c.execute("DELETE FROM ga4_changes WHERE confirm_token LIKE 'x%'")
p = fn["create_custom_metric"](property_id="111", parameter_name="err_m", display_name="Err")
orig = Coll.create
Coll.create = lambda self, parent, body: Ex(lambda: e(400))
d = fn["create_custom_metric"](property_id="111", parameter_name="err_m", display_name="Err",
                               confirm_token=p["confirm_token"])
Coll.create = orig
ok("google error reported", d["status"] == "error" and "boom 400" in d["error"], d)
with db.db() as c:
    st = c.execute("SELECT status FROM ga4_changes WHERE confirm_token=?", (p["confirm_token"],)).fetchone()[0]
ok("failed logged", st == "failed", st)

bad = [x for x in R if not x[1]]
for n, good, info in R:
    print(("PASS " if good else "FAIL ") + n + ("" if good else f"  {str(info)[:400]}"))
print(f"{len(R) - len(bad)}/{len(R)} passed")
sys.exit(1 if bad else 0)
