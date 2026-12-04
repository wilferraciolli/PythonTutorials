# CV/Résumé Parsing APIs: Competitive Landscape and Pricing (researched 2026-12-04)

Currency is as published (USD unless stated; Zyla in GBP). "Credit" means one parsed document unless stated. Many figures come from third-party roundups, and vendor pages often don't match them. Each line says which kind of source it is.

## Q1. Vendor prices and plans (competitor table)

### Takeaway
The market splits into three price bands:
- **Legacy enterprise parsers** (Textkernel/Bullhorn, DaXtra, HireAbility) are mostly sold by quote. Textkernel now has a self-serve entry tier from $99/mo.
- **Transparent mid-tier vendors** (Affinda at $0.10/doc self-serve and down to about $0.01/doc at volume; RChilli from $75 for 500 credits).
- **Commodity marketplace and LLM wrappers** (APILayer, Zyla, Apify actors, Eden AI, Parseur, LlamaExtract, Reducto) cost roughly $0.01 to $0.13 per CV, many with free tiers.

### Competitor table

| Vendor | Ownership / size evidence | Public pricing | Free tier / trial | Contract / minimum | Overage | Languages | Positioning |
|---|---|---|---|---|---|---|---|
| **Textkernel (incl. Sovren, Tx Platform)** | Founded in Amsterdam in 2001. Main Capital bought it in Sept 2020. It acquired Sovren (end 2021; LeadIQ says Dec 2022 for $45M, a conflict), Akyla (Jun 2022), Wiseguys and Joboti. Five companies were unified on 14 Dec 2023. **Bullhorn's acquisition was announced 18 Jun 2024**: price undisclosed, FD/Techzine reported about EUR 300M. Main's exit release cited revenue "almost tripled" in under 4 years, clients going from under 1,000 to almost 2,500, and 200+ staff. Customer counts conflict: 2,000+, 2,500+ and 3,000+ on different pages. It claims about 2bn resumes processed a year. ([jobspipe, Sep 2026](https://jobspipe.dev/blog/textkernel-review); [Crunchbase](https://www.crunchbase.com/organization/textkernel/financial_details); [LeadIQ](https://leadiq.com/c/sovren-group-a-textkernel-by-bullhorn-company/5a1dbbc62300005e00b98d3f)) | Professional from **$99/mo**. Monthly plans cover 500 to 25,000 credits; annual plans go up to 100,000. **Accelerator pack: $200 for 5,000 credits** (one-off). Enterprise is custom. A resume parse costs 1 credit. Add-ons: LLM parser +0.1, OCR +0.05, job-title normalisation +0.2, skills normalisation +0.1. A fully enriched parse is 1.45 credits, rising to 2.45 with indexing. ([jobspipe](https://jobspipe.dev/blog/textkernel-review); [Pin, Oct 2026](https://www.pin.com/blog/best-resume-parsing-tools/)). Capterra lists "$2,000/yr starting", which conflicts ([Capterra](https://www.capterra.com/p/126982/Textkernel/)). The official pricing page fetched on 2026-12-04 showed no prices, only "Request a demo" ([textkernel.com](https://www.textkernel.com/products-solutions/parser/pricing/)). | 500 trial credits (no LLM parser) | Monthly or annual; enterprise by quote | Not published | 29 languages ([Pin](https://www.pin.com/blog/best-resume-parsing-tools/)). Bullhorn cites 27 for keyword expansion ([jobspipe](https://jobspipe.dev/blog/textkernel-review)) | Incumbent embedded in ATS platforms. Claims 100+ ATS integrations, ISO 27001, SOC 2, GDPR and EU AI Act compliance ([textkernel.com](https://www.textkernel.com/products-solutions/parser/pricing/)), and says 60% of HR-tech platforms use it ([Pin](https://www.pin.com/blog/best-resume-parsing-tools/)) |
| **RChilli** | Based in San Ramon, CA. Revenue estimates conflict: $19.9M (Growjo) vs $6.5M in 2026 (RocketReach). Headcount estimates run 75 to 137. Named customers include ADP, Wipro and FinancialForce ([web summary of Growjo/RocketReach/Bitscale](https://growjo.com/company/RChilli)) | Standard **$75 for 500 credits** ($0.15/CV). Monthly, quarterly and annual billing, with annual up to 1,000,000 credits; prices for the larger tiers were not readable from the page. **Incubator: $150 for 3,000 credits**, then auto-renews at $75/mo for 500. Enterprise is custom, cloud or on-prem ([rchilli.com/pricing](https://www.rchilli.com/pricing)). Third-party sites say annual starts at about $825 for 6,000 ([SelectSoftwareReviews](https://www.selectsoftwarereviews.com/buyer-guide/resume-parsing-software)). The LLM parser (OpenAI-based, beta) has an additional per-transaction cost, amount not published ([RChilli docs](https://docs.rchilli.com/kc/RChilli_marketplace_LLM_Parsing_Beta.html)) | 100 free credits | Subscription; auto-renewal | Not stated | Resumes in 40+ languages, jobs in 26 ([rchilli.com/pricing](https://www.rchilli.com/pricing)). Pin says 30+ | Low-cost incumbent API. Runs a "move from Textkernel to RChilli" campaign ([rchilli.com](https://www.rchilli.com/move-textkernel-to-rchilli)) |
| **Affinda** | Based in Melbourne. Raised $10M in 2024 ($22.9M in 18 months), claiming 150 to 200% annual revenue growth ([ChannelLife](https://channellife.com.au/story/affinda-raises-usd-10-million-to-expand-ai-team-global-reach)). PitchBook lists a **$25M round on 16 Feb 2026**, about $47.9M raised in total, a reported $220M valuation and about 55 staff. CB Insights says $32.9M ([PitchBook](https://pitchbook.com/profiles/company/519962-14)). Dealroom estimates revenue at $1 to 10M | **Self-serve $0.10/document**, card, no commitment. **Annual hosted:** $3,600 for 66k docs; $6,000 for 132k; $9,000 for 240k; $15,000 for 600k; $21,000 for 1.2M; $31,000 for 2.5M; $48,000 for 5M. **Self-hosted:** $12,000 for 500k up to $34,000 for 5M ([affinda.com pricing](https://www.affinda.com/resume-parser/pricing/)). Older figures, likely superseded: $0.20/page PAYG with 200 free pages, and $800 for 6,000 credits a year ([affinda recruitment-ai-pricing](https://www.affinda.com/recruitment-ai-pricing)) | 1,000 free docs in the first 14 days | Annual tiers are commitments | Billed at the committed per-doc rate | 50+ languages ([Pin](https://www.pin.com/blog/best-resume-parsing-tools/)). G2 complaint: weaker on Indic languages ([G2](https://www.g2.com/products/affinda-resume-parser/reviews)) | Most transparent pricing among the incumbents. Moved to per-document LLM-era pricing |
| **DaXtra** | HQ in Edinburgh. Revenue estimates: $13.1M in 2023 (CB Insights), $15.9M (Growjo), $21M (ZoomInfo), £9.8M in FY2021 (Craft). About 110 staff (LeadIQ, Oct 2025). PE-backed by Strattam Capital; acquired PivotCX in Apr 2024 ([CB Insights](https://www.cbinsights.com/company/daxtra-technologies); [Growjo](https://growjo.com/company/DaXtra_Technologies)) | **Quote only.** Capterra's "$0.01" figure has no defined unit ([Capterra](https://www.capterra.com/p/133344/Daxtra/)). Third-party estimates put the bundled suite at $49 to $100/user/mo ([Pin](https://www.pin.com/blog/best-resume-parsing-tools/)) | None ([TrustRadius](https://www.trustradius.com/products/daxtra-parser/pricing)) | Sales-led | n/a | 40+ ([daxtra.com](https://www.daxtra.com/parser)) | Staffing-agency and UK-heavy incumbent with structured XML output. Cloud or on-prem |
| **HireAbility** | No reliable size data found | No published prices. Volume-discounted per-parse pricing ([TrustRadius compare](https://www.trustradius.com/compare-products/hireability-vs-daxtra-parser)) | Unknown | Quote | Unknown | Not found | Legacy US parser |
| **Eden AI (aggregator)** | French aggregator | Eden lists per-provider prices: **Affinda $0.07/file**, **SenseLoaf $0.045/file**, **Klippa $0.10/page**, **Extracta $0.10/page**, **OpenAI GPT-4o $0.04/page**. These are Eden's list prices, not the vendors' own. Some older docs cite $0.10/file for Affinda ([Eden AI search summary](https://www.edenai.co/post/best-resume-parser-apis); [Eden provider page](https://www.edenai.co/providers/affinda)). Pages returned 403 on direct fetch | Free credits typical (not verified) | Pay-as-you-go | n/a | Depends on the provider | One API in front of many providers. Its markup undercuts Affinda's own self-serve price |
| **Klippa** | Dutch IDP vendor | Quote-based: depends on fields, volume and pages. Pay-per-use or monthly licence ([klippa.com](https://www.klippa.com/en/ocr/hr-documents/resumes/)). Via Eden: from $0.10/file | Unknown | Quote | n/a | Not stated | General document AI that also handles CVs |
| **APILayer Resume Parser** | Part of the APILayer marketplace | **Free: 100 req/mo**. **Starter $29.99/mo for 1,500** ($0.020/CV). **Pro $49.99/mo for 4,500** ($0.011/CV). Custom above that ([APILayer marketplace](https://marketplace.apilayer.com/resume_parser-api)) | 100/mo free for life | Monthly | Not stated | Not stated | Commodity developer API |
| **Zyla API Hub resume parser** | Zyla claims 10,000+ APIs, 5M+ developers and 3B+ calls/mo across the platform. This listing shows a 5/5 rating from 100 ratings; no subscriber count | **Basic £21.99/mo for 1,000**; **Pro £43.99 for 2,500**; **Pro £175.99 for 11,000**; **Pro Plus £439.99 for 30,000**; **Premium £879.99 for 65,000**; Enterprise from £8,999/yr. **Overage £0.0286/request**. The JSON-LD shows different prices (e.g. Basic £24.99) ([Zyla listing](https://zylalabs.com/api-marketplace/nlp/resume%20parser%20api/2910)) | 7-day trial up to 50 requests, if offered; 3 free test calls | Monthly | £0.0286/req | Not stated. No image or scanned-PDF support. The FAQ says it runs on an OpenAI model with 20 to 30 s latency | Thin LLM wrapper sold through a marketplace |
| **RapidAPI "Resume Parser API"** | No subscriber counts found | Reported Ultra **$59/mo for 1,000** and Mega **$350/mo for 10,000**, via a blog that seems to have attributed these to APILayer by mistake ([api.market blog](https://api.market/blog/sharpapi/resume-api/best-resume-data-apis-2026)) | Unknown | Monthly | Unknown | Unknown | Marketplace listing |
| **Apify actors** (e.g. HireLayer "Resume Parser - CV to JSON"; others such as gochujang's Claude-based parser, ntriqpro, keith-apis with a job-match score) | HireLayer actor: **2 total users, 1 monthly user**, no ratings ([Apify](https://apify.com/hirelayer/resume-parser)) | HireLayer: **$80 per 1,000 resumes ($0.08/CV)** pay-per-event; failed parses not charged | Apify free platform credits | None | n/a | "English, French and others" | Very low traction. Many hobby LLM wrappers ([Apify gochujang](https://apify.com/gochujang/resume-parser); [keith-apis](https://apify.com/keith-apis/resume-parser-job-match)) |
| **Parseur** (generic, LLM-based) | Based in Belgium/France | **Free 20 pages/mo**. Micro $49 for 100 pages; Mini $89 for 300; **Starter $129 for 1,000**; Premium $269 for 3,000 per month. Annual: $468, $828, $1,188, $2,388 a year. Plans scale to 1M pages/mo. 1 page = 1 credit ([parseur.com/pricing](https://parseur.com/pricing)) | 20 pages/mo | Subscription, cancel anytime; unused credits expire | Not stated | Multilingual; Portuguese and German marketing pages exist ([parseur.com/pt](https://parseur.com/pt/extracao-dados/analisador-de-curriculos)) | No-code general extractor that markets itself as a "DaXtra alternative" ([parseur.com/de](https://parseur.com/de/vergleichen-mit/daxtra-alternative)) |
| **LlamaExtract (LlamaIndex)** | VC-backed | Extract is billed per page on top of parsing: Fast 5 credits/page, Balanced 10, Multimodal 20, Premium 60. **$1.25 to $1.50 per 1,000 credits** (Pro $500/mo at $1.25). 10k free credits/mo. Older docs say $3 per 1k ([llamaindex.ai/pricing](https://llamaindex.ai/pricing); [docs](https://developers.llamaindex.ai/llamaparse/general/pricing/)) | 10k credits/mo | PAYG or plan | Per credit | LLM, multilingual | Generic schema extraction that can be pointed at CVs |
| **Reducto** | VC-backed | Moved to per-product pricing on 1 Sep 2026 (existing PAYG accounts on 1 Oct 2026) ([Reducto docs](https://docs.reducto.ai/reference/pricing-migration)). Old Extract price was about $0.045/page ([Reducto blog](https://reducto.ai/blog/reducto-simple-transparent-document-processing-pricing)). New Extract about $0.02/page ([plushcap mirror](https://www.plushcap.com/content/reducto/blog/reducto-introducing-simpler-more-transparent-pricing-at-reducto)). An r-1 parse snapshot from Nov 2026 shows $10 per 1k pages ([withorb](https://www.withorb.com/pricing-atlas/reducto)) | Unknown | PAYG or enterprise | Per page | LLM | Generic, enterprise-grade document AI |
| **Hirize** | Newer vendor | Credit-based (1 credit per parse) with 30% off versus PAYG. No public dollar prices ([Pin](https://www.pin.com/blog/best-resume-parsing-tools/)) | Free trial | Credits | n/a | Not published | "LLM-first", claims over 95% accuracy |
| **SuperParser** | Only one G2 review (2021) | No price found. Markets itself as a "cost effective" API with 150+ fields. That 2021 review says English only ([G2](https://www.g2.com/products/superparser/reviews)) | Unknown | Unknown | Unknown | English only (2021) | Low-cost API for HR-tech platforms |
| **CVParser.AI** | n/a | From **£50 per 1,000 CVs** (£0.05/CV), per an aggregated search snippet ([Eden AI roundup, via search summary](https://www.edenai.co/post/best-resume-parser-apis)) | Unknown | Unknown | Unknown | Unknown | UK low-cost |
| **CandidateZip** (Microsoft Power Platform connector) | n/a | Price not found. Limit of 100 calls per 60 s ([MS Learn](https://learn.microsoft.com/pt-br/connectors/candidatezip)) | n/a | n/a | n/a | n/a | Low-code channel |

### Inferences
- Textkernel's $99 Professional tier probably includes 500 credits (about $0.20/CV), but no source states the credits included. The Accelerator pack works out to $0.04/credit, or about $0.058 for a fully enriched 1.45-credit parse.
- Textkernel and RChilli both now sell LLM parsing as a paid add-on on top of a rules or ML parser. They are reacting to LLM-native entrants rather than replacing their stacks.

### Gaps
- No public prices found for HireAbility, DaXtra, SuperParser, Klippa (direct), Apyhub/SharpAPI, Mindee, Nanonets, or resumeparser.app. Mindee and Nanonets returned no CV-specific pricing results.
- The Eden AI pages returned 403, so its per-provider prices come from search summaries only.
- No RapidAPI subscriber or popularity numbers were found.
- Open-source tools (pyresparser, OpenResume) were not researched in this pass. They are free but self-hosted. pyresparser is spaCy-based and dated; OpenResume is a browser-side PDF parser (both from general knowledge, unverified here).

## Q2. Effective per-CV price at 1k / 10k / 100k CVs per month

### Takeaway
At 100k CVs a month, published prices converge on about $0.01 to $0.02 per CV (Affinda annual, APILayer and Zyla scale). At 1k a month, transparent vendors charge $0.02 to $0.15 per CV. Legacy vendors are sales-led and opaque.

### Cited findings and calculations (from the published plans above; my own arithmetic)

| Vendor | 1k CVs/mo | 10k CVs/mo (120k/yr) | 100k CVs/mo (1.2M/yr) |
|---|---|---|---|
| Affinda ([pricing](https://www.affinda.com/resume-parser/pricing/)) | Self-serve $100/mo = **$0.10** | 132k/yr tier $6,000/yr = **~$0.045** (~$500/mo) | 1.2M/yr tier $21,000/yr = **$0.0175** (~$1,750/mo) |
| RChilli ([pricing](https://www.rchilli.com/pricing)) | Entry $0.15 at 500 credits. 1k requires a larger tier whose price wasn't extractable. Incubator rate is $0.05 | Quote or unreadable | Enterprise quote |
| Textkernel ([jobspipe](https://jobspipe.dev/blog/textkernel-review)) | Monthly plan from $99 (likely about $0.10 to $0.20); or Accelerator packs at $0.04/credit | Monthly plans up to 25k credits (price unknown) | Annual up to 100k credits, then Enterprise quote |
| APILayer ([listing](https://marketplace.apilayer.com/resume_parser-api)) | Starter $29.99 = **$0.03** (1,500 cap) | Above 4,500 is custom | Custom |
| Zyla ([listing](https://zylalabs.com/api-marketplace/nlp/resume%20parser%20api/2910)) | Basic £21.99 = **£0.022** | Pro £175.99 (11k) = **£0.0176** | Premium £879.99 (65k) + 35k × £0.0286 = about £1,880 = **£0.0188**, or Enterprise from £8,999/yr |
| Eden AI → Affinda / SenseLoaf / GPT-4o | $0.07 / $0.045 / $0.04 per page (flat) | same | same |
| Apify HireLayer ([Apify](https://apify.com/hirelayer/resume-parser)) | $0.08 | $0.08 | $0.08 |
| Parseur ([pricing](https://parseur.com/pricing)) | Starter $129 for 1,000 pages: **$0.13/page**, about $0.26 for a 2-page CV | Custom high-volume tiers (not extracted) | Custom |
| LlamaExtract ([pricing](https://llamaindex.ai/pricing)) | Fast extract 5 credits/page × $1.50/1k = about **$0.0075/page** plus parse credits | about $0.006 to $0.01/page | same, or Pro at $1.25/1k credits |
| Reducto | about $0.02 to $0.045/page depending on date and product ([docs](https://docs.reducto.ai/reference/pricing-migration)) | same | enterprise |

### Inferences
- CVs average 1 to 3 pages, so per-page vendors (Parseur, Klippa, Reducto, Eden's GPT-4o) cost 1.5 to 2.5× their headline price per CV.
- A Groq or Workers AI pipeline's marginal cost is likely well under $0.005/CV (not researched here). That leaves room to price at $0.01 to $0.03/CV and still undercut Affinda's self-serve rate and every incumbent's entry tier.

### Gaps
- RChilli's higher-tier prices, Textkernel's credits per $99, and DaXtra and HireAbility quotes are not public.

## Q3. Regional dominance: Brazil, Greece/Cyprus, UK, DACH/EU

### Takeaway
Textkernel (NL, now Bullhorn) and DaXtra (Edinburgh) are the European and UK incumbents, embedded in ATS platforms. No Brazil-specific or Greek CV-parsing API vendor surfaced. Brazilian ATSs such as Gupy and Solides appear to parse in-house and don't sell parsing as an API.

### Cited findings
- **Textkernel**: EU sub-processors in the Netherlands, Ireland and Luxembourg, with German locations. Described as having a high entry barrier ([trusted.de / search summary](https://trusted.de/beste-cv-parsing-software)). Covers 15 labour markets in North America, Europe and APAC ([textkernel.com](https://www.textkernel.com/products-solutions/parser/pricing/)).
- **DaXtra**: UK (Edinburgh) incumbent serving job boards, ATS/CRM vendors and staffing agencies. Parses 40+ languages ([CB Insights](https://www.cbinsights.com/company/daxtra-technologies); [daxtra.com](https://www.daxtra.com/parser)). A German-language site exists ([de.daxtra.com](https://de.daxtra.com/?p=1170)).
- **Bullhorn**: 10,000+ customer companies and 1,400 staff in 14 countries. It bundles Textkernel into a staffing ATS that is dominant in the UK and US ([jobspipe](https://jobspipe.dev/blog/textkernel-review)).
- **Brazil**: searches found no Brazilian parsing API with public pricing. Parseur markets Portuguese pages, and Zyla has a Spanish/Portuguese listing ([parseur.com/pt](https://parseur.com/pt/extracao-dados/analisador-de-curriculos); [Zyla](https://zylalabs.com/api-marketplace/nlp/resume%20parser%20api/2910)). A TabNews developer post describes parsers failing on Brazilian freelance or "autônomo" experience without a formal employer, which loses career time ([TabNews](https://www.tabnews.com.br/genildoburgos/a-engenharia-por-tras-do-parsing-de-freelancers-e-projetos-autonomos-em-ats-por-que-extratores-quebram-sem-empresa-formal-e-como-resolver)). Gupy only appears as a job-board scraping target on Apify ([Apify](https://apify.com/zen-studio/gupy-jobs-scraper)).
- **Greece/Cyprus**: no local parsing API found. Workable, an ATS with semantic parsing priced from $299/mo, appears in roundups ([Pin](https://www.pin.com/blog/best-resume-parsing-tools/)).

### Inferences
- Workable was founded in Greece (general knowledge, unverified here), but it parses inside its own ATS and doesn't sell an API. Greek-language CV parsing is a likely gap that incumbents under-serve. Textkernel's 29 languages may not include Greek (unverified).
- In Brazil, DIY LLM parsing inside ATSs is probably the main alternative. A Portuguese-strong, BRL-priced API has no visible direct competitor.

### Gaps
- No market-share data by country. No confirmation of Greek or Portuguese support lists for Textkernel, RChilli or Affinda. No data on Brazilian vendors (e.g. Gupy, Solides, InHire, Kenoby) exposing parsing APIs.

## Q4. Commoditisation signals and customer complaints

### Takeaway
There are strong commoditisation signals:
- Affinda moved to $0.10/doc self-serve with volume tiers down to about $0.01.
- Both legacy leaders (Textkernel, RChilli) bolted on LLM parsers.
- Textkernel introduced self-serve plans from $99/mo.
- Generic LLM extractors (Reducto, LlamaExtract) cut per-page prices in 2026.
- Marketplaces are full of OpenAI-wrapper parsers at about £0.02/CV.

Public complaints about legacy parsers mostly concern price, opacity and sales-led procurement, not accuracy. Review volume is thin.

### Cited findings
- Affinda's older pricing was $0.20/page PAYG with 200 free pages. Current pricing is $0.10/document with 1,000 free ([Affinda pricing](https://www.affinda.com/resume-parser/pricing/); older figures cited in [search roundup](https://www.edenai.co/post/best-resume-parser-apis)).
- Reducto moved to simpler per-product pricing on 1 Sep 2026. Extract fell from about $0.045 to about $0.02/page, and r-1 was announced at about $1 per 1,000 pages ([Reducto docs](https://docs.reducto.ai/reference/pricing-migration); [techintelpro](https://techintelpro.com/news/ai/enterprise-ai/reducto-breaks-price-barrier-with-r-1-mini-at-1-per-1000-pages)).
- RChilli's LLM parser is an OpenAI-based beta at extra cost. Its docs warn of "factually incorrect or misleading" output and fall back to the classic parser. Textkernel's LLM parser costs +0.1 credit with similar warnings ([RChilli docs](https://docs.rchilli.com/kc/RChilli_marketplace_LLM_Parsing_Beta.html); [Textkernel dev docs](https://developer.textkernel.com/tx-platform/v10/resume-parser/overview/llm-parser/)).
- RChilli targets Textkernel customers directly ([rchilli.com](https://www.rchilli.com/move-textkernel-to-rchilli)). Parseur positions itself as a cheaper "DaXtra alternative" ([parseur.com](https://parseur.com/de/vergleichen-mit/daxtra-alternative)).
- Complaints found:
  - DaXtra: "expensive but justified" (G2) ([G2](https://www.g2.com/products/daxtra-parser/reviews)); no free trial ([TrustRadius](https://www.trustradius.com/products/daxtra-parser/pricing)).
  - RChilli: "credit-based pricing can escalate quickly at high volume" ([Pin](https://www.pin.com/blog/best-resume-parsing-tools/)).
  - Textkernel: rival Techmap describes procurement for Jobfeed as taking weeks to months ([jobspipe](https://jobspipe.dev/blog/textkernel-review)).
  - Affinda: weaker on Indic languages ([G2](https://www.g2.com/products/affinda-resume-parser/reviews)).
- Accuracy benchmarks are dated: up to 87% for parsers versus about 96% for humans ([Wikipedia](https://www.wikipedia.org/wiki/Resume_parsing)). A consultant recommends a 93%+ field-accuracy threshold for production and warns that vendor accuracy sheets don't match results on your own corpus ([4Spot Consulting](https://4spotconsulting.com/?p=37339)).
- Eden AI notes that resume-parser pricing is quoted in incompatible units (per page, parse, credit or month) ([Eden AI, via search](https://www.edenai.co/post/best-resume-parser-apis)).

### Inferences
- Plain field extraction is now a commodity at about $0.01 to $0.05/CV. Incumbents defend their price with taxonomies and normalisation, search and match, ATS integrations, compliance (ISO, SOC 2, EU AI Act) and on-prem options.
- A newcomer needs to stand out on:
  - zero retention (GDPR),
  - computed experience totals,
  - anonymisation for bias-reduced hiring,
  - "never scores" positioning against EU AI Act high-risk classification of candidate ranking,
  - per-language accuracy for PT-BR and Greek.

### Gaps
- No Reddit threads were found (r/recruitinghell, r/humanresources, r/SaaS). Review volume on G2 and Capterra for parsers is very low, so complaint evidence is anecdotal.
- No dated historical price series for Textkernel, RChilli or DaXtra to quantify 2024 to 2026 price drops.
