# Recruitment-technology trends 2025-2026 affecting demand for a CV parsing API

Scope: trends that change what buyers want from CV parsing, and where new paid features could come from. Seller context: solo developer, LLM-based CV-to-JSON API, stores nothing, anonymise option, no scoring; markets UK, Cyprus, Brazil, EU. Research date: Dec 2026. Figures are dated where the source gives a date. Many sources are vendor marketing; this is flagged where it applies.

## 1. LLM commoditisation of parsing: are ATS vendors swapping legacy parsers for GPT/Claude/Gemini?

### Takeaway
The incumbents did not get replaced. They took in LLMs: Textkernel and RChilli now sell "LLM parsers" built on OpenAI models, with the legacy parser kept as a fallback. Academic benchmarks (2025) show LLM extraction clearly beats rule-based and older NLP parsers on real-world CVs. Small fine-tuned models now match frontier models, so plain field extraction is becoming a commodity. A seller has to compete on something other than "we use an LLM".

### Cited Findings
- Textkernel launched an "LLM Parser", which it markets as first to market. It was powered by GPT-3.5, sold through its Sovren brand, and pairs Textkernel's own parser with ChatGPT. Textkernel says it integrates with 100+ ATS/HR systems. — [Textkernel newsroom](https://www.textkernel.com/newsroom/textkernel-introduces-llm-parser); [Textkernel](https://www.textkernel.com)
- RChilli's LLM Parser combines its parsing platform with ChatGPT. Its help-centre comparison lists the LLM parser as **beta**. If the LLM fails or times out, RChilli falls back automatically to the traditional parser. RChilli calls the traditional parser "highly scalable for bulk parsing and ATS integration". — [RChilli help: Comparison of Resume Parser vs LLM Parser](https://help.rchilli.com/hc/en-us/articles/35983891972889-Comparison-of-RChilli-Resume-Parser-and-RChilli-LLM-Parser); [RChilli LLM parser](https://rchilli.com/solutions/llm-parser)
- RChilli warns that its LLM Parser makes external calls to OpenAI APIs. It tells customers with strict data compliance policies to review this, and recommends the standard parser for highly sensitive data. — [RChilli help](https://help.rchilli.com/hc/en-us/articles/35983891972889-Comparison-of-RChilli-Resume-Parser-and-RChilli-LLM-Parser)
- Alibaba layout-aware study (arXiv 2510.09722, Oct 2025):
  - On a synthetic CV set, the non-LLM parser "Bello" scored 0.852 accuracy, Claude-4 with OCR+LLM scored 0.977, and the PaddleNLP baseline scored 0.433.
  - On **real-world** CVs, Bello fell to 0.469 and Claude-4 reached 0.731.
  - The authors' fine-tuned **0.6B Qwen3** model reportedly beat Claude-4.
  - The authors say rule-based systems fail to generalise across layouts and writing styles.
  - [arXiv 2510.09722](https://arxiv.org/abs/2510.09722)
- ResumeBench (Ling et al., EMNLP 2025):
  - 2,500 synthetic CVs, 50 templates, 30 career fields, 5 languages; 24 LLMs evaluated.
  - Even GPT-4o struggles with hybrid and multilingual layouts.
  - JSON mode improves schema adherence.
  - [ACL Anthology 2025.emnlp-main.1626](https://aclanthology.org/2025.emnlp-main.1626)
- Careerflow "ResumeBench" (vendor-hosted; 300 real CVs, 18 systems):
  - LlamaParse: 87.16 F1, about $54 per 1K pages, about 70 s.
  - Reducto: 85.55 F1, about $40 per 1K pages, about 65 s.
  - No traditional-parser baseline is reported.
  - [Careerflow ResumeBench](https://www.careerflow.ai/human-data/resumebench)
- Community MCP projects already exist that "lint a CV against 5 real ATS parsers". This suggests legacy ATS parsers are still in production and still mis-parse CVs. — [dev.to](https://dev.to/goofypluto999/i-built-an-open-source-mcp-server-that-lints-a-cv-against-5-real-ats-parsers-pjb)

### Inferences
- LLM-based extraction is now table stakes, not a differentiator. A fine-tuned sub-1B model matches frontier models, so any ATS or HR-tech team can build a "good enough" parser in-house. The likely buyer is a small or mid-sized ATS, job board or agency that does not want to own the prompt, eval and model-update cycle.
- The incumbents' weakness is data residency. RChilli itself warns that its LLM parser sends data to OpenAI. A "stores nothing, EU-hosted or zero-retention model" position answers a concern the incumbents admit to. That is a sellable point in the EU, UK and Brazil (LGPD).
- Real-world multilingual and hybrid layouts are where models still fail (ResumeBench). That means PT-BR, Greek (Cyprus) and two-column designer CVs. Publishing a small public benchmark on those languages would be a credible marketing asset.

### Gaps
- No independent, dated data on how many ATS vendors have actually swapped out Textkernel/RChilli/Daxtra. The evidence is vendor product pages only.
- No public per-parse price comparison between legacy parsers (often quote-based) and raw LLM token costs. The Careerflow per-page costs are for generic document parsers, not CV-specific APIs.
- RChilli's "beta" label may be out of date. The page is undated.

## 2. Application volume, AI-written CVs, auto-apply bots, fraud and identity

### Takeaway
Application volume per role has roughly doubled since 2021-22, while job openings are flat or falling. Nearly half of job seekers use AI to write CVs. Recruiters now worry about fake candidates more than about any shortage of CVs. Gartner projects that 1 in 4 candidate profiles will be fake by 2028. Identity verification is being built into ATSs (Greenhouse + CLEAR). The pain has moved from "extract fields" to "triage, de-duplicate, and decide what is real".

### Cited Findings
- Volume figures:
  - Greenhouse: applications per open role rose 111% since 2022, from 116 to 244.
  - Ashby: about 291 applications per hire, against about 100 in early 2021.
  - LinkedIn: 11,000 applications per minute, up 45% year on year.
  - Graduate roles (AMS): 47 applications per position in 2022, 94 by 2025.
  - Joveo 2026 benchmarks: applicant volume up to 9x in some occupations.
  - These are secondary compilations, and the per-hire and per-posting figures measure different things. — [search summary sources: Axios Aug 2026](https://www.axios.com/2026/08/21/job-seekers-ai-hiring-ghost-jobs-trust); [eWeek](https://www.eweek.com/de/news/ai-job-applications-linkedin/); [ISE UK](https://ise.org.uk/knowledge/insights/572/how_to_ride_the_tidal_wave_of_applications); [Joveo](https://www.joveo.com/?p=10012)
- LinkedIn CEO Dan Shapero (Sep 2026): job seekers are sending about 30% more applications than before the pandemic, which makes it harder to know who can actually do the job. — [Fortune, 30 Sep 2026](https://fortune.com/2026/09/30/linkedin-ceo-dan-shapero-says-job-seekers-sending-out-30-more-applications-pre-pandemic-harder-know-who-can-do-job/)
- Workday Global Workforce Report (Oct 2026):
  - Volume and time to fill:
    - Applications per offer reached 69, up 19% year on year.
    - Tech and media: up 40% year on year. Financial services: up 27%.
    - Job openings fell about 4% year on year (about 83 a month in Mar 2025, about 79 in Jul 2026).
    - Median time to fill is unchanged at 60 days.
  - Candidate AI use:
    - 84% of job seekers have used AI in their search; 47% use it to write or adapt CVs and cover letters.
    - Among AI-using seekers, 42% say AI increased the number of jobs they applied for.
    - In tech, 93% of external applicants use AI.
  - Hiring managers: 34% say roles go unfilled because too few candidates have the required skills.
  - [Workday, 27 Oct 2026](https://www.workday.com/en-us/perspectives/hr/2026/10/ai-hiring-match-problem.html)
- Clutch survey: 86% of AI-using job seekers say AI lets them submit more applications per week. Fast Company reports that recruiters handle about 3x the applications per job compared with a few years ago. — [Clutch](https://clutch.co/resources/state-ai-hiring); [Fast Company](https://fastcompany.com/91547078/how-ai-keeps-both-jobseekers-and-employers-from-filling-roles)
- Gartner (press release 31 Jul 2025):
  - By 2028, 1 in 4 candidate profiles worldwide will be fake.
  - In its 4Q24 survey of 3,290 candidates, 39% used AI during applications.
  - Only 26% of applicants trust AI to evaluate them fairly.
  - Gartner warns that candidate fraud is a cybersecurity risk, not just a bad-hire risk.
  - [Gartner](https://www.gartner.com/en/newsroom/press-releases/2025-07-31-gartner-survey-shows-just-26-percent-of-job-applicants-trust-ai-will-fairly-evaluate-them); [Personnel Today](https://www.personneltoday.com/hr/by-2028-one-in-four-candidate-profiles-will-be-fake)
- Gartner 2Q25 survey of about 3,000 job seekers: 6% admitted interview fraud, meaning they posed as someone else or had someone else interview for them. In a Gartner 2024 survey, only 7% of recruiting leaders used identity-document validation software. — [Personnel Today](https://www.personneltoday.com/hr/by-2028-one-in-four-candidate-profiles-will-be-fake); [Greenhouse guidance (citing Gartner)](https://www.greenhouse.com/guidance/mitigate-rising-candidate-fraud-through-identity-verification)
- Greenhouse 2026 "Future of Hiring" report (about 1,350 recruiters and hiring managers in the US, UK, Ireland, Germany and Australia):
  - 90% of US employers believe they may have rejected real candidates because applications looked fake or AI-generated.
  - 33% cite AI-polished CVs as a problem.
  - 28% cite **hidden text in CVs aimed at AI screeners** (prompt injection or white-text keyword stuffing).
  - Greenhouse's 2025 report: 28% of candidates admit using AI to generate fake work samples.
  - [HR Dive](https://www.hrdive.com/news/job-candidates-ai-usage-is-obscuring-their-viability-report-finds/875232/)
- Greenhouse launched "Real Talent with CLEAR" in 2025. Candidates verify identity with a selfie in MyGreenhouse, and checks can run before video interviews and contract signature. — [Greenhouse blog](https://www.greenhouse.com/blog/introducing-greenhouse-real-talent); [CLEAR](https://identity.clearme.com/post/how-greenhouse-is-using-clear1-to-verify-identities)
- Tech CEOs report fake applicants flooding remote roles. — [NBC News](https://www.nbcnews.com/tech/security/fake-job-seekers-are-flooding-us-companies-are-hiring-remote-positions-rcna200199)

### Inferences
Paid features that follow directly from these pain points, and that still fit the "no scoring" stance:
- **Hidden-text / prompt-injection detection.** Flag white text, tiny fonts, off-page text and instruction-like strings such as "ignore previous instructions", and return them as a `integrity_flags` field. 28% of recruiters name this as a problem. A parser sees the raw document layer, so it is well placed to catch it. Defending its own LLM against injection is also a necessary security measure for the seller.
- **Duplicate and near-duplicate detection.** Return deterministic fingerprints (hashes of normalised email, phone, name+DOB and an employment-history signature) so the buyer can de-duplicate across job boards and agencies without the API storing anything.
- **Consistency checks.** Overlapping date ranges, impossible tenures, and company names that cannot be resolved. These are factual signals, not a score.
- **Identity pre-checks.** Do not build ID verification. Return verifiable handles (LinkedIn/GitHub URLs, email domain, phone country) to pass on to Persona or CLEAR-type vendors.
- **AI-generated-text detection:** caution. Detectors are unreliable, and Greenhouse's "rejected real candidates" stat shows the cost of false positives. Better to present it as a weak "AI-polish" indicator or not offer it at all.
- **Throughput pricing.** Volume is up 2x or more per role while openings are flat. Customers will pay per CV at high volume, so cheap, fast, batch/async endpoints become more important than peak accuracy.

### Gaps
- No primary data found on auto-apply tools (LazyApply, AIApply etc.) user numbers or share of applications.
- No UK/EU-specific application-per-job figure for 2026 beyond the ISE graduate figure. No Brazil or Cyprus figures found.
- No reliable accuracy data on AI-text detectors applied to CVs.

## 3. Skills-based hiring and skills taxonomies (ESCO, O*NET, Lightcast, Europass/EDC, UK SSC)

### Takeaway
Employer surveys show skills-based hiring as near universal, but the effect on actual hires is disputed. The public taxonomy infrastructure has matured:
- ESCO v1.2 (May 2024) and v1.2.1, with an API.
- UK Standard Skills Classification (Nov 2025), which reuses ESCO skills.
- EU Europass/EDC, with a proposed skills-portability regulation (2026).

That makes "map extracted skills to ESCO/UK SSC/O*NET IDs" a credible add-on. Multilingual ESCO labels suit PT, EL and EN.

### Cited Findings
- TestGorilla State of Skills-Based Hiring 2025 (1,084 UK/US hiring decision-makers):
  - 85% of employers use skills-based hiring, against 81% the year before and 73% in 2023.
  - 53% have dropped degree requirements.
  - This is a vendor survey from a company that sells skills tests.
  - [TestGorilla](https://www.testgorilla.com/skills-based-hiring/state-of-skills-based-hiring-2025/); [UNLEASH, 16 Jun 2025](https://www.unleash.ai/talent-acquisition/employers-are-struggling-to-source-talent-and-dropping-degree-requirements-finds-testgorilla/)
- Counter-evidence: Harvard/Burning Glass research, cited second-hand, found that fewer than 1 in 700 hires were affected by dropped degree requirements. Verify against the original paper before using. — [Interview Guys roundup](https://blog.theinterviewguys.com/?p=8547)
- LinkedIn Economic Graph published skills-based hiring research notes (March 2025 update, data to Jan 2025) and a "Skills Signal Report 2025". The figures were not extracted here. — [LinkedIn skills-based hiring Mar 2025](https://economicgraph.linkedin.com/content/dam/me/economicgraph/en-us/PDF/skills-based-hiring-march-2025.pdf); [Skills Signal Report 2025](https://economicgraph.linkedin.com/content/dam/me/business/en-us/talent-solutions/resources/pdfs/the-skills-signal-report-2025.pdf)
- ESCO v1.2:
  - Presented on 21 May 2024. It focuses on the green/digital transition and emerging tech, and adds 35 occupations, 42 skills and 196 knowledge concepts. More than 12,000 concepts were updated, using AI-assisted extraction from job ads.
  - Size: 3,039 occupations and 13,939 skills/competences/knowledge concepts (the launch deck figure).
  - API: the web-service API selects the version with `selectedVersion`. The default was historically v1.0.9, and v1.2 is available. A downloadable Local API also exists.
  - v1.2.1 is a quality/translation fix with no content additions and comes with a delta file.
  - [ESCO v1.2 launch deck](https://esco.ec.europa.eu/system/files/2024-05/V1.2%20Launch%20-%20ESCO%20SEC%20combined%20-%20final%20clean.pdf); [ESCO web-service API](https://esco.ec.europa.eu/en/use-esco/use-esco-services-api/esco-web-service-api)
- UK Standard Skills Classification (SSC):
  - Developed by Skills England with the Warwick Institute for Employment Research.
  - Launched in November 2025 with the "UK Skills Explorer". An updated first full version followed in July 2026.
  - ESCO Level-4 skills are among its input libraries.
  - Management moved to DWP when Skills England moved from DfE to DWP.
  - [Skills England blog, 27 Nov 2025](https://skillsengland.blog.gov.uk/2025/11/27/introducing-the-uk-standard-skills-classification-a-new-way-to-explore-skills-and-occupations-by-frank-bowley/); [Skills England blog, 6 Jul 2026](https://skillsengland.blog.gov.uk/2026/07/06/updating-the-uk-standard-skills-classification-a-simpler-shared-system-for-describing-skills-needs-by-frank-bowley/); [SSC Development Report](https://assets.publishing.service.gov.uk/media/69f07a6608ecdb5c6f34b04f/UK_Standard_Skills_Classification_-_Development_Report.pdf)
- Skills England Annual Skills Report 2026 published. — [gov.uk](https://www.gov.uk/government/publications/skills-england-annual-skills-report-and-sectoral-skills-needs-assessments-2026/skills-england-annual-skills-report-2026)
- EU: European Digital Credentials for Learning (EDC) are promoted under Europass, including guidance on how employers can use EDCs in hiring. A 2026 Council document proposes a regulation on skills portability. It builds on the Europass Decision (EU) 2018/646 and requires the common semantic model "European Learning Model" for digital qualification attestations. — [Europass EDC for employers](https://europass.europa.eu/ro/node?page=66); [Council ST-13243-2026](https://data.consilium.europa.eu/doc/document/ST-13243-2026-INIT/en/pdf)
- Hiring managers say skills shortage is the top reason roles go unfilled (34%, Workday Oct 2026). — [Workday](https://www.workday.com/en-us/perspectives/hr/2026/10/ai-hiring-match-problem.html)

### Inferences
- **Skills normalisation as a paid tier.** Return each extracted skill with an ESCO URI (multilingual labels, free API or local copy), plus optional UK SSC and O*NET codes. ESCO's local API and downloadable data mean this can run without third-party calls, which keeps the "stores nothing" promise. Lightcast Open Skills is an alternative, but check its licence before reusing it commercially.
- **ESCO occupation mapping of job titles** (ISCO-08 codes) is valuable for EU public employment services and job boards, and for statistics.
- **EDC/Europass ingestion.** Parse Europass XML/JSON-LD CVs and verify EDC credential signatures. This is a niche but defensible EU feature. If the skills-portability regulation passes, verifiable credentials become a "proof" signal that answers the fraud problem from section 2.
- Skills-based hiring claims are inflated. Market skills mapping as "searchability/matching input", not as a hiring-outcome promise.

### Gaps
- O*NET and Lightcast Open Skills current versions, API terms and licences were not checked in this pass.
- No adoption data for EDC (number of credentials issued or verified by employers).
- Cyprus and Brazil skills-taxonomy usage not researched. Brazil uses CBO (Classificação Brasileira de Ocupações), which was not verified here.

## 4. AI agents in recruiting and how they consume parsing (MCP)

### Takeaway
Agentic recruiting is now mainstream and well funded:
- LinkedIn Hiring Assistant went global in English in September 2025.
- Mercor raised at a $10B valuation in October 2025.
- ATS vendors (Ashby, and reportedly Greenhouse, Workable, Zoho Recruit and Manatal) expose MCP servers.

Agents consume CVs as tool calls. A parsing API that is also an MCP server with clean JSON schemas fits that workflow directly. Few dedicated parsing MCP servers exist yet.

### Cited Findings
- LinkedIn Hiring Assistant:
  - Announced in October 2024; globally available in English by the end of September 2025.
  - LinkedIn-reported results: more than 500 charter customers and 8,000 users; users save more than 4 hours per role and review 62% fewer profiles. These figures are not independently verified.
  - Integrates with ATSs to assess candidates who applied on or off LinkedIn. Voice screening is in testing.
  - [LinkedIn News](https://news.linkedin.com/2025/hiring-assistant-globally-available); [HR Brew, 3 Sep 2025](https://www.hr-brew.com/stories/2025/09/03/linkedin-s-first-agent-hiring-assistant-expands-availability-globally-after-first-year); [TechCrunch, Oct 2024](https://techcrunch.com/2024/10/29/linkedin-launches-its-first-ai-agent-to-take-on-the-role-of-job-recruiters)
- Mercor funding:
  - $100M Series B at a $2B valuation in February 2025.
  - $350M Series C at a $10B valuation on 27 October 2025.
  - Its business has shifted toward supplying domain experts to AI labs.
  - [TechCrunch Feb 2025](https://techcrunch.com/2025/02/20/mercor-an-ai-recruiting-startup-founded-by-21-year-olds-raises-100m-at-2b-valuation); [TechCrunch Oct 2025](https://techcrunch.com/2025/10/27/mercor-quintuples-valuation-to-10b-with-350m-series-c/)
- Ashby runs an MCP server, in open beta on all plans. It gives Claude/ChatGPT-type clients access to Ashby data under existing user permissions. — [Ashby product update](https://www.ashbyhq.com/product-updates/mcp)
- Greenhouse publishes material on Greenhouse MCP. A secondary article (Aug 2026) says five ATS vendors run official MCP servers: Zoho Recruit, Workable, Greenhouse, Ashby and Manatal. Not verified against each vendor. — [Greenhouse UK blog](https://www.greenhouse.com/uk/blog/ai-tools-for-recruiting-greenhouse-mcp); [HireVire](https://hirevire.com/articles/greenhouse-mcp)
- Community and commercial MCP tools:
  - open-greenhouse-mcp v0.3.0 has 175 tools.
  - HireLayer MCP offers resume parsing, matching and ranking, hosted or via npx.
  - Airbyte's agent connector reads CVs from Greenhouse/Ashby for a screening agent.
  - [PyPI open-greenhouse-mcp](https://pypi.org/project/open-greenhouse-mcp/0.3.0/); [HireLayer MCP](https://mcpservers.org/servers/hirelayer/hirelayer-mcp); [Airbyte](https://airbyte.com/use-case/candidate-screening-agent)

### Inferences
- Ship an **MCP server** (remote HTTP plus a local stdio option) exposing `parse_cv`, `anonymise_cv`, `parse_job` and `normalise_skills`. Agent builders using Claude, ChatGPT or Gemini pick tools by schema clarity, so a well-documented JSON schema is itself the product.
- Frontier agents can read a PDF themselves, so why call a parser? Reasons that hold up:
  - deterministic schema and stable IDs;
  - lower cost per CV than sending a whole PDF to a frontier model;
  - anonymisation and PII redaction before the CV reaches the agent's context, which limits data exposure (a GDPR data-minimisation argument);
  - injection sanitisation (section 2).
- "No scoring" is an advantage for agent builders under the EU AI Act (section 5). The parser stays a data-preparation tool, and the agent vendor carries the high-risk obligations.

### Gaps
- Paradox, HireVue and Juicebox funding and parsing details were not retrieved in this pass. No Juicebox funding figures were found.
- No data on how agent products actually ingest CVs, whether by in-house LLM parsing or third-party APIs.

## 5. Blind/anonymised recruitment, photo/age norms, and regulation (UK, EU, Germany, Brazil)

### Takeaway
The evidence on anonymised CVs is mixed. Name-blind procedures raise callbacks for some groups (DE, NL, SE studies), but France's randomised trial backfired and the policy was dropped in 2015. Germany legally allows photo-free CVs, yet most employers still expect a photo. Brazilian CVs routinely carry photo, marital status and CPF, which LGPD commentary treats as unnecessary or sensitive. The stronger commercial driver is compliance and data minimisation (GDPR/LGPD/EU AI Act), with fairness as a secondary argument. The EU AI Act high-risk deadline for recruitment AI was pushed to 2 Dec 2027.

### Cited Findings
- France: anonymous CVs were mandated in 2006 but never enforced. In the 2009 voluntary experiment (Behaghel, Crépon, Le Barbanchon), anonymisation *reduced* minority interview and hire rates in participating firms, because those firms already favoured minorities on standard CVs. The government abandoned the policy in 2015. Women did benefit from higher callbacks. — [J-PAL](https://povertyactionlab.org/node/1595); [IZA World of Labor](https://wol.iza.org/articles/anonymous-job-applications-and-hiring-discrimination/v2/long)
- Evidence from Germany, Sweden, the Netherlands and the US suggests name-blind procedures can raise callbacks for disadvantaged groups. They may also just postpone discrimination to later stages, and the name is not the only signal: other CV details also need anonymising. — [McQuaid, Univ. of Stirling](https://www.storre.stir.ac.uk/retrieve/c87ec018-c332-4586-b7ef-e83ff161e22c/McQuaid-Conversation-Dec15.pdf); [IZA WoL](https://wol.iza.org/articles/anonymous-job-applications-and-hiring-discrimination/v2/long)
- Germany:
  - A Turkish-sounding name cut callback chances by about 14% (IZA study).
  - Under the AGG (2006), a photo is optional, and employers may not require one or reject an application solely for lacking one.
  - In a Staufenbiel survey of 297 companies, 82% said an application is incomplete without a photo. Another study found 19% disregard applications with no photo.
  - Anonymised applications "have not gained a foothold" in Germany.
  - [LTO](https://www.lto.de/recht/hintergruende/h/arbeitsrechtliche-gleichbehandlung-die-anonymisierte-bewerbung-als-wille-und-vorstellung/print.html); [business-on.de](https://www.business-on.de/lebenslauf-ohne-foto.html); [tageskarte.io](https://www.tageskarte.io/zahlen/detail/anonymisierte-bewerbungen-haben-schweren-stand-in-deutschland.html); [IAB Kurzbericht 23/2025](https://doku.iab.de/kurzber/2025/kb2025-23.pdf)
- UK: the civil service and many large employers adopted name-blind application forms. No UK evaluation was found. — [McQuaid](https://www.storre.stir.ac.uk/retrieve/c87ec018-c332-4586-b7ef-e83ff161e22c/McQuaid-Conversation-Dec15.pdf)
- Brazil (legal commentary, not case law):
  - Some commentators treat the CV photo as sensitive data under LGPD, since it can reveal racial origin or count as biometric data. Others note there is no express ban.
  - A bill in the Câmara would ban requiring photos; its status was not confirmed.
  - Marital status should not be requested, and CLT art. 373-A bars discrimination on that basis.
  - Requiring CPF/RG for CV registration is generally considered not permitted by LGPD.
  - LGPD art. 11 restricts processing of sensitive data and applies at the pre-contract stage.
  - [Jus.com.br](https://jus.com.br/artigos/105353/o-recrutador-pode-exigir-curriculo-com-foto-do-candidato); [Migalhas](https://www.migalhas.com.br/depeso/335578/e-permitida-a-solicitacao-de-dados-pessoais-como-rg-e-cpf-para-o-envio-de-curriculo-em-vagas-de-emprego); [OAB-SP](https://www.oabsp.org.br/noticia/22-09-01-1349-os-desafios-da-lgpd-no-processo-de-recrutamento-e-selecao)
- Gupy, Brazil's dominant ATS, publishes an LGPD candidate privacy notice (2025 version). — [Gupy](https://www.gupy.io/hubfs/LGPD/RS%20Candidatos/9%20versao/Aviso%20Recrutamento%20%26%20Sele%C3%A7%C3%A3o%20-%20Candidatos%20-%209%20vers%C3%A3o%202025.pdf)
- EU AI Act:
  - Recruitment and selection AI is high-risk (Annex III).
  - Under the Digital Omnibus, a provisional agreement was reached on 7 May 2026 and the Council gave its final green light on 29 June 2026. Standalone high-risk obligations move from 2 Aug 2026 to **2 Dec 2027**; product-embedded systems move to 2 Aug 2028.
  - Publication in the Official Journal was not confirmed in this pass.
  - [DLA Piper](https://knowledge.dlapiper.com/dlapiperknowledge/globalemploymentlatestdevelopments/2026/The-Digital-AI-Omnibus-Proposed-deferral-of-high-risk-AI-obligations-under-the-AI-Act); [Ogletree](https://ogletree.com/insights-resources/blog-posts/eu-nears-approval-of-agreement-to-delay-rules-for-ai-use-in-employment-decisions/); [Pinsent Masons](https://www.pinsentmasons.com/en-gb/out-law/news/rules-high-risk-ai-delayed-under-eu-omnibus-deal)
- Brazilian legal commentary also discusses whether there is a right to an explanation when an algorithm rejects a CV. — [Âmbito Jurídico](https://ambitojuridico.com.br/curriculo-rejeitado-por-algoritmo-existe-direito-a-explicacao/)

### Inferences
- **Country-aware redaction profiles** are a concrete paid feature:
  - `BR`: strip photo, CPF, RG, estado civil, filhos, date of birth and full address.
  - `DE`: strip photo, DOB, nationality, Familienstand and religion.
  - `UK`: name-blind plus university-blind (Civil Service style).
  - `EU-GDPR-minimal`: keep only job-relevant fields.
  The redaction report itself (what was removed, and why) is an audit artefact. A full redaction would cover photo detection in images, DOB-to-age removal and gendered pronouns.
- Selling point: "We return no special-category data unless you opt in". That supports GDPR art. 9 and LGPD art. 11 compliance for buyers. It is stronger than a bias-reduction claim, which the French evidence undercuts.
- The AI Act delay to Dec 2027 gives a window. A no-scoring parser that documents itself as preprocessing/data minimisation helps deployers argue they are outside, or lower down, the high-risk chain. Legal advice is needed: Annex III covers systems used "to analyse and filter applications", and parsing that feeds a filter could still be in scope.

### Gaps
- No quantitative adoption data on blind recruitment in UK/EU employers for 2025-26.
- No Cyprus-specific norms or data found. Cyprus CVs often follow the Europass format, but that is unverified here.
- Status of the Brazilian bill banning CV photos is not confirmed. No ANPD guidance specific to CVs found.

## 6. Job description parsing and structured job postings (adjacent demand)

### Takeaway
Google for Jobs still depends on schema.org `JobPosting` structured data, so any job board or careers site needs clean JD → JSON-LD. Demand for a "JD parser" API is unquantified, but a reverse parser that turns free-text JDs into valid JobPosting JSON-LD plus ESCO skills is a natural extension of a CV parser and is needed for CV-JD matching by downstream agents.

### Cited Findings
- Google Job Search requires `JobPosting` structured data matching the visible page content. Expired postings should be removed or updated via the Indexing API. — [Google Search Central: JobPosting](https://developers.google.com/search/docs/data-types/job-posting)
- Google clarified its JobPosting guidance on change notifications and dropped sitemap "ping" mentions (article date unconfirmed). — [Search Engine Journal](https://www.searchenginejournal.com/google-clarifies-job-posting-structured-data-guidance/505284/)
- A job-board vendor says the market moved "from pushing data through an API to pulling data via structured markup". This is a vendor opinion. — [Jobboardly](https://www.jobboardly.com/blog/google-jobs-api-integration-guide)
- Open-source MCP servers already exist for reading live jobs from Greenhouse, Ashby, Lever and Workable boards, and a "jd-intel" MCP server for JD analysis. — [PyPI ats-jobs-mcp](https://pypi.org/project/ats-jobs-mcp); [Glama jd-intel](https://images.glama.ai/mcp/servers/prPMDev/jd-intel)
- Axios (Aug 2026) reports job-seeker distrust linked to "ghost jobs". — [Axios](https://www.axios.com/2026/08/21/job-seekers-ai-hiring-ghost-jobs-trust)

### Inferences
- Candidate features: `parse_job`, which outputs schema.org JobPosting JSON-LD that passes Google's Rich Results test, ESCO occupation and skills codes, and a salary-transparency check. The check is relevant because the EU Pay Transparency Directive must be transposed by 7 Jun 2026; this is background knowledge, not verified in this pass. The same normalised schema on both sides lets an agent compare CV and JD without the parser scoring anything.
- Selling CV + JD parsing together to small job boards in Brazil, Cyprus and the UK, which need Google for Jobs visibility, may be easier than competing head-on for ATS CV parsing deals.

### Gaps
- No data on demand or pricing for JD parsing APIs. No 2025-26 Google for Jobs traffic share data found.
- EU Pay Transparency Directive transposition status by country was not verified in this pass.
