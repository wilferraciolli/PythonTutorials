# CV parsing API market: feature benchmark and gap analysis (late 2026)

Baseline being compared (the developer's API): is_cv, document_language, name, headline, email, phone, location, links, summary, experience[] (title, employer, location, start/end YYYY-MM, current, description, highlights), education[] (institution, qualification, field_of_study, start, end, grade), skills[] (free strings), languages[] (language, level), certifications[]; computed total experience months and current role; issues list; anonymise option. Inputs are DOCX, PDF and images (via OCR) and text. It is synchronous only, one CV per request, with no confidence scores, taxonomy, JD parsing, webhooks or SDKs.

Research note: developer.textkernel.com v10 and docs.edenai.co returned HTTP 403, and jsonresume.org returned 522, so some vendor details come from older doc versions (Textkernel v9) or search snippets. Each case is flagged below.

---

## 1. Output schemas: which fields are standard across vendors and standards?

### Takeaway
Commercial parsers return much richer and more *normalised* schemas than the baseline. They share four common extras: structured address components with ISO country codes; per-skill metadata (type, months of experience, last used, taxonomy ID); job-title and occupation normalisation (SOC, ISCO or O*NET); and "other personal data" such as nationality, right to work, availability, salary, preferred location and photo. Driving licence and management level are less consistent: only Textkernel (management level) and RChilli (a generic LicenseNo) touch them.

### Cited Findings
**RChilli (200+ fields, configurable on or off per account)**
- RChilli claims 200+ resume fields returned as JSON. Fields can be disabled in API settings and are then left out of the output. The skill taxonomy returns up to 20 values by default. — [RChilli docs search summary](https://docs.rchilli.com/kc/c_RChilli_resume_parser); [Configurable Data Fields](https://docs.rchilli.com/kc/c_RChilli_resume_parser_config_data_field)
- **Metadata:** ResumeLanguage (Language, LanguageCode), ParsingDate, and ResumeCountry (Country, Evidence, CountryCode, IsoAlpha2, IsoAlpha3, UNCode). — [RChilli Resume Parser Fields](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Name:** FullName, TitleName, First, Middle, Last, FormattedName and **ConfidenceScore**. Email, PhoneNumber and Address each carry their own ConfidenceScore. — [same](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Phone:** Number, ISDCode, OriginalNumber, FormattedNumber, Type. **Address:** Street, City, State, StateIsoCode, Country, CountryCode, IsoAlpha2/3, UNCode, ZipCode, FormattedAddress, Type. — [same](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Personal:** FatherName, MotherName, DateOfBirth, Gender, MaritalStatus, Nationality, LicenseNo, PanNo, VisaStatus, and Passport details (number, issue and expiry dates, place of issue). — [same](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Experience:** Employer (Name, FormattedName, Confidence). JobProfile (Title, **FormattedName, Alias, RelatedSkills**, ProficiencyLevel). Location with ISO codes. JobPeriod (StartDate, EndDate, **IsCurrentEmployer**). Projects (UsedSkills, ProjectName, **TeamSize**). — [same](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Education:** Institution (Name, Type), SubInstitution, Location, and Degree (DegreeName, **NormalizeDegree**, Specialization, dates, Aggregate value and MeasureType). — [same](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Skills:** SegregatedSkill (Skill, **Type, Evidence, ExperienceInMonth, LastUsed**, FormattedName, Alias, **Ontology**). — [same](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Other:** Category and SubCategory (from a job-profile taxonomy), **CurrentSalary and ExpectedSalary** (amount, currency, unit), **PreferredLocation**, **Availability**, Hobbies, Objectives, References, Coverletter, ManagementSummary, **CandidateImage** (image data and format), **TemplateOutput** (a formatted CV file), Certifications (Authority, Code, IsExpiry, URL), Publications and Achievements. — [same](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- RChilli's taxonomy claims 3M+ skills and 2.4M job profiles across multiple languages, refreshed monthly. Category and SubCategory require parser v8.0.0 or later. A separate Taxonomy API returns synonyms and related terms. — [RChilli search summary](https://docs.rchilli.com/kc/c_RChilli_taxonomy_feature.html); [What is Taxonomy API](https://help.rchilli.com/hc/en-us/articles/360011283773-What-is-Taxonomy-API)

**Affinda**
- **Personal:** candidateName (title, first, middle, last), dateOfBirth, birthplace, nationality, **headshot**, **rightToWork**, email, phoneNumber, website (type and URL), location, **preferredWorkLocation, willingToRelocate, availability**. — [Affinda Data Extracted](https://docs.affinda.com/resumes/data-extracted)
- **Overview:** objective, summary, achievement, association, hobby. — [same](https://docs.affinda.com/resumes/data-extracted)
- **workExperience:** jobTitle (mapped to taxonomies, including **Standard Occupation Classifications**), organisation, location, dateRange, jobDescription, and **workExperienceType** (full-time, volunteer, intern). — [same](https://docs.affinda.com/resumes/data-extracted)
- **education:** accreditation, **educationLevel**, organisation, location, major, minor, dateRange, grade (score and unit). — [same](https://docs.affinda.com/resumes/data-extracted)
- **Other sections:** project (title, description, dates, organisation, type), language with proficiency, skill mapped to "multiple default taxonomies", publication, patent, referee, **totalYearsExperience**, rawText. — [same](https://docs.affinda.com/resumes/data-extracted)
- Every field carries `raw` and `parsed` values plus `confidence` (0–1), `classificationConfidence` and `textExtractionConfidence`. Bounding boxes come as `rectangle` plus `pageIndex`. Document metadata includes `language`, `pages`, `isOcrd` and `ocrConfidence`. — [Affinda skill.md](https://docs.affinda.com/skill.md)
- In the API, Affinda adds SOC codes, structured location and extra contact detail that the UI does not show. — [Affinda Resume Parsing Guide](https://docs.affinda.com/resumes/getting-started)

**Textkernel (Tx Platform, formerly Sovren)**
- **Output sections:** Contact Info, Job Objective, Executive Summary, Qualification Summary, Employment History, Education History, Skills, Licenses and Certifications, Languages, Hobbies, Additional Optional Personal Data (gender, DOB and so on), **Workforce and Management Experience**, **Best Fit Professions** (derived from the skills profile), Culture, and custom fields or generated content via **FlexRequests**. — [Tx v9 specs](https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/specs/)
- **Normalised values:** School Name, Degree Type, Degree Name, Employer Name, Job Title, Skills, Phone Number, GPA, Region Name, Country Code. — [same](https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/specs/)
- Job titles are classified against Textkernel's profession taxonomy with **O*NET and ISCO mappings**, through `ProfessionsSettings` on the job parser. The profession-classification add-on applies to resumes too. Skills Taxonomy V2 is about twice as large and costs extra. — [Tx search summary: job parser API](https://developer.textkernel.com/tx-platform/v10/job-parser/api); [Tx FAQ](https://developer.textkernel.com/tx-platform/v9/faq/); [CV data model](https://developer.textkernel.com/Parser/master/data_model/candidate-data-model)
- Textkernel's taxonomy claims 12,000–13,000+ unique skills, 250,000–300,000+ synonyms in 20+ languages, and 4,500+ professions in 9 languages. — [Tx v9 specs](https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/specs/); [Tx search summary](https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/parser-output/)
- A separate **Geocoder** adds latitude and longitude to parsed addresses. — [Tx v9 specs](https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/specs/)

**Eden AI (aggregator, unified schema)**
- The v3 unified resume schema contains `extracted_data.personal_infos.name` (first_name, last_name, raw_name) and `work_experience` (total_years_experience, plus entries with title, dates and company). The response envelope is status, cost, provider, feature, subfeature, output. — [Eden AI v3 resume parser docs](https://www.edenai.co/docs/v3/expert-models/features/ocr/resume-parser); [Eden AI JS tutorial](https://www.edenai.co/post/how-to-use-resume-parsing-api-with-javascript-in-5-minutes)
- Provider counts conflict. The v3 docs list affinda and extracta, while a Senseloaf page says "5 providers". The example cost is 0.07 per call with Affinda. — [Eden AI docs](https://www.edenai.co/docs/v3/expert-models/features/ocr/resume-parser); [Senseloaf on Eden AI](https://www.edenai.co/expert-models/senseloaf-resume-parser)

**HireAbility (ALEX)**
- ALEX outputs XML, JSON or a custom format, described as schema-compliant JSON or HR-XML. Language claims vary from 40+ (SourceForge and Slashdot) to 50+ (TrustRadius). All of these are aggregator sources, not vendor docs. — [TrustRadius](https://www.trustradius.com/products/hireability/details); [SourceForge](https://www.sourceforge.net/software/product/ALEX-Resume-Parser); [findailist](https://www.findailist.com/tools/hireability)

### Inferences
- The fields most often returned beyond the baseline are:
  - structured address with ISO-3166 codes and a formatted phone number in E.164 style
  - nationality, right to work or visa status, DOB and gender (as optional fields)
  - availability, willingness to relocate, preferred location, and current or expected salary
  - photo or headshot
  - employment type
  - projects, publications, awards, references and hobbies
  - per-skill type, months of experience and last-used date
  - a normalised degree or education level
  - occupation codes (SOC, O*NET or ISCO) and a candidate category
- **Seniority or management level** appears only in Textkernel ("Workforce and Management Experience"). **Driving licence** is not a named field in any schema reviewed. These are cheap LLM-prompt additions that EU and UK buyers in logistics or field roles would value.
- **Raw plus normalised pairs** (raw text alongside a parsed or normalised value) are the norm at Affinda and RChilli (FormattedName/Alias). The baseline returns only one value per field.

### Gaps
- I could not fetch the full current schemas for DaXtra or the HireAbility vendor docs. Only aggregator listings were available.
- I did not retrieve the HR-Open Standards (HR-JSON) Candidate schema, Europass XML/JSON, or JSON Resume (jsonresume.org was down with a 522). From prior knowledge, not verified this session: JSON Resume has basics (with location and profiles), work, volunteer, education (studyType, area, score, courses), awards, certificates, publications, skills (name, level, keywords), languages (fluency), interests, references and projects. Europass has an EQF/ISCED-level field for education. Confirm both before relying on them.
- No vendor reviewed explicitly maps education to ISCED or EQF. Textkernel's Degree Type and Affinda's educationLevel are proprietary enumerations.

---

## 2. Taxonomy and normalisation: ESCO, O*NET, Lightcast, ISCO, and feasibility on Cloudflare

### Takeaway
ESCO is the best fit for an EU, Portuguese and Greek product. It is free under EUPL 1.2, covers 28 languages (including pt and el), and comes as both a hosted REST API and a downloadable local API or datasets, so it can be embedded into Vectorize. Lightcast's free tier is now very limited (50 extractions a month, nonprofit-focused) and unsuitable for a commercial API. Competitors use proprietary taxonomies with crosswalks to O*NET, ISCO or SOC.

### Cited Findings
- ESCO offers a **web-service API** (v1.2, JSON in the HAL model) and a **Local API** you can self-host "for increased performance and independence". — [ESCO services API](https://esco.ec.europa.eu/en/use-esco/use-esco-services-api); [ESCO API doc](https://ec.europa.eu/esco/api/doc/esco-api-further-doc.html)
- The ESCO API is licensed under **EUPL 1.2**. — [ESCO web service API](https://esco.ec.europa.eu/en/use-esco/use-esco-services-api/esco-web-service-api)
- ESCO datasets cover **28 languages**: the EU official languages (which include Portuguese and Greek) plus Icelandic, Norwegian, Ukrainian and Arabic. — [ESCO use page](https://esco.ec.europa.eu/en/use-esco)
- Lightcast's free API access is for nonprofits and public-good initiatives, subject to approval, with **50 skill-extraction requests per month** (scope `lightcast_open_free`). — [Lightcast Free API Access](https://docs.lightcast.io/lightcast-api/docs/free-api-access); [Extract endpoint](https://docs.lightcast.io/lightcast-api/reference/extract)
- This conflicts with the Open Skills site, which says the library is "free for individual and not-for-profit use" with attribution. A third-party blog (Sep 2026, unofficial) says the free tier has been nonprofit-only since April 2026, with commercial access by contract. — [skills.lightcast.io](https://skills.lightcast.io/); [JobsPipe blog (unofficial)](https://jobspipe.dev/blog/lightcast-api)
- Lightcast offers a file-based extract endpoint (`/skills/extract/file`). — [Lightcast extract from file](https://docs.lightcast.io/lightcast-api/reference/classification_post_release_skills_extract_file-1)
- On competitor approaches:
  - Textkernel uses a proprietary profession taxonomy mapped to O*NET and ISCO, plus a proprietary skills taxonomy connected to profession groups through an ontology. — [Tx FAQ](https://developer.textkernel.com/tx-platform/v9/faq/)
  - RChilli uses a proprietary ontology (3M+ skills) with a monthly refresh. — [RChilli taxonomy](https://docs.rchilli.com/kc/c_RChilli_taxonomy_feature.html)
  - Affinda uses "default taxonomies" plus SOC. — [Affinda data extracted](https://docs.affinda.com/resumes/data-extracted)

### Inferences
- **Feasibility on Cloudflare:** ESCO v1.2 has about 3,000 occupations and about 13,900 skills/competences (prior knowledge, verify). Labels plus alternative labels in pt, el and en come to a few tens of thousands of vectors, comfortably inside Vectorize index limits. Occupations link to ISCO-08 codes in ESCO, so ISCO comes for free. The pipeline would be:
  1. Ingest the ESCO CSV download into D1 (URI, preferredLabel, altLabels, ISCO group, skill type and reuse level).
  2. Embed the labels with a Workers AI multilingual embedding model into Vectorize.
  3. At parse time, use the LLM's raw skills and titles to run a kNN lookup, then optionally an LLM re-rank, and return `esco_uri`, `preferred_label`, `isco_code` and a `match_score`.
- A local copy avoids the hosted ESCO API's latency and availability risk, which ESCO itself names as the reason for the Local API.
- Using ESCO in output is likely the strongest *differentiator* for a small EU-oriented vendor, because the incumbents' taxonomies are proprietary.
- **O\*NET** is US-centric. It is probably useful only as a secondary crosswalk (ESCO and O*NET crosswalks exist; verify).

### Gaps
- I did not confirm the exact ESCO download licence terms for the datasets (as opposed to the API), the current ESCO version (1.2.x), or whether a newer release (v1.3 or 2.0) shipped in 2026.
- I did not verify the O*NET licence (believed to be CC BY 4.0) or the ISCO-08 ILO reuse terms.
- I did not verify Vectorize limits (max vectors and dimensions) for late 2026 in this session.

---

## 3. Operational features

### Takeaway
Affinda shows what the "full" operational surface looks like:
- sync, async and webhooks (HMAC-signed)
- duplicate rejection
- per-field confidence and bounding boxes
- a redacted-PDF endpoint
- SDKs in four languages
- a generous file-type list

Textkernel competes on breadth (29 languages, about 0.5 s median latency, many input formats, geocoding). The baseline lacks nearly all of these.

### Cited Findings
- **Affinda async and webhooks:**
  - Sync is the default (`wait=true`) and "can time out on large files". `wait=false` returns an ID you poll.
  - Webhooks are recommended for production. Events include `document.parse.completed`, `.succeeded`, `.failed` and `document.rejected`.
  - Subscription uses the REST Hooks pattern (`X-Hook-Secret`). Payloads are signed with HMAC-SHA256 (`X-Hook-Signature`, 10-minute timestamp window) and carry metadata only. Retries run for about a day.
  - [Affinda skill.md](https://docs.affinda.com/skill.md)
- **Affinda upload options:** `rejectDuplicates` (gives `duplicate_document_error`), `customIdentifier`, `expiryTime`, `deleteAfterParse`, `lowPriority`, `compact`. — [same](https://docs.affinda.com/skill.md)
- **Affinda limits:** 5 MB for resumes; 20 pages by default (can be raised); 20 docs per minute on the high-priority queue and unlimited on low priority. — [same](https://docs.affinda.com/skill.md)
- **Affinda formats:** PDF, DOC, DOCX, XLSX, ODT, RTF, TXT, HTML, PNG, JPG, TIFF, JPEG. — [same](https://docs.affinda.com/skill.md)
- **Affinda SDKs:** Python (`affinda`, with Pydantic model generation), JS/TS (`@affinda/affinda`), .NET (`Affinda.API`) and Java. The .NET and Java SDKs may lag. — [same](https://docs.affinda.com/skill.md)
- **Affinda redaction:** the Resume Redactor returns a redacted PDF via `GET /v3/documents/{id}/redacted`. — [same](https://docs.affinda.com/skill.md)
- **Affinda product suite:** Resume Parser, JD Parser, Resume Redactor, Resume Summary, Search & Match. — [Affinda getting started](https://docs.affinda.com/resumes/getting-started)
- **Textkernel performance and formats:**
  - median parse time about 0.5 s
  - simultaneous transactions allowed
  - 29 languages with automatic language and locale detection
  - inputs: Word (including DOCX), PDF, HTML, RTF, OpenOffice, MS Office HTML, HTML archives, text, Excel, LinkedIn and job-board formats
  - no data stored; runs on AWS
  - [Tx v9 specs](https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/specs/)
- **Textkernel redaction:** applies to the **HTML output**. It covers name, emails, phones, location, birth date and nationality (photos are not listed) and must be enabled by support. — [Textkernel CV anonymization](https://developer.textkernel.com/Parser/master/data_model/cv-anonymization/)
- **RChilli extras:** returns CandidateImage (photo extraction) and TemplateOutput (a re-formatted CV document). The API response includes ApiInfo (CreditLeft, AccountExpiryDate, BuildVersion). — [RChilli fields](https://docs.rchilli.com/kc/c_RChilli_resume_parser_fields)
- **Language counts:** Textkernel 29; HireAbility 40+ or 50+ (aggregators, conflicting). — [Tx specs](https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/specs/); [SourceForge](https://www.sourceforge.net/software/product/ALEX-Resume-Parser); [TrustRadius](https://www.trustradius.com/products/hireability/details)
- **Make integration:** Eden AI promotes resume parsing through Make (Integromat) scenarios. — [Eden AI Make post](https://www.edenai.co/post/how-to-integrate-resume-parsing-into-your-application-using-make)
- **Power Automate:** a third-party CandidateZip resume/job parser connector exists in Microsoft connectors. — [CandidateZip connector](https://learn.microsoft.com/fr-fr/connectors/candidatezip)

### Inferences
- **Async and webhooks fit Cloudflare naturally.** Queues plus R2 for the upload, a Durable Object or D1 row for status, and a Worker to send HMAC-signed webhooks. This removes the timeout risk on large OCR'd PDFs, the problem Affinda itself warns about with sync mode.
- **Source spans are cheaper for an LLM parser than bounding boxes.** Asking the model to quote evidence substrings and then fuzzy-matching them in the extracted text gives character offsets for highlighting. For PDFs, the OCR service's word boxes can map those offsets to rectangles.
- **Confidence scores** can be approximated by combining logprobs (where available), cross-validation (regex agreement for email and phone, date-parse validity) and evidence-match success. Buyers expect a 0–1 per-field value (Affinda, RChilli).
- **The anonymise option is JSON-only today.** A redacted PDF or DOCX output (as Affinda offers) and photo removal are distinct, sellable features for EU "blind hiring".
- **Duplicate detection** is cheap. A content hash and a normalised (name, email, phone) hash per tenant, stored in D1, is enough.

### Gaps
- I found no public **latency SLAs** (as opposed to medians) for any vendor.
- Max file sizes for Textkernel and RChilli were not found.
- Support for `.msg` and `.eml` email files was not confirmed for any vendor in this session.
- Zapier apps were not verified for Affinda, RChilli or Textkernel.
- Sandbox or free-trial key terms were not verified. Affinda mentions a free-trial workspace, but its terms were not retrieved.

---

## 4. Job description parsing

### Takeaway
Every major vendor (Textkernel, RChilli, Affinda, HireAbility) sells a JD parser alongside the CV parser, usually as a lead-in to search and match. Buyers building ATSs and matching tools expect both from one vendor.

### Cited Findings
- Textkernel has a "Parse a Job" endpoint with `ProfessionsSettings` that returns a profession plus O*NET and ISCO mappings. — [Tx Job Parser API](https://developer.textkernel.com/tx-platform/v10/job-parser/api)
- RChilli publishes a JD Parser response schema. — [RChilli JD parser Response Schema](https://docs.rchilli.com/kc/c_RChilli_JD_parser_Response_Schema)
- Affinda lists a Job Description Parser and Search & Match (scoring candidates against jobs) in its recruitment suite. — [Affinda getting started](https://docs.affinda.com/resumes/getting-started)
- HireAbility is marketed as "Smart Resume and Job Parsing". — [Eden AI HireAbility page](https://www.edenai.co/providers/hireability)

### Inferences
- A minimal JD schema mirroring the CV schema would include: job title (with ESCO occupation), employer, location or remote, employment type, seniority, salary range, required and preferred skills (ESCO), required education level, required languages, years of experience, and responsibilities.
- That schema enables a cheap **match score** endpoint (skill overlap on ESCO URIs plus embedding similarity), which is the feature JD parsing is usually bought for.

### Gaps
- I did not retrieve the exact JD field lists from RChilli or Affinda (only that the schemas exist).

---

## 5. Accuracy benchmarks

### Takeaway
There is no widely accepted public CV-parsing benchmark with real CVs, mainly for privacy reasons. Academic work in 2025–2026 uses synthetic benchmarks (ResumeBench, 5 languages) or private data. Vendor accuracy claims are marketing-level and not reproducible.

### Cited Findings
- **ResumeBench (EMNLP 2025):** 2,500 synthetic resumes across 50 templates, 30 career fields and 5 languages, plus a ResumeBench-Mix set with authentic resumes; 24 LLMs evaluated.
  - Top models such as GPT-4o struggled to align structure across languages.
  - Code LLMs did worse than general models.
  - Requesting JSON output improved schema compliance but not semantic ambiguities.
  - The abstract gives no headline accuracy figure.
  - [ACL Anthology 2025.emnlp-main.1626](https://aclanthology.org/2025.emnlp-main.1626)
- **Zhu et al., arXiv:2510.09722 (Oct 2025):** pairs a layout-aware parser with an efficient LLM, using SynthResume (synthetic) and RealResume (private, Alibaba). The authors state that no public resume dataset exists for evaluation. A fine-tuned **Qwen3-0.6B** reached "top-tier accuracy" with much lower latency. They also built a two-stage automated evaluation framework. — [arXiv 2510.09722](https://arxiv.org/abs/2510.09722)
- **JobHop v2 (arXiv 2607.11715):** a large career-trajectory dataset extracted from unstructured resumes. It evaluates LLM extraction on 200 benchmark resumes with graduated partial-credit scoring. The date and metrics were not verified. — [arXiv 2607.11715](https://arxiv.org/pdf/2607.11715)
- Affinda's "Improving Accuracy" guide describes strategies for "99%+" accuracy through model memory, field prompts and OCR settings. It is generic, not a resume benchmark. — [Affinda docs index](https://docs.affinda.com/); [Affinda skill.md](https://docs.affinda.com/skill.md)

### Inferences
- A credible differentiator would be to publish your own field-level eval (precision, recall and F1 per field, with exact and fuzzy match) on ResumeBench, if it is released, plus a small synthetic pt-BR/el-GR/en-GB set. Incumbents publish no comparable per-field numbers.
- The baseline's `issues` list is a good start. Exposing an eval-backed "expected accuracy per field" page would answer the buyer's "how accurate is it?" question.

### Gaps
- It is unconfirmed whether the ResumeBench data or code is publicly released.
- Kaggle resume datasets (for example, the commonly used category-labelled resume dataset) were not reviewed this session. Most are classification datasets without field-level gold annotations (unverified).
- I found no independent head-to-head vendor accuracy comparison.

---

## Feature-gap matrix

Legend: Y = documented; P = partial or add-on; N = not offered or not found; ? = not verified.

| Feature | Baseline | Textkernel | RChilli | Affinda | HireAbility | Eden AI |
|---|---|---|---|---|---|---|
| Core contact, experience, education, skills, languages | Y | Y | Y | Y | Y | Y (subset) |
| Address split into components with ISO country codes | N (string) | Y (+Geocoder) | Y | Y (API) | ? | ? |
| Normalised or formatted phone | N | Y | Y | Y | ? | ? |
| DOB, gender, nationality (optional) | N | Y | Y | Y | ? | ? |
| Right to work or visa | N | ? | Y | Y | ? | ? |
| Availability, relocation, preferred location | N | ? | Y (no relocation) | Y | ? | ? |
| Current or expected salary | N | ? | Y | N | ? | ? |
| Driving licence | N | ? | P (LicenseNo) | N | ? | ? |
| Employment type | N | ? | ? | Y | ? | ? |
| Seniority or management level | N | Y | N | N | ? | ? |
| Projects, publications, awards, references | N | P | Y | Y | ? | ? |
| Skill type, months of experience, last used | N | P | Y | ? | ? | ? |
| Skill taxonomy IDs | N | Y (proprietary) | Y (proprietary ontology) | Y (default taxonomies) | ? | ? |
| Occupation codes (ISCO, O*NET, SOC) | N | P (add-on, ISCO + O*NET) | P (Category/SubCategory) | Y (SOC) | ? | ? |
| Normalised education level | N | Y (Degree Type) | Y (NormalizeDegree) | Y (educationLevel) | ? | ? |
| Total experience | Y | Y | Y (per skill) | Y | ? | Y |
| Per-field confidence | N | ? | Y | Y | ? | ? |
| Bounding boxes or source spans | N | ? | N | Y | ? | ? |
| Raw and normalised value pairs | N | Y | Y | Y | ? | ? |
| Photo extraction | N | ? | Y | Y | ? | ? |
| Redacted document output | N (JSON anonymise) | P (HTML, on request) | P (TemplateOutput) | Y (PDF) | ? | ? |
| Async and webhooks | N | ? | ? | Y | ? | ? |
| Duplicate detection | N | ? | ? | Y | ? | ? |
| SDKs | N | ? | ? | Y (Python, JS, .NET, Java) | ? | Y (unified API) |
| File types beyond DOCX, PDF, image, text | N | Y (DOC, RTF, ODT, HTML, XLS) | ? | Y (DOC, RTF, ODT, HTML, XLSX, TIFF) | ? | ? |
| Language count | LLM-dependent (not stated) | 29 | "multiple" | ? | 40+ or 50+ | via providers |
| JD parsing | N | Y | Y | Y | Y | ? |
| Match or search | N | Y | ? | Y | ? | ? |
| Custom fields or generative prompts | N | Y (FlexRequests) | Y (configurable fields) | Y (field prompts) | ? | ? |

---

## Ranked feature list by buyer value ÷ build effort (inferences)

This ranking is my own judgement, based on the cited competitor coverage above and the developer's stack (LLM, Cloudflare Workers, D1, Vectorize, Queues).

| Rank | Feature | Buyer value | Effort | Rationale |
|---|---|---|---|---|
| 1 | Structured address and phone (city, region, postcode, ISO country; E.164 phone) | High | Very low | All major vendors have it; it's a prompt and schema change plus libphonenumber. |
| 2 | Extra profile fields: availability, notice period, willing to relocate, right to work, expected salary, driving licence, nationality (opt-in, GDPR-flagged) | High (EU and UK staffing) | Low | Matches RChilli and Affinda. Driving licence and seniority would beat both. |
| 3 | Employment type and seniority or management level per role | Medium–High | Low | Only Textkernel offers management level, so this differentiates. |
| 4 | Skill objects instead of strings `{name, type (hard, soft, language, tool), months, last_used, evidence}` | High | Low–Medium | RChilli's SegregatedSkill is the reference. Months can be derived from role dates. |
| 5 | Per-field confidence plus evidence spans (quoted source text and char offsets) | High (ATS review UIs) | Medium | Affinda and RChilli set the expectation. LLM evidence quotes plus fuzzy matching make this cheap. |
| 6 | Async mode plus HMAC-signed webhooks (Queues and R2) | High for platforms | Medium | Affinda's production default; it also fixes OCR timeouts. |
| 7 | ESCO skill and occupation mapping (with ISCO-08 via ESCO) in pt, el and en, using D1 and Vectorize | High (EU, public sector, differentiator) | Medium | Free under EUPL. Competitors' taxonomies are proprietary or add-on. Lightcast's free tier is not viable. |
| 8 | Education level normalised to ISCED or EQF | Medium | Low | No competitor clearly does this, but Europass users expect EQF (unverified). |
| 9 | JD parser with the same schema, plus a match-score endpoint | High | Medium | Every incumbent bundles one. It unlocks matching use cases. |
| 10 | Redacted PDF or DOCX output plus photo detection and removal | Medium–High (EU blind hiring) | Medium | Affinda offers redacted PDF; Textkernel only redacts HTML. |
| 11 | Projects, publications, awards, references, volunteer sections | Medium | Very low | Present in RChilli, Affinda and JSON Resume (unverified). |
| 12 | Raw plus normalised value pairs (title_raw → title_normalised) | Medium | Low | Matches Affinda and RChilli. |
| 13 | More input formats: DOC, RTF, ODT, HTML, TXT; .eml and .msg | Medium | Medium (DOC and MSG need converters) | Textkernel and Affinda list most of these. |
| 14 | Duplicate detection (file hash plus identity hash per tenant) | Medium | Low | Affinda `rejectDuplicates`. |
| 15 | SDKs (Python, TS) generated from OpenAPI; Postman collection; sandbox keys | Medium | Low–Medium | Affinda ships four SDKs. Generating from an OpenAPI spec is cheap. |
| 16 | Batch or bulk upload (ZIP or multi-file to async jobs) | Medium | Low once async exists | Builds on #6. |
| 17 | Custom fields or prompt-defined extraction per tenant | Medium | Medium | Textkernel FlexRequests and Affinda field prompts. Natural for an LLM parser. |
| 18 | Output adapters: JSON Resume, HR-JSON, Europass export | Low–Medium | Low–Medium | Helps interoperability. Schemas need verifying first. |
| 19 | Published per-field accuracy eval (synthetic multilingual set, ResumeBench if available) | Medium (trust) | Medium | No incumbent publishes per-field metrics. |
| 20 | Zapier or Make apps | Low–Medium | Medium | Eden AI uses Make. Do this after webhooks exist. |
| 21 | Geocoding (lat/lon) | Low–Medium | Low | Textkernel Geocoder. |
