# API Business Opportunities in the UK (England) and Cyprus for a Solo Developer API Vendor (as of Dec 2026)

Scope: regulatory drivers, data APIs, competitors and prices, and gaps for a solo vendor with small Cloudflare Workers APIs (OCR, invoice/receipt extraction, doc-to-markdown, web reader, STT, TTS, translation, text intelligence, QR, URL shortener, notifications, uptime, webhooks, HTML-to-PDF, image tools). Research date: 4 Dec 2026. Most sources are 2025-2026; older items are dated inline. Many prices come from third-party aggregators and are flagged as such.

---

## UK 1: Making Tax Digital (MTD) for VAT and Income Tax. Demand for receipt capture, bank statement parsing, and bridging software

### Takeaway
MTD for Income Tax is live since 6 April 2026 for sole traders and landlords with qualifying income over £50k. The threshold drops to £30k in April 2027 and £20k in April 2028, so the number of people who need digital records and quarterly updates keeps growing. HMRC has a "firebreak" on new MTD software connections, which makes it hard for a newcomer to become a recognised MTD submission product. The better opening is to sell extraction APIs (receipts, bank statements, invoices) to existing MTD and bridging vendors, at a much lower price per document than Dext's add-ons.

### Cited Findings
- MTD for Income Tax thresholds: qualifying income over £50,000 in 2024-25 means using MTD from 6 Apr 2026; over £30,000 in 2025-26 means 6 Apr 2027; over £20,000 in 2026-27 means 6 Apr 2028. The £20k step needs legislation. The rules are in the Income Tax (Digital Obligations) Regulations 2026. HMRC writes to people above the threshold, and from Sept 2026 it starts signing up anyone required for 2026-27 who has not signed up yet. — [GOV.UK: find out if and when you need MTD for IT](https://www.gov.uk/guidance/find-out-if-and-when-you-need-to-use-making-tax-digital-for-income-tax); [GOV.UK policy paper](https://www.gov.uk/government/publications/extension-of-making-tax-digital-for-income-tax-self-assessment-to-sole-traders-and-landlords/making-tax-digital-for-income-tax-self-assessment-for-sole-traders-and-landlords); [ICAEW](https://www.icaew.com/technical/tax/making-tax-digital/mtd-guidance/mtd-and-income-tax)
- HMRC press release headline: "864,000 sole traders and landlords face new tax rules in two months" (the April 2026 cohort). — [GOV.UK press release](https://www.gov.uk/government/news/act-now-864000-sole-traders-and-landlords-face-new-tax-rules-in-two-months)
- HMRC does not provide MTD software. Users need approved third-party software. Bridging software links spreadsheets to HMRC for quarterly updates. — [LITRG](https://www.litrg.org.uk/tax-nic/making-tax-digital-income-tax/choosing-making-tax-digital-software); [GOV.UK software finder](https://www.gov.uk/guidance/find-software-thats-compatible-with-making-tax-digital-for-income-tax)
- Which? counts more than 60 MTD IT products on HMRC's list. LITRG says HMRC has introduced a "firebreak" and is no longer accepting applications to connect new MTD software products. — [Which?](https://www.which.co.uk/money/tax/income-tax/making-tax-digital-mtd-for-income-tax-aboJ39E1tbWw); [LITRG blog](https://www.litrg.org.uk/blog-post/making-tax-digital-software-where-are-we-now)
- Free tiers exist, for example Sage Sole Trader Free (vendor claim). ICAEW warns that free products often have transaction or time limits. — [Sage blog](https://www.sage.com/en-gb/blog/mtd-income-tax-needs-to-know/); [ICAEW software](https://www.icaew.com/technical/tax/making-tax-digital/software)
- MTD for VAT software finder: — [HMRC MTD VAT software](https://tax.service.gov.uk/making-tax-digital-software)
- **Dext (UK) pricing, from its own page:** Business plan £24.17/month ex VAT, or £290/year, with 250 documents/month. Bank statement add-on from £10/month or pay-as-you-go from **£0.25/document**. AI Assist add-on £7.50/month until 31 Jan 2027, then from £16.50/month, or pay-as-you-go from **£0.40/document**. Accountancy practices pay from £2.50 per client per month. A July 2026 blog gives other tiers (£24/£39/£59), which do not match the current page and are unverified. — [Dext UK pricing](https://dext.com/uk/business/pricing); [Dext partner pricing](https://dext.com/uk/partner/pricing); [marcandrews.com, Jul 2026](https://marcandrews.com/dext-pricing-uk-2026-is-it-worth-it-for-small-businesses/)

### Inferences
- Dext's pay-as-you-go anchors are £0.25 per bank statement and £0.40 per AI-processed document. A receipt/invoice/bank-statement extraction API at roughly £0.02-0.10 per page, sold B2B to bridging-software makers, bookkeepers and landlord apps, would undercut Dext by a wide margin.
- The firebreak protects incumbents on the HMRC submission side. The solo vendor should sell the extraction layer, not try to become the MTD filing product.
- Landlords and tradespeople are the target groups for the 2027 and 2028 cohorts. Useful features: expense categorisation into the MTD IT categories (text intelligence), a spreadsheet template plus a CSV normaliser for bridging tools, and statement PDF-to-CSV conversion.

### Gaps
- I did not retrieve current prices for AutoEntry, Hubdoc (bundled with Xero) or FreeAgent.
- I found no official count of MTD IT sign-ups for 2026-27.

---

## UK 2: E-invoicing mandate (2029) and Peppol / NHS

### Takeaway
The UK confirmed mandatory VAT e-invoicing from 1 April 2029, for B2B and B2G VAT invoices, on a Peppol access-point model. HMRC will take over the UK Peppol Authority role from NHS Supply Chain. The roadmap was published 28 Oct 2026. Final standards are due Oct 2027 to Apr 2028, and readiness testing is in summer 2028. A solo vendor cannot easily become a certified access point, but it can sell format conversion and validation tools ahead of 2029.

### Cited Findings
- The government published its response to the consultation on 26 Nov 2025 (Budget 2025). All VAT invoices must be e-invoices from April 2029. Real-time reporting will not launch with the mandate. — [GOV.UK consultation outcome](https://www.gov.uk/government/consultations/promoting-electronic-invoicing-across-uk-businesses-and-the-public-sector/outcome/promoting-electronic-invoicing-across-uk-businesses-and-the-public-sector-consultation-response); [EY 3 Dec 2025](https://globaltaxnews.ey.com/news/2025-2407-uk-government-announces-mandatory-e-invoicing-will-go-live-with-effect-from-april-2029); [ICAS](https://www.icas.com/news-insights-events/news/tax/autumn-budget-2025-e-invoicing-will-go-ahead-from-2029)
- Roadmap (HMRC/DBT, 28 Oct 2026):
  - Peppol is the core interoperability framework, and businesses connect via certified access points (OpenPeppol conformance testing).
  - HMRC takes over the UK Peppol Authority role from NHS Supply Chain; timing still to be decided.
  - Spring 2027: technical consultation on standards and access-point certification.
  - Oct 2027 to Apr 2028: final requirements (scope, standards, identifiers, software provider rules).
  - Summer 2028: readiness testing. Winter 2028: infrastructure goes live.
  - 1 Apr 2029: go-live; all providers in the regime are expected to be accredited with the UK Peppol Authority.
  - Scope covers B2B and B2G VAT invoices, but not B2C or cross-border. Non-established taxable persons are treated like UK businesses.
  - Digital reporting is still being explored (Budget 2026 consultation), with no decision yet.
  - The roadmap is internally inconsistent on when software-provider rules arrive. — [GOV.UK roadmap](https://www.gov.uk/government/publications/e-invoicing-implementation-roadmap/roadmap-for-e-invoicing-implementation)
- A separate HMRC/DBT consultation (28 Oct 2026) asks how to extend the benefits of e-invoicing. It does not change the 2029 decision. — [GOV.UK e-invoicing digital reporting consultation](https://www.gov.uk/government/consultations/e-invoicing-digital-reporting/e-invoicing-digital-reporting-consultation-on-the-future-use-of-e-invoicing-digital-reporting); [ACCA Oct 2026](https://www.accaglobal.com/gb/en/technical-activities/technical-resources-search/2026/October/Mandatory-e-invoicing.html)

### Inferences
- **Opportunity 1, 2027-2029:** PDF/image invoice to Peppol BIS Billing 3.0 / UBL / EN 16931 conversion, plus a validation API. The existing invoice-extraction Worker could add a "to UBL" endpoint and a Schematron-style validator. Small businesses and their software vendors will need to turn legacy PDF invoices into structured data, and receivers will need structured invoices rendered back to PDF (the HTML-to-PDF Worker covers this).
- **Opportunity 2:** Sell to access-point providers and accounting tools rather than end users. Certification as an access point (OpenPeppol, then UK Peppol Authority accreditation) is probably too heavy for a solo developer.
- The same UBL/EN 16931 tooling also serves Cyprus and the EU ViDA 2030 deadline, so one product covers both markets.

### Gaps
- Whether the UK will add a UK-specific CIUS (core invoice usage specification) on top of Peppol BIS will only be known after spring 2027.
- I found no figures on NHS Peppol transaction volumes.

---

## UK 3: Companies House API and ECCTA identity verification; KYB/IDV, Open Banking and address API pricing

### Takeaway
The Companies House Public Data API is free but capped at 600 requests per 5 minutes per key, so a caching/enrichment wrapper is a common product. Identity verification under the Economic Crime and Corporate Transparency Act (ECCTA) is done either by the person through GOV.UK One Login or through an Authorised Corporate Service Provider (ACSP). ACSPs can use commercial IDV vendors but stay responsible, and must keep records for 7 years, which creates demand for audit-trail and document storage tools. Address lookup has consolidated: Ideal Postcodes says getAddress.io shut down in Feb 2026.

### Cited Findings
- Companies House Public Data API limit: 600 requests per 5 minutes, then HTTP 429 until the window resets. Small increases are possible on request, and applications that try to bypass the limit can be banned. — [Companies House developer guidelines](https://developer.company-information.service.gov.uk/developer-guidelines); [Rate limiting spec](https://developer-specs.company-information.service.gov.uk/guides/rateLimiting); [CH forum](https://forum.companieshouse.gov.uk/t/companies-house-api-limits/8626)
- Identity verification routes: GOV.UK One Login, or an ACSP. ACSPs must be registered with an AML supervisor, must meet the CH identity verification standard, may use third-party IDV providers while keeping responsibility, and must keep records for 7 years. CH can suspend ACSPs that fail the standard. — [GOV.UK verify identity](https://www.gov.uk/guidance/verifying-your-identity-for-companies-house); [ACSP guidance](https://www.gov.uk/guidance/using-an-authorised-corporate-service-provider-acsp-to-verify-your-identity); [CH blog 11 Dec 2025](https://companieshouse.blog.gov.uk/2025/12/11/using-a-third-party-provider-to-verify-your-identity-with-companies-house/); [ACCA Sept 2026](https://www.accaglobal.com/an/en/technical-activities/uk-tech/in-practice-ezine-archive/In-Practice-archive-2026/september/Companies-House-identity-checks.html)
- IDV pricing benchmark (vendor marketing): Didit advertises facial age estimation at $0.10 per check and full ID verification at $0.33. Yoti does not publish an age-check price. — [Didit blog](https://didit.me/blog/age-assurance-vs-age-verification/)
- Open Banking: aggregators describe GoCardless Bank Account Data (formerly Nordigen) as having the most generous free AIS tier. One GoCardless page lists £0.25 (€0.25) per requisition per month. TrueLayer pricing is mostly custom; one third-party source cites pay-by-bank at a flat fee or 0.1-0.5% per payment. A third-party report says Mollie agreed to buy GoCardless for €1.05bn in Dec 2025 (not verified with a primary source). — [GoCardless BAD](https://gocardless.com/bank-account-data/personal-finance); [Open Banking Tracker](https://openbankingtracker.com/answers/cheapest-open-banking-api-uk); [Finexer blog on TrueLayer](https://blog.finexer.com/truelayer-pricing-uk/); [WorldFirst](https://www.worldfirst.com/uk/?p=76413)
- Address APIs: Ideal Postcodes is pay-as-you-go with credit packs: £9 (£0.045/lookup), £42 (£0.038), £155 (£0.036), £420 (£0.033), £900 (£0.028). Credits are valid for 12 months and there are no subscriptions. On G-Cloud the lowest tier is about £0.011 per PAF lookup. Ideal Postcodes (a competitor, so self-interested) says getAddress.io ceased operations on 4 Feb 2026. — [Ideal Postcodes pricing](https://ideal-postcodes.co.uk/pricing); [G-Cloud 15 pricing doc](https://assets.applytosupply.digitalmarketplace.service.gov.uk/g-cloud-15/documents/703280/495164157376040-pricing-document-2025-11-24-1344.pdf); [Ideal Postcodes blog](https://blog.ideal-postcodes.co.uk/getaddress-alternative)

### Inferences
- **"Companies House plus" API:** cached company profile, officers and PSC data, filing-history PDFs run through the OCR/doc-to-markdown Workers (accounts PDFs to structured JSON), and a webhook when a watched company files (using the existing webhooks/notifications Workers). This sells to accountants, ACSPs, lenders and B2B onboarding teams. Prices should be compared with existing CH wrappers (not researched here).
- **ACSP compliance helpers:** ACSPs need a verification record pack that is kept for 7 years. A cheap "evidence pack" API (HTML-to-PDF report plus a hash or timestamp) is a niche that fits the existing toolset. Being an IDV provider itself is not realistic for a solo developer.
- **Address/postcode:** competing with Ideal Postcodes requires a Royal Mail PAF licence. Postcode-only lookups via free ONS/OS open data are possible but low value. getAddress.io's exit may have left price-sensitive users looking for alternatives.
- **Open Banking:** do not become a provider (FCA AISP authorisation needed). Instead, parse the bank-statement PDFs and CSVs that users export, which needs no regulated status.

### Gaps
- I found no published per-check price list for Onfido, Yoti, or the CH-certified IDVTs specifically.
- I did not price commercial Companies House data wrappers or Loqate.
- I could not verify the TrueLayer 2026 rate card.

---

## UK 4: UK GDPR / Data (Use and Access) Act 2025 and the Online Safety Act

### Takeaway
The data protection parts of the Data (Use and Access) Act (DUAA) are all in force. Most commenced on 5 Feb 2026, and a mandatory data-protection complaints process applied from 19 Jun 2026. The Act also relaxes consent for some low-risk cookies. Under the Online Safety Act, Ofcom requires "highly effective age assurance" for risky services. That market belongs to biometric vendors, but text and image moderation for small platforms is a feasible add-on.

### Cited Findings
- ICO: all data protection provisions of the DUAA are now in force (19 Jun 2026 update). Most commenced on 5 Feb 2026. — [ICO statement Feb 2026](https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2026/02/statement-on-the-commencement-of-the-data-use-and-access-act-duaa); [ICO one year on, Jun 2026](https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2026/06/one-year-on-marking-the-12-month-commencement-of-the-data-use-and-access-act/); [GOV.UK commencement plans](https://www.gov.uk/guidance/data-use-and-access-act-2025-plans-for-commencement)
- Complaints duty from 19 Jun 2026: organisations must have a data protection complaints process. The ICO's example of compliance is an electronic complaints form. Organisations must check that third parties complaining for a data subject are authorised. One Mayer Brown piece gives 5 Feb 2026 instead (conflict). — [CMS](https://cms.law/en/gbr/legal-updates/data-use-and-access-act-2025-new-statutory-rules-on-handling-data-protection-complaints-from-19th-june-2026); [Mayer Brown Feb 2026](https://www.mayerbrown.com/en/insights/publications/2026/02/preparing-for-the-data-use-and-access-act-2025-upcoming-complaints-procedure-requirement)
- Cookies: some lower-risk cookies (e.g. analytics used to improve services) can be set without consent, but transparency and opt-out still apply. — [Didomi](https://didomi.io/blog/data-use-and-access-act-duaa-2025); [HSF Kramer](https://www.hsfkramer.com/en_US/notes/data/2026-posts/uk-data-protection-and-privacy-reform-goes-live-what-you-need-to-know)
- Online Safety Act: Ofcom expects the riskiest user-to-user services to use highly effective age assurance. Ofcom published a report on age assurance use in July 2026. — [Ofcom age assurance](https://www.ofcom.org.uk/online-safety/protecting-children/age-assurance); [Ofcom report 2026](https://www.ofcom.org.uk/siteassets/resources/documents/online-safety/information-for-industry/age-assurance-report-2026/report-on-the-use-of-age-assurance.pdf)
- Age-check price benchmark: about $0.10 for facial age estimation (Didit, vendor claim). — [Didit](https://didit.me/blog/age-assurance-vs-age-verification/)

### Inferences
- **DUAA complaints and DSAR tooling:** a complaint-intake form, ticket and webhook API (notifications plus webhooks Workers), with redaction of PII from documents before release (OCR plus text-intelligence PII detection). SMEs need a cheap, compliant complaints channel.
- A cookie-classification / "is this cookie low-risk" scanner (web reader Worker) is plausible but low value.
- **Online Safety Act:** a solo developer should not sell age assurance, which needs certification and biometric accuracy evidence. Text moderation (toxicity, CSAM-adjacent keyword flags, spam) for small forums and community sites is feasible via the text-intelligence Worker, but serious image or CSAM detection requires hash-matching partnerships (e.g. IWF).

### Gaps
- I did not research content moderation API competitor prices for the UK (OpenAI moderation is free, Hive and others are paid).
- I found no figures on how many small services are in Online Safety Act scope and buying moderation.

---

## UK 5: Small business software demand (landlords, sole traders, tradespeople)

### Takeaway
The demand drivers are MTD IT (landlords and sole traders above £50k now, £30k in 2027, £20k in 2028) and VAT e-invoicing (2029). The micro-business buyer pays about £10-25/month for apps like Dext, so APIs should be sold B2B2C through software makers and bookkeepers.

### Cited Findings
- Cohort size and thresholds: see UK 1. — [GOV.UK press release](https://www.gov.uk/government/news/act-now-864000-sole-traders-and-landlords-face-new-tax-rules-in-two-months)
- UK VAT registration threshold for 2026/27 is £90,000 (deregistration £88,000), unchanged since Apr 2024. Non-established taxable persons (NETPs) must register from their first UK taxable supply, with no threshold. — [GOV.UK VAT Notice 700/1](https://www.gov.uk/government/publications/vat-notice-7001-should-i-be-registered-for-vat/vat-notice-7001-should-i-be-registered-for-vat); [Avask 2026](https://avask.com/blog/uk-vat-threshold-2026/); [HMRC community forum](https://community.hmrc.gov.uk/customerforums/vat/2095f20b-d233-ef11-a81d-6045bd0b6b38)

### Inferences
- Product ideas by segment:
  - **Landlords:** rent statement, letting-agent statement and utility bill extraction into MTD property categories.
  - **Tradespeople:** photo of a supplier receipt (Screwfix, Toolstation) to line items plus VAT, and a quote/invoice PDF generator with QR payment links.
  - **Bookkeepers:** bulk bank-statement PDF-to-CSV conversion.
- A UK business above £90k turnover will charge 20% VAT. A Cyprus-based seller of digital services to UK consumers must register for UK VAT from the first sale. B2B sales to UK businesses fall under the reverse charge (general rule, not separately sourced here).

### Gaps
- I found no UK-specific survey of software spending by landlords or tradespeople.

---

## Cyprus 1: VAT, Tax For All (TFA), e-invoicing plans, e-kalathi, Registrar of Companies data

### Takeaway
Cyprus has no domestic B2B e-invoicing mandate yet. The only fixed dates are a public-procurement requirement for IT/digital tenders (announced May 2026) and the EU ViDA intra-EU B2B mandate from 1 July 2030 (EN 16931). TFA handles VAT, but the full move of income tax returns slipped to 2027. The Registrar of Companies has no official live API; it publishes monthly bulk open data, and commercial KYB aggregators resell access. e-kalathi price data is collected by the state, and at least one private app reuses it, but I found no documented API.

### Cited Findings
- Domestic e-invoicing: B2B is voluntary, and public bodies must be able to receive e-invoices. Ecosio says there is no confirmed national timetable for B2B or B2C. — [EC eInvoicing in Cyprus](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467108880/eInvoicing+in+Cyprus); [Ecosio](https://ecosio.com/en/compliance/cyprus/e-invoicing/); [VATupdate Mar 2026](https://www.vatupdate.com/2026/03/29/e-invoicing-in-cyprus-current-rules-submission-channels-and-future-eu-developments/)
- May 2026 announcement by the Deputy Ministry of Research, Innovation and Digital Policy:
  - New tenders for IT, computer equipment and digital-transformation services must use e-invoices.
  - E-invoices get priority processing and payment within about 20 days.
  - E-invoicing is voluntary for other government suppliers.
  - The EU ViDA cross-border B2B mandate starts 1 Jul 2030 (EN 16931). — [dom.com.cy, 14 May 2026, updated 3 Dec 2026](https://dom.com.cy/en/live/digest/cyprus-intends-to-introduce-electronic-business-accounts/)
- ViDA allows member states to mandate domestic e-invoicing before 2030. Cyprus has not set a date. — [Zeno Legal](https://www.zenolegal.com/resources/cyprus-vida-e-invoicing-2026)
- TFA status:
  - VAT and VIES have run on TFA since stage 1 (Mar 2023).
  - In Apr 2026 the Tax Department kept 2025 income tax returns on TAXISnet, so the full TFA rollout moved to 2027.
  - Form T.F.1220 (VAT on property leasing) must be filed only via TFA in 2026.
  - From 5 Oct 2026, bank account changes for tax refunds can only be made via TFA (requires CY Login). — [Cyprus Mail 24 May 2026](https://cyprus-mail.com/2026/05/24/last-years-tax-returns-shift-to-taxisnet-as-tfa-rollout-pushed-to-2027); [Mondaq T.F.1220](https://www.mondaq.com/cyprus/tax-authorities/1787690/vat-update-submission-of-form-tf1220-through-tax-for-all-tfa); [VATupdate 2023](https://www.vatupdate.com/2023/07/21/new-tax-administration-portal-tax-for-all-tfa/)
- Registrar of Companies:
  - Full digital transformation was targeted for Aug 2026.
  - Bilingual electronic certificates come from a new information system (Sept 2025).
  - Kyckr says there is no live official API, but monthly bulk datasets are free on the National Data Portal. Kyckr separately claims to offer live API access as an intermediary.
  - KYC Sphere reports 212,827 registered companies at 30 Sep 2026.
  - Law 25(I)/2026 opened the beneficial ownership register to people with a legitimate interest (Mar 2026), but there was no operational access route as of Sept 2026.
  - Entities must confirm beneficial ownership between 1 Oct and 31 Dec 2026. — [Mondaq: Registrar goes digital](https://webiis08.mondaq.com/cyprus/corporate-and-company-law/1664636/cyprus-registrar-of-companies-goes-fully-digital-what-you-need-to-know); [Cyprus Mail Sept 2025](https://cyprus-mail.com/2025/09/29/cyprus-publishes-new-reforms-to-modernise-company-registration-procedures); [Kyckr](https://kyckr.com/guides-and-reports/cyprus-company-registry); [companies.gov.cy news](https://www.companies.gov.cy/en/knowledgebase/news)
- e-kalathi: state platform launched in 2025. Supermarkets submit daily prices by 9am to the Consumer Protection Service. The app is geo-restricted to Cyprus app-store accounts. The private app smartKalathi reuses price data published under Law 150(I)/2023. Consumer groups criticise uneven coverage (Jan and Oct 2026). — [Cyprus Mail Feb 2025](https://cyprus-mail.com/2025/02/19/e-kalathi-price-comparison-app-goes-live-on-march-4); [Cyprus Mail Jan 2026](https://cyprus-mail.com/2026/01/22/consumers-demand-supermarket-names-in-e-kalathi-data); [Cyprus Mail Oct 2026](https://cyprus-mail.com/2026/10/13/supermarket-prices-differ-by-up-to-226-per-cent-in-cyprus-survey-reveals); [smartKalathi listing](https://mwm.ai/apps/smartkalathi/6745406232)

### Inferences
- **Cyprus company data API:** load the free monthly bulk data from the National Data Portal into D1/R2 and serve a fast, searchable, bilingual (Greek/Latin transliteration) company lookup API. This fits Cloudflare Workers well, and the only competitors are expensive global KYB aggregators. Before building, check the portal's licence terms.
- **E-invoicing:** the EN 16931/UBL converter built for the UK (2029) also covers Cyprus government IT suppliers now and ViDA in 2030. Greek-language invoice OCR is a differentiator.
- **e-kalathi data:** a normalised grocery price API or price-alert notifications are possible if the published data is machine-readable. The market is small (consumer apps, journalists).

### Gaps
- I could not confirm the licence or format of the Registrar's bulk datasets, or the e-kalathi open-data format.
- I found no Cyprus Tax Department API for VAT number validation beyond EU VIES (not researched).

---

## Cyprus 2: Business landscape (forex, fintech, iGaming, shipping, tech in Limassol) and the APIs they consume

### Takeaway
CySEC-regulated forex/CFD and crypto firms face tighter AML/KYC scrutiny in 2026: stricter conditions for verifying identity after onboarding starts, criticism of vague AML reports, and incoming EU AMLA standards. They buy KYC, AML screening and document-processing tools mostly from established regtech vendors. A solo developer's realistic way in is supporting tools: multilingual document OCR, translation (Greek/Russian/English) and report generation, not regulated KYC itself.

### Cited Findings
- CySEC circular tightened when firms may start a client relationship before completing identity verification. Administrative Service Providers cannot use this exception. — [Finance Magnates](https://www.financemagnates.com/forex/cysec-lowers-deposit-limit-before-id-check-will-it-impact-cfd-brokers-client-onboarding/)
- CySEC's January 2026 supervisory review stressed stronger enforcement, with thematic inspections of FX/CFD and crypto in 2025 and early 2026. CySEC criticises vague AML reports. — [Finance Magnates AML reporting](https://www.financemagnates.com/forex/regulation/cyprus-watchdog-cracks-down-on-sloppy-aml-reporting-warns-of-sanctions/amp); [Chambers Fintech 2026 Cyprus](https://chambers.com/practice-guides/guides/fintech-2026/cyprus/law-and-practice)
- CySEC told investment firms about the new EU AML rules (Feb 2026). A hearing on draft CDD standards was set for 24 Mar 2026. — [Cyprus Mail Feb 2026](https://cyprus-mail.com/2026/02/17/cysec-alerts-investment-firms-to-new-eu-anti-money-laundering-rules); [Cyprus Mail Jul 2026 KYC explainer](https://cyprus-mail.com/2026/07/06/kyc-verification-in-cyprus-what-every-business-must-know-in-2026)
- Remote onboarding rules for forex brokers took effect Dec 2024. Vendor marketing (Shufti) stresses "audit-ready evidence". — [Shufti handbook](https://shuftipro.com/resources/whitepapers-reports/cyprus-forex-kyc-compliance-handbook/)

### Inferences
- **Sellable add-ons:**
  - Proof-of-address and utility-bill OCR for Cyprus utilities (EAC, CYTA) in Greek and English.
  - Russian/Ukrainian/Greek document translation for source-of-funds files.
  - Audit-evidence PDF packs.
  - Sanctions-list fuzzy matching on public UN/EU/UK/OFAC lists, which is buildable but faces strong competitors.
- iGaming: no source found. It is likely supervised by the National Betting Authority / Gaming and Casino Supervision Commission, not CySEC. This needs checking.
- Shipping (Limassol ship management): likely needs bill-of-lading, crew-document and invoice OCR. No source found.

### Gaps
- I found no Cyprus-specific KYC/AML vendor prices, no iGaming regulatory sources, and no shipping-sector API demand data.

---

## Cyprus 3: Greek-language AI quality gaps (OCR, STT, TTS, translation)

### Takeaway
Greek is a mid-resource language. Open Greek LLMs exist (ILSP's Meltemi 7B and Krikri), but research shows existing speech recognition handles domain Greek (medical) poorly. I found no evaluations of Greek OCR or Greek TTS. Cypriot Greek dialect is a likely further gap (not sourced).

### Cited Findings
- Meltemi 7B, the first open Greek LLM: Mistral adapted on a 40-billion-token Greek corpus, Apache 2.0 licence (2024). — [arXiv Meltemi](https://arxiv.org/html/2407.20743v1)
- ILSP's 2025 annual report (published Aug 2026) describes the Krikri family of Greek LLMs and VOX-KRIKRI, which unifies speech and language. — [ILSP Annual Report 2025](https://www.ilsp.gr/wp-content/uploads/2026/08/ILSP_AnnualReport25_ENG_210x297_low_pbp.pdf)
- A Sept 2025 paper finds existing ASR performs poorly on Greek medical dictation. The authors build a Whisper-based system with Greek GPT-2 reranking. — [arXiv Greek medical ASR](https://arxiv.org/html/2509.23550v1)
- ILSP has long-standing Greek TTS systems (unit selection/HMM, EKFONITIS+). No current quality benchmarks are given. — [ILSP project page](https://www.ilsp.gr/en/projects/eyfonon/); [Athena RC Speech](https://www.athenarc.gr/en/node/58)

### Inferences
- **Opportunity:** Greek-tuned pipelines rather than new models:
  - Greek-aware OCR post-correction (accents/tonos, mixing of the Latin and Greek letters that look alike, e.g. Α/A, Ε/E).
  - Greek invoice and receipt field extraction (ΑΦΜ/ΦΠΑ terms).
  - Greek-English transliteration, including ELOT 743 for names in KYC.
  - Domain glossaries for translation.
- These fit the existing OCR, invoice and translation Workers with a "?lang=el" mode and could be sold to Cyprus accountants and Greek SMEs.

### Gaps
- I found no benchmark comparing Greek OCR (Tesseract, Google, Azure) or Greek TTS quality.
- I found no Cypriot-dialect STT data.
- I found no Greek-specific vendor prices.

---

## Cyprus 4 and UK 6: Practicalities of running the business (company, tax, VAT, OSS)

### Takeaway
Cyprus raised corporation tax from 12.5% to 15% from 1 Jan 2026 (EY and KPMG). The reform also extended loss carry-forward to 7 years and the R&D super-deduction to 2030, and the IP regime remains. The Cyprus VAT threshold is €15,600 for established businesses, with none for non-residents. Selling B2C digital services across the EU uses OSS (€10k EU-wide threshold for EU-established sellers). The UK VAT threshold is £90k, and non-established sellers have no threshold.

### Cited Findings
- Cyprus tax reform enacted, effective 1 Jan 2026:
  - Corporation tax rises from 12.5% to 15%, described as the most significant reform in 20 years.
  - Tax losses can be carried forward 7 years (was 5).
  - The R&D super-deduction is extended to 2030.
  - Defensive measures apply to payments to related parties in low-tax or EU-blacklisted jurisdictions. — [EY 7 Jan 2026](https://globaltaxnews.ey.com/news/2026-0140-cyprus-enacts-major-tax-reform-legislation); [KPMG Jan 2026](https://kpmg.com/us/en/taxnewsflash/news/2026/01/tnf-cyprus-tax-reform-legislation-enacted-and-effective-january-1-2026.html); [PwC Cyprus significant developments](https://taxsummaries.pwc.com/cyprus/corporate/significant-developments)
- The IP regime and non-dom regime remain after the reform (law-firm commentary). I found no detail on any changes to the IP box. — [Legal500 / Patrikios](https://www.legal500.com/intelligence/cyprus/tax/cyprus-as-a-corporate-hub-in-the-post-pillar-two-era)
- Cyprus VAT registration: €15,600 in 12 months for Cyprus-established businesses. Non-residents have no threshold. EU-established B2C digital sellers have a €10,000 EU-wide threshold, above which OSS applies. Non-EU sellers use non-Union OSS. Sources partly conflict. — [Avalara Cyprus](https://www.avalara.com/vatlive/en/country-guides/europe/cyprus/cyprus-vat-registration.html); [EC OSS Cyprus rules](https://vat-one-stop-shop.ec.europa.eu/national-vat-rules/cyprus-vat-rules_en); [Legarithm](https://legarithm.io/cyprus-vat-registration-non-eu-companies/); [Kintsugi](https://trykintsugi.com/sales-tax-guides/europe/cyprus)
- UK: £90k VAT threshold (2026/27), NETPs register from the first supply. — [GOV.UK VAT Notice 700/1](https://www.gov.uk/government/publications/vat-notice-7001-should-i-be-registered-for-vat/vat-notice-7001-should-i-be-registered-for-vat); [Avask](https://avask.com/blog/uk-vat-threshold-2026/)

### Inferences
- **Cyprus-based Ltd:** 15% corporation tax on profits. Qualifying IP income (software copyright) may get the IP box benefit (historically an effective rate of about 2.5% at 12.5%; at 15% the effective rate would be about 3%, my calculation from the 80% deduction, unverified for 2026). Selling via a merchant of record (Paddle, Lemon Squeezy, Stripe Tax) avoids handling OSS and UK VAT for B2C. B2B sales are reverse-charged in both regions.
- **UK-based:** no VAT registration needed below £90k unless voluntary. To sell B2C digital services to EU consumers from the UK, register for non-Union OSS (in any EU state) from the first sale, or use a merchant of record.
- Being based in Cyprus gives EU-side positioning (ViDA, GDPR adequacy is not an issue) and Greek-language credibility. Being based in the UK gives easier access to MTD and Companies House customers. Both markets can be served from either location.

### Gaps
- I found no primary Cyprus Tax Department text confirming the IP box rate after the reform.
- I did not research Cyprus Ltd formation costs, UK Ltd costs (Companies House incorporation fee) or the Cyprus non-dom/60-day rules.
- I did not research the Cyprus Deputy Ministry of Research, Innovation and Digital Policy grant schemes (e.g. RIF startup programmes).
