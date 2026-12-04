# Named prospective customers in Brazil for a Portuguese CV ("currículo") parsing API

Research date: 2026-12-04. About 17 web searches were run. Most findings come from search-result snippets and summaries of vendor pages and Brazilian tech press (Baguete, Startups.com.br, Startupi, Bloomberg Línea, Forbes Brasil, Tecnoblog). Few full pages were fetched, so check each row against the live site before outreach. No personal emails or phone numbers were collected. Routes in are company-level only.

Legend for "Source" in the table: [S#] refers to the numbered source list at the end of section 1. Where a cell says "not found", the searches turned up nothing public.

---

## 1. Who are the named Brazilian prospects, and what do they do with CVs today?

### Takeaway
Almost every Brazilian ATS that matters already promotes some form of "leitura de currículo" with AI: Gupy, Recrutei, Abler, Quickin, Pandapé, Selecty and Mindsight. That proves they ingest raw PDF/DOCX CVs. It also means a parse-only API is pitched as a cheaper, compliance-first, Portuguese-tuned replacement or fallback for an LLM or in-house parser, not as a first parser. The best openings are smaller ATS vendors and recently funded startups (InHire, Yapp, Recrutei, Abler, Selecty, Empregare, Jobconvo, Quickin, Coalize), plus internship agents (Nube, CIEE, Companhia de Estágios) and tech-talent marketplaces. Gupy, Sólides, Catho/Pandapé (Redarbor) and Vagas.com are mainly reference logos and low-probability buyers.

### Prospect table

| # | Company | City (HQ) | Segment | Size signal | Current parsing approach (if public) | Evidence they ingest raw CVs | Fit | One-line reason | Company-level route in |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Gupy | São Paulo | ATS / HR suite (market leader) | 4,000+ clients including 80% of the Ibovespa (Forbes BR, Dec 2026) [S1]; raised about US$92M (R$500M) from SoftBank/Riverwood in 2022 [S2] | In-house. Gupy calls its parser "one of the most efficient on the market" and says the match is not 100% [S3] | Candidates upload PDF/.doc/.docx and "agentes de IA" fill the profile [S3] | Low | Large in-house AI team; buys rather than rents. Useful as a benchmark, since complaints about its CV registration flow are public [S4] | gupy.io (contact/sales form); gupy.io/imprensa |
| 2 | Kenoby (now Gupy) | São Paulo | Former ATS | Acquired by Gupy in Feb 2022; brand retired, product folded into Gupy [S2] | n/a (merged) | n/a | Low (does not exist as a buyer) | Remove from list; it is part of Gupy | n/a |
| 3 | Sólides | Belo Horizonte | HR suite for SMEs (ATS, payroll, DP) | R$530M Series B led by Warburg Pincus, plus R$14M with DGF [S5] | Not found. Runs its own AI agents, including a WhatsApp hiring agent [S6] | Recruitment module plus a WhatsApp agent connecting companies and job seekers [S6] | Low–Medium | Heavily funded and building AI in-house; the SME focus could make a cheap parse-only component tempting, but unlikely | solides.com.br (sales form); partner program (verify) |
| 4 | Recrutei | Not confirmed (believed São Paulo; verify) | ATS / recruitment with AI ("Rê") | Not found | In-house/LLM "Rê" AI extracts CV data for automatic import, says it makes no automatic decisions, and admits it can make mistakes [S7] | Manual candidate registration in which the AI fills experience/education from the attached file [S7][S8] | High | Mid-size ATS whose AI positioning already matches "no automated decisions". A specialist PT-BR parser could cut LLM cost and errors | recrutei.com.br; help.recrutei.com.br |
| 5 | Abler | Not confirmed (verify) | ATS for SMEs/mid-market | Not found | Not named. Autofill from LinkedIn import or PDF/Word [S9] | "Cadastro de currículo" autofill from PDF/Word [S9] | High | Small/mid ATS with a PDF autofill feature it must maintain; good candidate to outsource the parsing layer | abler.com.br; help.abler.com.br |
| 6 | InHire | Salvador (BA) | ATS / recruitment platform for mid-large companies | DGF-led round (Aug 2025, undisclosed) with Bridge One and Endeavor Scale-Up Ventures; about 600–650+ clients (Cielo, Magalu, Banco Toyota); target R$60M revenue in 2026 [S10][S11] | Not found. Funding earmarked for "automação do processo de recrutamento com IA" [S10] | Not confirmed by docs (no public CV-reading feature found) | High | Freshly funded, building AI features now; buy-vs-build window is open | inhire.com.br (contact form); Reclame Aqui company page exists [S12] |
| 7 | Quickin | Not confirmed (verify) | ATS with AI | Not found | Not named. "Leitura automática do currículo" feeds a "Match Score" [S13] | Automatic CV reading [S13] | Medium | Ingests CVs, but its scoring (Match Score) is a feature we refuse to provide. Sell parsing only and let them keep scoring | quickin.io; quickin.io/plataforma |
| 8 | Pandapé (Redarbor: Infojobs / Catho / Computrabajo) | São Paulo / Barcelona group | ATS bundled with job boards | Group-level (Redarbor); the only ATS integrated with Infojobs and Catho [S14] | In-house. "Analisador Pandapé" auto-fills CV data after PDF/Word import [S15] | Imports PDF/Word CVs from the talent base [S15] | Low | Multinational group with its own analyzer and engineering | pandape.com/pt-br; supportcenter.infojobs.com.br |
| 9 | Catho (Redarbor) | São Paulo (Barueri) | Job board / career site | One of Brazil's largest job boards (no figure found) | In-house AI matches CVs to jobs [S16] | CV registration; AI evaluates the CV, including page count [S16] | Low | Group-owned; in-house AI | catho.com.br (empresas) |
| 10 | VAGAS.com (VAGAS for business) | São Paulo | Job board plus ATS | Not found in this pass | A third-party claim of automatic CV–job matching (unverified) [S17] | CV registration (common knowledge, not sourced here) | Low–Medium | Long-established with a large in-house stack; possible interest in PT-BR quality, but unverified | vagas.com.br (empresas contact) |
| 11 | Selecty | Paraná (city not confirmed; verify) | ATS plus digital admission, strong with RH consultancies/staffing | Described as a reference among RH consultancies [S18]; launched an AI recruiter bot in 2025 [S19] | Not found | Talent bank plus admission; ingests candidate files (inferred) | High | Serves staffing/consultancies, a high-volume parsing market at our price points | selecty.com.br |
| 12 | Empregare | Not confirmed (verify) | ATS plus onboarding for SMEs, corporates and consultancies | 1,300+ companies [S20] | Not found | Recruitment software with talent bank (inferred) | High | SMB/mid ATS serving consultancies; price-sensitive, so BRL tiers fit | empregare.com/pt-br/business |
| 13 | Jobconvo | Not confirmed (verify) | ATS / recruitment software | Not found | Not found. Blog promotes "triagem automática de currículos" [S21] | Automatic CV screening marketed [S21] | Medium | Ingests CVs; need to check whether it parses or only keyword-filters | jobconvo.com |
| 14 | Mindsight | São Paulo (verify) | AI-native people platform (recruitment, assessments); part of the Sankhya RH ecosystem [S22] | Not found | Not found. "AI screening algorithm" plus Mindmatch [S22] | Job-portal integrations and AI screening [S22] | Medium | Has a screening product (we don't score), but a parsing layer is needed upstream; corporate parent (Sankhya) may slow buying | mindsight.com.br |
| 15 | TAQE | São Paulo (verify) | Gamified recruitment for high-volume operational roles | Not found (CB Insights profile exists) | Not found | Candidate bank for operational roles [S23] | Medium | High volume, but operational candidates often have no CV document; parsing matters less | taqe.com.br |
| 16 | Jobecam | São Paulo (verify) | Blind/diversity recruitment (3D avatars masking skin colour, voice, gender) [S24] | Not found | Not found | Not confirmed | High (positioning) / unknown (volume) | Anti-bias brand matches redaction of photo, age and marital status exactly | jobecam.com |
| 17 | INTERA (byintera) | Salvador (BA), founded 2018 | Tech recruitment ("Talent Hacking") / RPO | Raised R$9.8M (Startups.com.br) [S25] | Not found | Sourcing pipeline; delivers 6 talents per cycle [S26] | Medium | Tech-recruitment RPO that handles CVs at volume; may prefer to build | byintera.com |
| 18 | Yapp | Belo Horizonte (MG) | Recruitment automation, multi-agent AI | R$6M pre-seed; 50+ clients; 12 AI agents planned by mid-2026; spin-off of Yellow consultancy [S27][S28] | Not found | Recruitment automation (inferred) | High | Early, agent-heavy, cost-sensitive; buying a compliant parse step beats building one | yapp (find site via startups.com.br article) [S28] |
| 19 | Coalize | Not confirmed (verify) | HR tech | R$3.2M seed (Urca Angels, Grão VC) [S29] | Not found | Not confirmed | Medium | Recently funded HR tech; recruitment relevance not confirmed | startups.com.br article [S29] |
| 20 | Start Carreiras | Not confirmed (verify) | Career / jobs platform for young people | R$13M led by Graphene Ventures (Apr 2025) [S30] | Not found | Not confirmed | Medium | Funded career platform; youth candidates often upload simple CVs | baguete.com.br article [S30] |
| 21 | Comp | São Paulo (verify) | Compensation / HR analytics | R$100M Series A led by Khosla (Feb 2026) [S31] | n/a | Not a CV ingester | Low | Comp/payroll analytics, not recruitment | — |
| 22 | Humand | Buenos Aires (strong in Brazil) | Employee app / internal comms | US$66M Series A (Kaszek, Goodwater) [S32] | n/a | Not a CV ingester | Low | Not recruitment-focused | — |
| 23 | Revelo | São Paulo | Tech talent marketplace (remote devs) | About 1.5M candidates (unverified blog figure) [S33] | Not found | Candidates register CVs [S33] | Medium | Tech talent marketplace; English/PT CVs; may already use a global parser | revelo.com.br |
| 24 | GeekHunter | Florianópolis (verify) | Tech recruitment marketplace | About 400k professionals (unverified blog) [S33] | Not found | Candidate profiles | Medium | Profile-based; CV upload matters for onboarding | geekhunter.com.br |
| 25 | Programathor | Not confirmed (verify) | Dev job board | About 200k users (unverified blog) [S33] | Not found | Candidate profiles | Medium | Small dev job board; cheap tiers fit | programathor.com.br |
| 26 | Trampos.co | São Paulo (verify) | Creative/tech job board | Not found [S33] | Not found | Not confirmed | Medium–Low | Small job board; volume unknown | trampos.co |
| 27 | 99jobs | São Paulo (verify) | Culture-fit job platform | Not found | Not found | Not confirmed | Medium–Low | Niche job site; volume unknown | 99jobs.com |
| 28 | Nube (Núcleo Brasileiro de Estágios) | São Paulo (Osasco; verify) | Internship/apprentice agent | Describes itself as the largest private integration agent [S34] | Not found | Students register CVs on the site [S34] | High | Huge volume of student CVs; LGPD-sensitive (minors and apprentices); redaction is a real selling point | nube.com.br (empresas) |
| 29 | CIEE | São Paulo | Non-profit internship/apprentice agent | National reach (no figure found) | AI matching of job requirements to profiles (per competitor content) [S35] | Student profile/CV registration | Medium | Very large but non-profit and bureaucratic (procurement); in-house matching | ciee.org.br |
| 30 | Companhia de Estágios | São Paulo (verify) | Internship/trainee recruitment | Not found | "Pré-seleção com inteligência artificial exclusiva" [S36] | Candidate applications | Medium | Mid-size with proprietary AI pre-selection; parsing could feed it | ciadeestagios.com.br/en/solutions |
| 31 | Academia do Universitário | Not confirmed (verify) | AI-native internship/early-careers platform | Not found | AI-native positioning [S35] | Student profiles | Medium | Smaller AI-native challenger to CIEE; build-vs-buy open | academiadouniversitario.com.br |
| 32 | Mappa | US-incorporated, Brazilian founder | HR tech / recruitment AI | US$3.4M raised [S37] | Not found | Not confirmed | Medium | Funded recruitment AI with Brazilian roots; verify product | startups.com.br tag page [S37] |
| 33 | SINE / Portal Emprega Brasil (MTE) | Brasília | Government job intermediation | National | In-house / government IT (Dataprev) — not sourced | Worker registration | Low | Public procurement (licitação), and a foreign seller can't easily bid | — |
| 34 | Randstad Brasil, ManpowerGroup Brasil, Adecco Brasil | São Paulo | Global staffing | Global groups | Global ATS stacks (not sourced) | Yes (staffing) | Low | Global procurement and tools | — |

Notes on rows:
- Talentify, Hunter.ai, eureca, Recruiter.io BR, Luandre and Grupo Employer were searched for but returned nothing usable. Gaps are listed below.
- City "verify" means it was not confirmed in this pass. Do not rely on it.

### Cited Findings
- [S1] Gupy serves 4,000+ clients, including 80% of Ibovespa companies (Itaú, Ambev, GPA, Vivo) — [Forbes Brasil, Dec 2026](https://forbes.com.br/carreira/2026/12/gupy-transforma-dados-em-resultados-para-a-gestao-de-pessoas-com-inteligencia-artificial/). Its R&S product page says "+2.500 clientes" — [Gupy](https://www.gupy.io/software-de-recrutamento-e-selecao?utm=blog-gupy). In 2025 it had 3.5M+ hires, about 100k jobs/month and 90k hires/month — [Baguete](https://www.baguete.com.br/noticias/gupy-ia-comanda-selecao).
- [S2] Gupy bought Kenoby in Feb 2022, shortly after a US$92M (R$500M) round led by SoftBank and Riverwood. Kenoby's brand was discontinued and its 100 staff merged in. The combined company had 2,300+ customers — [Bloomberg Línea](https://www.bloomberglinea.com/2022/02/10/after-92m-round-softbank-funded-gupy-buys-brazils-competitor-kenoby/); [Gupy blog](https://www.gupy.io/blog-do-emprego/kenoby-agora-e-gupy).
- [S3] Gupy's own page: candidates upload PDF/.doc/.docx and AI agents fill the profile. Gupy calls its parser "um dos mais eficientes do mercado" but says the match is not 100% and candidates should review every field. Experience and skills are used for ranking; personal and diversity data are not — [Gupy: preenchimento do currículo](https://www.gupy.io/inteligencia-artificial/preenchimento-do-curriculo). Recruiters see only the parsed profile fields, not the file — [Gupy blog do emprego](https://www.gupy.io/blog-do-emprego/preenchimento-de-curriculo).
- [S4] Candidate complaints about Gupy include long processes, little information, and complex CV registration ("cadastro do currículo") — [Tecnoblog](https://tecnoblog.net/especiais/processo-seletivo-longo-e-feedbacks-rasos-o-que-acontece-com-a-gupy/). Reclame Aqui case about viewing a CV — [Reclame Aqui](https://www.reclameaqui.com.br/gupy/erro-ao-acessar-andamento-de-vagas-e-visualizar-curriculo_oSdh5xKxy7I3T9vb/).
- [S5] Sólides raised R$530M (Series B, Warburg Pincus), then R$14M with DGF — [Sólides blog](https://solides.com.br/blog/solides-recebe-aporte-de14-milhoes/).
- [S6] Sólides' first AI agent connects companies with job seekers via WhatsApp, without an ATS integration — [NeoFeed brand story](https://neofeed.com.br/brand-stories/apresentado-por-solides/solides-usa-inteligencia-artificial-para-transformar-o-rh-e-expandir-sua-presenca-entre-pequenos-negocios/).
- [S7] Recrutei's AI "Rê" extracts CV information for automatic data import, takes no automatic decision for the recruiter, and may make mistakes — [Recrutei help: Rê](https://help.recrutei.com.br/pt-BR/articles/7437930-re-da-recrutei-inteligencia-artificial).
- [S8] In manual candidate registration, the AI fills experiences, education and courses from the attached file — [Recrutei help: cadastro de candidatos](https://help.recrutei.com.br/pt-BR/articles/6346764-cadastro-de-candidatos).
- [S9] Abler autofills a candidate CV from a LinkedIn import or a PDF/Word file — [Abler help](https://help.abler.com.br/cadastro-de-curr%C3%ADculo-para-candidatos-p%C3%A1gina-de-ajuda-abler).
- [S10] InHire (Salvador) round led by DGF with Bridge One and Endeavor Scale-Up Ventures, amount undisclosed (Aug 2025). Funds go to AI recruitment automation and large-company expansion. About 600 clients — [Baguete](https://www.baguete.com.br/noticias/inhire-capta-recursos-com-dgf); [ComputerWeekly BR](https://www.computerweekly.com/br/noticias/366629432/InHire-recebe-investimento-para-acelerar-expansao-nas-maiores-empresas-do-Brasil). Later coverage cites 650+ clients (Cielo, Magalu) and a R$60M revenue target for 2026 (from the search summary; the exact article was not isolated). Growth claims conflict: "300% in 2024" in one source, "quadrupled revenue" in another.
- [S11] Banco Toyota recruits with InHire — [Baguete](https://www.baguete.com.br/noticias/banco-toyota-recruta-funcionarios-com-inhire).
- [S12] InHire Reclame Aqui page — [Reclame Aqui](https://www.reclameaqui.com.br/empresa/inhire-software-de-recrutamento/lista-reclamacoes/).
- [S13] Quickin: automatic CV reading feeds a "Match Score"; the final decision stays human — [Quickin plataforma](https://www.quickin.io/plataforma).
- [S14] Pandapé is marketed as the only HR software integrated with Infojobs and Catho — [Infojobs materiais](https://materiais.infojobs.com.br/conheca-o-pandape).
- [S15] After a PDF/Word CV is imported, the "analisador Pandapé" fills in the CV information automatically — [Infojobs support center](https://supportcenter.infojobs.com.br/hc/pt-br/articles/41245644359441-Posso-importar-curr%C3%ADculos-da-minha-base-de-talentos).
- [S16] Catho's AI evaluates the CV to match jobs; factors include number of pages — [Catho](https://www.catho.com.br/carreira-sucesso/inteligencia-artificial/).
- [S17] Claim that Vagas.com does automatic CV–job matching. The source is a commercial CV-tool site, so this is unverified — [AjustaCV](https://ajustacv.com/ats).
- [S18] Selecty is described as a reference among RH consultancies and is based in Paraná — [Revista TI](https://revistati.com.br/noticias/empresa-do-parana-promove-debate-nacional-sobre-o-futuro-do-recrutamento-e-selecao-na-era-da-ia); [Selecty](https://selecty.com.br/).
- [S19] Selecty launched an AI recruiter bot and claims up to a 78% reduction in time-to-hire for one client — [Business Moment](https://businessmoment.com.br/selecty-bot-recrutador-ia-rh/).
- [S20] Empregare serves SMEs, large corporates and RH consultancies, with 1,300+ companies (figure from the search summary) — [Empregare business](https://www.empregare.com/pt-br/business/sistemas/recrutamento-selecao).
- [S21] Jobconvo blog promotes automated CV screening — [Jobconvo](https://jobconvo.com/blog/automatizacao-do-recrutamento-e-selecao).
- [S22] Mindsight is an "AI-native" people platform with portal integrations, Mindmatch, and an AI screening algorithm, in the Sankhya RH ecosystem — [Mindsight](https://mindsight.com.br/software-de-recrutamento-e-selecao/).
- [S23] TAQE focuses on operational roles, with a candidate bank, tests and automations; it does not serve manager or director roles — [TAQE](https://taqe.com.br/).
- [S24] Jobecam uses 3D avatars to mask skin colour, accent, voice, hair and gender in interviews — [Ideia Sustentável](https://ideiasustentavel.com.br/diversidade-conheca-o-software-que-usa-inteligencia-artificial-para-evitar-discriminacoes-na-hora-do-recrutamento/).
- [S25] INTERA raised R$9.8M to recruit tech talent — [Startups.com.br](https://startups.com.br/negocios/hrtech-intera-levanta-r-98-mi-para-recrutar-talentos-de-tecnologia/).
- [S26] INTERA (Salvador, founded 2018) promises at least 6 talents in up to two cycles within 30 days (company claim) — [byintera](https://byintera.com/solucoes/servico-de-recrutamento-e-selecao/).
- [S27] Yapp (Belo Horizonte) raised R$6M and has 50+ clients. It is a spin-off of Yellow and planned 12 AI agents by mid-2026 — [Startupi](https://startupi.com.br/yapp-capta-r-6-milhoes-aposta-em-ia/); [Diário do Comércio](https://diariodocomercio.com.br/negocios/startup-mineira-yapp-quer-escalar-selecao-pessoas-ia/).
- [S28] Yapp planned US/Canada tests and was targeting R$1M revenue in 2025 — [Startups.com.br](https://startups.com.br/negocios/hrtech/apos-captar-r-6m-yapp-prepara-expansao-internacional/).
- [S29] Coalize raised a R$3.2M seed (Urca Angels, Grão VC) — [Startups.com.br](https://startups.com.br/negocios/hrtech/coalize-capta-r-32m-e-mira-expansao-nacional/).
- [S30] Start Carreiras raised R$13M led by Graphene Ventures — [Baguete](https://www.baguete.com.br/noticias/start-carreiras-capta-r-13-milhoes).
- [S31] Comp raised a R$100M Series A led by Khosla — [Forbes Brasil](https://forbes.com.br/carreira/2026/02/conheca-os-fundadores-por-tras-da-hrtech-brasileira-que-levantou-r-100-milhoes/).
- [S32] Humand raised a US$66M Series A — [Bloomberg Línea](https://www.bloomberglinea.com.br/startups/humand-capta-us-66-mi-e-atrai-kaszek-e-marcos-galperin-como-investidores/?outputType=amp).
- [S33] Unverified user counts from a 2025 roundup blog: Revelo about 1.5M candidates, GeekHunter about 400k, Programathor about 200k — [Divulga Vagas](https://divulgavagas.com.br/blog/15-melhores-sites-para-buscar-emprego-no-brasil-em-2025).
- [S34] Nube presents itself as the largest private integration agent; students register CVs on the site — [Nube](https://www.nube.com.br/estudantes/vagas/).
- [S35] CIEE "Soluções Especiais" uses AI to match job requirements with profiles (claim made in competitor content, so treat as biased) — [Academia do Universitário](https://www.academiadouniversitario.com.br/blog/ciee-academia-do-universitario-comparacao).
- [S36] Companhia de Estágios offers "pré-seleção com inteligência artificial exclusiva" — [Cia de Estágios](https://www.ciadeestagios.com.br/en/solutions/).
- [S37] Mappa (founded in the US by a Brazilian) raised US$3.4M — [Startups.com.br tag hrtech](https://startups.com.br/tag/hrtech).

### Inferences
- The "parse-only, no scoring" message is differentiating but has to be pitched carefully. Quickin, Mindsight, Gupy and CIEE all sell scoring or matching, so the API should be framed as the clean upstream layer that feeds their own matching, with redaction helping their LGPD posture. Recrutei already says its AI "makes no automatic decisions", so the two positions align.
- Gupy states that its parser output (not the file) is what recruiters see. Parsing quality therefore directly affects candidates, and Gupy admits that quality is imperfect. Smaller ATS vendors face the same problem with fewer resources, which is the strongest pitch.
- The Selecty and Empregare segments (staffing consultancies) and the internship agents (Nube, Companhia de Estágios) are likely the highest-volume, most price-sensitive buyers. The R$369–1,390 tiers suit them.
- Several ATS vendors probably already use a general-purpose LLM (OpenAI/Gemini) for extraction. That is inferred from "agentes de IA" language, not confirmed. The competitive pitch is cost per CV, determinism, PT-BR conventions (PJ/MEI/"atual") and redaction, not "we use AI".
- Highest-priority outreach: Recrutei, Abler, InHire, Selecty, Empregare, Yapp, Jobecam, Nube, then Jobconvo, Quickin, Companhia de Estágios, GeekHunter/Programathor.

### Gaps
- No public evidence was found of any Brazilian ATS naming Textkernel, RChilli, Affinda or DaXtra as its parser. Searches for "parceiro Brasil" returned only generic global comparisons ([Eden AI](https://www.edenai.co/post/best-resume-parser-apis)). Current parsing vendors for all rows except Gupy, Recrutei and Pandapé (in-house) are unknown.
- Nothing usable was found on Talentify, Hunter.ai, eureca, Recruiter.io BR, Luandre or Grupo Employer. Brazilian staffing firms (Luandre, Grupo Employer, RHBrasil, Gi Group BR) and their tooling were not researched in depth. Their n8n/Make/Zapier use is not publicly documented.
- Employee counts were not gathered (they would need LinkedIn company pages, which were not fetched). HQ cities marked "verify" are unconfirmed.
- No partner or API documentation pages were confirmed for any company. The routes in listed are homepages or help centres. Recrutei, Gupy and Sólides are believed to have integration or partner programmes, but this was not verified.
- The Distrito HR Tech Report 2025/2026 was not retrieved, so there is no consolidated count of Brazilian HR techs.
- University career services (USP, Unicamp, FGV, Insper career offices) were not researched. They are probably low volume and procurement-heavy.

---

## 2. How do Brazilian companies prefer to buy, and what does that mean for a foreign seller?

### Takeaway
B2B buyers in Brazil commonly expect BRL pricing, Pix or boleto, and a fiscal document (NFS-e). A foreign seller without a Brazilian entity can't issue an NFS-e, and the buyer then carries cross-border tax costs (IOF on FX, plus import-of-services taxes and, under the tax reform, CBS/IBS self-assessment). The usual workarounds are a merchant of record that collects locally, or invoicing in USD/EUR by card to small buyers who accept it.

### Cited Findings
- Advice to use local methods (Pix, boleto) because they carry different IOF treatment from international card payments — [PayPro Global: IOF Brasil](https://payproglobal.com/pt_br/respostas/o-que-e-iof-brasil/).
- Under the tax reform, non-resident providers must apply CBS/IBS. Brazilian business customers may have to self-assess if the supplier does not collect, and the place of supply for cross-border B2B is the destination (Brazil) — [PayPro Global: SaaS tax Brazil](https://payproglobal.com/pt_br/imposto-sobre-vendas-de-saas/brasil/). This is vendor content; confirm with a Brazilian accountant.
- NFS-e is mandatory whenever a Brazilian company provides services. This is the reverse direction (Brazilian exporter), but it shows the NFS-e culture buyers' finance teams expect — [Wise BR](https://wise.com/br/blog/emitir-nota-fiscal-empresa-estrangeira).

### Inferences
- For small ATS startups (Yapp, Abler, Recrutei), a USD/EUR card subscription is probably acceptable, since they already pay OpenAI/AWS in USD. For consultancies, internship agents and corporates, expect requests for a boleto/Pix and a nota fiscal. A Brazil-capable merchant of record (one that issues local invoices and accepts Pix/boleto) removes most of this friction.
- Listing prices in BRL (as planned) is correct. Buyers will still compare against the BRL cost of USD alternatives after IOF.

### Gaps
- No official Receita Federal source was retrieved on the exact withholding/CIDE/PIS-COFINS-import treatment of SaaS imports in 2026 during the CBS/IBS transition. Needs a professional check.
- No survey data was found on the share of Brazilian SMBs paying SaaS by Pix vs boleto vs card.

---

## 3. Public signals of poor CV reading and demand for "parser de currículo"

### Takeaway
Public complaints exist mainly against Gupy and focus on its cumbersome CV registration flow. Vendors themselves (Gupy, Recrutei) admit their parsers are imperfect. Foreign tools (Parseur, Zyla, CandidateZip) appear in Portuguese searches for "parser de currículo", while no Brazilian-built parser API showed up, which suggests the niche is open.

### Cited Findings
- Gupy: "the match is not 100%; review field by field" — [Gupy](https://www.gupy.io/inteligencia-artificial/preenchimento-do-curriculo). Recrutei: the Rê AI "pode cometer erros" — [Recrutei help](https://help.recrutei.com.br/pt-BR/articles/7437930-re-da-recrutei-inteligencia-artificial).
- Candidates list CV registration as their first complaint about platforms like Gupy — [Tecnoblog](https://tecnoblog.net/especiais/processo-seletivo-longo-e-feedbacks-rasos-o-que-acontece-com-a-gupy/).
- Portuguese-language results for "parser de currículo API" return foreign vendors: Parseur (PT landing page), Zyla Labs resume parser API, and CandidateZip (Power Automate connector) — [Parseur PT](https://parseur.com/pt/extracao-dados/analisador-de-curriculos); [Microsoft Learn CandidateZip](https://learn.microsoft.com/pt-br/connectors/candidatezip).
- An academic study (REASE) on AI CV screening in Brazil cites the LGPD right to review automated decisions — [REASE](https://periodicorease.pro.br/rease/en/article/download/33223/21776/115489).

### Inferences
- The LGPD automated-decision angle (Art. 20) supports a "parse only, never score" positioning for compliance-conscious buyers such as Jobecam, Recrutei and the internship agents.

### Gaps
- No LinkedIn posts or Reclame Aqui complaints specifically about smaller ATS vendors misreading CVs were found. Neither LinkedIn nor B2B Stack/G2 Brasil reviews were searched directly.
