# CV/Résumé Parsing API: Buyers, Volumes, Channels and Buying Criteria (UK, Cyprus/Greece, Brazil, EU), as of Dec 2026

Scope note: research done 2026-12-04 with 16 web searches/fetches. Much of the available material is written by vendors (Textkernel, RChilli, Affinda, Gupy, Sólides), and the paid market reports contradict each other. Each finding is dated where possible. Seller context: a solo-developer API that returns structured JSON, stores nothing, never scores candidates, offers an anonymise option and handles multilingual dates (including PT and EL).

## 1. Buyer segments: who buys parsing from third parties and who builds in-house?

### Takeaway
The large ATS/CRM platforms either buy from or own the incumbent parsers. Bullhorn now owns Textkernel and Sovren and also uses DaXtra. The big Brazilian ATSs (Gupy, Sólides) present parsing and AI as in-house "IA" features. That leaves a realistic market for a solo seller in four places: the long tail of small ATS/CRM vendors, niche HR SaaS, job boards, career-services tools and agency automation builders (Zapier/n8n/Make, Apify, MCP agents). Their alternative is "glue an LLM together ourselves", and incumbents are responding by adding LLM layers to their classic parsers rather than replacing them.

### Cited Findings
- Bullhorn acquired Textkernel in June 2024, and Textkernel is now a Bullhorn brand — [TrustRadius](https://www.trustradius.com/products/textkernel-resume-parser/details); [Bullhorn UK blog](https://www.bullhorn.com/uk/blog/bullhorn-a-salesforce-summit-partner-acquires-textkernel-to-advance-ai-solutions-for-salesforce-customers/)
- Sovren is now "a Textkernel by Bullhorn company" and licenses parsing and matching components — [LinkedIn Sovren/Textkernel](https://linkedin.com/company/sovrentextkernel)
- Textkernel says it has "2,500+ HR software vendors, HR teams and job boards" as customers or partners and "100+ ATS and HR software" integrations. Customer logos include Randstad, Manpower, Adecco, Kelly, Carerix and the UK Office for National Statistics. The page names no ATS partners — [Textkernel partners page](https://textkernel.com/de/our-partners)
- Bullhorn ATS's own parser "incorporates Textkernel technology". Bullhorn for Salesforce parses with DaXtra or Textkernel depending on configuration — [Bullhorn KB parsing updates](https://kb.bullhorn.com/ats/Content/BHATS/Topics/parsingUpdates.htm); [Bullhorn KB BH4SF](https://kb.bullhorn.com/bh4sf/Content/BH4SF/LP/resumeParsing.htm)
- DaXtra sells into Bullhorn customers through the Bullhorn Marketplace ("Search Nexus", built on multilingual parsing) — [Bullhorn Marketplace DaXtra](https://www.bullhorn.com/marketplace/daxtra-capture/)
- RChilli integrates across Oracle (HCM, Taleo, PeopleSoft) and ServiceNow, and is listed on Oracle Cloud Marketplace and Salesforce AppExchange. It runs certification-based technical and sales partner programmes — [RChilli partnership](https://rchilli.com/partnership); [Onrec RChilli/Taleo](https://onrec.com/news/partnerships/rchilli-sets-a-strong-foothold-in-complete-oracle-ecosystem-with-taleo-integration)
- Affinda markets to "ATS providers, HR tech platforms, staffing agencies and enterprise recruiting teams", with hosted and self-hosted options — [Affinda ATS/recruit products](https://www.affinda.com/ats-recruit-ai-products)
- Gupy (Brazil) calls its file-reading technology "Parser". Gupy admits the conversion is imperfect, fails on two-column layouts, and recommends one-column CVs without images — [Gupy preenchimento do currículo](https://www.gupy.io/inteligencia-artificial/preenchimento-do-curriculo)
- Gupy's AI ranks CVs ("100 currículos por segundo") and says it does not eliminate candidates. 60% of hires come from its top-10 AI recommendations, and the platform recorded more than 3.5 million hires in 2025 — [Baguete, Apr 2025](https://www.baguete.com.br/noticias/gupy-ia-comanda-selecao); [Gupy IA](https://gupy.io/inteligencia-artificial)
- Sólides and InHire both use AI to suggest candidates against job criteria, and Recrutei advertises automated CV triage and matching. None names an external parser vendor — [Sólides vs InHire](https://solides.com.br/llm/solides-ou-inhire-qual-ats-usa-melhor-a-ia-na-selecao-de-candidatos-para-pmes.html); [B2B Stack Recrutei vs Sólides](https://www.b2bstack.com.br/compare/recrutei-vs-solides)
- Build-vs-buy: a parser vendor claims a custom parser costs "$150,000 or more before you process your first real candidate". This is vendor-biased — [Equip blog](https://equip.co/blog/the-hidden-cost-of-building-your-own-resume-parser/)
- An HR buyer's guide says building only makes sense for unique needs such as "non-Latin character sets". It also says English/US-trained parsers "underperform significantly on multilingual resumes" — [4Spot Consulting buyer's guide 2026](https://4spotconsulting.com/?p=45926)
- RChilli now offers an "LLM Parser" (beta) alongside its classic NLP parser, with automatic fallback. RChilli warns that it makes external OpenAI calls, which strict-compliance buyers must review — [RChilli help: LLM vs classic parser](https://help.rchilli.com/hc/en-us/articles/35983891972889-Comparison-of-RChilli-Resume-Parser-and-RChilli-LLM-Parser)
- Kombo (European unified ATS API) exposes candidate and application attachments (CV files) but documents no parsing into structured fields. Partners must parse those files themselves. For some ATSs only the CV attachment is retrievable (e.g. Welcome to the Jungle) — [Kombo ATS API](https://www.kombo.dev/use-cases/ats-api); [apis.io Kombo](https://apis.io/apis/kombo/kombo-unified-ats-api-api/)

### Inferences
- **ATS vendors (Bullhorn, Workable, Teamtailor, Greenhouse, SmartRecruiters, Gupy, Sólides):** mostly locked in to an incumbent or in-house parser. A solo seller can win them only as a secondary or niche language engine (e.g. Greek and Portuguese date handling), not as the primary parser.
- **Small and mid ATS/CRMs and new AI-recruiting startups** (many are Kombo, Merge or StackOne users that receive raw CV files): the best fit. They already handle attachments through unified APIs and need a stateless parser to turn files into JSON.
- **Recruitment agencies:** most small agencies parse inside their ATS (Bullhorn, Vincere, JobAdder, Recruit CRM). They buy a separate parser only for automation workflows, such as inbox-to-CRM via Zapier/Make/n8n. So reach them through no-code channels, not direct API sales.
- **Job boards and career services or universities:** plausible buyers for CV-to-profile prefill (Gupy's "preenchimento do currículo" feature is this use case). No public data found on their sourcing.
- **Government employment services:** the UK ONS uses Textkernel (for labour-market insights, not parsing). This segment favours established, certified vendors and long tenders. It is a poor fit for a solo seller.
- "Stores nothing / never scores" lines up with buyers' wariness of LLM parsers that send data to third parties (RChilli's own warning) and with EU AI Act high-risk concerns (see section 4).

### Gaps
- I found no public statement of which parser (if any third party) Workable, Teamtailor, Personio, Recruitee/Tellent, SmartRecruiters, Greenhouse, Vincere, JobAdder, Eploy, Occupop, Pinpoint, Manatal, Pandapé, Catho, Vagas.com or InfoJobs BR uses. Each vendor's help centre or sales team would need to be asked directly.
- I found no data on universities, career services or public employment services buying parsing in UK/BR/CY.
- I found no independent data on how many ATS vendors have switched from bought parsers to in-house LLM parsing.

## 2. ATS landscape and named parsing partners (UK/EU, Brazil, Cyprus/Greece)

### Takeaway
The only partner relationships confirmed publicly are Bullhorn with Textkernel, Sovren and DaXtra; RChilli with Oracle, ServiceNow and Salesforce; Beamery with Sovren; and the Eden AI resellers (Affinda, HireAbility, Klippa, Senseloaf, Extracta). Greek parsing is already offered by Textkernel, RChilli, Sovren (via Beamery) and Spark Hire. Greek is therefore not unique, but it is a scarce feature in a cheap, stateless API.

### Cited Findings
- Bullhorn: Textkernel (owned) plus DaXtra (Marketplace and BH4SF) — [Bullhorn KB](https://kb.bullhorn.com/bh4sf/Content/BH4SF/LP/resumeParsing.htm); [Bullhorn blog on Auto Match partners DaXtra and Textkernel](https://www.bullhorn.com/customer-blog/improving-candidate-to-job-matching-with-a-new-integration/)
- Beamery's parsing is "powered by Sovren" and includes Greek — [Beamery supported languages](https://support.beamery.com/hc/en-us/articles/11413120457105-Supported-Languages)
- Textkernel added Greek as its 17th CV-parsing language. Its developer docs list Greek, with support varying by data-centre region — [Onrec](https://onrec.com/news/news-archive/new-extract-release-including-greek-cv-parsing); [Textkernel Tx languages](https://developer.textkernel.com/tx-platform/v10/languages/)
- RChilli has added Greek; Spark Hire parses Greek — [RChilli multilingual](https://www.rchilli.com/press-and-media/multilingual-parsing-for-accurate-resume-data-extraction); [Spark Hire languages](https://recruit-support.sparkhire.com/hc/en-us/articles/40045032750235-Supported-languages)
- Workable (Greek-founded) documents Greek only as an interface and job-posting language. I found no public statement of its parsing partner or Greek CV parsing support — [Workable help](https://help.workable.com/hc/en-us/articles/115011943887-Changing-your-interface-language)
- RChilli runs a "move from Textkernel to RChilli" migration campaign, showing that competitors target Bullhorn-owned Textkernel's customers — [RChilli](https://www.rchilli.com/move-textkernel-to-rchilli)
- Kombo is listed as a partner on the Greenhouse, Tellent/Recruitee and Bullhorn integration pages. It covers Eploy, Bullhorn, Recruit CRM and Welcome to the Jungle among others — [Greenhouse partners: Kombo](https://integrations.greenhouse.com/partners/kombo); [Tellent marketplace: Kombo](https://marketplace.tellent.com/partners/kombo.md); [Recruitee: Kombo](https://www.recruitee.com/marketplace-integration/kombo); [Kombo Eploy](https://www.kombo.dev/integrations/eploy/ats)

### Inferences
- Since Bullhorn bought Textkernel, other ATS vendors may be wary of depending on a competitor's parser (Bullhorn is a direct competitor to Vincere, JobAdder and Recruit CRM). RChilli's migration campaign targets that discomfort. A neutral, stateless parser can use the same pitch.
- Brazilian ATSs appear to build in-house. Pitch them a Portuguese-specific accuracy layer, or skip them in favour of smaller BR ATSs and agencies.
- Cyprus is too small to size separately. Treat Greece plus Cyprus as one Greek-language market.

### Gaps
- Parsers used by Kenoby (merged into Gupy), Solides, Recrutei, Abler, InHire, Pandapé, Catho, Vagas.com, InfoJobs BR, kariera.gr and ergodotisi: not found.
- No Greek/Cypriot ATS adoption data found.

## 3. Volumes and market size

### Takeaway
The UK has about 31,000 recruitment enterprises by REC's count (about 17,000 on ONS/IBISWorld counts), and about 85% employ fewer than 10 people. Application volumes are surging because of AI-written applications, which raises parsing demand per vacancy. Market-size reports for resume parsing are unreliable: estimates for 2025 range from $1.1bn to $24bn.

### Cited Findings
- REC: 31,345 UK recruitment enterprises in 2025 (31,225 in 2024; 29,635 in 2023). 236,470 people employed in 2024. The sector contributed £40.6bn GVA in 2025 (1.6% of UK GVA) — [REC press release](https://www.rec.uk.com/our-view/news/press-releases/recruitment-sector-contributes-more-40-pounds-billion-year-uk-economy-despite-tough-job-market); [REC Industry Status Report 2024/25](https://www.rec.uk.com/our-view/research/recruitment-and-industry-status-report/uk-recruitment-industry-status-report-202425)
- ONS (SIC 78109): 16,745 agencies registered for VAT/PAYE in March 2026, and 84.6% (14,160) have fewer than 10 employees (via Whito, secondary) — [Whito](https://whito.co.uk/recruitment-agencies/uk-recruitment-industry/)
- IBISWorld: 17,371 UK employment placement agencies in 2025 and 17,110 in 2026 (-1.5%) — [IBISWorld](https://www.ibisworld.com/united-kingdom/number-of-businesses/employment-placement-agencies/4165)
- UK applications: ISE reports 140 applications per graduate vacancy in 2025 (+14% YoY, a record; 38 two decades earlier). Retail/FMCG had 290 per hire, and apprenticeships 113 per vacancy (+66%) — [ISE](https://ise.org.uk/knowledge/insights/552/the_application_explosion_key_insights_for_employers/); [HR Review](https://hrreview.co.uk/hr-news/recruitment/graduate-job-applications-hit-record-high-says-institute-of-student-employers/377348)
- The all-economy UK average is about 22 applications per vacancy (Totaljobs, Oct 2025, cited second-hand) — [EP Advisory briefing Jul 2026](https://ep-advisory.com/wp-content/uploads/2026/07/ep-briefing-ai-application-arms-race.pdf)
- 67% of UK hiring managers say AI-generated applications have lengthened time-to-hire (Robert Half) — [Staffing Industry Analysts](https://www.staffingindustry.com/news/global-daily-news/ai-generated-cvs-flood-employers-and-slow-hiring-in-the-uk). LinkedIn applications are up about 45% YoY, at up to 11,000 per minute (Hays) — [Hays](https://www.hays.co.uk/market-insights/article/ai-hiring-challenges-public-sector)
- Brazil: Gupy recorded more than 3.5M hires in 2025 — [Baguete](https://www.baguete.com.br/noticias/gupy-ia-comanda-selecao). A NeoFeed headline describes Brazilian recruitment and selection as "um mercado de R$ 2 bilhões" (date and methodology not verified) — [NeoFeed](https://neofeed.com.br/startups/flash-entra-em-recrutamento-e-selecao-e-busca-uma-vaga-em-um-mercado-de-r-2-bilhoes/)
- Brazil HR tech ecosystem: Distrito counted 373 HR startups in 2020 (28.2% in recruitment and selection) and 356 in 2021 (116 in hiring) — [Forbes Brasil 2020](https://forbes.com.br/forbes-insider/2020/06/exclusivo-estudo-mapeia-rh-techs-do-brasil-e-aponta-enorme-potencial-de-crescimento/); [Distrito](https://distrito.me/blog/hrtech/). Distrito's "AI for HR 2025" report found recruitment and selection is the top HR process with AI solutions (26.9%) — [Distrito](https://www.distrito.me/blog/ia-para-rh-panorama-aplicacoes-e-tendencias-para-o-setor). Brazilian HR techs raised R$590m in 2024 — [IT Forum](https://itforum.com.br/?p=9610370)
- Market size, global resume parsing software, 2025: Reportprime $1.14bn (7% CAGR to $1.83bn by 2032); Global Growth Insights $3.3bn; The Business Research Company $23.54bn; The Insight Partners $23.94bn. The figures conflict too much to rely on — [Reportprime](https://www.reportprime.com/resume-parsing-software-r14756.md); [GII/TBRC](https://www.giiresearch.com/report/tbrc1983041-resume-parsing-software-global-market-report.html?); [Global Growth Insights](https://www.globalgrowthinsights.com/market-reports/resume-parsing-software-market-123855); [Insight Partners](https://www.theinsightpartners.com/reports/resume-parsing-software-market/)
- Europe ATS market: "Rest of Europe" ATS is $125.1m in 2025 at 6.3% CAGR, excluding the UK (MarketsandMarkets). Technavio expects Europe ATS to grow by $202.8m between 2024 and 2029 at 5.1% CAGR — [MarketsandMarkets](https://www.marketsandmarkets.com/Market-Reports/geography/applicant-tracking-system-market/Rest-Of-Europe); [Technavio](https://www.technavio.com/report/applicant-tracking-systems-market-size-in-europe-industry-analysis)
- Scale benchmark: Textkernel says it parses "2 billion+ resumes and job postings yearly" (vendor claim) — [Textkernel resume parser](https://textkernel.com/resume-parser)

### Inferences
- Rough sizing (my estimate, not sourced): a 1–9-person UK agency running a few dozen live roles at 20–100+ applications each could see roughly 500–5,000 CVs/month. Many of those are already parsed by its ATS, so the incremental volume for a third-party API is lower.
- Willingness to pay is anchored low. Affinda's self-serve rate is $0.10/CV, Senseloaf on Eden AI is about $0.045/file, and Apify actors sell at $5–$100 per 1,000 (see section 4). A solo seller likely needs about $0.01–$0.05/CV at volume, or a flat monthly tier, to compete. Margin then depends on low-cost inference.
- The AI-application surge (more CVs per role) raises parsing volume per buyer, but it also pushes buyers toward bundled screening and scoring, which this seller deliberately excludes.

### Gaps
- No UK-only or Brazil-only recruitment-software market size from a credible source. Statista and Grand View figures were not retrieved (paywalled or not surfaced).
- No published figure for "typical CVs/month" for a small agency or ATS.
- Total job applications per year in UK, Brazil or Cyprus: not found.
- No Cyprus data.

## 4. Channels/marketplaces and buying criteria

### Takeaway
The channels open to a solo developer are Apify Store, Eden AI (which already resells 5 parsers, though its onboarding process for new providers isn't public), Zapier/Make/n8n apps, ATS third-party listings (Workable's third-party track has a low entry bar, and Teamtailor's marketplace is webhook-based with self-serve partner creation) and MCP servers. Bullhorn Marketplace, Workable native integrations (minimum 15 mutual customers) and enterprise ATS partnerships need traction and certifications. Buyers judge parsers on accuracy across their own CV set, languages, deployment and data residency, GDPR posture, ISO 27001/SOC 2, price per document and skills taxonomy. EU AI Act high-risk obligations for CV filtering and evaluation are now expected from about Dec 2027, which makes "parse only, never score" a meaningful compliance position.

### Cited Findings
**Channels**
- Eden AI offers resume parsing from 5 providers under one API key. Confirmed: Affinda, HireAbility, Klippa, Senseloaf (from $0.045/file) and Extracta. Its "top 10" article also lists Sovren. No public application process for new providers was found — [Eden AI Senseloaf](https://www.edenai.co/expert-models/senseloaf-resume-parser); [Eden AI HireAbility](https://edenai.co/post/hireability-resume-parser-engine-is-available-on-eden-ai); [Eden AI Affinda](https://edenai.co/post/affinda-resume-invoice-parsers-engines-are-available-on-eden-ai); [Eden AI Extracta](https://www.edenai.co/expert-models/extracta-resume-parser)
- Apify Store already lists many resume-parser actors, priced from $5 to $100 per 1,000 CVs: vivid_astronaut and keith-apis from $5/1k; panix $10/1k; ntriqpro $52–$100/1k; hirelayer $80/1k (no charge if unparseable); gochujang $0.02/CV plus pass-through Claude tokens — [Apify vivid_astronaut](https://apify.com/vivid_astronaut/resume-parser); [Apify hirelayer](https://apify.com/hirelayer/resume-parser.md); [Apify gochujang](https://apify.com/gochujang/resume-parser.md); [Apify ntriqpro](https://apify.com/ntriqpro/resume-parser.md); [Apify panix](https://apify.com/panix/resume-cv-json-parser)
- Workable partner programme: native integrations need at least 15 mutual customers and use the Partner API. The third-party track has lower entry requirements (unified API, iPaaS, Zapier or Public API), and the partner owns support. Rate limits are 50 req/10s for native and 10 req/10s for third-party — [Workable technology partners](https://workable.com/partnership-program/technology-partners); [Workable partner FAQ](https://partnerhelp.workable.com/hc/en-us/articles/14651335564183-General-FAQs); [Workable developers](https://developers.workable.com)
- Teamtailor Marketplace: partners self-create through the Integration's Hub (name, category, logo, webhook activation config). Integrations are webhook-driven, tested in a sandbox, and the Partner API shows which companies have activated them — [Teamtailor Integration's Hub](https://support.teamtailor.com/en/articles/5477200-integration-s-hub); [This is Marketplace](https://support.teamtailor.com/en/articles/2861357-this-is-marketplace); [StackOne Teamtailor Partner API](https://docs.stackone.com/integration-guides/ats/teamtailor-partner-api)
- Bullhorn Marketplace hosts parsing and search partners such as DaXtra — [Bullhorn Marketplace](https://www.bullhorn.com/marketplace/daxtra-capture/)
- Kombo (EU-based, with an EU API host api.kombo.dev and a US host) is a partner of Greenhouse, Tellent/Recruitee and others. It gives integrators CV files but no parsing — [Kombo](https://www.kombo.dev/use-cases/ats-api); [apis.io Kombo spec](https://apis.io/apis/kombo/kombo-unified-ats-api-api/). A third-party comparison calls Kombo the deepest European ATS coverage among unified APIs (Merge, StackOne, Unified.to are alternatives) — [Unified.to blog](https://unified.to/blog/best_unified_api_for_ats_integrations_in_2026.md)
- RChilli is distributed through Oracle Cloud Marketplace and Salesforce AppExchange — [RChilli partnership](https://rchilli.com/partnership)

**Pricing benchmarks (willingness to pay)**
- Affinda: US$0.10/document self-serve, 1,000 free documents in the first 14 days. Annual plans and self-hosted deployments are priced by volume — [Affinda pricing](https://www.affinda.com/resume-parser/pricing/). Older Affinda tiers: 6,000 parses/yr for $800, 13,200 for $1,200 — [Affinda recruitment pricing](https://affinda.com/recruitment-ai-pricing). A secondary site (checked 7 Oct 2026) lists $3,600 per 66k docs and $6,000 per 132k, up to $48,000 per 5M (not verified) — [macmyths](https://macmyths.com/apps/affinda-resume-parser/)
- Textkernel: a listed plan starts at $99/month (snippet from its pricing page, not independently verified) — [Textkernel pricing](https://textkernel.com/pricing)

**Buying criteria**
- Buyers are advised to test parsers on their own CV set because independent benchmarks are scarce. Multilingual and non-linear CVs are a known weakness of US-trained parsers — [4Spot buyer's guide](https://4spotconsulting.com/?p=45926); [Affinda: picking a CV reader for HR SaaS](https://www.affinda.com/blog/cv-reader)
- Data handling: RChilli flags that its LLM parser calls OpenAI, which strict-compliance buyers must review. Affinda offers self-hosted deployment, and Textkernel's language support varies by data-centre region. Residency and deployment options are therefore real selection criteria — [RChilli help](https://help.rchilli.com/hc/en-us/articles/35983891972889-Comparison-of-RChilli-Resume-Parser-and-RChilli-LLM-Parser); [Affinda](https://www.affinda.com/ats-recruit-ai-products); [Textkernel languages](https://developer.textkernel.com/tx-platform/v10/languages/)
- Field depth: RChilli advertises 140+ data fields — [SourceForge RChilli](https://sourceforge.net/software/product/Rchilli/)
- EU AI Act: Annex III point 4 classes AI used to "analyse and filter job applications, and to evaluate candidates" as high-risk. Those obligations were originally due 2 Aug 2026. The Digital Omnibus moves them to 2 Dec 2027 (political agreement May 2026). DLA Piper (30 Jun 2026) noted the original date would apply if the Omnibus was not adopted before 2 Aug 2026. FPF describes it as adopted. Confirm in the Official Journal — [DLA Piper](https://knowledge.dlapiper.com/dlapiperknowledge/globalemploymentlatestdevelopments/2026/The-Digital-AI-Omnibus-Proposed-deferral-of-high-risk-AI-obligations-under-the-AI-Act); [FPF](https://fpf.org/blog/the-ai-act-implementation-timeline-what-changes-under-the-ai-omnibus); [Morgan Lewis Jun 2026](https://www.morganlewis.com/ru/pubs/2026/06/changes-to-eu-ai-act-deadlines-what-it-means-for-employers-and-hr-technology-providers); [ActuIA](https://www.actuia.com/en/news/hr-tools-and-artificial-intelligence-europe-delays-high-risk-obligations-to-december-2027/?app=true)
- Gupy publicly says its AI does not use photos, gender or age. This shows that anti-bias and anonymisation claims are part of how Brazilian buyers market AI — [Gupy IA](https://gupy.io/inteligencia-artificial)

### Inferences
- Apify is crowded, and cheap LLM-wrapper parsers already sell at $5–$20 per 1,000. Price alone won't differentiate. The differentiators should be the multilingual date and locale accuracy (PT/EL), zero retention and anonymisation, published accuracy on a PT/EL/EN test set, and EU hosting.
- Pure extraction that never ranks or filters plausibly sits outside the Annex III "filter/evaluate" use. That reduces the compliance burden for integrators who use the API as a component. This is a legal interpretation to confirm with counsel, not a sourced finding.
- Suggested order for distribution: (1) Apify plus RapidAPI-style listings and an MCP server, for discovery by agent builders; (2) Zapier/Make/n8n apps, for agency automation; (3) Teamtailor Marketplace and the Workable third-party track (low entry bars); (4) direct sales to small ATSs that use Kombo, Merge or StackOne and receive raw CVs; (5) asking Eden AI about provider onboarding; (6) Bullhorn Marketplace only after traction, since Bullhorn owns a competing parser.
- Enterprise criteria (ISO 27001, SOC 2, SLA, DPA, ESCO/O*NET skills taxonomy) shut a solo seller out of enterprise and government deals. Offering a GDPR DPA, EU-only processing, a published sub-processor list and optional ESCO skill codes would cover most small and mid-market buyers.

### Gaps
- Eden AI's provider-onboarding criteria are not public (contact needed).
- RapidAPI resume-parser listings and prices were not retrieved.
- Zapier, Make and n8n resume-parser app counts and pricing were not retrieved.
- Merge.dev's attachment and parsing capabilities were not checked.
- Bullhorn Marketplace partner fees and requirements were not found.
- Which buyers actually require ESCO vs O*NET taxonomy: no direct evidence found.
- Textkernel's and RChilli's current per-CV list prices: not verified.
- Whether the AI Omnibus has been formally adopted: sources conflict.
