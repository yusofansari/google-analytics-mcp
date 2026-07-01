# Google Analytics 4 (GA4) MCP Server

A [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server that connects **Google Analytics 4** to [Claude](https://claude.ai) and any MCP-compatible AI client — **44 tools** for traffic analysis, funnels, real-time data, and e-commerce reporting through natural language.

Ask *"how did organic traffic convert last week?"* or *"show my signup funnel drop-off"* and get answers straight from GA4 — no report builder, no exports.

## Features

- **44 tools** over the `analytics.readonly` scope
- Traffic, engagement, and acquisition reports
- **Real-time** users, events, pages, and sources
- Funnel, cohort, and pivot reports
- User demographics and e-commerce / revenue analysis
- Per-user OAuth 2.0 — every user connects their own Google account
- Stateless: your Analytics data is never stored

## Quick Start

### Use as a Claude Connector (no install)

1. Open [claude.ai/settings/connectors](https://claude.ai/settings/connectors)
2. Click **Add custom connector**
3. Enter: `https://saveyourclicks.com/mcp/ga4`
4. Claude handles Google sign-in automatically via OAuth 2.0.

### Self-host

```bash
git clone https://github.com/YOUR_USERNAME/google-analytics-mcp.git
cd google-analytics-mcp
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # fill in your Google OAuth credentials
python ga4/run.py
```

You'll need a Google Cloud OAuth client with the **Google Analytics Data API** enabled. Production systemd + nginx examples are in [`deploy/`](deploy/).

## How it works

The server uses [FastMCP](https://github.com/modelcontextprotocol) with a custom OAuth 2.0 provider so each user authenticates with their own Google account. Tokens are the only thing persisted (short-lived access + refresh); GA4 responses stream straight through to the model and are never stored. OAuth, token storage, and the ASGI wrapper live in [`shared/`](shared/).

## Privacy & Security

- **No data storage** — Google API data is never retained
- **Token-only storage** — only OAuth tokens are kept (24h access, 90d refresh)
- **Per-user isolation** — complete separation between users
- **HTTPS only** and compliant with the [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy)

## License

[MIT](LICENSE)

## Author

**Yusof Ansari-Renani** — [saveyourclicks.com](https://saveyourclicks.com)

- [LinkedIn](https://www.linkedin.com/in/yusof-ansari-renani-325319222/)
- [Telegram](https://t.me/yusofansari)

---

*Keywords: Google Analytics MCP, GA4 MCP server, Claude MCP, Model Context Protocol, analytics automation, Google Analytics Data API, AI marketing analytics.*
