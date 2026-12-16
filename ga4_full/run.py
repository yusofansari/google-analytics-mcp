"""
Entry point for the Google Analytics 4 connector WITH write access (/mcp/ga4-full).
Same read tools as /mcp/ga4 plus guarded write tools (ga4_full/writes.py), own OAuth client
and Cloud project (analytics.readonly + analytics.edit).
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.config import BASE_URL, GOOGLE_SCOPES
from shared.database import init_db
from shared.google_oauth_provider import GoogleOAuthProvider
from shared.callback_handler import handle_google_callback
from shared.optional import load
from shared import annotations, tool_design
from shared.asgi_wrapper import create_app
from shared.tool_logging import create_logging_middleware

# Optional add-ons of the hosted SaveYourClicks connectors; each is None when its
# file is absent (open-source copy), and the feature is then off.
help_tool = load("help")
ai_visibility = load("ai_visibility")
emails = load("emails")
connect_page = load("connect_page")

init_db()

SERVICE = "ga4-full"
SERVICE_PREFIX = f"/mcp/{SERVICE}"
PORT = 8104

import ga4.server as server  # noqa: E402

# The GA4 read tools build their clients with GOOGLE_SCOPES["ga4"]; in this process
# they refresh with this connector's own scope set instead (its connections grant
# analytics.readonly + analytics.edit + email). ga4/server.py itself is unchanged,
# so the read-only /mcp/ga4 connector is not touched.
server.GOOGLE_SCOPES = {**GOOGLE_SCOPES, "ga4": GOOGLE_SCOPES[SERVICE]}

from ga4_full import writes  # noqa: E402

server.mcp._mcp_server.name = "Google Analytics 4 (full access)"
if help_tool:
    help_tool.apply_help(server.mcp, "Google Analytics 4")
if ai_visibility:
    ai_visibility.install(server.mcp, SERVICE)   # no-op unless AI_VISIBILITY_ENABLED=1
writes.register(server.mcp)              # after help/AI tools: annotates the rest read-only
tool_design.apply(server.mcp, SERVICE)   # consolidated tools, parameter docs, descriptions
annotations.apply(server.mcp, SERVICE)   # last: title + read/write hints on every tool

from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions

server.mcp.settings.streamable_http_path = SERVICE_PREFIX
server.mcp.settings.json_response = True
server.mcp.settings.stateless_http = True
server.mcp.settings.transport_security.enable_dns_rebinding_protection = False

provider = GoogleOAuthProvider(SERVICE)
server.mcp._auth_server_provider = provider

from mcp.server.auth.provider import ProviderTokenVerifier

server.mcp._token_verifier = ProviderTokenVerifier(provider)

server.mcp.settings.auth = AuthSettings(
    issuer_url=f"{BASE_URL}{SERVICE_PREFIX}",
    resource_server_url=f"{BASE_URL}{SERVICE_PREFIX}",
    client_registration_options=ClientRegistrationOptions(enabled=True),
)

# Google redirects to the service's registered callback <base>/mcp/<service>/callback.
CALLBACK_URL = provider.callback_url


@server.mcp.custom_route("/callback", methods=["GET"])
async def google_callback(request):
    return await handle_google_callback(request, CALLBACK_URL)


# Optional "Connected" page form (2026-12-11): stores answers, then 303 to the client.
if connect_page:
    @server.mcp.custom_route("/connected", methods=["POST"])
    async def connected(request):
        return await connect_page.handle_connected(request)


# Unsubscribe link of the opt-in emails (GET) and RFC 8058 one-click (POST).
if emails:
    @server.mcp.custom_route("/unsubscribe", methods=["GET", "POST"])
    async def unsubscribe(request):
        return await emails.handle_unsubscribe(request)


if __name__ == "__main__":
    import uvicorn

    starlette_app = server.mcp.streamable_http_app()
    app = create_app(starlette_app, SERVICE_PREFIX)
    app = create_logging_middleware(app, SERVICE_PREFIX, SERVICE)

    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")
