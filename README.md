# Google Analytics 4 (GA4) MCP Server

**Free hosted Google Analytics 4 MCP connector for Claude, ChatGPT, Grok Build (formerly Cursor), VS Code, Codex and any MCP client, plus the open-source Python server behind it.** Ask about traffic, conversions, funnels, e-commerce and real-time users in plain language, and run a free check of how often ChatGPT mentions your site.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) [![Free hosted connector](https://img.shields.io/badge/Hosted_connector-Free-22c55e)](https://saveyourclicks.com/mcp/google-analytics/) [![Free AI visibility check](https://img.shields.io/badge/AI_visibility_check-Free-8b5cf6)](#free-ai-visibility-check-hosted-connector) [![MCP: Streamable HTTP + OAuth 2.1](https://img.shields.io/badge/MCP-Streamable_HTTP_%2B_OAuth_2.1-3b82f6)](https://modelcontextprotocol.io/) [![yusofansari/google-analytics-mcp MCP server](https://glama.ai/mcp/servers/yusofansari/google-analytics-mcp/badges/score.svg)](https://glama.ai/mcp/servers/yusofansari/google-analytics-mcp)

| Connector | One-click install |
|---|---|
| **Google Analytics 4** (`/mcp/ga4`, 46 tools, read-only) | [![Add to Claude](https://img.shields.io/badge/Claude-Add_connector-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=SaveYourClicks%20Google%20Analytics&connectorUrl=https%3A%2F%2Fsaveyourclicks.com%2Fmcp%2Fga4%3Fvia%3Dgithub) [![Add to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](https://cursor.com/install-mcp?name=saveyourclicks-ga4&config=eyJ1cmwiOiJodHRwczovL3NhdmV5b3VyY2xpY2tzLmNvbS9tY3AvZ2E0P3ZpYT1naXRodWIifQ%3D%3D) [![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_Server-0098FF?style=for-the-badge)](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-ga4%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fga4%253Fvia%253Dgithub%2522%257D) [![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_Server-24bfa5?style=for-the-badge)](https://vscode.dev/redirect?url=vscode-insiders%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-ga4%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fga4%253Fvia%253Dgithub%2522%257D) |

Ask *"how did organic traffic convert last week?"*, *"where do users drop out of my signup funnel?"* or *"how many people are on the site right now?"* and get answers straight from your own GA4 property. No report builder, no exports, no API keys.

## Contents

- [Why this server](#why-this-server)
- [Use it in 30 seconds (hosted, free)](#use-it-in-30-seconds-hosted-free)
- [Free AI visibility check (hosted connector)](#free-ai-visibility-check-hosted-connector)
- [What you can ask](#what-you-can-ask)
- [Tools](#tools)
- [Privacy and security](#privacy-and-security)
- [Hosted or self-hosted?](#hosted-or-self-hosted)
- [Self-host quick start](#self-host-quick-start)
- [Run locally over stdio (Docker or Python)](#run-locally-over-stdio-docker-or-python)
- [Glama](#glama)
- [FAQ](#faq)
- [Related servers](#related-servers)

## Why this server

- **Free hosted connector, nothing to install.** Paste a URL into your AI client and sign in with Google. No API key, no Google Cloud project, no local Python.
- **Works with any MCP client** that supports remote servers: Claude (web, Desktop, mobile, Claude Code), ChatGPT, Grok Build (formerly Cursor), VS Code with GitHub Copilot, Codex, Grok, Devin, Kilo Code, Cline, Zed and more.
- **Read-only by design.** The connector uses the `analytics.readonly` scope and every tool is a read tool, so it cannot change your GA4 settings or data.
- **Every GA4 report type:** standard, comparison, pivot, cohort, funnel and batch reports, plus ready-made tools for traffic sources, landing pages, events, conversions, e-commerce, demographics, devices and real-time users.
- **Accurate custom reports.** The assistant can look up every dimension and metric of your property and check that they work together before it runs a report.
- **Free AI visibility check** (hosted only): how often ChatGPT mentions and cites your site when it answers real buyer questions.
- **Your own data, your own account.** Each user signs in with their own Google account (OAuth 2.1). Analytics data is streamed to your AI client and not stored.
- **Open source (MIT).** The code in this repository is the same code that runs the hosted connector, minus a few hosted-only extras.

## Use it in 30 seconds (hosted, free)

Paste this URL into your AI client:

| Connector | URL | Google scope | Tools (hosted) |
|---|---|---|---|
| Google Analytics 4 | `https://saveyourclicks.com/mcp/ga4?via=github` | `analytics.readonly` | 46 (all read) |

It uses Streamable HTTP and OAuth 2.1 with dynamic client registration, so every client below only needs the URL; the first connection opens Google sign-in, where you pick the Google account that has access to your GA4 properties. The examples use the server name `saveyourclicks-ga4`.

> **Google sign-in note:** Google's review of the Analytics scope for this connector is still pending. Until it is finished, Google shows an "unverified app" screen at sign-in: choose **Advanced**, then continue to SaveYourClicks.

### Claude (claude.ai, Claude Desktop, Claude mobile)

One click: use the **Add to Claude** button above. It opens Claude's "Add custom connector" dialog with the name and URL filled in; you review it and click **Add**.

Or by hand:

1. Open **Customize → Connectors** ([claude.ai/customize/connectors](https://claude.ai/customize/connectors)). Claude Desktop has the same screen.
2. Click **+ Add** → **Add custom connector**.
3. Paste `https://saveyourclicks.com/mcp/ga4?via=github` and click **Add**, then **Connect** and sign in with Google.
4. In a chat, turn it on under **+** → **Connectors**.

Connectors are saved to your Claude account, so they also show up in Claude Desktop, the mobile apps and Claude Code. The Free plan allows one custom connector. On Team and Enterprise plans, an Owner adds the connector under **Organization settings → Connectors**, then members click **Connect**.

### Grok Build (formerly Cursor)

One click: use the **Add to Cursor** button above (the install link still uses the Cursor name). Or add it to `~/.cursor/mcp.json` (all projects) or `.cursor/mcp.json` (one project):

```json
{
  "mcpServers": {
    "saveyourclicks-ga4": {
      "url": "https://saveyourclicks.com/mcp/ga4?via=github"
    }
  }
}
```

Save the file; the server appears under **Customize → MCPs** and asks you to sign in on first use. In the Grok Build terminal app:

```bash
grok mcp add --transport http saveyourclicks-ga4 https://saveyourclicks.com/mcp/ga4?via=github
```

### ChatGPT

1. Open **Plugins** ([chatgpt.com/plugins](https://chatgpt.com/plugins)) → **+** → **Add custom MCP server**.
2. Enter a name (for example "SaveYourClicks Google Analytics") and the server URL `https://saveyourclicks.com/mcp/ga4?via=github`.
3. Authentication: **OAuth**, and leave the client credentials empty.
4. Tick **I understand and want to continue**, then **Create as a plugin**, install it and sign in with Google.
5. In a chat, type `@` and pick it.

Plans: OpenAI documents custom MCP servers on ChatGPT web for **Business** (admins and owners) and **Enterprise/Edu** (with the "Create plugins with MCPs" permission). Pro users report it works after turning on **Developer mode** in Settings → Security; Plus is not confirmed. On Free, Go or Plus, use the Codex route below, which works on every ChatGPT plan.

### VS Code (GitHub Copilot)

One click: use the **Install in VS Code** or **VS Code Insiders** button above. Or run **MCP: Add Server** → **HTTP** → paste the URL, or add it to `.vscode/mcp.json` (note the `servers` key):

```json
{
  "servers": {
    "saveyourclicks-ga4": {
      "type": "http",
      "url": "https://saveyourclicks.com/mcp/ga4?via=github"
    }
  }
}
```

From a terminal:

```bash
code --add-mcp '{"name":"saveyourclicks-ga4","type":"http","url":"https://saveyourclicks.com/mcp/ga4?via=github"}'
```

MCP works on Copilot Free, Pro, Pro+ and Max. On Copilot Business and Enterprise, an admin must turn on the "MCP servers in Copilot" policy (off by default).

### Claude Code

```bash
claude mcp add --transport http --scope user saveyourclicks-ga4 https://saveyourclicks.com/mcp/ga4?via=github
```

Then start `claude`, run `/mcp`, pick the server and sign in with Google. If you already added the connector on claude.ai with the same account, it is there already. Claude Code needs a paid Claude plan or a Console (API) account.

### Codex (CLI, IDE extension, ChatGPT desktop app)

```bash
codex mcp add saveyourclicks-ga4 --url https://saveyourclicks.com/mcp/ga4?via=github
codex mcp login saveyourclicks-ga4
```

Or in `~/.codex/config.toml`:

```toml
[mcp_servers.saveyourclicks-ga4]
url = "https://saveyourclicks.com/mcp/ga4?via=github"
```

The Codex CLI, the Codex IDE extension and the ChatGPT desktop app share this config. In the desktop app you can also use **Settings → MCP servers → Add server** (Streamable HTTP). Codex is included in every ChatGPT plan, Free and Go too.

<details>
<summary><strong>More clients</strong>: Grok, Devin, Kilo Code, Cline, Antigravity, Gemini CLI, Zed, goose, LM Studio, Raycast, Perplexity, Copilot Studio</summary>

Any client that supports remote MCP servers over Streamable HTTP with OAuth works the same way: paste the URL and sign in with Google.

- **Grok (grok.com):** [grok.com/connectors](https://grok.com/connectors) → **New Connector** → **Custom** → paste the URL → sign in. On Grok Business and Enterprise, an admin adds the connector first in console.x.ai.
- **Devin Desktop (formerly Windsurf):** `~/.config/devin/mcp_config.json` or `.devin/mcp_config.json`:
  ```json
  { "mcpServers": { "saveyourclicks-ga4": { "url": "https://saveyourclicks.com/mcp/ga4?via=github", "transport": "http" } } }
  ```
- **Devin CLI:** `devin mcp add -s user saveyourclicks-ga4 https://saveyourclicks.com/mcp/ga4?via=github`, then `devin mcp login saveyourclicks-ga4`.
- **Devin (app.devin.ai):** **Customize → MCPs** → **+** → **New MCP** → transport **HTTP** → URL → Authentication **Automatic** → **Add** → **Connect**. Choose **Access: Personal** so each member signs in with their own Google account.
- **Kilo Code:** **Settings → MCP** → **Add Server** → **Remote (HTTP)**, or `kilo.jsonc`:
  ```json
  { "mcp": { "saveyourclicks-ga4": { "type": "remote", "url": "https://saveyourclicks.com/mcp/ga4?via=github", "enabled": true } } }
  ```
- **Cline:** **MCP Servers** → **Remote Servers** → name, URL, transport **Streamable HTTP**. In `cline_mcp_settings.json` set `"type": "streamableHttp"` (without it Cline assumes SSE). CLI: `cline mcp add saveyourclicks-ga4 https://saveyourclicks.com/mcp/ga4?via=github --transport http --yes`, then `cline mcp` → **Authorize OAuth**.
- **Antigravity (CLI, app, IDE):** `agy mcp add --type http saveyourclicks-ga4 https://saveyourclicks.com/mcp/ga4?via=github`, or `"serverUrl": "https://saveyourclicks.com/mcp/ga4?via=github"` in `mcp_config.json`, then `/mcp` → **Authenticate**.
- **Gemini CLI:** `gemini mcp add --transport http saveyourclicks-ga4 https://saveyourclicks.com/mcp/ga4?via=github` (in `settings.json` use `httpUrl`, not `url`), then `/mcp auth saveyourclicks-ga4`.
- **Zed:** **Settings → AI → MCP Servers** → **Add Remote Server**, or `"context_servers": { "saveyourclicks-ga4": { "url": "https://saveyourclicks.com/mcp/ga4?via=github" } }`.
- **goose:** **Extensions** → **Add custom extension** → type **Streamable HTTP** → URL.
- **LM Studio (0.3.17+):** [one-click install link](https://lmstudio.ai/install-mcp?name=saveyourclicks-ga4&config=eyJ1cmwiOiJodHRwczovL3NhdmV5b3VyY2xpY2tzLmNvbS9tY3AvZ2E0P3ZpYT1naXRodWIifQ%3D%3D), or `"url"` in `~/.lmstudio/mcp.json`. Tool use depends on the local model you load.
- **Raycast (Pro):** **Install MCP Server** → transport **HTTP** → URL → OAuth type **Dynamic** → **Sign In**.
- **Perplexity (Pro, Enterprise):** **Account settings → Connectors** → **+ Custom connector** → **Remote** → URL; under **Advanced** choose OAuth and Streamable HTTP.
- **Microsoft Copilot Studio:** agent → **Tools** → **Add a tool** → **New tool** → **Model Context Protocol** → URL → **OAuth 2.0**, type **Dynamic discovery**.

</details>

## Free AI visibility check (hosted connector)

> **Ask: "Check my AI visibility for example.com"**

The hosted GA4 connector includes `check_ai_visibility`, a free check of how visible your site is in ChatGPT. It asks ChatGPT (with web search) about **20 real buyer questions** from your market and reports:

- **Mention rate:** in how many of the answers your brand is named.
- **Average position** of your brand when it is mentioned.
- **Citations:** how often your site is cited as a source.
- **Competitors** ChatGPT names instead of you.
- **Sources** ChatGPT relies on for your market.
- Where available, questions where competitors were named and you were not, and suggested next steps.

How it works:

- Just ask your assistant. If it does not know your website, it asks you or reads the property's host name from GA4. Brand, country and language are optional (for example `brand: Example`, `country: US`, `language: en`); `.ir` domains are checked for the Iranian market in Persian automatically.
- A run takes **3 to 7 minutes**. The assistant starts it and fetches the result a few minutes later with the returned `check_id`; if it says "still running", ask again shortly.
- A finished result for a domain is **reused for 7 days**.
- **Only the domain** (plus the optional brand, country and language) is sent to the checker. No Analytics data leaves your connection.
- The result links to the **full report, free, in Outbloom**.

The free check measures ChatGPT only. To track every AI engine over time (ChatGPT, Gemini, Google AI Overviews, AI Mode, Claude, Perplexity and more), see [Outbloom AI visibility](https://outbloom.ai/ai-visibility).

`check_ai_visibility` is part of the hosted connector only (powered by Outbloom). It is not included in the open-source code in this repository.

## What you can ask

- "How many users and sessions did example.com have last week compared with the week before?"
- "Which traffic sources brought the most conversions this month?"
- "Show the funnel from product page to add_to_cart to purchase, and where users drop off."
- "Which landing pages have the lowest engagement rate?"
- "How many people are on the site right now, and on which pages?"
- "Compare e-commerce revenue by source this quarter with last quarter."
- "Which cities and languages do my users come from?"
- "Build a weekly cohort report of returning new users for the last 6 weeks."
- "At what hours and on which days do we get the most traffic?"
- "Which Google Ads campaigns bring engaged sessions, according to GA4?"
- "List every event and how often it fired in the last 30 days."
- "Check my AI visibility for example.com." (hosted connector)

## Tools

All tools are read-only. Every tool carries a human title and MCP annotations (`readOnlyHint: true`, `destructiveHint: false`), so clients such as Claude and ChatGPT know none of them can change anything.

**Discovery**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `list_ga4_properties` | List GA4 Properties | GA4 accounts and properties your Google account can access | read |

**Core / generic**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `run_report` | Run Report | Custom report with any dimensions, metrics, filters and date ranges | read |
| `run_report_comparison` | Run Report Comparison | Two date ranges side by side; each row carries both periods (`period1_<metric>`, `period2_<metric>`) | read |
| `run_pivot_report` | Run Pivot Report | Cross-tabulates dimensions like a pivot table | read |
| `run_cohort_report` | Run Cohort Report | Follows groups of users over time (retention) | read |
| `run_funnel_report` | Run Funnel Report | How users move through the steps you define, and where they drop off | read |
| `batch_reports` | Run Batch Reports | Up to 5 reports in one API call | read |
| `get_metadata` | Get Dimensions and Metrics | Every dimension and metric available in the property, custom ones included | read |
| `check_compatibility` | Check Dimension and Metric Compatibility | Checks that dimensions and metrics can be used together before a report runs | read |

**Traffic and acquisition**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_traffic_overview` | Get Traffic Overview | Daily sessions, users, page views, bounce rate, duration and engagement | read |
| `get_traffic_sources` | Get Traffic Sources | Traffic by source and medium | read |
| `get_user_acquisition` | Get User Acquisition | The channels that first brought each user | read |
| `get_channel_grouping` | Get Channel Grouping | Traffic by default channel group (Organic Search, Paid Search, Direct and others) | read |
| `get_campaign_performance` | Get Campaign Performance | Sessions, users and conversions per campaign | read |
| `get_google_ads_performance` | Get Google Ads Performance | Google Ads campaigns, ad groups and keywords with GA4 engagement metrics | read |

**Content and pages**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_top_pages` | Get Top Pages | Top pages by views, with engagement metrics | read |
| `get_landing_pages` | Get Landing Pages | The pages users enter the site on, and how they perform | read |
| `get_page_performance` | Get Page Performance | Daily performance of one page | read |
| `get_exit_pages` | Get Exit Pages | Pages where users most often leave the site | read |

**Users and demographics**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_user_demographics` | Get User Demographics | Users by country, with engagement metrics | read |
| `get_user_cities` | Get User Cities | Users by city | read |
| `get_user_language` | Get User Language | Users by language | read |
| `get_user_age_gender` | Get User Age and Gender | Users by age and gender (needs Google Signals) | read |
| `get_new_vs_returning` | Get New vs Returning Users | New and returning users side by side | read |

**Technology and devices**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_device_breakdown` | Get Device Breakdown | Desktop, mobile and tablet | read |
| `get_browser_breakdown` | Get Browser Breakdown | Users by browser | read |
| `get_os_breakdown` | Get OS Breakdown | Users by operating system | read |
| `get_screen_resolution` | Get Screen Resolution | Users by screen resolution | read |

**Events and conversions**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_conversions` | Get Conversions | Conversion events by date | read |
| `get_all_events` | Get All Events | Every event in the property, with counts | read |
| `get_event_by_page` | Get Event by Page | One event broken down by page | read |
| `get_event_by_source` | Get Event by Source | One event broken down by traffic source | read |
| `get_ecommerce_overview` | Get Ecommerce Overview | Revenue, transactions and average purchase value by date | read |
| `get_ecommerce_by_source` | Get Ecommerce by Source | Which traffic sources bring revenue | read |

**Engagement**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_engagement_overview` | Get Engagement Overview | Engagement rate, duration and events per session by date | read |
| `get_hourly_traffic` | Get Hourly Traffic | Traffic by hour of day | read |
| `get_day_of_week_traffic` | Get Day of Week Traffic | Traffic by day of week | read |

**Real-time**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_realtime_users` | Get Realtime Users | Active users right now | read |
| `get_realtime_by_page` | Get Realtime Users by Page | Active users by page | read |
| `get_realtime_by_source` | Get Realtime Users by Source | Active users by traffic source | read |
| `get_realtime_by_country` | Get Realtime Users by Country | Active users by country | read |
| `get_realtime_by_device` | Get Realtime Users by Device | Active users by device | read |
| `get_realtime_events` | Get Realtime Events | Events happening right now | read |
| `get_realtime_last_minutes` | Get Realtime Users per Minute | Active users for each of the last N minutes | read |

**Hosted extras** (hosted connector only, not in this repository)

| Tool | Title | What it does | Access |
|---|---|---|---|
| `check_ai_visibility` | Check AI Visibility (ChatGPT) | The [free AI visibility check](#free-ai-visibility-check-hosted-connector): mention rate, position, citations, competitors and sources in ChatGPT answers | read |
| `get_professional_help` | Get Professional Help | Contact options for hands-on analytics or SEO help; used only when you ask for it | read |

**Counts:** hosted connector 46 tools (44 GA4 tools and 2 extras), all read-only. This repository: 44 tools, all read-only.

## Privacy and security

- **Your Analytics data is not stored.** It is fetched live with your own Google token and streamed to your AI client.
- **What is kept:** OAuth tokens (MCP access token 24 hours, refresh token 90 days), your Google account email, and a log of which tools were called with their arguments (never the data Google returns).
- **Read-only:** the connector asks only for `analytics.readonly` (plus your email) and cannot change anything in GA4.
- **Per-user isolation:** each user signs in with their own Google account and sees only the properties that account can access.
- **Disconnect any time** at [Google Account permissions](https://myaccount.google.com/permissions), and remove the connector from your AI client.
- **The AI visibility check** sends only the domain and the optional brand, country and language to the checker, never Analytics data.
- HTTPS only. The hosted service follows the [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy). Full details: [saveyourclicks.com/privacy](https://saveyourclicks.com/privacy/).

## Hosted or self-hosted?

| | Hosted connector (free) | Self-hosted (this repository) |
|---|---|---|
| Setup | Paste a URL, sign in with Google | Your own Google Cloud project, OAuth client and HTTPS server |
| Cost | Free | Free (MIT); you pay for your own hosting |
| Tools | 46 (all read) | 44 (all read) |
| Free AI visibility check (`check_ai_visibility`) | Yes | No |
| `get_professional_help` | Yes | No |
| Standard, pivot, cohort, funnel and real-time reports | Yes | Yes |
| Google OAuth app | Run by SaveYourClicks (Google's review of `analytics.readonly` pending) | Your own (needs Google's verification for public use) |
| Updates | Automatic | `git pull` |

Also left out of the open-source copy: the optional opt-in emails, the "Connected" page after sign-in (the server sends you straight back to your AI client instead), and a one-time reconnect notice. They load only when their files exist (`shared/optional.py`), so the core server runs without them.

## Self-host quick start

You need Python 3.10 or newer (tested on 3.12), a Google Cloud project and a public HTTPS host for remote clients such as claude.ai.

```bash
git clone https://github.com/yusofansari/google-analytics-mcp.git
cd google-analytics-mcp
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill it in (see below)
python ga4/run.py           # 127.0.0.1:8100, endpoint /mcp/ga4
```

`requirements.txt` pins `mcp[cli]>=1.27.0,<2`. Keep the pin: mcp 2.x renamed FastMCP and breaks this code.

**1. Google Cloud setup**

1. In the [Google Cloud console](https://console.cloud.google.com/), create a project and enable the **Google Analytics Data API** and the **Google Analytics Admin API** (the Admin API lists your properties).
2. Set up the OAuth consent screen and add the scopes `analytics.readonly` and `userinfo.email`. `analytics.readonly` is a sensitive scope: Google shows an "unverified app" screen until your app passes Google's verification, and while the app is in Testing only the test users you list can sign in.
3. Create an OAuth client ID of type **Web application** with the authorized redirect URI `<MCP_BASE_URL>/mcp/ga4/callback`.

**2. Environment** (`.env`, every variable is documented in [`.env.example`](.env.example))

| Variable | Required | Meaning |
|---|---|---|
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | yes | The OAuth client from step 1 |
| `MCP_BASE_URL` | yes | Public base URL, no trailing slash (for example `https://mcp.example.com`). The OAuth issuer, the endpoint `<base>/mcp/ga4` and the Google redirect URI are built from it |

Fixed in code: port 8100 on 127.0.0.1, SQLite database in `data/mcp.db`, MCP access token 24 hours, refresh token 90 days, stateless Streamable HTTP with JSON responses, OAuth 2.1 with dynamic client registration and PKCE.

**3. Run it behind HTTPS**

[`deploy/`](deploy/) has a systemd unit (`mcp-ga4-public.service`) and nginx location blocks (`nginx-ga4-public.conf`) for the MCP endpoint, the OAuth routes and the two `.well-known` metadata paths. Then add `<MCP_BASE_URL>/mcp/ga4` to your AI client like the hosted URL above.

**4. Check it**

```bash
curl https://mcp.example.com/mcp/ga4            # health check: "ok"
python tests/test_annotations.py --env .env     # titles and read-only annotations of every tool
```

**Layout**

```
ga4/          GA4 server: tools (server.py), HTTP entry point (run.py) and stdio entry point (stdio.py)
shared/       OAuth 2.1 provider, Google callback, SQLite token store, annotations, tool-call log, config
deploy/       systemd and nginx examples
tests/        annotation checks
```

**How it works:** the server is built on FastMCP (MCP Python SDK). It acts as an OAuth 2.1 authorization server for your AI client (dynamic client registration, PKCE) and hands the user on to Google's consent screen. Google tokens stay on the server; the client only gets its own MCP token. Each tool call uses the signed-in user's Google token to query the Google Analytics Data API (reports and real-time) or Admin API (property list) and returns the result directly.

## Run locally over stdio (Docker or Python)

For MCP clients that start a local process instead of connecting to a URL. This mode has no OAuth server and no web host: it uses one Google account, given as a refresh token. Without any Google settings the server still starts and lists its 44 tools, so you can inspect it first.

```bash
docker build -t ga4-mcp .
docker run -i --rm \
  -e GOOGLE_CLIENT_ID=... -e GOOGLE_CLIENT_SECRET=... -e GOOGLE_REFRESH_TOKEN=... \
  ga4-mcp

# or without Docker, after pip install -r requirements.txt
python ga4/stdio.py
```

| Variable | Required | Meaning |
|---|---|---|
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | to call tools | An OAuth client of your own (Google Cloud project with the Google Analytics Data API and Google Analytics Admin API enabled) |
| `GOOGLE_REFRESH_TOKEN` | to call tools | A refresh token of that client with the scope `https://www.googleapis.com/auth/analytics.readonly`. One way to get it: add `https://developers.google.com/oauthplayground` as a redirect URI of the client, then use the [OAuth 2.0 Playground](https://developers.google.com/oauthplayground) with "Use your own OAuth credentials" |

Client configuration (Claude Desktop, Cursor and others use the same shape):

```json
{
  "mcpServers": {
    "ga4-mcp": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "GOOGLE_CLIENT_ID", "-e", "GOOGLE_CLIENT_SECRET", "-e", "GOOGLE_REFRESH_TOKEN", "ga4-mcp"],
      "env": { "GOOGLE_CLIENT_ID": "...", "GOOGLE_CLIENT_SECRET": "...", "GOOGLE_REFRESH_TOKEN": "..." }
    }
  }
}
```

## Glama

[![yusofansari/google-analytics-mcp MCP server](https://glama.ai/mcp/servers/yusofansari/google-analytics-mcp/badges/score.svg)](https://glama.ai/mcp/servers/yusofansari/google-analytics-mcp)

This server is listed on [Glama](https://glama.ai/mcp/servers/yusofansari/google-analytics-mcp). The listing lets you browse its tools, check its quality score and try it in the browser with the [MCP Inspector](https://glama.ai/mcp/inspector) before you install anything. The free hosted version is listed there as well: [SaveYourClicks Google Analytics 4](https://glama.ai/mcp/connectors/com.saveyourclicks/google-analytics).

## FAQ

**Is it really free?**
Yes. The hosted connector and the AI visibility check cost nothing, and the code is MIT-licensed. Your AI client may limit custom connectors by plan (for example one custom connector on the Claude Free plan).

**Why does Google show an "unverified app" screen?**
`analytics.readonly` is a sensitive scope, and Google's review of it for this connector is still pending. Until it is finished, choose **Advanced**, then continue to SaveYourClicks. The connector stays read-only either way.

**Can the AI change my GA4 property?**
No. Every tool is read-only and the connector only has the `analytics.readonly` scope.

**Is my data stored?**
No Analytics data is stored. Only OAuth tokens, your account email and a log of tool names and arguments are kept. See [Privacy and security](#privacy-and-security).

**Which properties can it see?**
Every GA4 property your Google account can access. Ask "list my GA4 properties" to see them, then name the one you want.

**Does it work with Universal Analytics?**
No. Google has retired Universal Analytics; this server uses the GA4 Data and Admin APIs.

**Which AI clients work?**
Any client that supports remote MCP servers over Streamable HTTP with OAuth: Claude, ChatGPT, Grok Build (formerly Cursor), VS Code, Claude Code, Codex, Grok, Devin, Kilo Code, Cline and the others listed above.

**Is the AI visibility check in the open-source code?**
No. It runs on the hosted connector only, because it calls Outbloom's API with a private key. It measures ChatGPT; for other AI engines and ongoing tracking, see [Outbloom](https://outbloom.ai/ai-visibility).

## Links

- Google Analytics 4 MCP connector page: [saveyourclicks.com/mcp/google-analytics](https://saveyourclicks.com/mcp/google-analytics/) (also in [Persian](https://saveyourclicks.com/mcp/google-analytics/fa/) and [Arabic](https://saveyourclicks.com/mcp/google-analytics/ar/))
- All SaveYourClicks MCP connectors: [saveyourclicks.com/mcp](https://saveyourclicks.com/mcp/)
- Privacy policy: [saveyourclicks.com/privacy](https://saveyourclicks.com/privacy/)

## Related servers

- [**google-search-console-mcp**](https://github.com/yusofansari/google-search-console-mcp): Google Search Console MCP server with Google AI Overviews data. Hosted connectors `https://saveyourclicks.com/mcp/gsc?via=github` (45 tools, read-only) and `https://saveyourclicks.com/mcp/gsc-full?via=github` (47 tools, with sitemap and property changes).
- [**google-ads-mcp**](https://github.com/yusofansari/google-ads-mcp): Google Ads MCP server with guarded writes and manager (MCC) accounts. Hosted connector `https://saveyourclicks.com/mcp/gads?via=github` (62 tools).

## License

[MIT](LICENSE)

## Author

**Yusof Ansari-Renani** — [saveyourclicks.com](https://saveyourclicks.com)

- [LinkedIn](https://www.linkedin.com/in/yusof-ansari-renani-325319222/)
- [Telegram](https://t.me/yusofansari)

---

*Keywords: Google Analytics MCP, GA4 MCP server, Google Analytics 4 MCP connector, remote MCP server, Claude connector, ChatGPT MCP, Grok Build MCP, Cursor MCP, VS Code MCP, Codex MCP, Model Context Protocol, GA4 real-time, funnel analysis, AI visibility check, generative engine optimization, Google Analytics Data API, AI marketing analytics.*
