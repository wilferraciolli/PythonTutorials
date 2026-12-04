# EU regulation- and market-driven API opportunities for a solo developer API vendor (as of Dec 2026)

Scope: EU-wide, excluding the UK. Cyprus is covered in a separate note. The research date is 2026-12-04. Many sources are vendor blogs or aggregators, and the conflicts between them are flagged. Dates that slipped are marked **[SLIPPED]**.

## 1. E-invoicing: ViDA and national B2B mandates, formats, vendors/prices, gaps

### Takeaway
E-invoicing is the strongest regulation-driven API market in the EU through 2030, and most national mandates are now live. Belgium (Jan 2026), Croatia (Jan 2026), Poland KSeF (Feb/Apr 2026), Greece (Mar 2026, slipped) and France (receive from Sept 2026) are in force, Germany's issuing obligation lands in 2027/2028 (possibly slipping), and ViDA makes e-invoicing the default for intra-EU B2B from July 2030. Full Peppol access points and CTC (clearance) connectors are crowded and certification-heavy. A small vendor's realistic opening is the "glue" layer: PDF to EN 16931 conversion, validation, XML to PDF visualisation, and ZUGFeRD/XRechnung generation. Cheap competitors already price that layer at €10–50/month.

### Cited Findings
**ViDA (EU level)**
- The Council adopted ViDA on 11 March 2025, and it was published in the OJ (L-series) on 25 March 2025. — [EC TAXUD](https://taxation-customs.ec.europa.eu/news/adoption-vat-digital-age-package-2025-03-11_en); [KPMG](https://kpmg.com/us/en/taxnewsflash/news/2025/03/tnf-eu-adoption-of-vat-in-digital-age-vida-package.html)
- From 1 Jan 2030, using e-invoices no longer requires the recipient's acceptance. From 1 July 2030, mandatory e-invoicing and near-real-time digital reporting (DRR) apply to intra-EU B2B transactions. Member states may mandate domestic e-invoicing without EU derogation. Existing domestic systems must converge on the EU standard (EN 16931) by 2035. Sources differ between Jan 2035 and July 2035. — [EC ViDA page](https://taxation-customs.ec.europa.eu/taxation/vat/vat-digital-age-vida_en); [PwC Malta](https://www.pwc.com/mt/en/publications/vat/digital-reporting-and-e-invoicing-in-the-eu.html); [Norton Rose Fulbright](https://nortonrosefulbright.com/de-de/wissen/publications/7f7569e5/vat-in-the-digital-age-vida-package-finally-adopted); [Deloitte BE](https://www.deloitte.com/be/en/services/tax/blogs/final-go-for-the-vida-package.html)
- The Commission's ViDA implementation strategy was published on 24 Sept 2025. — [EC ViDA page](https://taxation-customs.ec.europa.eu/taxation/vat/vat-digital-age-vida_en)

**National mandates (status as of late 2026)**
- **Belgium:** mandatory structured B2B e-invoicing between Belgian VAT-registered businesses from 1 Jan 2026, via Peppol (BIS 3.0). — [SPS Commerce](https://www.spscommerce.com/community/articles/e-invoicing-mandates-in-europe-the-2026-business-guide); [BPR Global](https://bprglobal.co/resources/compliance-guides/eu-e-invoicing-mandates/); [mediaatelier](https://www.mediaatelier.com/en/Posts/E-Invoices-Belgium/)
- **Germany:** all domestic B2B businesses must be able to receive EN 16931 e-invoices (XRechnung/ZUGFeRD) since 1 Jan 2025. Issuing becomes mandatory from 1 Jan 2027 for businesses with prior-year turnover above €800,000, and from 1 Jan 2028 for everyone. — [IHK Stuttgart](https://www.ihk.de/stuttgart/fuer-unternehmen/recht-und-steuern/steuerrecht/steuermeldungen/e-rechnungen-5864496); [Sage DE](https://www.sage.com/de-de/blog/e-rechnung-pflicht-2027/); [borncity](https://borncity.com/news/e-rechnung-ab-2027-pflicht-zunaechst-fuer-firmen-ueber-800-000-euro-umsatz/)
  - **[POSSIBLE SLIP]** A July 2026 Bundestag lobby-register entry on a draft regulation proposes moving the >€800k group from 1 Jan 2027 to 1 Jan 2028. I found no confirmation that it was enacted. — [Lobbyregister Bundestag](https://www.lobbyregister.bundestag.de/media/0c/38/817936/Lobbyregister-Regelungsvorhaben-Detailansicht-RV0027321-2026-07-22_11-32-48.pdf)
- **France:** live since 1 Sept 2026. All businesses must be able to receive via a *plateforme agréée* (PA), and large companies and ETIs must issue and e-report. SMEs and micro-enterprises must issue from 1 Sept 2027. — [economie.gouv.fr](https://economie.gouv.fr/actualites/facturation-electronique-entre-entreprises-coup-denvoi-de-la-reforme); [propulsebyca](https://propulsebyca.fr/comptabilite/facture/electronique/2026)
  - Launch day had about 149 PAs (Presse-citron). Dougs/AIFE counted 139 connected platforms at end of June. Fifteen days after launch, no new registrations had occurred in September. — [Presse-citron](https://www.presse-citron.net/facturation-electronique-entre-vigueur-aujourdhui-voici-149-plateformes-agreees-france/); [Dougs](https://www.dougs.fr/blog/point-etape-facturation-electronique/); [JDN](https://www.journaldunet.com/fintech/1554783-facturation-electronique-quinze-jours-apres-l-obligation-le-registre-ne-grandit-plus-il-se-corrige/)
  - No sanctions will apply until end of 2026. — [La Finance pour tous](https://www.lafinancepourtous.com/2026/08/26/facturation-electronique-une-nouvelle-obligation-pour-les-entreprises/)
  - France was originally planned for July 2024. The 2026/2027 schedule is itself the product of an earlier slip, which is background knowledge not re-verified here. Formats are Factur-X, UBL and CII.
- **Poland KSeF:** mandatory for large taxpayers from 1 Feb 2026 and for most other VAT payers from 1 Apr 2026. Micro-businesses (≤ PLN 10k gross monthly invoicing) can stay outside KSeF until end-2026, and that exemption ends 1 Jan 2027. — [SPS Commerce](https://www.spscommerce.com/community/articles/e-invoicing-mandates-in-europe-the-2026-business-guide); [imagetotable](https://imagetotable.ai/blog/europe-e-invoicing-mandate-timeline-2026-2027) (aggregators; KSeF has slipped repeatedly since 2024 per general knowledge)
- **Croatia (Fiscalization 2.0):** B2B e-invoicing for VAT-registered businesses from 1 Jan 2026, and non-VAT entities from 2027. One outlier source still lists "2027 planned". — [originstamp](https://originstamp.com/en/blog/reader/eu-e-invoicing-mandates-timeline-2026-2030); [edi-service.partners](https://edi-service.partners/en/aktuelles/e-invoicing-digital-reporting-requirements-in-europe-deadlines-for-2026-27/)
- **Greece [SLIPPED]:** the original dates were 2 Feb 2026 for entities with 2023 revenue above €1m and 1 Oct 2026 for all others. The start was moved to 2 Mar 2026 (announced 17 Feb 2026), with a transition window to 3 May 2026. Phase 2 is now reported as 2 Nov 2026, with transition to 31 Jan 2027. Invoices go via a certified e-invoicing provider or AADE's free timologio / myDATAapp. myDATA e-reporting was already mandatory. — [Deloitte GR](https://www.deloitte.com/gr/en/services/tax/perspectives/mandatory-b2b-e-invoicing-in-greece.html); [VATupdate](https://www.vatupdate.com/2025/10/02/greece-to-implement-mandatory-b2b-e-invoicing-for-large-companies-starting-february-2026); [Sovos](https://sovos.com/regulatory-updates/vat/greece-extends-b2b-e-invoicing-deadline/); [Taxually (Oct 2026)](https://www.taxually.com/blog/greece-b2b-e-invoicing-2026)
- **Spain Verifactu [SLIPPED, possibly twice]:** RDL 15/2025 (BOE 3 Dec 2025) moved Verifactu to 1 Jan 2027 for corporate income-tax payers and 1 Jul 2027 for everyone else. A further move to October 2028 is reported. One source cites "RDL 43/2026 of 24 November" with a 6 Oct 2028 date, while others describe it as only announced (Hacienda note of 5 Oct 2026) and not yet in the BOE. — [TeamSystem](https://teamsystem.es/magazine/verifactu-se-retrasa-2027/); [AVASK](https://avask.com/es/blog/verifactu/); [webpsilon](https://www.webpsilon.com/blog/verifactu-que-es-cuando-entra-en-vigor-y-a-quien-afecta/)
- **Spain Crea y Crece (B2B e-invoicing):** one source cites Real Decreto 238/2026, with dates of 6 Oct 2027 (larger companies) and 6 Oct 2028 (others). This is unverified against the BOE. — [webpsilon](https://www.webpsilon.com/blog/verifactu-que-es-cuando-entra-en-vigor-y-a-quien-afecta/)
- **Portugal / Italy:** not re-verified in this round (see Gaps).

**Vendors and prices**
- **Invopop** (official pricing page): the Dev plan is free with 200 "Pops"/month and 1 country. Pro costs €500/month in "Pro extras" plus a Pops bundle. Bundles run from €40/month (1,000 Pops) to €1,000/month (200k Pops). Each document costs 1 Pop plus a country cost (BE 3, FR 4, DE 1, GR 5, IT 3, PL 3, PT 3, ES 2). Each extra government app costs €300/month (the first is free), and Stripe/Chargebee integrations cost €200/month. Their worked example: Spain at 500 docs/month is €70/month. — [Invopop pricing](https://invopop.com/pricing.md)
- **Storecove** (Peppol AP API used by Zoho and others): quote-only, priced per transaction with volume tiers, plus a 30-day sandbox. An older listing shows "from €495/mo" (likely outdated, c. 2020). — [e-invoice.app](https://www.e-invoice.app/vendors/storecove); [Slashdot](https://slashdot.org/software/p/Storecove/); [Zoho KB](https://www.zoho.com/billing/kb/e-invoicing/belgium/payments-through-storecove-peppol.html)
- **e-invoice.be** (Peppol API): figures are secondhand. Starter is €29/month for 200 documents and Professional is €99/month for 1,000 documents. A Pro plan at €0.25/invoice (packages from €350) is also reported, as is "from €1/invoice", along with SDKs in several languages. — search summary of [SourceForge](https://sourceforge.net/software/product/e-invoice) and the integration listings; not verified on the vendor's own page.
- **Billit, Qvalia:** both have public pricing pages ([Billit](https://www.billit.eu/pricing), [Qvalia](https://qvalia.com/pricing)). I did not extract the figures.
- **Validation and conversion niche (direct competitors to a small vendor):**
  - NormAPI: free validator and validation API. Its free account includes 25 generated invoices/month, and paid plans start at €49/month. It generates XRechnung (UBL/CII) or ZUGFeRD PDFs from JSON.
  - Verax-Check: API Basic is €15/month for 1,500 validations and includes UBL↔CII and ZUGFeRD conversion.
  - RechnungsAPI.de: €9.99/month for up to 100 invoices. It converts PDF to ZUGFeRD/XRechnung and validates.
  - Apify actors: a validator from $4 per 1,000, and an e-invoice parser at $50 per 1,000.
  - Sources: [Capterra NormAPI](https://www.capterra.co.uk/software/1245121/NormAPI); [Capterra Verax Check](https://www.capterra.com/p/10043428/Verax-Check/); [Capterra RechnungsAPI](https://www.capterra.com/p/10037950/RechnungsAPI-de/); [Apify validator](https://apify.com/kamerozkan/xrechnung-xml-batch-validator-api); [Apify parser](https://apify.com/siccscha/e-invoice-parser)

### Inferences
- The developer's existing **invoice-extraction + OCR + HTML-to-PDF** stack maps directly onto five productisable endpoints:
  1. PDF/image invoice to EN 16931 JSON, then to UBL / CII / Peppol BIS 3.0 / XRechnung / Factur-X.
  2. A validation endpoint (EN 16931 schematron plus CIUS rules such as XRechnung, Peppol BIS and Factur-X profiles) that returns human-readable errors, optionally in multiple languages.
  3. XML to human-readable PDF/HTML visualisation. German recipients receiving raw XRechnung XML need this, and French PAs exchange UBL/CII.
  4. JSON to ZUGFeRD/Factur-X hybrid PDF (PDF/A-3 with embedded XML).
  5. Peppol participant lookup (SML/SMP) to answer "can this VAT/KBO number receive via Peppol?".
- Price anchors for that layer are low (€10–50/month entry; $4–50 per 1,000 calls). Differentiation would have to come from AI extraction quality on messy PDFs, multilingual error messages, developer experience, and EU-only processing, not from validation alone. Validation is a commodity because the KoSIT validator and the Peppol schematrons are open source (general knowledge).
- Becoming a Peppol Access Point or a French PA is not realistic for a solo dev: it requires certification, ISO 27001 for French PAs, and liability. The better route is to partner with or resell an AP (Storecove, e-invoice.be) and sell the pre- and post-processing.
- Demand timing: Germany's issuing wave (2027/2028, even if the >€800k group slips to 2028), French SME issuance (Sept 2027), and the Spanish and Greek phase-ins create successive waves of small businesses and SaaS tools needing conversion. ViDA 2030 then generalises the demand.
- A Greek-language capability is a niche advantage given the Greek B2B rollout (myDATA plus certified providers) and the Cyprus angle.

### Gaps
- Portugal (QR/ATCUD, certified software, public-sector e-invoicing deadlines that have slipped repeatedly) and Italy SDI (B2B since 2019, flat-tax extension) were not re-verified this round.
- Official EC eInvoicing country factsheets (ec.europa.eu/digital-building-blocks) were not fetched. A dedicated Mandato timeline page returned 403.
- Pricing for Pagero, Avalara, Tickstar and Billit was not extracted. No published Peppol directory-lookup API pricing was found, and I believe the Peppol Directory itself is free to query (unverified here).
- Whether the German 2027→2028 move and the Spanish Verifactu 2028 move were formally enacted is unconfirmed as of research date.
- Poland KSeF 2026 go-live problems and outages were not checked.

## 2. European Accessibility Act (EAA): demand and vendors/prices

### Takeaway
The EAA has applied since 28 June 2025, but enforcement in its first year was mostly remediation orders rather than fines. Italy declared 2026 its "year of enforcement", Sweden is running systematic e-commerce inspections, and Germany's BAFA opens proceedings under the BFSG. That points to steady but not panic demand. Automated PDF/UA remediation APIs price at about $0.30–2/page, against $4–25/page for human remediation. That leaves room for a cheap API combining alt-text, captioning and PDF tagging built on the developer's existing STT, OCR and HTML-to-PDF services.

### Cited Findings
- No monetary EAA fines were confirmed under transposed national laws by mid-2026. Authorities are favouring compliance orders, and Taylor Wessing describes a limited adjustment period, not a lasting approach. — [Taylor Wessing June 2026](https://www.taylorwessing.com/en/insights-and-events/insights/2026/06/the-eaa-and-bfsg-recap-and-update); [disabilityworld](https://www.disabilityworld.org/articles/eaa-first-year-enforcement-report/)
- Norway (EEA, not EU) imposed daily fines of NOK 50,000 on a healthcare company from Dec 2025 after an inspection found 119 errors. Sweden's PTS began systematic inspections of e-commerce. Italy's AgID declared 2026 "the year of enforcement". — [Level Access](https://www.levelaccess.com/blog/eaa-compliance-in-2026-how-enforcement-has-evolved-and-what-to-expect-next/); [Deque](https://www.deque.com/blog/early-signs-of-eaa-enforcement-across-europe/); [allaccessible](https://allaccessible.org/blog/european-accessibility-act-one-year-on-2026-enforcement-update)
- Penalty ceilings vary widely by country. Vendor blogs cite Spain up to €1m and Italy up to 5% of turnover, but these figures are unverified. — [clym](https://www.clym.io/blog/european-accessibility-act-fines-by-country)
- PDF accessibility API prices:
  - Fruition: $0.50/page structural, $2/page with AI alt text, 10 free pages/month. — [Fruition](https://fruition.net/ai-platforms/pdf-accessibility)
  - SecureScan: from $0.30/page automated, $1.80/page with contextual alt text. — [SecureScan](https://www.securescan.com/services/pdf-remediation/)
  - Nutrient DWS Accessibility API: plan quotas. — [Nutrient](https://www.nutrient.io/guides/dws-accessibility/pricing/)
  - Adobe PDF Services Autotag: about 500 free transactions/month, then sales-led pricing. — [Nutrient comparison](https://www.nutrient.io/blog/best-pdf-accessibility-apis.md)
  - Open-source pdf-a11y claims PDF/UA-1 output with VLM alt text, validated with veraPDF. — [PyPI](https://pypi.org/project/pdf-a11y/)
- Human remediation benchmarks:
  - Accessible.org: $4–11.50/page. — [Accessible.org](https://accessible.org/services/pdf-remediation/)
  - Documenta11y: $4–8/page. — [Harvard vendor list](https://accessibility.huit.harvard.edu/doc-vendors.md)
  - Typical range: $5–25/page. — [Venngage](https://venngage.com/blog/pdf-accessibility-cost/)

### Inferences
- E-invoices and invoices sent to consumers, along with e-commerce receipts, e-books and banking documents, fall within EAA-covered services. "Accessible PDF output" (tagged PDF/UA) from the developer's **HTML-to-PDF** service is a natural upsell, as is "accessible invoice visualisation". Generating tagged output from semantic HTML is far easier than remediating arbitrary PDFs.
- The developer's **STT** maps to captions/transcripts (WebVTT/SRT) for video under EAA and WCAG 2.1 AA (EN 301 549), and **OCR + image tools + an LLM** map to alt-text generation. All of these compete with $0.30–2/page or minute automated tiers. Enforcement is still soft, so expect "nice-to-have" buying until fines materialise.
- Website scanning (axe-core-style checks) is crowded with overlays and enterprise vendors (Level Access, Deque, AudioEye). A small vendor's edge would be a cheap API for CI pipelines with EU language support.

### Gaps
- No pricing was gathered for web-accessibility scanning APIs or for caption/alt-text APIs specifically marketed for the EAA.
- There is no reliable data on the size of EU EAA spend. Fine maximums per member state are from vendor blogs only.

## 3. EU AI Act and GDPR: PII redaction, AI labelling, EU-hosted AI and data residency

### Takeaway
The Digital Omnibus on AI (reported as Reg. (EU) 2026/1744, in force 27 July 2026) postponed high-risk obligations to Dec 2027 / Aug 2028 **[SLIPPED]**. Article 50 transparency duties largely applied from 2 Aug 2026, but the Art. 50(2) machine-readable marking of AI output got a short grace period for existing systems. The date for that grace period conflicts between sources. EU data residency is a real but secondary buying criterion. Surveys show stated willingness to pay, and the sovereign-cloud premium is estimated at 10–30%. Final decisions still lean on price and performance.

### Cited Findings
- **Omnibus timing:**
  - The Omnibus is reported as Regulation (EU) 2026/1744, in force 27 July 2026. High-risk obligations moved to 2 Dec 2027 for Annex III systems and 2 Aug 2028 for Annex I systems. — [vLex](https://vlex.com/vid/yes-august-2-still-1131227875); [Slovenian AKOS FAQ](https://www.akos-rs.si/en/umetna-inteligenca/explore/frequently-asked-questions-and-answers/digital-omnibus-on-artificial-intelligence); [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement)
  - Art. 50 became applicable and enforceable on 2 Aug 2026 — [Goodwin, Aug 2026](https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force)
  - Art. 50(1), (3) and (4) are unchanged — [Ropes & Gray](https://www.ropesgray.com/en/insights/viewpoints/2026/08/102nfqm/you-talkin-to-me-operationalising-the-eu-ai-acts-transparency-obligations)
- **Art. 50(2) marking/watermarking (conflicting):** Orrick says provider marking obligations are postponed to Dec 2026. Taylor Wessing says the delay applies to systems placed on market before 2 Aug 2026, until 2 Feb 2027. — [Orrick](https://www.orrick.com/de-DE/Insights/2026/05/EUs-Digital-Omnibus-on-AI-7-Key-Changes-You-Need-to-Know); [Taylor Wessing](https://www.taylorwessing.com/de/global-data-hub/2026/the-digital-omnibus-proposal/gdh---the-digital-omnibus-changes-to-the-ai-act)
- **GPAI obligations:** these applied from 2 Aug 2025 (per the brief; not re-sourced here).
- **Data residency willingness to pay:** a Forsa poll for Strato (about 1,000 German adults, Aug 2025, vendor-commissioned) found 65% rate EU server location and GDPR compliance above low price, up from 52% in 2019. — [heise](https://heise.de/-10962646)
- **Sovereign premium:** the Commission's analysis for the Cloud and AI Development Act puts sovereign cloud at 10–30% above standard public cloud. A Jan 2026 comparison of six AWS services found about 15% above Frankfurt. — [brandsit.pl](https://brandsit.pl/?p=1998591); [ITPro](https://www.itpro.com/business/policy-and-legislation/eu-cant-afford-sovereign-cloud-research-claims)
- In a BARC survey, 84% of companies call sovereignty strategically important. Orrick expects price and performance to still dominate final decisions. The Futurum paper (Nov 2026) is titled "Sovereignty Is Control Not Location". — [BARC](https://barc.com/data-sovereignty-test-european-cloud-providers/); [Orrick](https://www.orrick.com/de-DE/Insights/2026/01/Data-Localization-and-the-Sovereign-Cloud-EU-Cloud-Regulations-Explained); [Futurum](https://futurumgroup.com/wp-content/uploads/2026/11/Sovereignty-Is-Control-Not-Location.pdf)

### Inferences
- **PII redaction/anonymisation** (the developer's text-intelligence service) is a durable GDPR-driven need, but there is no new deadline creating a spike. It sells best bundled into pipelines: redact PII in OCR'd documents, STT transcripts, or before text goes to a non-EU LLM. EU languages (Greek, Polish and others) are where US tools are weak.
- **Art. 50 labelling** creates demand mainly among AI-content providers and deployers: C2PA manifests, IPTC "trainedAlgorithmicMedia" metadata, and visible "AI-generated" labels. The developer's image tools and TTS could offer "add C2PA/AI-disclosure metadata" or "check for AI markers" endpoints. Watermark *detection* is technically hard and dominated by model providers, so treat it as low priority.
- **"EU-hosted" positioning:** Cloudflare Workers run globally by default. Credible EU-only processing claims require Cloudflare's Data Localization Suite, which is enterprise-plan (general knowledge, not verified here), or routing to EU-only backends. A solo dev can honestly claim "no data stored, EU-region AI backends, EU-based vendor, DPA available". A 10–30% premium is plausible for B2B buyers with a DPO, but residency alone rarely wins deals.
- The high-risk delay to 2027/2028 means there is no near-term surge in conformity-assessment tooling demand.

### Gaps
- Exact Art. 50(2) grace date: this needs the OJ text of Reg. 2026/1744.
- Cloudflare Data Localization Suite pricing and plan availability was not verified.
- There is no hard data on price premiums actually paid for EU-hosted *APIs*, as opposed to IaaS.
- No 2026 survey was found on EU SMB willingness to pay for PII-redaction APIs.

## 4. Other EU-specific data APIs (VIES, IBAN, BRIS, EORI, Digital Product Passport)

### Takeaway
VIES VAT validation is free at source, yet wrappers still sell at $1.80–30 per 1,000 checks or about €89/month for 25k. The paid value is reliability (VIES member-state outages), caching, bulk processing and audit-proof consultation numbers. The Digital Product Passport is a real but later wave: the battery passport is mandatory from 18 Feb 2027 for certain large batteries, and the EU DPP Registry has been live since 20 July 2026. Textiles follow, with the delegated act planned around Q4 2027 and an 18-month or longer transition.

### Cited Findings
- **VIES is free.** Third-party VIES wrappers on Apify range from $1.80 to $30 per 1,000 checks, and some don't charge when VIES is unavailable. TrustComponent VAT Checker is free up to 100 checks/month and €89/month for 25,000 checks. The SAP/Varelmann VAT ID Check Cloud API is "contact us" (100k calls in its standard edition). — [Apify (andok)](https://apify.com/andok/eu-vat-validator/pricing); [Apify (factpipe)](https://apify.com/factpipe/eu-vat-validation); [TrustComponent](https://www.trustcomponent.com/en/products/vat-checker/pricing); [SAP](https://www.sap.com/sea/products/erp/partners/varelmann-beratungs-gesellschaft-mbh-vat-id-check-cloudapi.html)
- **IBAN validation:** iban.com sells a combined VAT and IBAN suite; prices were not extracted. — [iban.com](https://www.iban.com/vat-suite)
- **Battery passport:** mandatory from 18 Feb 2027 for relevant battery categories (CMS: certain large batteries). — [EC batteries DPP](https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/batteries_en); [CMS](https://cms.law/en/int/legal-updates/key-development-in-the-eu-digital-product-passport-launch-of-the-dpp-registry)
- **DPP Registry:** operational since 20 July 2026. — [EC DPP](https://single-market-economy.ec.europa.eu/single-market/digital-product-passport_en); [Transition pathways](https://transition-pathways.europa.eu/textiles/news/digital-product-passport-registry-goes-live-support-implementation-across-eu)
- **Textiles:** ESPR delegated act planned for Q4 2027. The EC's general timeline lists textiles, aluminium and tyres for Q3–Q4 2027, followed by a transition of at least 18 months. — [EC textiles DPP](https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/textile-apparel_en); [EC DPP timeline](https://circulareconomy.europa.eu/node/10371)

### Inferences
- VIES, IBAN, EORI (also free via the EC EOS service) and BRIS are free at source. A solo dev can resell reliability, caching, batch/CSV processing, normalised JSON and a "one call" KYB bundle (VAT + IBAN checksum + BIC lookup + Peppol-capable?) for about €10–50/month. The market is crowded, so this is low-moat and best used as a funnel or bundled with e-invoice validation. Buyer VAT validity is part of invoice correctness checks.
- DPP: the developer's **QR + URL shortener + HTML-to-PDF** services fit "DPP data carrier" tooling: resolvable QR (GS1 Digital Link), a hosted passport page, and multilingual rendering. Battery producers in 2027 are mostly large firms using specialist platforms. Textiles (~2029+) will bring many SMEs, which is a better fit for a cheap API, but that is 2–3 years out.

### Gaps
- No pricing was gathered for IBAN validation APIs, EORI wrappers, company-registry APIs (OpenCorporates and others) or BRIS access.
- No DPP SaaS/API vendor pricing was collected.

## 5. Multilingual demand (24 EU languages, Greek) for translation and STT

### Takeaway
No new sources were gathered in this round. The multilingual angle mainly strengthens the other opportunities rather than standing alone: e-invoice validation errors and invoice visualisation in the recipient's language, EAA captions in 24 languages, and PII redaction tuned for Greek and other smaller languages.

### Cited Findings
- No sources were collected specifically on EU translation/STT demand or pricing in this research round (tool budget exhausted).

### Inferences
- The regulations above are multilingual by design. ViDA, Peppol and national mandates all require invoices and their visualisation in local languages, and the EAA applies to consumer-facing content in each member state's language. That creates embedded demand for translation, STT and TTS inside compliance pipelines, rather than as standalone commodity endpoints where DeepL, Google and Azure dominate on price and quality.
- Greek (EL) is a smaller-language niche where quality and EU-hosting claims could differentiate, which is relevant to both Greece's B2B rollout and Cyprus.

### Gaps
- DeepL, Google, Azure and AWS translation/STT per-character and per-minute prices were not re-verified.
- No data was found on EU demand for Greek STT/translation APIs or EU-hosted speech alternatives (e.g. Mistral/Voxtral, Gladia, Speechmatics pricing).
