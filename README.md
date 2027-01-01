<img src="assets/icon.png" alt="SAM.gov Federal RFP Monitor" width="72" />

# SAM.gov Federal RFP Monitor (No Login or API Key Required)

Track **40,000+ active US federal contract solicitations, RFPs, Sources Sought, and award notices** directly from **SAM.gov** — complete with **Contracting Officer names, direct emails, phone numbers, NAICS, PSC codes, set-asides, and response deadlines**.

Powered by the [`open-registry-labs/us-sam-gov-contracts`](https://apify.com/open-registry-labs/us-sam-gov-contracts?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=hero_actor) Apify Actor (**no SAM.gov account, no 10-req/day API key, no headless browser, and no proxies required**).

> **Free to try:** Apify includes **$5/month in free credits** (no credit card required) — enough for **~2,000 enriched federal contract opportunities** per month (~$2.50 / 1,000 leads, down to $1.75 / 1,000 on Gold+).

---

## What's Inside

- `fetch_rfps.py` — Zero-dependency Python 3 CLI (outputs `sam_rfps.csv` + `sam_rfps_digest.md`)
- `fetch_rfps.mjs` — Zero-dependency Node.js 22 CLI (outputs `sam_rfps.csv` + `sam_rfps_digest.md`)
- `workflows/n8n-sam-gov-daily-rfp-alerts.json` — Ready-to-import **n8n** weekday morning alert workflow
- `.github/workflows/daily-rfp-digest.yml` — Scheduled **GitHub Actions** digest workflow

---

## Quick Start

### 1. Get a free Apify API Token
Create a free account on [Apify](https://apify.com/open-registry-labs/us-sam-gov-contracts?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=setup_signup), open **Settings → API & Integrations**, and export your token:

```bash
export APIFY_TOKEN="your_apify_token_here"
```

### 2. Run with Python (Zero Dependencies)

```bash
python3 fetch_rfps.py --query "cybersecurity" --naics 541512,541511 --set-aside SBA --max-results 25
```

### 3. Run with Node.js 22 (Zero Dependencies)

```bash
node fetch_rfps.mjs --query "software" --set-aside SBA,8A --max-results 25
```

### 4. Import into n8n (Automated Daily Alerts)

1. In n8n, choose **Workflows → Import from File**.
2. Select [`workflows/n8n-sam-gov-daily-rfp-alerts.json`](workflows/n8n-sam-gov-daily-rfp-alerts.json).
3. Add an `APIFY_TOKEN` environment variable (or paste your Header Auth credential) and update the Slack/Webhook destination URL.
4. Activate the schedule — every weekday at **08:00**, high-scoring solicitations (`leadScore >= 70`) will land straight in your team channel.

### 5. Use with Claude / Cursor / AI Agents (MCP)

```json
{
  "mcpServers": {
    "apify-sam-gov": {
      "type": "http",
      "url": "https://mcp.apify.com/?tools=open-registry-labs/us-sam-gov-contracts"
    }
  }
}
```

### 6. Automate via GitHub Actions

1. Fork or clone this repository.
2. Add `APIFY_TOKEN` under **Settings → Secrets and variables → Actions**.
3. Trigger **Daily SAM.gov RFP Digest** manually or let it run weekdays at `13:00 UTC`.

---

## Sample Output Fields

| Field | Example |
| --- | --- |
| `solicitationNumber` | `HT940627QE009a` |
| `title` | `PA System Maintenance for NMC Portsmouth` |
| `agency` | `DEFENSE HEALTH AGENCY (DHA)` |
| `primaryNaics` / `pscCode` | `811210` / `J059` |
| `setAside` | `SBA` |
| `responseDeadline` | `2027-01-27T17:00:00-05:00` |
| `primaryContactName` | `Cynthia Scharnowske` |
| `primaryContactEmail` | `cynthia.e.scharnowske.civ@health.mil` |
| `primaryContactPhone` | `7579533412` |
| `leadScore` | `100` |
| `samUrl` | `https://sam.gov/opp/.../view` |

---

## Tutorials, Demos & Pre-Configured Examples

- **Step-by-step Tutorial (Dev.to):** [How to Pull Live SAM.gov Federal RFPs & Contracting Officer Emails Without an API Key](https://dev.to/brianliwei/how-to-pull-live-samgov-federal-rfps-contracting-officer-emails-without-an-api-key-python-n8n-4eah)
- **30s Video Demo:** [YouTube Shorts (`@openregistrylabs`)](https://youtube.com/shorts/Un3fNAGkOHA) · [X (`@BLi_SH`)](https://x.com/BLi_SH/status/2138526043069948172)
- **Free AI Agent Skill (Agensi.io):** [SAM.gov Federal Contracts & RFP Monitor ($0)](https://www.agensi.io/skills/sam-gov-federal-contracts-rfp-monitor)
- **Glama MCP Directory:** [Healthy · TDQS A](https://glama.ai/mcp/connectors/io.github.BrianLiWei/us-sam-gov-contracts)
- **Official MCP Registry:** `io.github.BrianLiWei/us-sam-gov-contracts` ([Open Registry MCP Hub](https://github.com/BrianLiWei/open-registry-mcp))
- **Pre-Configured Apify Example Tasks:**
  - [Active SAM.gov Cybersecurity & IT RFPs](https://apify.com/open-registry-labs/us-sam-gov-contracts/examples/sam-gov-cybersecurity-it-rfps?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=example_cybersecurity)
  - [Small Business Set-Aside Contracts](https://apify.com/open-registry-labs/us-sam-gov-contracts/examples/sam-gov-small-business-set-aside-contracts?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=example_set_aside)
  - [Sources Sought & Presolicitation Early Leads](https://apify.com/open-registry-labs/us-sam-gov-contracts/examples/sam-gov-sources-sought-early-leads?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=example_sources_sought)

---

## More Open Registry Labs Data APIs

- [SEC Form D Startup Funding Leads](https://apify.com/open-registry-labs/sec-form-d-startup-leads?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=cross_sell_sec_form_d)
- [US Building, Solar & Construction Permits (6 Metros)](https://apify.com/open-registry-labs/us-building-solar-permits?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=cross_sell_permits)
- [US Healthcare NPI Registry Leads (CMS)](https://apify.com/open-registry-labs/us-healthcare-npi-leads?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=cross_sell_npi)
- [UK Visa Sponsor Register Search](https://apify.com/open-registry-labs/uk-visa-sponsor-leads?utm_source=github&utm_medium=readme&utm_campaign=sam_gov_repo&utm_content=cross_sell_uk_visa)

---

## License & Disclaimer

MIT License. Independent open-source wrapper calling publicly available US federal contracting data via Apify; not affiliated with GSA or the US government.
