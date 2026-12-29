# Live Web & Market Intelligence Suite (Dify Tool Plugin)

Connect Dify Workflows, Chatflows, and AI Agents directly to five real-time, pure-HTTP data intelligence services hosted on Apify (`everlasting_card`):

1. **Website Contact Info, Socials & Schema.org JSON-LD (`website_contact_schema`)** — Extract role-classified public business emails, phones, canonical social profiles, flattened Schema.org JSON-LD entities, OpenGraph metadata, and B2B CTA links.
2. **iOS App Store Reviews & Pain Points (`appstore_reviews`)** — Search Apple App Store apps, pull multi-country reviews across 175+ storefronts, extract exact 5-star histograms, and cluster bug/churn pain points.
3. **Domain Tech-Stack, RDAP, DNS & SSL (`domain_techstack_rdap`)** — Fingerprint 80+ web technologies, run authoritative IANA RDAP lookups (1,205+ TLDs), inspect DNS/MX/SPF/DMARC/SaaS TXT records, and audit TLS certificates.
4. **PDF to LLM Markdown, Tables & RAG (`pdf_to_markdown_tables`)** — Convert public PDF URLs into clean layout-aware Markdown, structured tables (JSON/Markdown/CSV), headings, and overlapping RAG chunks.
5. **ATS Jobs & Hiring Intent (`ats_hiring_intent`)** — Query live Greenhouse, Lever, and Ashby job boards, auto-detect company ATS platforms, and compute B2B hiring-velocity scores (0–100).

Source repository: https://github.com/everlasting-data-labs/everlasting-data-dify-plugin

---

## Setup & Installation

1. Install **Live Web & Market Intelligence Suite** from the Dify Marketplace (or upload the packaged `.difypkg`).
2. Open **Plugins → Live Web & Market Intelligence Suite → Authorize**.
3. Paste your **Apify API Token** into the `apify_api_token` credential field and save.

## Required APIs & Credentials

- **Apify API Token (`apify_api_token`, required):** Create or copy a token from Apify Console under **Settings → API & Integrations** (`https://console.apify.com/settings/integrations`). Apify's free tier includes monthly credits for testing; paid plans unlock full scale. Agents without an account can alternatively use prepaid x402 tokens from `https://agi.apify.com`.
- **Transparent Usage:** Each Standby REST request and Batch dataset run bills directly to your own Apify account according to the public Pay-Per-Event pricing listed on each Actor's Apify Store page (`https://apify.com/everlasting_card`).

## Connection Requirements

Outbound HTTPS (`443`) access from your Dify plugin daemon to:
- `https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor`
- `https://everlasting-card--ats-hiring-intent-mcp.apify.actor`
- `https://everlasting-card--appstore-reviews-mcp.apify.actor`
- `https://everlasting-card--domain-techstack-rdap-mcp.apify.actor`
- `https://everlasting-card--pdf-to-markdown-tables-mcp.apify.actor`
- `https://api.apify.com` (credential check and optional synchronous Batch PPE dataset runs)

No proxy configuration or headless browser dependencies are required inside Dify.

## Usage Examples (Workflow & Agent)

- **B2B Sales / RevOps Workflow:** Run `ats_hiring_intent` (`action=hiring_signals`, `companies=greenhouse:vercel,ashby:linear`) followed by `domain_techstack_rdap` (`action=analyze`, `domain=linear.app`) to qualify hiring-surge accounts and enrich their email/DNS/CMS stack.
- **Product & ASO Monitoring Chatflow:** Call `appstore_reviews` (`action=pain_points`, `apps=1232780281,6448311069`, `countries=us,gb`) to inspect 5-star histograms and post-update bug regressions.
- **Research & RAG Pipeline:** Call `pdf_to_markdown_tables` (`action=convert`, `url=https://arxiv.org/pdf/1706.03762`, `max_pages=8`) to extract structured tables and token-sized Markdown chunks.
- **Lead Enrichment Workflow:** Call `website_contact_schema` (`action=contacts`, `urls=apify.com`) to extract role-classified business emails, canonical social links, and flattened Schema.org JSON-LD entities.
