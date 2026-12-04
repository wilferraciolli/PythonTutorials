# UK named prospects for a compliance-positioned CV parsing API (as of Dec 2026)

Method note: 14 web searches/fetches (limit about 15). Where a parser vendor is named, a source is given. Where "unknown" appears, no public source named the engine. "Route in" URLs are company-level pages; links marked (cited) were seen in search results; links marked (domain, path unverified) are the company's known public domain and were not fetched in this session. Check them before outreach. No personal contact data was collected.

## Q1. UK recruitment software vendors (ATS / recruitment CRM)

### Takeaway
Most UK agency CRMs either embed DaXtra (Vincere, itris) or have built their own "AI parsing" (Firefish). Corporate/in-house ATSs (Eploy, Hireful, Talos360, Tribepad, Pinpoint) all advertise CV parsing but mostly don't name the engine. Tribepad reportedly uses HrFlow.ai. The best openings are small or mid-sized vendors that use an undisclosed or LLM-based parser, plus the small CV-formatting and AI tools. Their buyers worry about the EU AI Act and GDPR, which fits a parse-only, no-retention, no-scoring API.

### Cited Findings
- Vincere uses DaXtra CV parsing and lists DaXtra on its partner page — [Vincere partner page](https://www.vincere.io/partner/daxtra/)
- itris (UK recruitment CRM/ATS) says it uses "best-in-class Daxtra parsing"; itris also migrates data from Bullhorn, Vincere, JobAdder and Firefish — [itris FAQ](https://www.itris.co.uk/recruitment-crm-ats-faqs/)
- DaXtra says it plugs into Bullhorn, Vincere, JobAdder and iCIMS, extracting 150+ fields in 40+ languages — [DaXtra](https://www.daxtra.com/); OEM programme page — [DaXtra OEM](https://www.daxtra.com/oem-partners/) (the partners page timed out when fetched; a search snippet suggests it is about 1.5 years old)
- Firefish markets "AI CV Parsing" built for agencies. It runs as a background process, and speed varies with CV size and complexity. No third-party vendor is named — [Firefish AI CV Parsing](https://www.firefishsoftware.com/product/ai-cv-parsing); [Firefish help](https://fishtank.firefishsoftware.com/cv-parsing-with-ai); [Firefish Enrich](https://www.firefishsoftware.com/campaigns/enrich)
- Tribepad's glossary describes CV parsing that auto-fills application forms. A third-party review says Tribepad's AI manifesto names HrFlow.ai as the parser behind its "Sidekick" assistant (secondary source, not verified on Tribepad's own site) — [Tribepad glossary](https://tribepad.com/glossary/); [HireAIScore review](https://www.hireaiscore.com/vendors/tribepad)
- Tribepad has a Platinum partnership with TrustID. Eploy, Talos360, Jobtrain and Tribepad are profiled as the mid-market and enterprise ATS options for UK social care — [Care Tech Guide](https://caretechguide.co.uk/caretechguide-co-uk-ats-systems-for-social-care-recruitment/)
- Eploy's candidate portal advertises automated CV parsing that pre-fills the profile and application form. Its FAQ admits complex layouts can be missed. No vendor is named — [Eploy candidate portal](https://www.eploy.com/product/applicant-tracking-system/candidate-portal/); [Eploy applications](https://www.eploy.com/product/applicant-tracking-system/candidate-portal/applications/)
- Hireful's ATS has built-in CV parsing and can produce anonymised CVs — [Hireful glossary](https://www.hireful.com/glossary/cv-parsing)
- Talos ATS (Talos360) lists "Resume Parsing" on GetApp UK. It is described as AI-first with the "Tali" co-pilot — [GetApp UK](https://www.getapp.co.uk/software/126399/talos); [Care Tech Guide](https://caretechguide.co.uk/caretechguide-co-uk-ats-systems-for-social-care-recruitment/)
- Capterra lists Jobtrain among Textkernel's integrated platforms — [Capterra Textkernel](https://www.capterra.com/p/126982/Textkernel/)
- Occupop's Build plan includes AI CV scoring. Occupop is reported to be part of Cezanne HR — [rectec.io comparison](https://rectec.io/compare/occupop-vs-tribepad/)
- Pinpoint's parser is described as "clean, conservative" and accepts PDF, DOC and DOCX. These are SEO guides only, so the claim is weak — [resumeoptimizerpro](https://resumeoptimizerpro.com/blog/pinpoint-resume-format-guide)
- Oleeo publishes a glossary entry on CV parsing, so it treats parsing as a product concept — [Oleeo glossary](https://www.oleeo.com/glossary/parsing-cv-parsing/)
- Bullhorn moved all Bullhorn ATS customers onto Textkernel parsing in H1 2026, which confirms Bullhorn and its ecosystem are a poor fit — [jobspipe Textkernel review](https://jobspipe.dev/blog/textkernel-review)
- Formatix.AI is a London-founded AI CV formatter for agencies. It claims 200+ agencies and 40+ languages — [Formatix about](https://formatix.ai/about)
- HireAra (London) offers AI CV formatting and candidate presentation for agencies ("ARA Present"). It raised a £450k seed round in January 2024, with Mercury among the investors — [HireAra](https://www.hireara.ai/post/hireara-raises-450k-for-ai-that-helps-recruiters-place-candidates-faster); [UKTN](https://www.uktechnews.info/2024/01/31/hireara-ai-t-a-hireara-secures-450k-seed-investment-from-investors-including-mercury/)

### Inferences
- Vendors that already embed DaXtra (Vincere, itris) or Textkernel (Jobtrain, per Capterra) are switch sales, so medium or low fit. The pitch for them is a cheaper secondary parser for Portuguese and Greek, or a redaction add-on.
- Firefish and Talos360 market in-house "AI parsing" and are probably LLM-based. They might buy a specialist API as a fallback or for compliance, but they are more likely to build. Medium fit.
- The CV-formatting tools (Formatix, HireAra, RefineCV) take raw CVs as their core input and serve agencies. They are a high fit for a parse-plus-redaction API, especially since redaction matches "anonymised CV" output.

### Gaps
- No public source names the parser engine for Eploy, Pinpoint, Hireful, Talos360, Cohesion, Mercury xRM, idibu, Access Recruitment, Logic Melon, Broadbean, eArcu, Networx, Talent Funnel, Oleeo, Clinch, Hireroad/Webrecruit, Applied or ThriveMap.
- The DaXtra partners page could not be fetched (timeout), so the full UK OEM list is unverified.
- Recruit CRM (India-origin), Zoho Recruit (India) and SocialTalent and Sonru (Ireland) are not UK companies and are excluded from the table.

## Q2. UK job boards and career platforms that parse CVs at upload

### Takeaway
CV-Library, Reed and Totaljobs all parse uploaded CVs. CV-Library is notable because it uses Kombo for ATS integrations, the same route the earlier research flagged. Large boards almost certainly have incumbent parsers, so they are medium or low fit. Graduate and niche boards are better targets.

### Cited Findings
- CV-Library uses Kombo for ATS integrations, having previously built them in-house. Kombo reports a 300% increase in applications — [Kombo case study](https://kombo.dev/case-study/how-cv-library-increased-candidate-applications-by-300-with-kombo)
- CV-Library has a public integrations page — [CV-Library integrations](https://www.cv-library.co.uk/integrations)
- Reed's CV builder auto-populates from an uploaded CV. Totaljobs and CV-Library reportedly share parsing infrastructure, but this comes from secondary SEO guides and is unverified — [resumeoptimizerpro UK guide](https://resumeoptimizerpro.com/blog/uk-resume-format)
- Kombo's customer list includes Welcome to the Jungle (Otta's parent), per an aggregator — [Metaintro](https://www.metaintro.com/company/kombo)
- Job boards commonly use resume parsing to pre-fill profiles (general vendor claim) — [JBoard](https://jboard.io/features/resume-parsing)

### Inferences
- CV-Library, Reed and Totaljobs (StepStone) have scale and incumbent parsers. They would be enterprise sales and unrealistic for a solo developer, so low or medium fit.
- Niche or early-career platforms (Bright Network, Escape the City, Prospects/Jisc, Urfuture) are more reachable, but I found no evidence that they parse CVs.

### Gaps
- I found no evidence on CV upload or parsing for Bright Network, Escape the City, Prospects or Guardian Jobs.
- No board publicly names its parser vendor.

## Q3. UK AI-recruiting startups, 2024-2026

### Takeaway
UK AI-recruiting funding is concentrated in agent-style products: Jack & Jill ($40M Series A, Sept 2026), Ethos (about $22.75M Series A, May 2026), Alfa (about £1M seed, mid-2026) and Urfuture (£1.7m seed, April 2026). Several of them deliberately "replace CVs", which lowers their fit. Alfa and the agency copilots (HireAra, Formatix) ingest CVs directly.

### Cited Findings
- Jack & Jill (London) runs AI agents for both jobseekers and employers. It raised a €18.3M ($20M) seed in Oct 2025 (led by Creandum) and a $40M Series A in Sept 2026 (led by Air Street), for about $60M in total. The new money mainly funds US expansion — [EU-Startups](https://www.eu-startups.com/2026/09/london-based-jack-jill-raises-e34-68-million-series-a-to-scale-its-ai-agents-for-jobseekers-and-employers/); [BM Magazine](https://bmmagazine.co.uk/get-funded/jack-and-jill-ai-recruitment-20m-seed/)
- Ethos (London) raised a $22.75M Series A led by a16z in May 2026. It uses voice onboarding instead of forms, onboards about 35k experts a week, and is building an agent "to replace CVs" — [TechCrunch](https://techcrunch.com/2026/05/06/ethos-raises-22-75m-from-a16z-for-its-expert-network-with-voice-onboarding/); [UKTN](https://www.uktech.news/ai/ethos-raises-16-7m-to-replace-cvs-with-its-ai-agent-20260507)
- Alfa AI raised a £1M seed (about $1.3M, mid-2026). It sources, screens and shortlists candidates and pushes them into the employer's ATS — [The Top Voices](https://thetopvoices.com/story/alfa-ai-raises-pound1m-to-scale-ai-powered-recruiting-platform); [airecruiter.co tracker](https://airecruiter.co/ai-recruiting-startups)
- Urfuture (Manchester) raised a £1.7m seed led by River Capital in April 2026. It aims to replace CVs and job boards for entry-level hiring and plans a white-label screening tool — [UKTN](https://www.uktech.news/funding/urfuture-raises-1-7m-to-rebuild-entry-level-hiring-20260420); [TFN](https://techfundingnews.com/urfuture-raises-1-7m-to-replace-cvs/)
- Flexzo raised a $12M Series A (Octopus Ventures, Mar 2026) for AI clinician shift-matching. TraqCheck raised an $8M Series A for AI sourcing and screening agents. Both come from a tracker list, and their UK status is not verified — [airecruiter.co](https://airecruiter.co/ai-recruiting-startups)
- Archer raised $10M (Nov 2026) and is expanding go-to-market teams in New York and London. It is not UK-headquartered — [Tech.eu](https://tech.eu/2026/11/20/archer-raises-10m-to-connect-recruiters-and-job-seekers-with-ai/)
- Kombo positions itself as "the infrastructure layer for AI screening companies" — [Kombo AI screening](https://kombo.dev/solutions/AI-screening)

### Inferences
- Startups that score or rank candidates (Alfa, Jack & Jill) can still buy a parse-only API, because parsing is upstream of their own scoring. The compliance pitch is that the parsing layer adds no AI Act risk.
- The well-funded startups (Jack & Jill, Ethos) probably build parsing in-house with LLMs. Fit is low or medium.

### Gaps
- I found no public UK customer list for StackOne or Merge.
- Funding amounts for Formatix and RefineCV were not found.

## Q4. Which publicly name a parser partner

### Takeaway
Only four UK products have a publicly named parser: Vincere (DaXtra), itris (DaXtra), Jobtrain (Textkernel, via Capterra) and Tribepad (HrFlow.ai, via a secondary source). Bullhorn uses Textkernel. Firefish, Eploy, Hireful and Talos360 describe their parsing as built-in or "AI" without naming a vendor.

### Cited Findings
- See the Q1 citations: [Vincere](https://www.vincere.io/partner/daxtra/), [itris](https://www.itris.co.uk/recruitment-crm-ats-faqs/), [Capterra/Jobtrain](https://www.capterra.com/p/126982/Textkernel/), [HireAIScore/Tribepad](https://www.hireaiscore.com/vendors/tribepad), [Firefish](https://www.firefishsoftware.com/product/ai-cv-parsing)
- RChilli publishes no UK partner list. It cites 1,600+ customers and a Zoho Recruit add-on use — [RChilli ATS market](https://rchilli.com/markets/ats-crm-erp); [RChilli partners](https://rchilli.com/partners)

### Gaps
- No "CV parsing powered by" statement was found for any other UK vendor in this session.

---

## Prospect table (34 UK companies)

Fit key: H = high, M = medium, L = low. In the "Route in" column, (c) means cited above and (d) means the domain is known but the path was not verified.

| # | Company | Segment | Size signal | Parser today | Raw-CV evidence | Fit | Route in |
|---|---|---|---|---|---|---|---|
| 1 | Formatix.AI | Agency CV formatter (London) | 200+ agencies, 40+ languages ([src](https://formatix.ai/about)) | Unknown (likely LLM) | Formats raw CVs as its core product | H: raw-CV volume; redaction maps to blind CVs | formatix.ai/about (c) |
| 2 | HireAra (ARA Present) | Agency AI CV formatting (London) | £450k seed, 2024 | Unknown | Converts CVs into branded presentations | H: small, CV-native, cost-sensitive | hireara.ai (c) |
| 3 | RefineCV / Recruiter Copilot | Agency CV formatting | Unknown | Unknown | CV formatting product ([src](https://refine-cv.com/about/)) | H, but UK base not verified | refine-cv.com/about (c) |
| 4 | Alfa AI | AI sourcing/screening startup | about £1M seed, 2026 | Unknown | Screens candidates and pushes them into the ATS | H: early stage, needs parsing; the no-scoring parser sits upstream of its own ranking | Site not verified; via [The Top Voices](https://thetopvoices.com/story/alfa-ai-raises-pound1m-to-scale-ai-powered-recruiting-platform) |
| 5 | Hireful | SME/mid ATS + RPO | UK SME vendor | Built-in, engine not named | Built-in parsing plus anonymised CVs | H: anonymisation fits redaction; engine undisclosed | hireful.com/glossary/cv-parsing (c) |
| 6 | Talos360 | Mid-market ATS (AI-first "Tali") | Social-care and mid-market customers | Built-in "Resume Parsing", engine not named | GetApp feature list | H/M: AI-first means the AI Act memo is a selling point | talos360.co.uk (d) |
| 7 | Eploy | Mid/enterprise ATS | Profiled among the leading UK mid-market ATSs | Not named; FAQ admits layout misses | Parses CVs to pre-fill applications | M/H: admitted accuracy gap gives a technical opening | eploy.com candidate-portal page (c) |
| 8 | Occupop (Cezanne HR) | SME ATS (UK/IE) | Part of Cezanne HR | Unknown; has AI CV scoring | Applications with CVs | M: scoring conflicts with the no-ranking positioning, but they need parsing upstream | occupop.com (d) |
| 9 | Pinpoint | Mid-market ATS (UK/US) | VC-backed, mid-market | Unknown ("conservative parser") | Accepts PDF/DOC/DOCX | M: engine undisclosed; may want a secondary-language parser | pinpointhq.com (d) |
| 10 | Firefish | Agency CRM | Large UK agency base | In-house/undisclosed "AI CV Parsing" | Background parser for CVs | M: likely builds; possible fallback or compliance buyer | firefishsoftware.com/product/ai-cv-parsing (c) |
| 11 | Tribepad | Enterprise/public-sector ATS | Large UK public-sector base | HrFlow.ai (secondary source) | Parses CVs to auto-fill forms | M/L: HrFlow is incumbent; EU-sovereign or compliance angle only | tribepad.com (c) |
| 12 | Vincere | Agency CRM | International | DaXtra ([src](https://www.vincere.io/partner/daxtra/)) | Agency CV volume | L: DaXtra-embedded | vincere.io/partner/ (c) |
| 13 | itris | Agency CRM/ATS | Since 1998 | DaXtra ([src](https://www.itris.co.uk/recruitment-crm-ats-faqs/)) | Agency CVs | L: DaXtra-embedded | itris.co.uk (c) |
| 14 | Jobtrain | ATS (NHS/public) | Mid/enterprise | Textkernel (per Capterra) | Applications | L: Textkernel incumbent | jobtrain.co.uk (d) |
| 15 | Mercury xRM | Agency CRM on Dynamics | Mid-market | Unknown | Agency CVs | M: engine undisclosed | mercuryxrm.com (d) |
| 16 | Cohesion | Agency/RPO software | Unknown | Unknown | Agency CVs | M | Domain not verified |
| 17 | idibu | Multiposting + CRM | SME | Unknown | Receives applicant responses | M: aggregator of applicant CVs | idibu.com (d) |
| 18 | Logic Melon | Multiposting | SME | Unknown | Collects applicant CVs | M | logicmelon.com (d) |
| 19 | Talent Funnel | Multiposting + ATS | SME | Unknown | Applicant CVs | M | talentfunnel.co.uk (d) |
| 20 | Networx | ATS (healthcare/public) | Mid | Unknown | Applications | M | networxrecruitment.com (d) |
| 21 | eArcu | Enterprise ATS (Scotland) | Mid/enterprise | Unknown | Applications | M | earcu.com (d) |
| 22 | Hireroad (Webrecruit/ThriveMap group) | ATS + assessments | PE-backed group | Unknown | Applications | M/L: assessment-led | hireroad.com (d) |
| 23 | Applied | Blind-hiring platform | VC-backed | Unknown; product de-emphasises CVs | Anonymised applications | M: redaction fits ethically, but the product avoids CVs | beapplied.com (d) |
| 24 | Oleeo | Enterprise ATS (graduate/public) | Enterprise | Unknown | Glossary covers CV parsing | L: enterprise procurement | oleeo.com (c) |
| 25 | Access Recruitment (Access Group) | Suite CRM | Large group | Unknown | Agency CVs | L: large and slow | theaccessgroup.com (d) |
| 26 | Broadbean (Veritone) | Multiposting / CV aggregation | US-owned, UK origin | Unknown | Aggregates applicant CVs | L: large, US parent | broadbean.com (d) |
| 27 | Willo (Glasgow) | Video interviewing | SME | N/A | CV upload is secondary | L | willo.video (d) |
| 28 | Clinch | Candidate CRM / career sites | Mid | Unknown | Talent-community CV uploads | M | clinch.io (d) |
| 29 | CV-Library | Job board | Large UK board; uses Kombo | Unknown/in-house | CV database and upload; Kombo applications | M/L: scale and incumbent; Kombo route noted | cv-library.co.uk/integrations (c) |
| 30 | Reed | Job board / agency | Large | Unknown | CV builder auto-populates from upload | L | reed.co.uk (d) |
| 31 | Totaljobs (StepStone UK) | Job board | Large, StepStone-owned | Unknown (reportedly shared infrastructure) | CV upload parsing | L | totaljobs.com (d) |
| 32 | Urfuture (Manchester) | Entry-level hiring startup | £1.7m seed, 2026 | N/A; aims to "replace CVs" | Not CV-centric | L/M: may still ingest legacy CVs for white-label screening | via [UKTN](https://www.uktech.news/funding/urfuture-raises-1-7m-to-rebuild-entry-level-hiring-20260420) |
| 33 | Jack & Jill (London) | AI agent recruiter | $60M raised (Seed + Series A) | Unknown; likely in-house LLM | Jobseeker-side agent | L/M: well-funded, likely builds; Portuguese/Greek data a possible angle | jackandjill.ai (d) |
| 34 | Ethos (London) | AI expert network | $22.75M Series A | N/A; voice onboarding replaces CVs | Low | L | via [TechCrunch](https://techcrunch.com/2026/05/06/ethos-raises-22-75m-from-a16z-for-its-expert-network-with-voice-onboarding/) |

Excluded as non-UK or poor fit: Bullhorn (Textkernel owner), Recruit CRM, Zoho Recruit, SocialTalent (IE, training), Sonru (IE, video), Archer (US-HQ). The table includes no recruitment agencies that automate with Zapier, Make or n8n. That segment needs a separate search, for example of the Zapier and Make community or agency case studies.
