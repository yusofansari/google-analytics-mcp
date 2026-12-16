# Google Analytics 4 (GA4) MCP Server

**Free hosted Google Analytics 4 MCP connector for Claude, ChatGPT, Grok Build (formerly Cursor), VS Code, Codex and any MCP client, plus the open-source Python server behind it.** Ask about traffic, conversions, funnels, e-commerce and real-time users in plain language, and run a free check of how often ChatGPT mentions your site.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) [![Free hosted connector](https://img.shields.io/badge/Hosted_connector-Free-22c55e)](https://saveyourclicks.com/mcp/google-analytics/) [![Free AI visibility check](https://img.shields.io/badge/AI_visibility_check-Free-8b5cf6)](#free-ai-visibility-check-hosted-connector) [![MCP: Streamable HTTP + OAuth 2.1](https://img.shields.io/badge/MCP-Streamable_HTTP_%2B_OAuth_2.1-3b82f6)](https://modelcontextprotocol.io/) [![yusofansari/google-analytics-mcp MCP server](https://glama.ai/mcp/servers/yusofansari/google-analytics-mcp/badges/score.svg)](https://glama.ai/mcp/servers/yusofansari/google-analytics-mcp)

| Connector | One-click install |
|---|---|
| **Read-only** (`/mcp/ga4`, 27 tools) | [![Add to Claude](https://img.shields.io/badge/Claude-Add_connector-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=SaveYourClicks%20Google%20Analytics&connectorUrl=https%3A%2F%2Fsaveyourclicks.com%2Fmcp%2Fga4%3Fvia%3Dgithub) [![Add to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](https://cursor.com/install-mcp?name=saveyourclicks-ga4&config=eyJ1cmwiOiJodHRwczovL3NhdmV5b3VyY2xpY2tzLmNvbS9tY3AvZ2E0P3ZpYT1naXRodWIifQ%3D%3D) [![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_Server-0098FF?style=for-the-badge)](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-ga4%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fga4%253Fvia%253Dgithub%2522%257D) [![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_Server-24bfa5?style=for-the-badge)](https://vscode.dev/redirect?url=vscode-insiders%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-ga4%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fga4%253Fvia%253Dgithub%2522%257D) |
| **Full access** (`/mcp/ga4-full`, 43 tools) | [![Add to Claude](https://img.shields.io/badge/Claude-Add_connector-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=SaveYourClicks%20Google%20Analytics%20%28full%29&connectorUrl=https%3A%2F%2Fsaveyourclicks.com%2Fmcp%2Fga4-full%3Fvia%3Dgithub) [![Add to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](https://cursor.com/install-mcp?name=saveyourclicks-ga4-full&config=eyJ1cmwiOiJodHRwczovL3NhdmV5b3VyY2xpY2tzLmNvbS9tY3AvZ2E0LWZ1bGw%2FdmlhPWdpdGh1YiJ9) [![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_Server-0098FF?style=for-the-badge)](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-ga4-full%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fga4-full%253Fvia%253Dgithub%2522%257D) [![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_Server-24bfa5?style=for-the-badge)](https://vscode.dev/redirect?url=vscode-insiders%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-ga4-full%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fga4-full%253Fvia%253Dgithub%2522%257D) |

Ask *"how did organic traffic convert last week?"*, *"where do users drop out of my signup funnel?"* or *"how many people are on the site right now?"* and get answers straight from your own GA4 property. No report builder, no exports, no API keys.

## Contents

- [Why this server](#why-this-server)
- [Use it in 30 seconds (hosted, free)](#use-it-in-30-seconds-hosted-free)
- [Free AI visibility check (hosted connector)](#free-ai-visibility-check-hosted-connector)
- [What you can ask](#what-you-can-ask)
- [Tools](#tools)
- [Write tools and safety (full access)](#write-tools-and-safety-full-access)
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
- **Two connectors.** Read-only for analysis (`analytics.readonly`, every tool is a read tool), or full access (adds `analytics.edit`) to also manage key events, custom dimensions and metrics, data retention, web data streams, Google Ads links and new properties from chat, each change confirmed by you first.
- **Every GA4 report type:** standard, comparison, pivot, cohort, funnel and batch reports, plus ready-made tools for traffic sources, landing pages, events, conversions, e-commerce, demographics, devices and real-time users.
- **Accurate custom reports.** The assistant can look up every dimension and metric of your property and check that they work together before it runs a report.
- **Free AI visibility check** (hosted only): how often ChatGPT mentions and cites your site when it answers real buyer questions.
- **Your own data, your own account.** Each user signs in with their own Google account (OAuth 2.1). Analytics data is streamed to your AI client and not stored.
- **Open source (MIT).** The code in this repository is the same code that runs the hosted connectors, minus a few hosted-only extras.

## Use it in 30 seconds (hosted, free)

Pick a connector and paste its URL into your AI client:

| Connector | URL | Google scope | Tools (hosted) |
|---|---|---|---|
| Google Analytics 4, **read-only** | `https://saveyourclicks.com/mcp/ga4?via=github` | `analytics.readonly` | 27 (all read) |
| Google Analytics 4, **full access** | `https://saveyourclicks.com/mcp/ga4-full?via=github` | `analytics.readonly` + `analytics.edit` | 43 (29 read, 14 write) |

Start with read-only if you only want reports. Choose full access if you also want to change the configuration of your properties from chat. Full access includes every report tool, so you need only one of the two.

Both use Streamable HTTP and OAuth 2.1 with dynamic client registration, so every client below only needs the URL; the first connection opens Google sign-in, where you pick the Google account that has access to your GA4 properties. The examples use the read-only URL and the server name `saveyourclicks-ga4`. For full access, use `https://saveyourclicks.com/mcp/ga4-full?via=github` and `saveyourclicks-ga4-full`.

> **Google sign-in note:** Google has verified the read-only connector's use of `analytics.readonly`, so sign-in shows Google's usual consent screen. Google is still reviewing the full-access connector's `analytics.edit` access: until that is finished, Google shows an "unverified app" screen for it (choose **Advanced**, then **Go to saveyourclicks.com**) and limits it to 100 users.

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

`check_ai_visibility` is part of the hosted connectors only (powered by Outbloom). It is not included in the open-source code in this repository.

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
- "Mark generate_lead as a key event." (full access: you see a preview and confirm first)
- "Create a custom dimension for the plan_type parameter." (full access)
- "Check my AI visibility for example.com." (hosted connector)

## Tools

Every tool carries a human title and MCP annotations, so clients such as Claude and ChatGPT know which tools only read (`readOnlyHint: true`) and which can change something (`destructiveHint: true`). On the read-only connector every tool is a read tool. The full-access connector has the same report tools plus the property settings and write tools below.

Reports that differ only in one breakdown are single tools with a selector parameter, such as `get_audience_breakdown` (`dimension`) or `get_traffic_acquisition` (`group_by`). The former one-dimension tools (`get_traffic_sources`, `get_channel_grouping`, `get_campaign_performance`, `get_top_pages`, `get_landing_pages`, `get_exit_pages`, `get_user_demographics`, `get_user_cities`, `get_user_language`, `get_user_age_gender`, `get_new_vs_returning`, `get_device_breakdown`, `get_browser_breakdown`, `get_os_breakdown`, `get_screen_resolution`, `get_hourly_traffic`, `get_day_of_week_traffic`, `get_event_by_page`, `get_event_by_source`, `get_ecommerce_overview`, `get_ecommerce_by_source`, `get_realtime_by_page`, `get_realtime_by_country`, `get_realtime_by_device`, `get_realtime_events`, `get_realtime_by_source`) are no longer listed but still answer when called by name, with the same output. `get_realtime_by_source` answers with a short explanation: GA4's Realtime API has no traffic-source dimension.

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
| `get_traffic_acquisition` | Get Traffic Acquisition | Sessions, users and engagement by `group_by`: source / medium, default channel group or campaign | read |
| `get_user_acquisition` | Get User Acquisition | The channels that first brought each user | read |
| `get_google_ads_performance` | Get Google Ads Performance | Google Ads campaigns, ad groups and keywords with GA4 engagement metrics | read |

**Content and pages**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_pages_report` | Get Pages Report | Pages by views, landing pages or exit pages (`page_type`) | read |
| `get_page_performance` | Get Page Performance | Daily performance of one page | read |

**Users and demographics**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_audience_breakdown` | Get Audience Breakdown | Users by one `dimension`: country, city, language, age and gender, new vs returning, device, browser, OS or screen resolution | read |

**Events and conversions**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_conversions` | Get Conversions | Conversion events by date | read |
| `get_all_events` | Get All Events | Every event in the property, with counts | read |
| `get_event_breakdown` | Get Event Breakdown | One event split by page or by traffic source (`by`) | read |
| `get_ecommerce_report` | Get E-commerce Report | Revenue, transactions and average purchase value per day or per source (`group_by`) | read |

**Engagement**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_engagement_overview` | Get Engagement Overview | Engagement rate, duration and events per session by date | read |
| `get_traffic_by_time` | Get Traffic by Time | Traffic by hour of day or by day of week (`granularity`) | read |

**Real-time**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_realtime_users` | Get Realtime Users | Active users right now | read |
| `get_realtime_breakdown` | Get Real-time Breakdown | Users active in the last 30 minutes by page, country, device or event | read |
| `get_realtime_last_minutes` | Get Realtime Users per Minute | Active users for each of the last N minutes | read |

**Property settings** (full-access connector only)

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_property_settings` | Get GA4 Property Settings | One property's configuration in a single call: key events, custom dimensions and metrics, data streams, Google Ads links, data retention | read |
| `get_change_history` | Get Change History | Recent configuration changes from Google's change history: when, who and what | read |

**Write tools** (full-access connector only, two-step confirm)

| Tool | Title | What it does | Access |
|---|---|---|---|
| `mark_key_event` | Mark Event as Key Event | Count an event as a key event (conversion) from now on | write |
| `unmark_key_event` | Unmark Key Event | Stop counting an event as a key event; the event itself is still collected | write |
| `create_custom_dimension` | Create Custom Dimension | Make an event, user or item parameter available in reports | write |
| `update_custom_dimension` | Update Custom Dimension | Rename a custom dimension or change its description | write |
| `archive_custom_dimension` | Archive Custom Dimension | Remove a custom dimension from reports and free its slot (cannot be reversed) | write |
| `create_custom_metric` | Create Custom Metric | Create a custom metric from a numeric event parameter | write |
| `update_custom_metric` | Update Custom Metric | Rename a custom metric or change its description or unit | write |
| `archive_custom_metric` | Archive Custom Metric | Remove a custom metric from reports and free its slot (cannot be reversed) | write |
| `update_data_retention` | Update Data Retention | How long GA4 keeps event-level and user-level data | write |
| `create_web_stream` | Create Web Data Stream | Create a web data stream and get its measurement ID (`G-...`) | write |
| `rename_data_stream` | Rename Data Stream | Rename a data stream | write |
| `link_google_ads` | Link Google Ads Account | Link a Google Ads account to the property | write |
| `unlink_google_ads` | Unlink Google Ads Account | Remove the link to a Google Ads account | write |
| `create_property` | Create GA4 Property | Create a new GA4 property in one of your accounts | write |

**Hosted extras** (hosted connectors only, not in this repository)

| Tool | Title | What it does | Access |
|---|---|---|---|
| `check_ai_visibility` | Check AI Visibility (ChatGPT) | The [free AI visibility check](#free-ai-visibility-check-hosted-connector): mention rate, position, citations, competitors and sources in ChatGPT answers | read |
| `get_professional_help` | Get Professional Help | Contact options for hands-on analytics or SEO help; used only when you ask for it | read |

**Counts:** hosted read-only 27 (25 GA4 tools and 2 extras); hosted full access 43 (29 read, 14 write). This repository: read-only server 25, full-access server 41 (27 read, 14 write).

## Write tools and safety (full access)

The write tools on `/mcp/ga4-full` never change anything in one call:

1. **Preview.** The first call changes nothing. It returns a plain-language preview with the values before and after, any warnings, and a one-time confirm token, valid for 10 minutes and tied to your connection and those exact arguments.
2. **Confirm.** Only after you say yes does the assistant call again with the token. The server checks the current state again and refuses if it changed since the preview.

Guards on top of that:

- At most 25 changes per connection in 24 hours.
- No tool deletes a property, an account or a data stream.
- The preview warns about what cannot be undone: archiving a custom dimension or metric, and a shorter data retention period, after which Google deletes the older event-level data.
- Every preview and every change is logged with the values before and after and the result, and a finished change comes back with how to undo it where that is possible.
- Your Google account needs a role that may edit the property; the connector cannot do more than your account can.
- The write tools are annotated as destructive, so clients such as Claude also ask for your permission before running them.

## Privacy and security

- **Your Analytics data is not stored.** It is fetched live with your own Google token and streamed to your AI client.
- **What is kept:** OAuth tokens (MCP access token 24 hours, refresh token 90 days), your Google account email, a log of which tools were called with their arguments (never the data Google returns), and for write tools a record of each change.
- **Least privilege:** the read-only connector asks only for `analytics.readonly` (plus your email) and cannot change anything in GA4; only the full-access connector also asks for `analytics.edit`.
- **Per-user isolation:** each user signs in with their own Google account and sees only the properties that account can access.
- **Disconnect any time** at [Google Account permissions](https://myaccount.google.com/permissions), and remove the connector from your AI client.
- **The AI visibility check** sends only the domain and the optional brand, country and language to the checker, never Analytics data.
- HTTPS only. The hosted service follows the [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy). Full details: [saveyourclicks.com/privacy](https://saveyourclicks.com/privacy/).

## Hosted or self-hosted?

| | Hosted connector (free) | Self-hosted (this repository) |
|---|---|---|
| Setup | Paste a URL, sign in with Google | Your own Google Cloud project, OAuth client and HTTPS server |
| Cost | Free | Free (MIT); you pay for your own hosting |
| Read-only connector | 27 tools | 25 tools |
| Full-access connector | 43 tools (29 read, 14 write) | 41 tools (27 read, 14 write) |
| Free AI visibility check (`check_ai_visibility`) | Yes | No |
| `get_professional_help` | Yes | No |
| Standard, pivot, cohort, funnel and real-time reports | Yes | Yes |
| Two-step writes, limits, change log | Yes | Yes |
| Google OAuth app | Run by SaveYourClicks (verified by Google for `analytics.readonly`; review of `analytics.edit` in progress) | Your own (needs Google's verification for public use) |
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
python ga4/run.py           # read-only server:   127.0.0.1:8100, endpoint /mcp/ga4
python ga4_full/run.py      # full-access server: 127.0.0.1:8104, endpoint /mcp/ga4-full
```

`requirements.txt` pins `mcp[cli]>=1.27.0,<2`. Keep the pin: mcp 2.x renamed FastMCP and breaks this code.

**1. Google Cloud setup**

1. In the [Google Cloud console](https://console.cloud.google.com/), create a project and enable the **Google Analytics Data API** and the **Google Analytics Admin API** (the Admin API lists your properties and makes the configuration changes).
2. Set up the OAuth consent screen and add the scopes `analytics.readonly`, `analytics.edit` (full-access server only) and `userinfo.email`. The two Analytics scopes are sensitive: Google shows an "unverified app" screen until your app passes Google's verification, and while the app is in Testing only the test users you list can sign in.
3. Create an OAuth client ID of type **Web application** with these authorized redirect URIs:
   - `<MCP_BASE_URL>/mcp/ga4/callback`
   - `<MCP_BASE_URL>/mcp/ga4-full/callback` (if the full-access server uses the same client)

**2. Environment** (`.env`, every variable is documented in [`.env.example`](.env.example))

| Variable | Required | Meaning |
|---|---|---|
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | yes | The OAuth client from step 1 |
| `MCP_BASE_URL` | yes | Public base URL, no trailing slash (for example `https://mcp.example.com`). The OAuth issuer, the endpoints `<base>/mcp/ga4` and `<base>/mcp/ga4-full` and the Google redirect URIs are built from it |
| `GA4FULL_GOOGLE_CLIENT_ID` / `GA4FULL_GOOGLE_CLIENT_SECRET` | no | A separate OAuth client for the full-access server; empty = the main client |

Fixed in code: ports 8100 (read-only) and 8104 (full access) on 127.0.0.1, SQLite database in `data/mcp.db`, MCP access token 24 hours, refresh token 90 days, stateless Streamable HTTP with JSON responses, OAuth 2.1 with dynamic client registration and PKCE.

**3. Run it behind HTTPS**

[`deploy/`](deploy/) has systemd units (`mcp-ga4-public.service`, `mcp-ga4full-public.service`) and nginx location blocks (`nginx-ga4-public.conf`, `nginx-ga4-full-public.conf`) for the MCP endpoint, the OAuth routes and the two `.well-known` metadata paths. Then add `<MCP_BASE_URL>/mcp/ga4` to your AI client like the hosted URL above.

**4. Check it**

```bash
curl https://mcp.example.com/mcp/ga4            # health check: "ok"
python tests/test_annotations.py --env .env     # titles and read/write annotations of every tool
python tests/test_ga4_full_writes.py            # write guard, with a fake Admin API (no Google account needed)
```

**Layout**

```
ga4/          read-only server: tools (server.py), HTTP entry point (run.py) and stdio entry point (stdio.py)
ga4_full/     full-access server (run.py) and the guarded write tools (writes.py)
shared/       OAuth 2.1 provider, Google callback, SQLite token store, annotations, tool-call log, config
deploy/       systemd and nginx examples
tests/        annotation and write-guard checks
```

**How it works:** the server is built on FastMCP (MCP Python SDK). It acts as an OAuth 2.1 authorization server for your AI client (dynamic client registration, PKCE) and hands the user on to Google's consent screen. Google tokens stay on the server; the client only gets its own MCP token. Each tool call uses the signed-in user's Google token to query the Google Analytics Data API (reports and real-time) or Admin API (property list and configuration) and returns the result directly.

## Run locally over stdio (Docker or Python)

For MCP clients that start a local process instead of connecting to a URL. This mode has no OAuth server and no web host: it runs the read-only server with one Google account, given as a refresh token. Without any Google settings the server still starts and lists its 25 tools, so you can inspect it first.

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
Yes. The hosted connectors and the AI visibility check cost nothing, and the code is MIT-licensed. Your AI client may limit custom connectors by plan (for example one custom connector on the Claude Free plan).

**Read-only or full access: which should I add?**
Read-only covers every report. Add full access only if you want to change the configuration of a property from chat. Every write needs your yes after a preview.

**Does Google show an "unverified app" screen?**
Not for the read-only connector: Google has finished its review of the `analytics.readonly` scope for it. For the full-access connector it does, until Google finishes reviewing `analytics.edit`: choose **Advanced**, then **Go to saveyourclicks.com**. If you run your own copy, your own OAuth app needs Google's verification before other people can use it without that screen.

**Can the AI change my GA4 property?**
Not with the read-only connector: every tool is a read tool and it only has the `analytics.readonly` scope. The full-access connector can change the configuration of a property, but only after you approve a preview of each change, and it cannot delete a property, an account or a data stream.

**Is my data stored?**
No Analytics data is stored. Only OAuth tokens, your account email, a log of tool names and arguments and, for write tools, a record of each change are kept. See [Privacy and security](#privacy-and-security).

**Which properties can it see?**
Every GA4 property your Google account can access. Ask "list my GA4 properties" to see them, then name the one you want.

**Does it work with Universal Analytics?**
No. Google has retired Universal Analytics; this server uses the GA4 Data and Admin APIs.

**Which AI clients work?**
Any client that supports remote MCP servers over Streamable HTTP with OAuth: Claude, ChatGPT, Grok Build (formerly Cursor), VS Code, Claude Code, Codex, Grok, Devin, Kilo Code, Cline and the others listed above.

**Is the AI visibility check in the open-source code?**
No. It runs on the hosted connectors only, because it calls Outbloom's API with a private key. It measures ChatGPT; for other AI engines and ongoing tracking, see [Outbloom](https://outbloom.ai/ai-visibility).

## Links

- Google Analytics 4 MCP connector page: [saveyourclicks.com/mcp/google-analytics](https://saveyourclicks.com/mcp/google-analytics/) (also in [Persian](https://saveyourclicks.com/mcp/google-analytics/fa/) and [Arabic](https://saveyourclicks.com/mcp/google-analytics/ar/))
- All SaveYourClicks MCP connectors: [saveyourclicks.com/mcp](https://saveyourclicks.com/mcp/)
- Privacy policy: [saveyourclicks.com/privacy](https://saveyourclicks.com/privacy/)

## Related servers

- [**google-search-console-mcp**](https://github.com/yusofansari/google-search-console-mcp): Google Search Console MCP server with Google AI Overviews data. Hosted connectors `https://saveyourclicks.com/mcp/gsc?via=github` (36 tools, read-only) and `https://saveyourclicks.com/mcp/gsc-full?via=github` (38 tools, with sitemap and property changes).
- [**google-ads-mcp**](https://github.com/yusofansari/google-ads-mcp): Google Ads MCP server with guarded writes and manager (MCC) accounts. Hosted connector `https://saveyourclicks.com/mcp/gads?via=github` (49 tools).

## License

[MIT](LICENSE)

## Author

**Yusof Ansari-Renani** — [saveyourclicks.com](https://saveyourclicks.com)

- [LinkedIn](https://www.linkedin.com/in/yusof-ansari-renani-325319222/)
- [Telegram](https://t.me/yusofansari)

---

*Keywords: Google Analytics MCP, GA4 MCP server, Google Analytics 4 MCP connector, remote MCP server, Claude connector, ChatGPT MCP, Grok Build MCP, Cursor MCP, VS Code MCP, Codex MCP, Model Context Protocol, GA4 real-time, funnel analysis, AI visibility check, generative engine optimization, Google Analytics Data API, AI marketing analytics.*
