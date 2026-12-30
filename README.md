# Live Web & Market Intelligence Suite (Dify Tool Plugin v0.2.0)

Connect Dify Workflows, Chatflows, Knowledge Pipelines, and AI Agents directly to five real-time, pure-HTTP data intelligence services hosted on Apify (`everlasting_card`, `v1.1` flagship capabilities):

1. **Website Contacts, Cloudflare Decoder, `/llms.txt` & JSON-LD (`website_contact_schema`)** — Priority depth-1 `/contact`, `/about`, `/team`, `/imprint`, and `/legal` crawling with native Cloudflare `data-cfemail` XOR email decoding, anti-junk role classification, `/llms.txt` extraction, flat CRM-ready columns, canonical social links, Schema.org JSON-LD entities, OpenGraph metadata, and B2B CTAs.
2. **App Store & Google Play Reviews & Regression Analyzer (`appstore_reviews`)** — Dual-platform (`apple` / `google_play` / `both`) search and deduplicated multi-country review sweeps across 175+ storefronts, star/keyword filters, exact 5-star histograms, 12 pain-point themes, and post-update version-regression alerts.
3. **Domain Tech-Stack (252 Rules), RDAP, AI-Crawler & Security Grades (`domain_techstack_rdap`)** — 252 web technology & SaaS fingerprints, RFC 9309 AI-crawler `/robots.txt` policies (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`, `Google-Extended`) plus `/llms.txt` readiness, deterministic `A–F` Email Security (SPF/DMARC) & HTTP Security Header grades, authoritative IANA RDAP across 1,205+ TLDs, DNS/MX/SaaS TXT tokens, and live TLS audits.
4. **PDF to LLM Markdown, Tables, Citations & Semantic RAG Chunks (`pdf_to_markdown_tables`)** — Convert public PDF URLs with 2-column academic/financial layout de-interleaving into clean LLM Markdown, structured tables (JSON/Markdown/CSV), citations/DOIs/key-value pairs, and configurable token-aware semantic `ragChunks[]` (`chunk_size_tokens`, `chunk_overlap_tokens`).
5. **ATS Jobs & B2B Hiring Intent — 6 Engines (`ats_hiring_intent`)** — Query live **Greenhouse**, **Ashby**, **Lever**, **SmartRecruiters**, **Workable**, and **Recruitee** career boards (plus 35 verified curated boards across `ai_leaders`, `dev_tools`, `fintech`, and `enterprise`), auto-detect company ATS platforms, filter by location/freshness, and compute B2B hiring-velocity scores (0–100), AI/Enterprise/Security hiring-intent flags, and salary medians.

Source repository: https://github.com/everlasting-data-labs/everlasting-data-dify-plugin

---

## What's New in 0.2.0

- **`appstore_reviews`:** Added dual-platform `platform` parameter (`both` / `apple` / `google_play`), multi-country default (`us,gb`), `min_rating`, `max_rating`, `keyword`, and version-regression alert reporting.
- **`website_contact_schema`:** Upgraded depth-1 priority crawl (`max_subpages` up to 14 / `maxPagesPerSite`), Cloudflare `data-cfemail` XOR decoding, `/llms.txt` check (`check_llms_txt`), `include_raw_jsonld`, `respect_robots_txt`, and flat CRM output fields.
- **`domain_techstack_rdap`:** Added `include_ai_readiness` (RFC 9309 `GPTBot`/`ClaudeBot`/`PerplexityBot` + `/llms.txt` check) and `include_http_techstack` across `/api/analyze`, `/api/enrich`, and `batch_sync` covering 252 tech fingerprints and `A–F` Email/HTTP Security grades.
- **`pdf_to_markdown_tables`:** Added `chunk_size_tokens` (`100–4000`, default `512`) and `chunk_overlap_tokens` (`0–500`, default `64`) for token-aware semantic `ragChunks[]`, alongside 2-column de-interleaving and citations/DOIs extraction.
- **`ats_hiring_intent`:** Expanded to all 6 ATS engines (`greenhouse`, `ashby`, `lever`, `smartrecruiters`, `workable`, `recruitee`), added `enterprise` preset (35 curated companies), `ats_filter`, `location_contains`, and `posted_within_days` freshness filtering, plus AI/Enterprise/Security hiring-intent flags & salary signals.

---

## Setup & Installation

1. Install **Live Web & Market Intelligence Suite** from the Dify Marketplace (or upload `everlasting_data_mcp_suite-0.2.0.difypkg`).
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

- **B2B Sales / RevOps Workflow:** Run `ats_hiring_intent` (`action=hiring_signals`, `companies=greenhouse:vercel,ashby:linear,smartrecruiters:Wise,workable:huggingface`) followed by `domain_techstack_rdap` (`action=analyze`, `domains=linear.app`, `include_ai_readiness=true`) to qualify AI/Enterprise hiring-surge accounts and inspect their 252-rule tech stack, AI-crawler readiness, and `A–F` security grades.
- **Cross-Platform Product & ASO Monitoring Chatflow:** Call `appstore_reviews` (`action=pain_points`, `platform=both`, `query_or_apps=1232780281,com.openai.chatgpt`, `countries=us,gb,de`) to compare iOS + Android 5-star histograms and post-update version-regression alerts.
- **Research & RAG Pipeline:** Call `pdf_to_markdown_tables` (`action=convert`, `urls=https://arxiv.org/pdf/1706.03762`, `max_pages=8`, `chunk_size_tokens=512`, `chunk_overlap_tokens=64`) to extract 2-column de-interleaved Markdown, citations/DOIs, tables, and token-aware `ragChunks[]`.
- **Lead Enrichment Workflow:** Call `website_contact_schema` (`action=contacts`, `urls=apify.com`, `max_subpages=3`) to extract Cloudflare-decoded business emails, `/llms.txt`, canonical social links, flat CRM fields, and Schema.org JSON-LD.
