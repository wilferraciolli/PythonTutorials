# Regulation applying to a CV/résumé parsing API sold in the EU, UK, Cyprus and Brazil (as of Dec 2026)

Scope assumed: a solo developer's API extracts structured fields from CVs with an LLM (Groq / Cloudflare Workers AI; processing may happen in the US). It stores nothing, offers an anonymise option, deliberately skips date of birth, gender, nationality and photos, and never scores, ranks or matches. Buyers are ATS vendors, job boards and recruitment agencies.

Status key: **[ENACTED]** = law in force or adopted. **[PROPOSED]** = bill or draft not yet law. **[DRAFT GUIDANCE]** = non-binding and not final. **[SLIPPED]** = a statutory or announced date that was missed or moved.

Verification caveat: I could not retrieve the EUR-Lex text of the Omnibus amending regulation or the Commission's draft guidelines PDF directly. Points marked "secondary" come from law-firm or compliance-vendor summaries. Check them against EUR-Lex (consolidated CELEX 02024R1689-20260727, as cited by one source) before putting them in a customer-facing memo.

---

## 1. EU AI Act: is a pure CV parser in scope, which derogations apply, what are the dates after the Omnibus, and what must the seller document?

### Takeaway
A CV parser sold for recruitment sits inside the wording of Annex III point 4(a): it is "intended to be used for the recruitment or selection of natural persons" and is arguably part of "analys[ing] ... job applications". So the default answer is presumptively high-risk. The vendor can rebut that through the Art. 6(3) derogations: point (a) narrow procedural task and point (d) preparatory task. The rebuttal only works if the system does not profile, and the seller must still document the assessment and register it in the EU database (Art. 6(4), Art. 49(2)). The Digital Omnibus on AI [ENACTED, OJ 24 Jul 2026, in force 27 Jul 2026, per secondary sources] moved Annex III high-risk obligations from 2 Aug 2026 to **2 Dec 2027** [SLIPPED]. The Art. 6(3) documentation and registration route survived, with trimmed Annex VIII fields. The Commission's Art. 6 guidelines were due 2 Feb 2026 but only appeared as a **draft on 19 May 2026** [SLIPPED; DRAFT GUIDANCE]. The final version is expected by the end of 2026. I could not confirm whether it has been adopted.

### Cited Findings

**Legal text (Regulation (EU) 2024/1689) [ENACTED]** — [EUR-Lex AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
- **Annex III point 4(a):** "AI systems intended to be used for the recruitment or selection of natural persons, in particular to place targeted job advertisements, to analyse and filter job applications, and to evaluate candidates."
- **Art. 6(3) derogation.** An Annex III system "shall not be considered to be high-risk where it does not pose a significant risk of harm to the health, safety or fundamental rights of natural persons, including by not materially influencing the outcome of decision making". One of four conditions must be met:
  - (a) "perform a narrow procedural task";
  - (b) "improve the result of a previously completed human activity";
  - (c) detect decision-making patterns or deviations without replacing or influencing a prior human assessment "without proper human review";
  - (d) "perform a preparatory task to an assessment relevant for the purposes of the use cases listed in Annex III".
- **Profiling override (Art. 6(3), last subparagraph):** "an AI system referred to in Annex III shall always be considered to be high-risk where the AI system performs profiling of natural persons." "Profiling" carries the GDPR Art. 4(4) meaning: automated processing "to evaluate certain personal aspects ... in particular to analyse or predict aspects concerning that natural person's performance at work ... reliability, behaviour..." — [EUR-Lex GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- **Art. 6(4).** A provider that considers an Annex III system not high-risk "shall document its assessment before that system is placed on the market or put into service". It is subject to the Art. 49(2) registration obligation, and it must hand over the documentation when a national competent authority asks. — [EUR-Lex AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
- **Art. 25(4) (value chain).** A provider of a high-risk system and any third party supplying "tools, services, components or processes that are used or integrated in a high-risk AI system" must agree in writing on the information, capabilities, technical access and other assistance needed for compliance. This is the clause ATS buyers will invoke if they build ranking on top of the parser. — [EUR-Lex AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
- **Art. 4 AI literacy** has applied since 2 Feb 2025. The Omnibus softened it: providers and deployers now must "support the development of AI literacy among their staff" rather than ensure "a sufficient level". — [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/)

**Commission draft high-risk guidelines (19 May 2026) [DRAFT GUIDANCE; SLIPPED from the 2 Feb 2026 Art. 6(5) deadline]**
- Published as a draft on 19 May 2026, in three documents (general principles; Art. 6(1); Art. 6(2)/Annex III). Not binding. Consultation ran to 23 Jun 2026, and final adoption was expected by the end of 2026. — [Osborne Clarke](https://www.osborneclarke.com/insights/european-commission-publishes-draft-ai-act-guidelines-high-risk-classification-and); [DLA Piper](https://www.dlapiper.com/en/insights/publications/2026/06/eu-commission-draft-guidelines-on-classification-of-high-risk-ai-systems-key-points); [Hunton](https://www.hunton.com/privacy-and-cybersecurity-law-blog/european-commission-releases-draft-ai-act-guidelines-on-high-risk-ai-under-the-eu-ai-act); [Freshfields](https://www.freshfields.com/en/our-thinking/blogs/technology-quotient/eu-ai-act-unpacked-32-draft-commission-guidelines-on-high-risk-ai-implicati-102n1bn)
- **Worked examples for point 4 (draft s.3.4.2), as reproduced by Modulos:**
  - Out of the Art. 6(3) route: an "automated job matching and ranking tool" that compares CV data to job descriptions and outputs "quantitative scores, rankings" is in 4(a), and Art. 6(3) is not available.
  - Profiling cases: background checks that output risk scores count as profiling, so they are always high-risk.
  - Inside the Art. 6(3) route: "scheduling interviews" is in 4(a), but Art. 6(3)(a) can apply.
  - A job-description generator working from a human-defined task and skills list can use Art. 6(3) as a narrow procedural task if there is no profiling. It is high-risk if it generates the qualifications itself or evaluates CVs against the description.
  - Outside 4(a) altogether: a tool that only flags discriminatory wording in job ads.
  - To fall under 4(a), a system must "relate to or impact the substance of the recruitment process" (para. 245).
  - Source: [Modulos – Commission draft worked examples](https://docs.modulos.ai/frameworks/eu-ai-act/commission-guidance/high-risk-examples)
- **No CV-parsing example in point 4.** The draft has no worked example of CV parsing or data extraction under point 4. — [Modulos](https://docs.modulos.ai/frameworks/eu-ai-act/commission-guidance/high-risk-examples)
- **Closest analogies from other sections of the draft:**
  - A system that "classif[ies] applications into predefined categories and flag[s] duplicates" (point 3(a)) can use Art. 6(3)(a).
  - A system that "collects and pre-sorts prior convictions" to prepare a file (point 6(d)) can use Art. 6(3)(d).
  - Transcribing interviews or producing "neutral summaries" (point 7(c)) can use Art. 6(3)(d), unless it adds assessments such as credibility.
  - Anonymising or pseudonymising judicial decisions is an "ancillary administrative activit[y]" outside point 8(a).
  - Source: [Modulos](https://docs.modulos.ai/frameworks/eu-ai-act/commission-guidance/high-risk-examples)
- **Secondary commentary (unverified against the primary text):**
  - The draft treats CV scoring, ranking and shortlisting as high-risk, while "CV databases organised for search without scoring" fall outside.
  - CV parsing and credential verification can fall outside if they stay procedural or preparatory.
  - A 20-of-200 shortlisting tool is not preparatory.
  - Sources: [Modulos blog](https://www.modulos.ai/blog/eu-ai-act-annex-iii-draft-guidelines-what-changed/); [ishighriskai](https://ishighriskai.com/ai-act-recruitment-hr); [recruitmentads.com](https://recruitmentads.com/resources/guides/eu-ai-act-recruitment)

**Digital Omnibus on AI [ENACTED per secondary sources]**
- **Legislative path:** provisional agreement 6/7 May 2026; Council representatives confirmed it 13 May; Parliament endorsed it 16 Jun 2026; Council adopted it 29 Jun 2026. Reported as Regulation (EU) 2026/1744, OJ 24 Jul 2026, in force 27 Jul 2026. — [Bird & Bird](https://www.twobirds.com/en/insights/2026/digital-omnibus-on-ai-provisional-agreement-reached-at-the-may-trilogue); [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/); [Lewis Silkin, 27 Jul 2026](https://www.lewissilkin.com/insights/2026/07/27/the-digital-omnibus-on-ai-enters-into-force-today-102nedo); [Modulos](https://www.modulos.ai/blog/eu-ai-act-omnibus-now-law)
- **New dates:**
  - Stand-alone Annex III high-risk obligations move from 2 Aug 2026 to **2 Dec 2027**.
  - Annex I embedded systems move from 2 Aug 2027 to **2 Aug 2028**.
  - GPAI obligations (Arts. 51–56) are unchanged and have applied since 2 Aug 2025.
  - The Art. 50 transparency obligations stayed on 2 Aug 2026.
  - Sources: [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/); [William Fry](https://www.williamfry.com/knowledge/eu-ai-act-omnibus-deal-reached-postponed-deadlines-watermarking-compromise-and-the-nudificiation-prohibition/); [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-eu-ai-act-omnibus-vii-deadline-delay-20260/)
- **Art. 49(2) registration:**
  - The Commission had proposed deleting registration for self-assessed Art. 6(3) systems [PROPOSED, then rejected]. The co-legislators reinstated it, so registration is retained with simplified Annex VIII Section B content.
  - One source says the deleted fields are the short grounds for the non-high-risk conclusion and the Member States of availability. Other sources do not specify which fields went.
  - The Art. 6(4) documentation duty remains.
  - Sources: [Modulos](https://www.modulos.ai/blog/eu-ai-act-omnibus-now-law); [simpleact.eu](https://simpleact.eu/digital-omnibus-ai-act). Pinsent Masons still describes the deletion as a proposal, which predates the final text: [Pinsent Masons](https://www.pinsentmasons.com/out-law/analysis/ai-omnibus-for-businesses)
- **Bias-detection data:** the Omnibus extends the legal basis for processing special category data for bias detection to all AI systems and GPAI models, "subject to a strict necessity standard". — [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/)

### Inferences
- **Provider vs deployer.** The seller is the AI Act **"provider"** (Art. 3(3)) of an AI system placed on the EU market under its own name. Calling an LLM API does not make it a GPAI model provider. The customers (ATS, job boards, agencies) are deployers, or become providers themselves if they integrate the parser into their own high-risk ranking or matching system under their own name. In that case the parser vendor is a component supplier under Art. 25(4) and will be asked for written technical information.
- **Strength of the Art. 6(3) case.** The case for (a) narrow procedural task and/or (d) preparatory task is strong but not certain:
  - The output is a transcription of what the candidate wrote into a schema, a human or downstream system then evaluates it, and nothing is filtered out.
  - The draft guidance's analogies (classifying applications into predefined categories, neutral summaries, pre-sorting records into a file, anonymisation as ancillary) support this.
  - The design choices (no DOB, gender, nationality or photo; no scores or ranks) are exactly the features that keep it on the right side of "materially influencing the outcome".
- **Profiling is the main trap.** Any feature that *evaluates* the person breaks Art. 6(3) completely, because profiling makes the system always high-risk. Examples:
  - inferred seniority level, or "skill proficiency" ratings;
  - computed "years of experience" used as a filter;
  - "strengths/weaknesses" summaries;
  - job-title normalisation to a seniority band;
  - language-level estimation;
  - gap detection flagged as a risk.
  - Normalising a stated skill to a taxonomy is lower risk than inferring an unstated one. The memo should list every output field and justify each one as extraction, not evaluation.
- **Intended purpose and marketing.** Classification follows the "intended purpose" (Art. 3(12)), including marketing materials. Advertising "faster screening" or "filter candidates by skills" pulls the product toward "analyse and filter job applications". Terms of service should prohibit using the output for automated rejection without human review, or the vendor should at least disclaim that use.
- **Art. 6(3) seller pack before the system is placed on the market:**
  1. A written classification memo mapping the system to Annex III 4(a), the chosen Art. 6(3) condition(s), and a no-profiling analysis field by field.
  2. Registration in the EU database under Art. 49(2) (simplified Annex VIII Section B).
  3. Keeping the memo for authorities.
  4. Re-assessing whenever features change.
- **Timing.** Registration and the high-risk obligations practically bite from 2 Dec 2027. Prudent vendors still prepare the memo now, because buyers ask for it in procurement.
- **If Art. 6(3) failed,** full provider obligations would apply from 2 Dec 2027:
  - Art. 9 risk management;
  - Art. 10 data governance;
  - Art. 11 / Annex IV technical documentation;
  - Art. 12 logging (this conflicts with "store nothing", so logs of system events without CV content would be needed);
  - Art. 13 instructions for use;
  - Art. 14 human oversight;
  - Art. 15 accuracy and robustness;
  - Art. 17 QMS (Omnibus SME/SMC simplifications reported but not verified here);
  - Art. 43 conformity assessment (internal control for Annex III point 4);
  - CE marking, EU declaration of conformity, Art. 49(1) registration, post-market monitoring.
- **GPAI downstream status.** The vendor is a "downstream provider" (Art. 3(68)) of a system built on third-party GPAI models (e.g. Llama, Qwen or GPT-OSS weights served by Groq or Workers AI).
  - The GPAI obligations sit with the model provider. Under Art. 53(1)(b) the model provider must give downstream providers information and documentation, and the vendor can cite it in its model card.
  - The vendor only becomes a GPAI provider if it substantially modifies or fine-tunes a model. Per the Commission's July 2025 GPAI guidelines, as recalled (verify), the indicative threshold is more than one-third of the original training compute. Prompting does not count.
- **Art. 50 transparency** is unlikely to apply. There is no direct interaction with natural persons, and structured extraction output is not "synthetic content" in the Art. 50(2) sense. Art. 50(2) also exempts systems that do "not substantially alter the input data". This should be stated in the memo.

### Gaps
- The verbatim text of Regulation (EU) 2026/1744, the exact Annex VIII fields removed, and any SME/small-mid-cap reliefs. The EUR-Lex text was not retrieved.
- Whether the final Commission Art. 6 guidelines were adopted by Dec 2026, and whether they added a CV-parsing example. Nothing dated after the June 2026 consultation was found.
- The status of the EU database for Art. 49(2) registrations (is it operational for registrations ahead of Dec 2027?). Not researched.
- The GPAI guidelines' compute threshold is from memory and was not re-verified in this session.

---

## 2. GDPR: processor role, Art. 28, special category data, US transfers, retention, DPIA, Art. 22

### Takeaway
For the customer's candidate data, the vendor is an Art. 28 **processor** and must sign a DPA with every customer. Groq and Cloudflare are **sub-processors**, and the customer must authorise them. The transfer route to Groq is the **EU SCCs, not the DPF**: Groq's DPA relies on SCC Modules 2/3 plus the UK Addendum. The DPF still stands in Dec 2026: the General Court upheld it on 3 Sep 2025, and the appeal C-703/25 P is pending. Special category data will inevitably appear in free-text CVs, so an Art. 9 condition is needed. That is the controller's job, but the processor's design (dropping or redacting fields) is evidence of Art. 25 compliance. Art. 22 is not triggered by extraction alone, but SCHUFA shows a third-party output can become the "decision" if it plays a determining role.

### Cited Findings
- **Art. 28 DPA terms.** Art. 28(3) requires a contract covering:
  - processing only on documented instructions;
  - confidentiality;
  - Art. 32 security;
  - sub-processor conditions (prior specific or general written authorisation, notice of changes, right to object), with obligations flowed down;
  - assistance with data-subject rights and with Arts. 32–36 (including DPIAs);
  - deletion or return at the end;
  - audits and information.
  - Art. 28(2) requires authorisation for sub-processors, and Art. 28(4) imposes equivalent obligations on them.
  - Source: [EUR-Lex GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- **Special category data.** Art. 9(1) prohibits processing special category data (health, religious beliefs, trade-union membership, racial or ethnic origin, sex life or sexual orientation, etc.) unless Art. 9(2) applies. In employment, Art. 9(2)(b) (employment law obligations, authorised by Union or Member State law) and 9(2)(a) (explicit consent) are the usual routes. — [EUR-Lex GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- **Art. 22 and Recital 71.** Art. 22(1) covers decisions "based solely on automated processing, including profiling" with legal or similarly significant effects. Recital 71 gives "e-recruiting practices without any human intervention" as an example. — [EUR-Lex GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- **SCHUFA.** CJEU C-634/21 (7 Dec 2023) held that automated generation of a probability value by a third party is a "decision" under Art. 22 where a third party to whom it is transmitted "draws strongly" on it. — [CURIA C-634/21](https://curia.europa.eu/juris/liste.jsf?num=C-634/21)
- **DPF status [ENACTED adequacy decision, under challenge]:**
  - The Commission's adequacy decision of 10 Jul 2023 was upheld by the General Court in T-553/23 *Latombe v Commission* on 3 Sep 2025.
  - The appeal C-703/25 P was lodged 31 Oct 2025 on points of law. No judgment was reported as of Oct 2026, and a ruling is projected for 2027 or later.
  - An appeal does not suspend the decision.
  - noyb has signalled a separate challenge; whether it was filed is unconfirmed.
  - Sources: [EDPL](https://edpl.lexxion.eu/article/EDPL/2026/1/15); [Captain Compliance](https://captaincompliance.com/education/latombe-pleas-in-eu-us-data-privacy-framework-appeal-published-in-eu-official-journal/); [continentalbrief](https://continentalbrief.org/eu-us-data-privacy-framework-status); [secureprivacy](https://secureprivacy.ai/blog/is-the-eu-us-data-privacy-framework-at-risk-the-ftc-ruling-explained-2026)
- **Groq DPA (effective 15 Oct 2025):**
  - Groq acts as processor or sub-processor.
  - **EU SCCs** are deemed executed "to the extent legally required": Module 2 (C2P) and Module 3 (P2P), with Clause 9 general authorisation and Irish law and forum.
  - **UK:** the "International Data Transfer Addendum to the EU SCCs".
  - **Swiss:** the SCCs adapted for the FADP.
  - Data may be processed "to and in the United States and other countries".
  - Retention is "for the time period needed to accomplish the purposes of Processing".
  - Deletion on request at termination, within a maximum of 180 days, with backups isolated.
  - The sub-processor list is at trust.groq.com/subprocessors.
  - The DPA does not mention the DPF.
  - Source: [Groq DPA](https://console.groq.com/docs/legal/customer-data-processing-addendum)
- **Groq retention and ZDR:** Groq's docs describe default 30-day retention and a customer-enabled Zero Data Retention setting. A third-party review says ZDR terms are negotiated with sales rather than documented in the DPA. — [Groq "Your data"](https://console.groq.com/docs/your-data); [Meetily](https://meetily.ai/llm-privacy/groq) (secondary; conflict unresolved)
- **DPIA (Art. 35):**
  - A DPIA is required where processing is "likely to result in a high risk". EDPB-endorsed WP248 criteria include evaluation/scoring, sensitive data, vulnerable data subjects (employees and applicants) and innovative technology. Recruitment AI typically meets two or more criteria.
  - The DPIA is the controller's duty, and the processor must assist (Art. 28(3)(f)).
  - Sources: [EUR-Lex GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj); [EDPB WP248 rev.01](https://ec.europa.eu/newsroom/article29/items/611236)

### Inferences
- **Roles.** Processor for the customer's CV data. Controller only for the vendor's own account, billing and abuse data. Never use CV content to improve prompts or models without a separate controller basis; doing so would make the vendor a controller and break the "stores nothing" claim.
- **"Stores nothing" must be true end to end, or qualified.** Groq's default 30-day retention (unless ZDR is enabled), Cloudflare logs, and error tracking or request logging (Sentry, Workers logs) all count as storage. The retention statement should name each layer and its retention period, and confirm that ZDR is enabled on Groq.
- **Transfers.** The vendor's DPA with customers needs:
  - EU SCC Module 2 where the vendor is outside the EEA (C2P). If the vendor is EEA-established, the onward transfer to Groq is covered by Module 3 in Groq's DPA.
  - A transfer impact assessment (TIA) summary.
  - For Workers AI, an option to pin processing to the EU, if Cloudflare's regional services or data localisation suite are available for Workers AI (not verified).
  - DPF reliance is possible only for sub-processors that are actually DPF-certified, and Groq does not invoke it. SCCs are the resilient fallback if *Latombe* succeeds on appeal.
- **Special category data.** The vendor cannot stop candidates from writing "member of X union", "wheelchair user" or "church volunteer". Options:
  - (i) A "sensitive-data redaction" mode that drops or masks such passages (an Art. 25 privacy-by-design point and a selling point).
  - (ii) Contract wording making the customer responsible for the Art. 9 condition and for not instructing extraction of special category data.
  - (iii) A schema that has no fields for them.
  - The deliberate exclusion of DOB, gender, nationality and photos supports both GDPR data minimisation (Art. 5(1)(c)) and equality-law risk reduction.
- **Art. 22.** Extraction alone is not a decision. However, if a customer auto-rejects on a parsed field (e.g. "no degree found"), a parsing error could be the determining factor in an Art. 22 decision, and SCHUFA-style reasoning could reach the vendor's output. The DPA and terms should require human review and give an accuracy and limitations statement.

### Gaps
- Groq's DPF certification status was not found. Its DPA relies on SCCs, so this is probably moot.
- Cloudflare's DPF certification and Workers AI regional pinning were not verified in this session.
- No EDPB guidance specific to recruitment AI or CV parsing was found. The EDPB Opinion 28/2024 on AI models is relevant to training, not to inference-only parsing (not fetched).

---

## 3. UK: ICO audit findings, Data (Use and Access) Act 2025, Equality Act 2010, transfers

### Takeaway
The UK has no AI Act equivalent. The binding regime is UK GDPR / DPA 2018 as amended by the **Data (Use and Access) Act 2025** [ENACTED]. Its new Arts. 22A–22D on automated decision-making came into force on **5 Feb 2026**. They permit solely-automated significant decisions subject to safeguards, and keep a near-prohibition only where special category data is used. The ICO's Nov 2024 recruitment audit report is the de facto checklist buyers will use: data minimisation, DPIA, clear controller/processor roles, bias and accuracy testing, and no inferring of protected characteristics.

### Cited Findings
- **ICO audit outcomes report (6 Nov 2024):**
  - Consensual audits ran Aug 2023 – May 2024 on sourcing, screening and selection tools.
  - The ICO made 296 recommendations and 42 advisory notes, all accepted by the audited organisations.
  - Recommendations for providers include: assess "the minimum personal information required to develop, train, test, and operate AI tools"; complete a DPIA early, even where acting as processor; monitor fairness, accuracy and bias.
  - Findings included "unnecessary collection of personal data" and a lack of accuracy testing.
  - The report says providers should consider whether EU AI Act requirements apply to them.
  - The ICO also published key questions for buyers.
  - Sources: [ICO news release](https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2024/11/ico-intervention-into-ai-recruitment-tools-leads-to-better-data-protection-for-job-seekers); [ICO report PDF](https://cy.ico.org.uk/media2/migrated/4031620/ai-in-recruitment-outcomes-report.pdf); [ICO buyer questions](https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2024/11/thinking-of-using-ai-to-assist-recruitment-our-key-data-protection-considerations); [Hunton](https://www.hunton.com/privacy-and-cybersecurity-law-blog/uk-ico-publishes-report-on-audit-of-ai-recruitment-tools); [Slaughter and May](https://thelens.slaughterandmay.com/post/102jo0c/ai-in-recruitment-ico-publishes-recommendations); [Pinsent Masons](https://www.pinsentmasons.com/en-gb/out-law/news/ico-data-protection-recommendations-ai-recruitment-tool)
- **DUAA 2025 commencement:**
  - The main Part 5 data protection changes, including ADM, came into force on 5 Feb 2026.
  - Art. 22 is replaced by Arts. 22A–22D. The general prohibition now applies only where significant decisions are based on special category data. Otherwise, safeguards apply under Art. 22C: information, the ability to contest and make representations, and human intervention.
  - Example commencement instrument: S.I. 2026/82.
  - Sources disagree slightly on which commencement regulation carries which date. The complaints-handling regime was reported to start 19 Jun 2026.
  - Sources: [GOV.UK commencement plans](https://www.gov.uk/guidance/data-use-and-access-act-2025-plans-for-commencement); [GOV.UK changes guidance](https://www.gov.uk/guidance/data-use-and-access-act-2025-data-protection-and-privacy-changes); [DLA Piper Feb 2026](https://privacymatters.dlapiper.com/2026/02/uk-commencement-of-the-data-protection-provisions-in-the-data-use-and-access-act/); [HSF Kramer](https://www.hsfkramer.com/en_US/notes/data/2026-posts/uk-data-protection-and-privacy-reform-goes-live-what-you-need-to-know); [legislation.gov.uk Sch. 6 para 3](https://www.legislation.gov.uk/ukpga/2025/18/schedule/6/paragraph/3)
- **UK transfers:** Groq uses the UK Addendum to the EU SCCs for UK transfers. — [Groq DPA](https://console.groq.com/docs/legal/customer-data-processing-addendum)

### Inferences
- **ADM under DUAA.** The parser does not itself make "significant decisions", so Art. 22A–D duties sit with the recruiter. A customer that auto-rejects on parsed fields needs the Art. 22C safeguards. If any special category data feeds the decision, it falls back to the stricter regime. The vendor's sensitive-data redaction mode helps customers stay out of that.
- **Equality Act 2010.** Liability for discrimination in recruitment sits primarily with the employer or agency (s.39 employers; s.55 employment service-providers, which may capture job boards and agencies). A vendor could face accessory liability under s.111 (instructing or causing) or s.112 (knowingly helping a contravention). This is my reading of the statute, not sourced to case law.
- **Indirect discrimination risk (s.19).** The risk lies in extraction quality differing by group: worse parsing of non-UK name formats, non-Latin scripts, non-standard CV layouts, or career gaps (maternity, disability). Excluding DOB, gender and nationality reduces direct-discrimination vectors, but a parsing-accuracy bias test across languages and formats is the evidence buyers and the ICO expect.
- **Do not infer protected characteristics** (e.g. gender from first name, age from graduation year). The ICO audit flagged inference of protected characteristics. This is widely reported in secondary commentary; Hunton's summary did not confirm it, so check it in the report PDF.
- **UK transfer pack.** Use the IDTA or the UK Addendum to the EU SCCs. The UK–US "data bridge" (UK Extension to the DPF, since 12 Oct 2023) only applies to US recipients certified under the UK Extension (from memory, not re-verified this session).

### Gaps
- The full text of the ICO's seven key recommendations, including any explicit finding about inferring gender or ethnicity from names. Only partial summaries were retrieved.
- Whether the ICO has issued post-DUAA updated ADM or recruitment guidance in 2026. Not searched.

---

## 4. Brazil: LGPD, ANPD, PL 2338/2023, international transfers

### Takeaway
LGPD (Lei 13.709/2018) [ENACTED] applies to processing of personal data of individuals in Brazil, or of data collected in Brazil, wherever the processor is located. The vendor is an **operador** (processor) for Brazilian customers. Transfers to US LLM providers need an Art. 33 mechanism. In practice that means ANPD **standard contractual clauses under Resolução CD/ANPD 19/2024**, adopted verbatim. The grace period ended **23 Aug 2025**. Brazil's AI bill **PL 2338/2023 is still [PROPOSED]**. The Senate approved it in Dec 2024. As of the last record found (27 Oct 2026), it was still "Aguardando Parecer" in the Câmara special committee, after five or more missed vote dates [SLIPPED]. The Senate text lists AI used for recruitment and selection as high-risk.

### Cited Findings
- **Res. 19/2024 SCCs.** Clauses must be incorporated "integralmente ... sem alterações". The adaptation period ended 23 Aug 2025, one year after publication. Firms that chose SCCs and missed the deadline face enforcement (fiscalização). The ANPD does not recognise foreign SCCs as equivalent. Alternatives are ANPD-approved specific clauses or binding corporate rules (normas corporativas globais). International transfers are on the ANPD's enforcement radar. — [Mattos Filho](https://www.mattosfilho.com.br/?p=115485); [Mayer Brown, Aug 2025](https://www.mayerbrown.com/pt/insights/publications/2025/08/end-of-grace-period-implementation-of-brazils-standard-contractual-clauses-in-international-transfers-of-personal-data); [Migalhas](https://www.migalhas.com.br/quentes/449475/envio-de-dados-ao-exterior-entra-no-radar-fiscalizatorio-da-anpd); [ANPD international transfer page](https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados/international-affairs)
- **ANPD AI sandbox.** A regulatory sandbox on machine-learning AI focused on algorithmic transparency; a monitoring cycle started 18 Mar 2026. No suspension of rules applies to participants. No recruitment-specific ANPD guidance was found. — [ANPD "Por que IA?"](https://www.gov.br/anpd/pt-br/assuntos/projetos-acoes-iniciativas/sandbox/por-que-inteligencia-artificial)
- **PL 2338/2023 [PROPOSED]:**
  - The Senate approved Sen. Eduardo Gomes' substitute text, and it went to the Câmara (Senate autógrafo dated 17 Mar 2025).
  - In the Câmara special committee, Luisa Canziani (PSD-PR) presides and Aguinaldo Ribeiro (PP-PB) is rapporteur.
  - An expected 19 May 2026 committee vote and 27 May plenary vote did not happen.
  - On 24 Aug 2026 the rapporteur deferred the vote until after the October elections, with an end-of-year vote hoped for.
  - The tramitação record, last updated 27 Oct 2026, showed "Aguardando Parecer".
  - Sources: [Senado – PL 2338](https://www25.senado.leg.br/web/atividade/materias/-/materia/157233); [IRIB](https://www.irib.org.br/?p=99212); [IA Wiki (accessed 5 Nov 2026)](https://ia.wiki.br/direito-e-regulacao/pl-2338-2023); [Instituto Brasileiro de IA, Oct 2026](https://institutobrasileiro.ia.br/artigos/pl-2338-2023-onde-esta-o-projeto-de-lei-de-ia/); [Grownt](https://grownt.tech/pl-da-ia-avanca-na-camara-mas-redata-e-impasse-com-o-senado-travam-o-calendario/); [desinformante](https://desinformante.com.br/votacao-do-marco-da-ia-fica-para-2026-em-meio-a-impasses-politicos-e-criticas-ao-texto/)
- **High-risk list:** PL 2338 classifies AI used for recruitment and candidate selection decisions as high-risk, with extra governance such as algorithmic impact assessment and logging. — [BMA Law](https://www.bmalaw.com.br/conteudo/blockchain-inovacao/artigos-e-noticias/projeto-de-lei-sobre-inteligencia-artificial-e-apresentado-no-senado-federal/pdf) (exact article number in the Senate-approved text not verified; commonly cited as Art. 14)

### Inferences
- **LGPD mechanics for a parser (statutory, from LGPD text):**
  - The legal basis (Art. 7, e.g. pre-contractual procedures or legitimate interest) is the customer's (controlador) responsibility.
  - Sensitive data (Art. 5 II and Art. 11) covers racial or ethnic origin, religion, political opinion, union membership, health and sex life. Its bases are narrower, and legitimate interest is not available. The same redaction logic as under GDPR applies.
  - Art. 20 gives a right to request review of decisions taken solely by automated processing, including profiling for professional profile. This is relevant to customers that auto-filter.
  - Art. 39 requires the operador to follow the controller's instructions.
  - Art. 37 requires processing records. ANPD Res. 2/2022 relaxes this for small agents but excludes high-risk processing, which "large-scale" or innovative-technology processing may trigger.
  - Source for the statute: [LGPD – Planalto](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
- **Transfers to the US.** Brazil has no adequacy decision for the US. The vendor should either put the ANPD SCCs (verbatim) into its customer contract or have the customer do so, and confirm whether Groq or Cloudflare offer ANPD clauses (not verified).
- **If PL 2338 passes with the Senate list,** a parser may face a Brazil-specific high-risk test with no direct equivalent to Art. 6(3). Monitor the Câmara text for a "preparatory/procedural" carve-out. The Senate text had exceptions, but I did not verify them.

### Gaps
- The verbatim high-risk item wording and article number in the Senate-approved PL 2338 text, and any Câmara substitute (none presented as of 27 Oct 2026).
- Whether Groq or Cloudflare offer ANPD Res. 19/2024 SCCs.
- No ANPD guidance specific to recruitment or CV processing was found.

---

## 5. Cyprus: Commissioner for Personal Data Protection

### Takeaway
Cyprus applies GDPR plus Law 125(I)/2018 [ENACTED]. No dedicated Commissioner guidance on CV retention or recruitment AI was found. The relevant signal is enforcement on **data minimisation in job applications**: a Feb 2024 order on salary-history questions. Retention periods come from employers' own policies (commonly around 6 months for unsuccessful candidates), not from a regulator rule.

### Cited Findings
- **Order of 21 Feb 2024.** The Commissioner found a breach of GDPR Art. 5(1)(c) where a company's standard application form asked for previous salaries. The company was ordered to collect them only for managerial or senior roles and not at the initial stage, and to report within two months. No fine was reported. The complaint came via the Department of Labour Relations. — [Ius Laboris / Legal500](https://www.legal500.com/intelligence/cyprus/privacy/ius-laboris-workplace-data-privacy-update-no-3-march-2025)
- **Enforcement posture.** A Q1 2026 law-firm update reports the Commissioner moving toward reprimands and fines in more cases. It also reports that no Cyprus-specific AI/GDPR guidance had been issued. — [VLO Law](https://vlolawfirm.com/legal-updates/cyprus-2026-q1-data-protection) (single source)
- **Retention practice.** One Cypriot employer policy keeps recruitment data for no more than 6 months; others refer to internal retention policies. — [UoL Cyprus](https://www.uol.ac.cy/en/potential-employees-policy/); [Deloitte Cyprus](https://www2.deloitte.com/cy/en/legal/gdpr-candidate-privacy-notice.html)

### Inferences
- Zero retention puts the vendor well inside any Cyprus retention expectation. The minimisation decision supports the design choice of extracting only job-relevant fields. A configurable field allow-list per customer would let Cypriot customers drop fields such as salary history.
- Cyprus is a likely EU establishment for a solo developer. If so, the vendor's lead authority would be the Cyprus Commissioner, and the AI Act national market-surveillance authority is whatever Cyprus designated. I did not determine which body that is.

### Gaps
- The Commissioner's own website (dataprotection.gov.cy) was not retrieved, so a specific recruitment guidance note may exist that I did not find.
- Cyprus's designated AI Act competent authorities.

---

## 6. Practical compliance pack and procurement asks

### Takeaway
Buyers (especially ATS vendors that may themselves be high-risk AI providers from Dec 2027) will want evidence that maps to GDPR Art. 28, AI Act Art. 6(3)/6(4)/25(4), the ICO audit findings and Brazil's SCCs. A small vendor can cover most of it with about ten documents.

### Cited Findings
- The ICO published "key questions" for organisations procuring AI recruitment tools. Buyers are told to get clear assurances from providers on DPIA, lawful basis, roles, minimisation, bias and accuracy, transparency, and retention. — [ICO](https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2024/11/thinking-of-using-ai-to-assist-recruitment-our-key-data-protection-considerations)
- Art. 25(4) AI Act requires a written agreement between a high-risk provider and suppliers of integrated components on information, capabilities and technical access. — [EUR-Lex AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
- Art. 28(3)(f) GDPR requires processors to assist controllers with DPIAs. — [EUR-Lex GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj)

### Inferences (recommended pack)
1. **DPA**, covering Art. 28(3) in full, with these annexes:
   - EU SCC Module 2/3 as applicable;
   - UK Addendum / IDTA;
   - ANPD Res. 19/2024 clauses for Brazil;
   - Swiss FADP rider;
   - a TIA summary;
   - Annex II security measures.
2. **Sub-processor list:** Groq (US), Cloudflare (Workers AI / hosting), any logging or error tooling. Give each one's location, transfer mechanism and retention, plus a change-notice mechanism.
3. **Retention statement:** in-memory processing only, Groq ZDR enabled (attach evidence), Cloudflare log settings, and no training on customer data.
4. **AI Act classification memo:**
   - Annex III 4(a) analysis and the Art. 6(3)(a)/(d) reasoning;
   - a field-by-field no-profiling table;
   - an intended-purpose statement and prohibited uses (no automated rejection, no scoring);
   - the Art. 49(2) registration plan (before 2 Dec 2027) and a re-assessment trigger list;
   - notes on Art. 4 literacy, GPAI downstream status and Art. 50 non-applicability.
5. **Model / system card:**
   - underlying models and versions, and the providers' Art. 53 documentation;
   - schema; known limitations (languages, scripts, layouts, OCR);
   - accuracy metrics per field and per language;
   - hallucination controls (quote-back / span grounding);
   - change log.
6. **Bias and fairness statement:**
   - excluded attributes (DOB, gender, nationality, photo) and the rationale;
   - no inference of protected characteristics;
   - a parsing-accuracy parity test across name origins, languages, formats and career-gap CVs;
   - the anonymise mode and the special-category redaction mode.
7. **DPIA support pack:** a template DPIA section the customer can paste in (data flows, risks, mitigations), per Art. 28(3)(f) and the ICO's recommendation that providers do DPIAs too.
8. **Security summary:** encryption in transit, API key handling, rate limiting, prompt-injection handling (CVs are untrusted input), pen-test or vulnerability policy, breach notification SLA (e.g. 24–48 h to the customer, so they can meet the 72 h Art. 33 deadline).
9. **Art. 25(4) technical information sheet** for ATS customers building high-risk systems: output schema semantics, error rates, logging hooks, versioning and deprecation policy.
10. **Acceptable use / terms:** a prohibition on using outputs for solely automated rejection without human review (GDPR Art. 22 / UK Art. 22A–D / LGPD Art. 20) and on attempts to infer protected characteristics.

### Gaps
- No public survey of what ATS vendors actually ask CV-parsing suppliers in security questionnaires was found. The list above is inferred from legal obligations and ICO buyer guidance.
