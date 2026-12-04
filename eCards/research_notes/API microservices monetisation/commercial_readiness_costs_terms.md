# Commercial readiness of 19 Cloudflare Python Worker APIs: platform costs, provider terms, sellable-API checklist, unit economics (as of Dec 2026)

Scope: a solo developer turning 19 FastAPI services on Cloudflare Python Workers (D1, R2, Workers AI, Browser Rendering, Images, cron) that call Groq, Gemini (AI Studio), OCR.space, Deepgram Aura (via Workers AI) and Resend into a paid API sold to integrators in the UK, Cyprus (EU), Brazil and the wider EU. Prices are given in the currency each vendor lists. Research date 2026-12-04.

## (a) Cloudflare platform costs and limits: Free vs Workers Paid

### Takeaway
Workers Free cannot carry a paid product. It allows 10 ms CPU per request, 100k requests/day, 50 subrequests and 5 cron triggers, and an image-processing FastAPI on Pyodide will hit those limits. Workers Paid costs $5/month and includes enough (10M requests, 30M CPU-ms, generous D1/KV/DO allowances) that Cloudflare's own costs will be a rounding error next to the third-party AI costs. The main paid-plan variable costs are Workers AI neurons ($0.011/1k), Browser Rendering ($0.09/browser-hour) and Images ($0.50 per 1k transformations). The rate-limiting binding is approximate and per-location, so billing-grade quotas need Durable Objects or a key-management service.

### Cited Findings
**Workers core**
- Workers Paid costs a $5.00/month minimum per account and includes 10M requests/month (+$0.30 per extra 1M) and 30M CPU-ms/month (+$0.02 per extra 1M CPU-ms). Duration (wall-clock) is not charged. Workers Free allows 100,000 requests/day and 10 ms CPU per invocation. — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- Limits, Free vs Paid: requests 100,000/day vs no limit; CPU per HTTP request 10 ms vs 5 min (default 30 s); subrequests 50 vs 10,000 per request; memory 128 MB on both; Worker size 64 MiB on both; Workers per account 100 vs 500; cron triggers per account 5 vs 1,000; 6 simultaneous outgoing connections per request on both. — [Cloudflare Workers limits](https://developers.cloudflare.com/workers/platform/limits/)
- Logpush is Paid only: 10M/month included, +$0.05 per 1M. From 1 Dec 2026, Workers Logs "follows Observability pricing". A Workers spending limit can block new invocations once spend passes a threshold. — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- Service bindings (Worker-to-Worker calls) count as one request plus the combined CPU time, so a gateway Worker in front of the 19 services does not double the request charge. — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)

**Storage and state**
- D1 Free: 5M rows read/day, 100k rows written/day, 5 GB total, 10 DBs. D1 Paid: 25B rows read/month included (+$0.001/M), 50M rows written/month included (+$1.00/M), 5 GB included (+$0.75/GB-month). — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- KV Free: 100k reads/day, 1k writes/day. KV Paid: 10M reads/month (+$0.50/M), 1M writes/month (+$5.00/M), 1 GB stored (+$0.50/GB-month). — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- R2 Standard: 10 GB-month free, then $0.015/GB-month. Class A ops: 1M free, then $4.50/M. Class B ops: 10M free, then $0.36/M. Egress is free. Infrequent Access costs $0.01/GB-month plus $0.01/GB retrieval. — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- Queues Free: 10k ops/day, 24 h retention. Queues Paid: 1M ops/month (+$0.40/M), retention 4 days by default, up to 14 days. — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- Durable Objects Paid: 1M requests/month (+$0.15/M), 400k GB-s (+$12.50/M GB-s), SQLite rows read 25B/month, rows written 50M/month (+$1.00/M), 5 GB-month stored (+$0.20/GB-month). Durable Objects with SQLite storage are also on Free: 100k requests/day and 13,000 GB-s/day. — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- Workflows Paid: 10M requests and 500k steps/month included, +$0.80 per extra 100k steps. — [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)

**Workers AI**
- Workers AI costs $0.011 per 1,000 neurons on Workers Paid. Everyone gets 10,000 neurons/day free, resetting at 00:00 UTC. — [Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- Per-model rates:
  - Llama 3.1 8B: $0.282/M input, $0.827/M output.
  - Llama 3.3 70B fp8-fast: $0.293/M input, $2.253/M output.
  - Llama 4 Scout: $0.270/M input, $0.850/M output.
  - Whisper and whisper-large-v3-turbo: $0.0005 per audio minute.
  - Deepgram Aura-1: $0.015 per 1k input characters. Aura-2 (en/es): $0.030 per 1k characters.
  - MeloTTS: $0.0002 per audio minute.
  - Llama 3.2 11B Vision: $0.049/M input, $0.676/M output.

  — [Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- Cloudflare does not use Customer Content to train Workers AI models or to improve Cloudflare or third-party services. Models are third-party services and "may be subject to open source or other license terms that apply between you and the model provider". — [Workers AI privacy](https://developers.cloudflare.com/workers-ai/platform/privacy/)

**Browser Rendering and Images**
- Browser Rendering Free: 10 browser-minutes/day, 3 concurrent browsers. Paid: 10 browser-hours/month included, then $0.09/hour. Concurrency: 10 browsers (monthly average of daily peaks), then $2.00 per extra browser. Quick Actions (REST) are billed on browser hours only. Monthly usage of 1,800 s or more rounds up to the next hour. — [Browser Rendering pricing](https://developers.cloudflare.com/browser-rendering/pricing/)
- Images Free: 5,000 unique transformations/month; beyond that requests fail with error 9422 and are not billed. Images Paid: 5,000 included, then $0.50 per 1,000 unique transformations; storage $5 per 100k images/month; delivery $1 per 100k images/month. — [Cloudflare Images pricing](https://developers.cloudflare.com/images/pricing/)

**Rate Limiting binding**
- The Rate Limiting binding's period must be 10 or 60 seconds. It "provides an approximate limit" and is eventually consistent. Counts are "local to the Cloudflare location" and "do not combine into one worldwide limit". For one strict global limit, Cloudflare recommends a Durable Object. The page gives no price. — [Rate Limiting binding docs](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/)

**Python Workers (Pyodide) in 2026**
- Cloudflare snapshots WebAssembly memory after top-level imports at deploy time, at no cost. Its vendor benchmark puts the mean cold start for a FastAPI+pydantic+httpx Worker at about 1.03 s, against 2.50 s on AWS Lambda and 3.07 s on Cloud Run. Before snapshots it was close to 10 s. — [Cloudflare blog: Python Workers redux](https://blog.cloudflare.com/python-workers-advancements); [changelog 2025-12-08](https://developers.cloudflare.com/changelog/post/2025-12-08-python-cold-start-improvements/)
- Python Workers support pure-Python packages and many packages with dynamic libraries via uv tooling. `multiprocessing` and `threading` import but do not work. The filesystem is ephemeral and in-memory. — [How Python Workers work](https://developers.cloudflare.com/workers/languages/python/how-python-workers-work/); [Cloudflare blog](https://blog.cloudflare.com/python-workers-advancements)
- InfoQ reported Python Workers reaching GA in Sept 2026. I only saw a snippet, so its details (open questions on startup and memory costs) are not verified. — [InfoQ](https://infoq.com/news/2026/09/cloudflare-python-workers-ga)

**Data localisation**
- D1 supports a `jurisdiction` (e.g. `eu`, `fedramp`) that guarantees where data is stored. It can only be set when the database is created, so existing DBs must be recreated and migrated. Location hints are preferences, not guarantees. — [D1 jurisdiction changelog](https://developers.cloudflare.com/changelog/post/2025-11-05-d1-jurisdiction/)
- Workflows document their own data-location options. — [Workflows data location](https://developers.cloudflare.com/workflows/reference/data-location/)
- Regional Services (where requests are processed, part of the Data Localization Suite) is believed to be an Enterprise add-on. That comes only from a third-party GitHub issue and is unverified. — [GitHub issue](https://github.com/vdavid/cmdr/issues/805)

### Inferences
- Move to Workers Paid before selling anything. The 10 ms CPU cap on Free cannot run Pyodide FastAPI request handling plus image or PDF work reliably, and 5 cron triggers cannot cover 19 services.
- At small scale (under about 10M calls/month), Cloudflare's own costs for 19 services stay close to the $5 base plus Workers AI, Browser Rendering and Images usage.
- A cold start of about 1 s on Python Workers should be stated in the SLA or docs: p99 latency for rarely called services will include it. Customers sensitive to latency may need a warm-up cron or a JS/TS gateway in front.
- An EU-hosted offering needs D1 created with `jurisdiction=eu` and R2 buckets in the EU jurisdiction. Request processing (Workers compute) still runs globally unless the developer buys Regional Services.
- The Rate Limiting binding is fine for abuse protection but not for billing-accurate quotas. Use a Durable Object counter per key, or Unkey/Zuplo.

### Gaps
- No primary source was found on whether Cloudflare's Self-Serve Subscription Agreement restricts commercial use on the Free plan. No such restriction is known, but it was not verified. The Service-Specific Terms for the Developer Platform should be checked: [Cloudflare service-specific terms](https://www.cloudflare.com/service-specific-terms-developer-platform/).
- Pricing for the Rate Limiting binding is not on its docs page.
- The price of R2 EU jurisdiction and of the Data Localization Suite (Regional Services) was not confirmed from Cloudflare.
- The details of Observability pricing from Dec 2026 (Workers Logs) were not fetched.

## (b) Provider terms that affect resale, and paid-tier prices

### Takeaway
None of the free tiers is a safe base for a paid product. Gemini's unpaid tier **may not be used for API clients made available to users in the EEA, UK or Switzerland**. Its data can also be read by human reviewers and used to improve Google products, which is incompatible with a GDPR processor role. Groq's agreement is B2B and lets any tier switch on Zero Data Retention, but free-tier limits are low. OCR.space Free caps file size at 1 MB and 500 requests/day per IP. Resend Free caps sending at 100 emails/day. Deepgram Aura via Workers AI inherits Deepgram's licence terms. The fix is to move each provider to a paid tier, sign each provider's DPA, and list them as sub-processors.

### Cited Findings
**Google Gemini API (AI Studio)**
- Unpaid Services: Google uses submitted content and generated output to "provide, improve, and develop" its products and ML. "Human reviewers may read, annotate, and process your API input and output" after the data is disconnected from the account. Google advises not to submit "sensitive, confidential, or personal information to the Unpaid Services." — [Gemini API Additional Terms](https://aistudio.google.com/docs/terms)
- On the EEA, UK and Switzerland the terms say: "You may use only Paid Services when making API Clients available to users in the European Economic Area" (the same clause covers the UK and Switzerland). — [Gemini API Additional Terms](https://aistudio.google.com/docs/terms)
- The terms cover professional and business use. They prohibit using the Services "to develop models that compete" and reverse-engineering. Users must be 18 or older, and API clients must not be aimed at under-18s. Grounding with Google Search results cannot be cached or resold, and is stored for 30 days even on paid. The terms say nothing explicit about reselling API access. — [Gemini API Additional Terms](https://aistudio.google.com/docs/terms)
- Paid Services: prompts and responses are not used to improve products. They are processed under Google's Data Processing Addendum, and logged "for a limited period of time, solely for detecting and preventing violations". Access counts as Paid only through a Cloud project with active billing. — [Gemini API Additional Terms](https://aistudio.google.com/docs/terms)
- Paid prices per 1M tokens:
  - Gemini 2.5 Flash-Lite: $0.10 input (text/image/video), $0.30 audio input, $0.40 output.
  - Gemini 3 Flash Preview: $0.50 input (text/image/video), $1.00 audio input, $3.00 output.
  - "Used to improve our products" is Free = Yes, Paid = No.

  — [Gemini API pricing](https://aistudio.google.com/docs/pricing)

**Groq**
- The Services Agreement (effective 15 Oct 2025) says Cloud Services "are not for consumer use", which fits B2B resale-as-component. Under the DPA, Groq processes personal data only to provide the services and on customer instructions. — [Groq Services Agreement](https://console.groq.com/docs/legal/services-agreement); [Groq Customer DPA](https://console.groq.com/docs/legal/customer-data-processing-addendum)
- "All customers may enable Zero Data Retention (ZDR) in Data Controls settings." Without ZDR, logs are kept for up to 30 days for reliability and abuse monitoring. — [Groq: Your data](https://console.groq.com/docs/your-data)
- A third-party summary says the agreement bars Groq from training on inputs or outputs without permission. — [standardcompute.com](https://standardcompute.com/providers/groq) (secondary)
- Upgrading from Free to the Developer tier requires a payment method (card, US bank or SEPA). — [developersdigest.tech](https://www.developersdigest.tech/models/free-api/groq) (secondary)
- Current list prices:
  - openai/gpt-oss-120b: $0.33/M input, $0.71/M output.
  - openai/gpt-oss-20b: $0.17/M input, $0.36/M output.
  - whisper-large-v3: $0.111 per audio hour.
  - whisper-large-v3-turbo: $0.04 per audio hour.
  - llama-3.1-8b-instant and llama-3.3-70b-versatile are listed as "ContactSales".

  — [Groq models](https://console.groq.com/docs/models)
- Groq's rate-limits page shows gpt-oss at 30 RPM, 1K RPD, 8K TPM and 200K TPD, and Whisper at 20 RPM, 2K RPD, 7.2K ASH and 28.8K ASD. The page labels these "base limits for the Developer plan", but they look like free-tier figures. The figures are ambiguous. Llama models do not appear on the page. — [Groq rate limits](https://console.groq.com/docs/rate-limits)

**OCR.space**
- Free: 25,000 requests/month, 1 MB files, 3 PDF pages, 500 requests/day per IP, watermark on searchable PDFs, no SLA. — [OCR.space OCR API](https://ocr.space/ocrapi)
- PRO: $30/month for 300,000 requests, 5 MB files. PRO PDF: $60/month for 300,000 requests, 100 MB+ files, 999+ pages. Both carry a "100% uptime or money back" guarantee and use redundant endpoints in the US, EU and Asia. Enterprise starts at $999/month. Prepaid yearly plans are 20% cheaper. — [OCR.space OCR API](https://ocr.space/ocrapi)
- For the GET endpoint, OCR.space says "we do not store such information". Searchable PDF results are deleted after 1 hour. The OCR API page does not state whether commercial use or resale is allowed. — [OCR.space OCR API](https://ocr.space/ocrapi)

**Resend**
- Free: $0, 3,000 emails/month, 100/day, 3 domains. Pro: $20/month for 50k emails or $35/month for 100k, overage $0.90 per 1k, 10 domains. Scale: from $90/month for 100k emails up to $1,150/month for 2.5M, 1,000 domains, dedicated IP add-on $30/month. Data retention is 30 days on all plans. — [Resend pricing](https://resend.com/pricing)

**Deepgram Aura via Workers AI**
- Aura-1 on Workers AI is a Cloudflare-hosted partner model. Its model page marks it as zero data retention, priced at $0.015 per 1k characters, and links "Terms and License" to deepgram.com/terms. — [Workers AI Aura-1 model page](https://developers.cloudflare.com/workers-ai/models/aura-1/); [Partner models changelog](https://developers.cloudflare.com/changelog/2025-08-27-partner-models)

**Transfers (Brazil)**
- ANPD Resolution 19/2024 sets mandatory Brazilian SCCs (Annex II). They must be incorporated in full and without changes. The grace period for existing contracts ended around 22–23 Aug 2025. — [ANPD International Data Transfer](https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados/international-affairs); [Mattos Filho](https://www.mattosfilho.com.br/en/unico/dpas-contractual-clauses/); [Mayer Brown 2025](https://www.mayerbrown.com/pt/insights/publications/2025/08/end-of-grace-period-implementation-of-brazils-standard-contractual-clauses-in-international-transfers-of-personal-data)
- The ANPD site mentions a Resolution 32/2026 on EU adequacy, which may have changed the position for BR–EU transfers. This was not verified. — [ANPD International Data Transfer](https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados/international-affairs)

### Inferences
- **The Gemini free tier is a hard blocker for UK, Cyprus and EU customers.** Once any API client is made available to EEA or UK users, only Paid Services are allowed. Enable Cloud Billing on the Gemini project before the first sale.
- The current free-tier stack conflicts with GDPR Art. 28 in two ways. Free Gemini allows human review and product-improvement use of customer data. OCR.space and Groq free tiers have no signed DPA in place. A seller cannot honestly promise processor-grade handling of customer documents on this stack.
- Each provider becomes a **sub-processor** in the developer's DPA: Cloudflare, Google, Groq, OCR.space (a6 Software / OCR.space operator), Resend, plus Deepgram via Cloudflare. Customers need a sub-processor list and notice of changes. Each provider is US-based or routes through the US, so transfers rely on each provider's SCCs or DPF certification. Brazilian customers also need ANPD SCCs in the contract chain.
- Turn on Groq ZDR and prefer Workers AI models (no training, ZDR for partner models). That makes the strongest "no retention" story available on the current stack.
- Resale of Gemini outputs through a value-added API looks permitted, since the terms target business developers and forbid only competing models, reverse-engineering and Search-grounding resale. The terms contain no explicit resale clause, so this is not legal advice.

### Gaps
- No explicit commercial-use or resale clause was retrieved for the OCR.space free tier or for Deepgram's terms. deepgram.com/terms and ocr.space/privacypolicy were not fetched.
- The exact free-plan rate limits for Groq Llama models and current Llama per-token prices are not shown ("ContactSales").
- Gemini 2.5 Flash (non-Lite) paid pricing was not captured; the page was truncated.
- A Resend DPA and sub-processor list exist on resend.com/legal but were not fetched.
- The UK IDTA / UK Addendum requirements were not fetched from the ICO. Standard practice is to use the EU SCCs plus the ICO UK Addendum for UK-to-third-country transfers.

## (c) What a sellable API needs: checklist, recommended tools and prices

### Takeaway
The minimum viable stack for a solo developer on Cloudflare has five parts:
- A key-management and quota layer: Unkey, Zuplo, or a home-grown D1 plus Durable Object setup.
- Metering into Stripe Billing Meters (0.7% of billing volume), or Polar as merchant of record so it handles VAT across UK, EU and Brazil.
- OpenAPI docs from FastAPI, rendered with Scalar or Mintlify. Mintlify Pro is now $450–540/month, which is expensive for a solo developer.
- A status page.
- A legal pack: ToS, AUP, Privacy Policy, DPA with sub-processor list, SCCs/UK Addendum/ANPD clauses, and professional indemnity / cyber insurance.

### Cited Findings
- Stripe Billing pay-as-you-go costs 0.7% of Billing volume. The Meters API is included with "up to 100M events per month". Advanced usage billing goes through Metronome (contact sales). UK card processing is extra: 1.5% + 20p for standard UK cards and 2.5% + 20p for EU cards. Managed Payments (merchant of record) is offered with no fee shown. — [Stripe Billing pricing](https://stripe.com/billing/pricing)
- Polar acts as merchant of record and has a usage-billing engine: it ingests events, aggregates them into meters and invoices metered line items. — [Polar usage billing](https://polar.sh/features/usage-billing); [Polar meters docs](https://polar.sh/docs/features/usage-based-billing/meters.md)
- Polar fees are reported as 4–5% plus $0.30–0.50 per transaction, depending on plan. This comes from a secondary source and was not verified on polar.sh. — [apis.io Polar FinOps](https://apis.io/finops/polar-sh/polar-sh-finops/)
- Polar meters reportedly do not block usage past a quota, so the API must enforce limits itself. — [Techbloat](https://www.techbloat.com/software/polar-merchant-of-record-software/) (secondary)
- Unkey: a 2026 Unkey blog post lists Starter, Pro and Business plans at $5, $25 and $50/month, each with usage credit equal to the fee. Third-party guides describe a free tier of about 150k verifications, then $25 for 250k, up to $1,000 for 100M. — [Unkey blog](https://www.unkey.com/blog/predictable-pricing-api-hosting); [buildmvpfast](https://www.buildmvpfast.com/blog/unkey-open-source-api-key-management-rate-limiting-2026) (secondary). Sources conflict; check unkey.com/pricing.
- Zuplo: sources conflict. One lists Free at 100K requests/month, Builder at $25/month and Enterprise from $1,000/month. An older DEV post lists 1M requests/month free. Another says self-serve signups are paused. — [appstackbuilder Zuplo](https://appstackbuilder.com/tools/zuplo); [DEV Community](https://dev.to/zuplo/unkey-vs-zuplo-the-api-security-showdown-that-matters-2a0e) (both secondary)
- Mintlify Pro costs $450/month billed annually or $540/month billed monthly, with 10,000 AI credits included and overage at $0.01 per credit. A free Starter tier exists. — [Mintlify pricing](https://www.mintlify.com/pricing); [dupple](https://dupple.com/learn/mintlify-pricing) (secondary)

**Sellable-API checklist.** Each item below is marked [have], [partial] or [missing] for this project. Recommended tools are named where relevant. These are practitioner recommendations; prices are only stated where cited above.

1. **Self-serve signup and key management** [partial: hashed, scoped per-service keys exist]. One customer account should own keys across all 19 services, with rotation, revocation and test/live keys. Options: Unkey, Zuplo's developer portal, or extending the existing D1 key table plus a small portal, e.g. on Cloudflare Pages behind Cloudflare Access or Clerk/Auth.js.
2. **Per-key quotas and rate limits** [missing]. Use a Durable Object per customer for exact monthly quotas, because the binding is approximate (cited above). Use the Rate Limiting binding for burst protection.
3. **Usage metering** [missing]. Emit one event per billable unit (page, minute, 1k tokens, email) to a Queue, aggregate it in D1, and push to Stripe Meters or Polar. Queues Paid costs $0.40 per 1M ops (cited above).
4. **Billing, invoicing and tax** [missing]. There are two routes:
   - Stripe Billing plus Stripe Tax. The seller is the merchant and must register for UK VAT, EU OSS VAT (Cyprus base) and handle Brazil's taxes.
   - A merchant of record (Polar, Paddle, or Stripe Managed Payments), which takes on VAT and sales-tax liability for a higher fee.
5. **Developer portal and OpenAPI docs** [partial: FastAPI emits OpenAPI]. Options: Scalar (open-source renderer, can self-host on Pages for free), Mintlify Starter/Pro, or Zuplo's built-in portal.
6. **SDKs** [missing]. Generate them from OpenAPI with openapi-generator, or with commercial generators (Speakeasy, Stainless, Fern). Pricing for those was not researched.
7. **Versioning** [missing]. Use URL (`/v1/`) or header versioning, a deprecation policy (e.g. 6–12 months), and a changelog.
8. **Status page and observability** [missing]. Options: Workers Logs/Logpush ($0.05 per 1M lines beyond 10M), an external uptime checker, and a hosted status page.
9. **SLA** [missing]. Upstream guarantees cap what can be promised. Only OCR.space PRO advertises a 100% uptime money-back guarantee; Gemini, Groq and Resend free tiers have no SLA. Offer best-effort on lower tiers and service credits only on paid tiers.
10. **Abuse prevention** [partial]. Covers key scoping, per-key spend caps, payload size limits (OCR.space Free is 1 MB, PRO 5 MB), content filters for LLM and TTS, an age gate (Gemini requires users to be 18+), a Turnstile CAPTCHA on signup, and the Workers spending limit.
11. **Legal pack** [missing]:
    - Terms of Service, with limitation of liability (typically capped at 12 months of fees), warranty disclaimer for AI output, and governing law (England and Wales, or Cyprus).
    - Acceptable Use Policy that flows down Google, Groq and Deepgram restrictions: no competing-model training, no under-18 apps.
    - Privacy Policy.
    - Art. 28 DPA with a sub-processor list.
    - EU SCCs (2021/914) plus the ICO UK Addendum or IDTA for UK transfers, and ANPD Annex II SCCs for Brazil (cited above).
    - LGPD: a processor ("operador") contract and appointment of an encarregado, or a check whether the small-business exemption applies.
12. **Insurance** [missing]. Professional indemnity / tech E&O and cyber cover. UK and EU premiums were not researched.

### Inferences
- The cheapest credible stack is roughly:
  - Workers Paid: $5/month.
  - Unkey: free or $25/month.
  - Stripe Billing: 0.7% plus card fees.
  - Scalar self-hosted: $0.
  - A free-tier status page.
  - Template legal docs, plus a lawyer review of the DPA and ToS.

  The paid upstream minimums (OCR.space PRO $30/month, Resend Pro $20/month, Gemini, Groq and Workers AI pay-as-you-go) push the fixed floor to roughly **$60–90/month before insurance and legal review**.
- For a solo developer selling across UK, EU (from Cyprus) and Brazil, a merchant of record removes the multi-jurisdiction VAT work at a fee premium of roughly 3–4 percentage points over Stripe. This is usually worth it below about $10–20k MRR. That threshold is a judgement, not sourced.
- Billing-grade quotas need to be enforced in the API path itself (Durable Objects or Unkey), because Polar meters reportedly do not block usage.

### Gaps
- Primary-source prices for Unkey, Zuplo, Polar fees, Scalar (hosted), OpenMeter, Cloudflare API Shield (an Enterprise add-on, unverified) and status-page tools were not retrieved. The figures above are partly from secondary sources and conflict.
- No ICO or EDPB guidance page was fetched for Art. 28 contract content.
- Insurance premiums were not researched.

## Unit economics: estimated cost per 1,000 calls on paid tiers

### Takeaway
Typical per-1,000-call costs on paid upstreams:

| Workload | Cost per 1k calls |
|---|---|
| OCR (one page) | about $0.10 (OCR.space PRO, fully used) or about $0.35 (Gemini 2.5 Flash-Lite vision) |
| Transcription (one audio minute) | about $0.50 (Workers AI Whisper) or about $0.67 (Groq whisper-large-v3-turbo) |
| LLM extraction (2k in / 500 out) | about $0.40 (Gemini 2.5 Flash-Lite) to about $2.50 (Gemini 3 Flash) |
| TTS (500 chars, Aura-1) | about $7.50 |
| Transactional email (Resend Pro) | about $0.40–0.90 |
| Screenshot or PDF (~5 s browser) | about $0.125 |
| Image transformation | $0.50 |

Cloudflare compute adds well under $0.01 per 1k calls. List prices of $2–$20 per 1,000 calls would give 80%+ gross margin on most services. TTS is the exception and needs per-character pricing.

### Cited Findings (inputs)
- OCR.space PRO: $30 for 300,000 requests, which is $0.10 per 1k if the quota is fully used. — [OCR.space](https://ocr.space/ocrapi)
- Gemini 2.5 Flash-Lite: $0.10/M input, $0.40/M output. Gemini 3 Flash Preview: $0.50/M input, $3.00/M output. — [Gemini pricing](https://aistudio.google.com/docs/pricing)
- Workers AI Whisper: $0.0005 per minute. Llama 3.1 8B: $0.282/M input, $0.827/M output. Llama 4 Scout: $0.270/M input, $0.850/M output. Aura-1: $0.015 per 1k characters. MeloTTS: $0.0002 per minute. — [Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- Groq whisper-large-v3-turbo: $0.04/hour. whisper-large-v3: $0.111/hour. gpt-oss-20b: $0.17/M input, $0.36/M output. gpt-oss-120b: $0.33/M input, $0.71/M output. — [Groq models](https://console.groq.com/docs/models)
- Resend Pro: $20 for 50k emails ($0.40 per 1k), overage $0.90 per 1k. — [Resend pricing](https://resend.com/pricing)
- Browser Rendering: $0.09 per hour. Images: $0.50 per 1k transformations. Workers: $0.30 per 1M requests and $0.02 per 1M CPU-ms. — [Browser Rendering pricing](https://developers.cloudflare.com/browser-rendering/pricing/); [Images pricing](https://developers.cloudflare.com/images/pricing/); [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)

### Inferences (worked arithmetic, my calculations)
**Workers overhead per 1k calls** (assuming 50 ms CPU per call): $0.0003 for requests + $0.001 for 50k CPU-ms, about **$0.0013**. This is negligible.

**OCR, one page per call**
- OCR.space PRO: **$0.10 per 1k** at full use. At 30k pages/month it rises to about $1.00 per 1k because of the fixed $30.
- Gemini 2.5 Flash-Lite vision, assuming about 1,500 input and 500 output tokens per page (token counts are my assumption): $0.15 + $0.20 = **$0.35 per 1k**.

**Transcription, one minute per call**
- Workers AI Whisper: **$0.50 per 1k minutes**.
- Groq whisper-large-v3-turbo: $0.04 / 60 × 1,000 = **$0.67 per 1k minutes**.
- Groq whisper-large-v3: **$1.85 per 1k minutes**.
- Groq may apply a minimum billed duration per request. Not verified.

**LLM extraction, assuming 2,000 input and 500 output tokens per call**

| Model | Calculation | Cost per 1k calls |
|---|---|---|
| Gemini 2.5 Flash-Lite | $0.20 + $0.20 | **$0.40** |
| Groq gpt-oss-20b | $0.34 + $0.18 | **$0.52** |
| Workers AI Llama 4 Scout | $0.54 + $0.425 | **$0.97** |
| Workers AI Llama 3.1 8B | $0.564 + $0.41 | **$0.98** |
| Groq gpt-oss-120b | $0.66 + $0.355 | **$1.02** |
| Gemini 3 Flash Preview | $1.00 + $1.50 | **$2.50** |

**Other workloads**
- TTS, 500 characters per call: Aura-1 **$7.50 per 1k**; Aura-2 $15 per 1k; MeloTTS about $0.01 per 1k for 30 s clips. Aura must be priced per character, not per call.
- Email: **$0.40–0.90 per 1k**.
- Screenshot or PDF render at about 5 s browser time: 5,000 s = 1.39 h × $0.09 = **about $0.125 per 1k**, after the 10 included hours.
- Image transform: **$0.50 per 1k** unique transformations.

**Payments overhead**
- Stripe: 0.7% Billing + 1.5% + 20p (UK) or 2.5% + 20p (EU) per charge. Merchant-of-record options cost about 4–5% + $0.30–0.50 per transaction (unverified).

**Pricing implication**
- A starting public price of **$5–10 per 1,000 OCR pages or LLM extractions** and **$3–6 per 100 transcription minutes**, with prepaid credit bundles, leaves room for retries, failed calls and fixed costs. It also lets small sales absorb Stripe's 20p/$0.30 fixed fee.
- Fixed monthly overhead (subscriptions, insurance, legal) will dominate unit costs until revenue reaches the low thousands per month.

### Gaps
- Token counts per page or image for Gemini vision OCR, and Groq's minimum billing per audio request, are assumptions, not sourced.
- Llama prices on Groq are not public ("ContactSales"), so they were excluded.
- No published benchmark gives CPU-ms per request for Pyodide FastAPI handlers. The 50 ms used above is an assumption; actual figures need measuring via Workers analytics.
