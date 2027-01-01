# Live Web & Market Intelligence Suite (Dify Tool Plugin v0.2.1)

> **Free to Start — No Credit Card Required:** Works on **Apify's Free plan** with **$5/mo in free credits included** (~1,500–5,000+ tool calls/month across all 5 tools). Grab your free API token in 10 seconds at [Apify Console → Settings → API & Integrations](https://console.apify.com/settings/integrations).

Connect Dify Workflows, Chatflows, Knowledge Pipelines, and AI Agents directly to five real-time, pure-HTTP data intelligence services hosted on Apify (`everlasting_card`):

1. **Website Contacts, Cloudflare Decoder, `/llms.txt` & JSON-LD (`website_contact_schema`)** — Priority depth-1 `/contact`, `/about`, `/team`, `/imprint`, and `/legal` crawling with native Cloudflare `data-cfemail` XOR email decoding, anti-junk role classification, `/llms.txt` extraction, flat CRM-ready columns, canonical social links, Schema.org JSON-LD entities, OpenGraph metadata, and B2B CTAs.
2. **App Store & Google Play Reviews & Regression Analyzer (`appstore_reviews`)** — Dual-platform (`apple` / `google_play` / `both`) search and deduplicated multi-country review sweeps across 175+ storefronts, star/keyword filters, exact 5-star histograms, 12 pain-point themes, and post-update version-regression alerts.
3. **Domain Tech-Stack (252 Rules), RDAP, AI-Crawler & Security Grades (`domain_techstack_rdap`)** — 252 web technology & SaaS fingerprints, RFC 9309 AI-crawler `/robots.txt` policies (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`, `Google-Extended`) plus `/llms.txt` readiness, deterministic `A–F` Email Security (SPF/DMARC) & HTTP Security Header grades, authoritative IANA RDAP across 1,205+ TLDs, DNS/MX/SaaS TXT tokens, and live TLS audits.
4. **PDF to LLM Markdown, Tables, Citations & Semantic RAG Chunks (`pdf_to_markdown_tables`)** — Convert public PDF URLs with 2-column academic/financial layout de-interleaving into clean LLM Markdown, structured tables (JSON/Markdown/CSV), citations/DOIs/key-value pairs, and configurable token-aware semantic `ragChunks[]` (`chunk_size_tokens`, `chunk_overlap_tokens`).
5. **ATS Jobs & B2B Hiring Intent — 6 Engines (`ats_hiring_intent`)** — Query live **Greenhouse**, **Ashby**, **Lever**, **SmartRecruiters**, **Workable**, and **Recruitee** career boards (plus 35 verified curated boards across `ai_leaders`, `dev_tools`, `fintech`, and `enterprise`), auto-detect company ATS platforms, filter by location/freshness, and compute B2B hiring-velocity scores (0–100), AI/Enterprise/Security hiring-intent flags, and salary medians.

Source repository: https://github.com/everlasting-data-labs/everlasting-data-dify-plugin

---

## What's New in 0.2.1

- **Free-Tier Onboarding Clarity:** Updated the Authorize modal and credential hints to highlight Apify's **$5/mo Free plan credits (no credit card required, ~1,500–5,000+ tool calls/mo)** with a direct 1-click link to Apify Console Integrations.
- **3 Ready-to-Import Dify Workflow DSL Templates (`workflows/`):** Shipped three zero-LLM-key-required `.yml` Dify Workflow templates covering all 5 tools so your first live run succeeds in under 30 seconds.
- **30-Second Quick-Start Copy-Paste Inputs:** Added verified first-run example parameters for every tool below.

*(See v0.2.0 for dual-store Apple+Google Play, 6 ATS engines, 252 tech fingerprints + RFC 9309 AI-crawler readiness, Cloudflare XOR decoding, and configurable semantic `ragChunks[]`.)*

---

## Setup & Installation (Under 30 Seconds)

1. **Get a Free Apify API Token (10 seconds):** Sign up or sign in at [Apify Console → Settings → API & Integrations](https://console.apify.com/settings/integrations) — every free Apify account includes **$5/mo in free credits (no credit card required, ~1,500–5,000+ calls/mo)**.
2. **Install the Plugin:** Install **Live Web & Market Intelligence Suite** from the Dify Marketplace (or upload `everlasting_data_mcp_suite-0.2.1.difypkg`).
3. **Authorize:** Open **Plugins → Live Web & Market Intelligence Suite → Authorize**, paste your Apify API token into `apify_api_token`, and save (validation calls zero-cost `/v2/users/me`).
4. **Run Your First Workflow:** Import one of the 3 ready-to-use `.yml` templates below or drop any tool node into a Dify Workflow or Agent!

---

## Ready-to-Import Dify Workflow Templates (`workflows/`)

Import any template directly in Dify Studio via **Studio → Create App → Import DSL File → URL** (paste the raw `.yml` link below — no LLM API key required to run out of the box):

| Workflow Template | Tools Used | What It Produces | 1-Click DSL Import URL |
| :--- | :--- | :--- | :--- |
| **B2B Hiring-Intent & Account Lead Enricher** | `ats_hiring_intent` + `domain_techstack_rdap` + `website_contact_schema` | Combines 6-engine ATS hiring velocity & AI/Security flags, 252-rule tech stack + AI-crawler/security grades, and Cloudflare-decoded contacts into a CRM-ready Markdown & JSON brief | [`b2b-hiring-intent-qualifier.yml`](https://raw.githubusercontent.com/everlasting-data-labs/everlasting-data-dify-plugin/main/workflows/b2b-hiring-intent-qualifier.yml) |
| **App Store & Google Play Regression Monitor** | `appstore_reviews` (`pain_points` + `reviews`) | Sweeps Apple App Store & Google Play across multiple countries for 5-star histograms, 12 pain-point themes, version-regression alerts, and filtered 1–3★ critical reviews | [`appstore-gplay-regression-monitor.yml`](https://raw.githubusercontent.com/everlasting-data-labs/everlasting-data-dify-plugin/main/workflows/appstore-gplay-regression-monitor.yml) |
| **PDF to Markdown, Tables & Semantic RAG Pipeline** | `pdf_to_markdown_tables` (`convert` + `tables`) | De-interleaves 2-column academic/financial PDFs into clean LLM Markdown, structured tables (JSON/Markdown/CSV), citations/DOIs, and token-aware `ragChunks[]` | [`pdf-to-rag-markdown-pipeline.yml`](https://raw.githubusercontent.com/everlasting-data-labs/everlasting-data-dify-plugin/main/workflows/pdf-to-rag-markdown-pipeline.yml) |

All three templates come pre-populated with safe public defaults so you can click **Run** immediately after authorizing your free Apify token.

---

## 30-Second Quick-Start Examples (All 5 Tools)

Paste any of these tested inputs into a Dify Tool node or Agent prompt for an instant first run:

| Tool | Sample Parameters | What You Get Back |
| :--- | :--- | :--- |
| **`ats_hiring_intent`** | `action=hiring_signals`, `companies=greenhouse:vercel,ashby:linear` | Hiring-velocity scores (0–100), surge flags, AI/Enterprise/Security intent flags & salary medians |
| **`website_contact_schema`** | `action=contacts`, `urls=apify.com`, `max_subpages=3` | Cloudflare-decoded emails, role classification, `/llms.txt`, flat CRM fields, socials & Schema.org JSON-LD |
| **`domain_techstack_rdap`** | `action=analyze`, `domains=stripe.com`, `include_ai_readiness=true` | 252 tech-stack fingerprints, `GPTBot`/`ClaudeBot`/`PerplexityBot` `/robots.txt` policies, `A–F` Email/HTTP grades, RDAP & TLS |
| **`appstore_reviews`** | `action=pain_points`, `platform=both`, `query_or_apps=1232780281,com.openai.chatgpt`, `countries=us,gb` | Dual iOS + Android 5-star histograms, 12 pain-point themes & post-update version-regression alerts |
| **`pdf_to_markdown_tables`** | `action=convert`, `urls=https://arxiv.org/pdf/1706.03762`, `max_pages=8`, `chunk_size_tokens=512`, `chunk_overlap_tokens=64` | 2-column de-interleaved Markdown, extracted tables (JSON/MD/CSV), citations/DOIs & semantic `ragChunks[]` |

---

## Required APIs & Credentials

- **Apify API Token (`apify_api_token`, required):** Works immediately on **Apify's Free plan ($5/mo free credits included, no credit card required — ~1,500–5,000+ tool calls/mo)**. Create or copy your token at `https://console.apify.com/settings/integrations`. Paid Apify plans unlock higher monthly scale when needed.
- **Transparent Pay-Per-Event Usage:** All five Actors use lightweight pure-HTTP execution (no slow headless browsers) with public Pay-Per-Event pricing listed on each Actor's Apify Store page (`https://apify.com/everlasting_card`). Free monthly credits cover testing and small-to-medium workflows automatically.

## Connection Requirements

Outbound HTTPS (`443`) access from your Dify plugin daemon to:
- `https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor`
- `https://everlasting-card--ats-hiring-intent-mcp.apify.actor`
- `https://everlasting-card--appstore-reviews-mcp.apify.actor`
- `https://everlasting-card--domain-techstack-rdap-mcp.apify.actor`
- `https://everlasting-card--pdf-to-markdown-tables-mcp.apify.actor`
- `https://api.apify.com` (zero-cost `/v2/users/me` credential check and optional synchronous Batch dataset runs)

No proxy configuration or headless browser dependencies are required inside Dify.

## Usage Examples (Workflow & Agent)

- **B2B Sales / RevOps Workflow:** Chain `ats_hiring_intent` (`action=hiring_signals`) with `domain_techstack_rdap` (`action=analyze`) and `website_contact_schema` (`action=contacts`) — or import `workflows/b2b-hiring-intent-qualifier.yml` — to qualify hiring-surge accounts with verified contacts, 252-rule tech stacks, and `A–F` security grades.
- **Cross-Platform Product & ASO Monitoring:** Import `workflows/appstore-gplay-regression-monitor.yml` or call `appstore_reviews` (`action=pain_points`, `platform=both`) to compare iOS + Android 5-star histograms and post-update version-regression alerts.
- **Research & RAG Pipeline:** Import `workflows/pdf-to-rag-markdown-pipeline.yml` or call `pdf_to_markdown_tables` (`action=convert`) to turn public academic papers, financial filings, and manuals into clean Markdown, structured tables, and token-aware `ragChunks[]`.
