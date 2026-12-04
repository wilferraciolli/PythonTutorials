# Brazil-specific API opportunities for a solo developer (as of Dec 2026)

Scope: Brazil only. Prices are in BRL unless stated. Research date 2026-12-04. Many vendor prices come from vendor pages fetched on that date. Where a figure comes only from a competitor's blog or a third-party aggregator, it is marked "unverified".

## 1. Fiscal documents (NF-e, NFC-e, NFS-e Nacional, CT-e, MDF-e) and the tax reform

### Takeaway
Fiscal-document APIs are the clearest Brazil-only API market with paying customers, but issuing documents is a crowded, compliance-heavy space. Established vendors charge about R$ 63 to R$ 660 a month plus R$ 0.055 to R$ 0.16 per document. The tax reform keeps changing XML layouts through 2026 and 2027, with the national NFS-e from Jan 2026, IBS/CBS fields becoming mandatory, and Simples Nacional joining in 2026-2027. That churn creates demand on the read side: parsing, validating and extracting data from NF-e/NFS-e XML, DANFE PDFs and NFC-e receipt photos. A solo developer can serve that side statelessly, without becoming a certified issuer.

### Cited Findings
**Regulatory timeline**
- LC 214/2025 requires municipalities to join the national NFS-e standard (NFS-e Padrão Nacional) from 1 Jan 2026. Municipalities may use their own system that shares data with the national platform, or the free national issuer (Emissor Nacional). Municipalities that do not join lose voluntary federal transfers from Jan 2026 and risk their full share of IBS revenue. — [Contábeis](https://www.contabeis.com.br/noticias/71679/nfs-e-nacional-sera-obrigatoria-para-municipios-a-partir-de-2026/); [SEFIN-RO](https://reformatributaria.sefin.ro.gov.br/noticias/municipios-devem-fazer-adesao-obrigatoria-a-nfs-e-nacional-ou-perderao-recursos-em-2026)
- By early Aug 2025, 1,463 municipalities had signed the national NFS-e agreement. This is an old figure, and I found no current count. — [SEFIN-RO](https://reformatributaria.sefin.ro.gov.br/2025/08/12/municipios-devem-fazer-adesao-obrigatoria-a-nfs-e-nacional-ou-perderao-recursos-em-2026/)
- Some capitals, such as Rio de Janeiro, moved to the national portal from 01/01/2026. — [Jornal Contábil](https://www.jornalcontabil.com.br/noticia/emissao-da-nfs-e-via-portal-nacional-a-partir-de-1-de-janeiro/)
- One schedule says Simples Nacional companies must issue NFS-e in the national standard from Sept 2026 (Resolução CGSN 189/2026). This is a secondary source and I did not verify it against the resolution text. — [Jornal Contábil](https://jornalcontabil.com.br/noticia/nfs-e-padrao-nacional-passa-a-ser-uma-obrigacao-em-2026/)
- The national NFS-e already has its own reform layout technical notes (NT 003 RTC, the new IBS/CBS layout) and sector layouts such as NT 006, "NFS-e Via", dated 2026-01-28. — [gov.br/nfse NT 003](https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/rtc/nt-003-1-2-se-cgnfse-novo-layout-rtc.pdf); [gov.br/nfse NT 006](https://www.gov.br/nfse/pt-br/nfs-e-via/documentacao-tecnica/nt-006-se-cgnfse-leiaute-nfse-via-v20260128.pdf)
- NF-e/NFC-e: NT 2025.002 added IBS, CBS and Imposto Seletivo groups. The obligation comes from LC 214/2025 art. 348 from 01/01/2026. v1.33 (Dec 2025) relaxed rejection 1115, so notes without IBS/CBS were not rejected in Jan 2026. — [Senior, Dec 2025](https://documentacao.senior.com.br/exigenciaslegais/noticias/federal/2025/2025-12-02-reforma-tributária-nota-fiscal-eletronica-flexibilizacao-do-preenchimento-do-ibs-e-cbs-em-janeiro-de-2026); [CRC-SP](https://online.crcsp.org.br/portal/noticias/noticia.asp?c=10957)
- NT 2025.002 v1.40 (May 2026) makes the CBS/IBS fields mandatory. Production for Simples (CRT=1), excess sublimit (CRT=2) and MEI (CRT=4) is reported as 04/01/2027. — [FIEMG IE-40](https://www.fiemg.com.br/wp-content/uploads/2026/05/IE-40-Nota-Tecnica-1.40-maio-de-2026.pdf)
- NT 2025.002 v1.53 (Oct 2026): homologation (testing) until 09/11/2026 and production from 16/11/2026, changing rule B25-40. The layout is still changing in late 2026. — [Senior, Oct 2026](https://documentacao.senior.com.br/exigenciaslegais/noticias/federal/2026/2026-10-30-nf-e-nfc-e-nota-tecnica-no-2025-002-versao-1-53-reforma-tributaria-adequacoes-nf-e-nfc-e)
- Split payment, where IBS/CBS is withheld at settlement: reported as starting in 2027, optional and gradual, B2B first. A TEF pilot is projected for Mar 2027, with TED, Pix and boleto later in 2027. Dynamic-QR Pix, Pix Automático and boleto would use a "super inteligente" split based on seller-supplied data. Sources conflict, and some claim tests in 2026 or a mandate only in 2028. — [Brasil61, Sep 2026](https://brasil61.com/n/reforma-tributaria-split-payment-sera-testado-em-operacoes-entre-empresas-em-2027-bras2617158.amp); [Econet](https://blog.econeteditora.com.br/split-payment-inicia-testes-em-2026-entenda-o-funcionamento-e-as-previsoes-para-2027.md); [IstoÉ Dinheiro](https://istoedinheiro.com.br/split-payment-2027-obrigatoriedade-2028)

**Vendor pricing**
- **Focus NFe** (official page, Dec 2026):

  | Plan | Price per month | CNPJs | Documents included | Price per extra document |
  |---|---|---|---|---|
  | Solo | R$ 94.90 | 1 | 100 | R$ 0.11 |
  | Start | R$ 119.90 | 3 (+R$ 39.90 per extra CNPJ) | 100 per CNPJ | R$ 0.11 |
  | Growth | R$ 572 | Unlimited | 4,000 | R$ 0.125 |
  | Retail | R$ 62.90 | 1 | 500 NFC-e + 100 NF-e | R$ 0.055 per NFC-e, R$ 0.16 per NF-e |
  | Retail+ | R$ 657.90 | Unlimited | 9,000 NFC-e + 1,000 NF-e | R$ 0.065 per NFC-e, R$ 0.16 per NF-e |
  | Enterprise | Quote | Unlimited | For more than 50k documents a month | Not stated |

  The main plans cover issuing NF-e, NFS-e, NFC-e, CT-e, MDF-e, NFCom and DCe, plus receiving NF-e, CT-e and NFS-e Nacional. Received documents count against the allowance like issued ones. There is a 30-day trial, no setup fee and no lock-in. — [Focus NFe preços](https://focusnfe.com.br/precos/)
- Focus NFe says that from 2027 its listed prices will exclude CBS/IBS/ISS, which will be shown separately. It says the net price is unchanged, at a R$ 94.35 base per R$ 100 paid today. — [Focus NFe preços 2027](https://focusnfe.com.br/precos/precos-2027-reforma-tributaria/)
- **NFE.io:** NF-e Base R$ 190/month (up to 250 notes), Crescimento R$ 265/month (500), Escala R$ 375/month (1,000). NFC-e Base R$ 220/month (2,000). Enterprise on quote. Its pages are inconsistent with each other. NFE.io also offers an MCP server billed at API rates. — [NFE.io NF-e](https://nfe.io/precos/emissao-nfe); [NFE.io NFC-e](https://nfe.io/precos/emissao-nfce); [NFE.io MCP](https://nfe.io/mcp)
- **Webmania:** PME R$ 249.90 and Business from R$ 599.90. Unverified, from a competitor (Notaas) comparison dated Nov 2026. — [Notaas](https://www.notaas.com.br/blog/post/webmania-api-nfe-nfce-ecommerce-comparativo-notaas-2026/)
- The same competitor blog lists Focus NFe at older or lower prices (Solo R$ 89.90, Growth R$ 548). This conflicts with the official page above, which is more current. — [Notaas on Focus](https://www.notaas.com.br/blog/post/focus-nfe-api-precos-planos-cidades-homologadas-alternativa-comparativo-notaas-2026/)
- **PlugNotas (TecnoSpeed):** a REST API for NF-e, NFS-e, NFC-e and MDF-e. No public price was found. — [TecnoSpeed blog](https://blog.tecnospeed.com.br/plugnotas/)
- **Arquivei/Qive:** focuses on receiving and managing documents (it bought ConexãoNF-e). No public price was found. — [Startups.com.br](https://startups.com.br/ma/arquivei-compra-rival-conexaonf-e-e-mira-automacao-de-rotinas-fiscais/)
- New entrants (Notaas) are publishing comparison content against Focus and Webmania, so the issuing market is competitive and price-led. — [Notaas](https://www.notaas.com.br/blog/post/focus-nfe-api-precos-planos-cidades-homologadas-alternativa-comparativo-notaas-2026/)

### Inferences
- Issuing NF-e is a poor fit for a solo developer on Cloudflare Workers. It needs A1 digital certificates per customer, SOAP/mTLS with 27 state SEFAZ services plus contingency handling, municipal NFS-e quirks, and constant NT updates. Incumbents charge about R$ 0.06 to R$ 0.16 per document. Competing on price there leaves little margin.
- Better fits for the existing invoice/receipt extraction, OCR, doc-to-markdown and PDF services:
  - A stateless "NF-e/NFS-e XML to normalised JSON" parser that understands the new IBS/CBS/IS groups, NFS-e Nacional and legacy municipal layouts.
  - An access-key (chave de acesso) validator/decoder (44 digits: UF, AAMM, CNPJ, model, series, number, check digit) and a DANFE/DANFSe PDF generator from XML. The PDF generation service maps directly onto this.
  - DANFE PDF/photo to structured data for accounts-payable automation and expense apps.
  - NFC-e receipt photo or QR code to items list. The NFC-e QR code holds a SEFAZ consultation URL, and receipt OCR covers the rest.
  These do not need a certificate and do not compete with issuers. Some issuers or ERPs may resell them.
- Reform churn makes "tell me what changed and validate my XML against NT 2025.002 vX" useful in 2026-2027. Price it per call or per month, aimed at ERP/SaaS developers.

### Gaps
- Current count of municipalities on NFS-e Nacional, and the exact Simples Nacional national NFS-e date: not verified against official text.
- No public pricing found for PlugNotas, eNotas, Qive/Arquivei or SEFAZ-consultation APIs.
- No pricing found for existing "XML parse" or "DANFE OCR" niche APIs. I could not size that segment.
- I did not verify whether CT-e/MDF-e have equivalent reform NTs with 2026 dates.

## 2. Payments: PIX (BR Code, Pix Automático, Pix por aproximação) and boletos

### Takeaway
PIX keeps expanding: Pix Automático since June 2025 (R$ 3.5bn in Q2 2026), contactless Pix through wallets and Open Finance JSR, and split payment pilots from 2027. Moving money, however, requires a licensed PSP. Asaas charges about R$ 1.99 per Pix or boleto received and R$ 0.49 + 2.99% on card, and the gateways give away QR generation free inside their APIs. A stateless utility that builds and parses static Pix "copia e cola" (EMV/BR Code) payloads and boleto linha digitável/barcodes is easy to build but mostly commoditised by open-source libraries. Its realistic value is as a free lead-magnet or bundled feature, not a standalone revenue line.

### Cited Findings
- Pix Automático launched in June 2025. In Q2 2026 it moved R$ 3.5bn across 9.5m transactions. — [Finsiders](https://finsidersbrasil.com.br/giro-noticias/pix-automatico-cresce-no-1o-semestre-de-2026-diz-bc/)
- In 2026 the Banco Central (BCB) made Pix Automático mandatory for institutions, published IN 743 (11/6/2026) on its operating procedures, and set new security rules. Use from salary accounts (conta-salário) is allowed from 1 Jul 2027. — [BCB Fórum Pix Nov 2026](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Forum_Pix_Plenaria/20261126-Forum_Pix.pdf); [Contábeis](https://www.contabeis.com.br/noticias/73344/pix-automatico-torna-se-obrigatorio-para-bancos-em-todo-o-pais/); [SBT News](https://sbtnews.sbt.com.br/noticia/economia/bc-libera-pix-automatico-em-conta-salario-a-partir-de-2027)
- A Sept 2026 BCB round of rules covers fraud, hybrid billing ("cobrança híbrida", boleto plus Pix) and salary accounts. — [Mercado&Consumo](https://mercadoeconsumo.com.br/18/09/2026/meios-de-pagamento/pix-tera-novas-regras-para-fraudes-cobranca-hibrida-e-contas-salario/)
- Pix por aproximação (contactless): Google Wallet launched it on 4 Nov 2024 with C6, PicPay and Itaú, and expanded it on 28 Feb 2025. It runs on Open Finance "Jornada Sem Redirecionamento" (JSR), with an initial limit of R$ 500 per transaction. — [Tecnoblog](https://tecnoblog.net/noticias/google-pay-anuncia-pix-por-aproximacao-com-itau-c6-bank-e-picpay/); [IstoÉ Dinheiro](https://istoedinheiro.com.br/pix-por-aproximacao-estreia-no-brasil-entenda-como-funciona-e-quem-podera-usar); [Santander](https://www.santander.com.br/blog/pix-google-pay)
- Pix is also available in Chrome without opening the bank app. — [Canaltech](https://canaltech.com.br/apps/pix-chega-ao-chrome-para-pagamentos-sem-abrir-o-app-do-banco/)
- **Asaas** standard fees:
  - R$ 1.99 per Pix received and per boleto paid, charged on payment rather than on issue.
  - Card: R$ 0.49 + 2.99%, with no monthly fee.
  - Receivables anticipation: card 1.25% a month, boleto from 5.79% a month.
  - Partner and promo rates are lower, for example Pix R$ 0.99 to R$ 1.29, boleto R$ 1.89, card 1.99% + R$ 0.49.
  — [Asaas preços](https://www.asaas.com:443/precos-e-taxas); [Quasa comparison, Oct 2026](https://quasa.io/pt/media/asaas-ou-iugu-tarifa-publicada-vence-ate-o-volume-pedir-proposta); [Asaas partner page](https://www.asaas.com/parceiros/sundaydrops)
- Split payment will apply to Pix and boleto from 2027 (see section 1). — [Brasil61](https://brasil61.com/n/reforma-tributaria-split-payment-sera-testado-em-operacoes-entre-empresas-em-2027-bras2617158.amp)

### Inferences
- A licensed PSP or bank is needed to receive and settle Pix or boletos. A solo developer should integrate Asaas, Efí, Mercado Pago, Pagar.me or Iugu rather than compete with them.
- Products that do have value:
  - **Pix payload parser/validator.** Decode a BR Code (EMV TLV + CRC16), extract the key, amount, merchant, city and txid, and flag dynamic-QR URLs. Useful for anti-fraud and bookkeeping reconciliation, and fits the existing QR service.
  - **Boleto linha digitável to barcode conversion** with due date (fator de vencimento), amount, bank code and check-digit validation. The due-date factor reset on 22 Feb 2025 is from general knowledge and needs verification. Fits OCR and receipt extraction: "photo of a boleto to payable data".
  - **Uptime monitor and webhooks services sold as "webhook relay/retry for Pix notifications"** to small integrators.
- Willingness to pay for stateless Pix/boleto utilities alone is likely low, because free libraries exist in every language. Bundle them with OCR ("read boleto/Pix QR from image or PDF") to create differentiation.

### Gaps
- Official Pix Automático adoption counts (payers/merchants) and Pix por aproximação volumes: not found.
- Current Efí, Mercado Pago, Pagar.me and Iugu Pix/boleto fees: not fetched.
- I found no pricing for existing paid "boleto/Pix parsing" APIs. I could not tell whether anyone sells this standalone.
- Boleto due-date factor reset (2025): not verified with a source in this research.

## 3. Data/validation APIs (CPF/CNPJ, CEP, banks, holidays)

### Takeaway
The basic public-data layer is free and well served. BrasilAPI is open source, keyless and covers CEP, CNPJ, banks, holidays, DDD (area codes) and FIPE (vehicle prices), and CNPJá has a free tier. Paid tiers are cheap: CNPJá Pro is R$ 50/month for 5,000 live and 50,000 cached queries, and enterprise reference prices are R$ 0.014 per live and R$ 0.0007 per cached query. A solo developer cannot win on raw lookups. Any value has to come from bundling: enrichment, batch validation, or combining CNPJ data with NF-e parsing.

### Cited Findings
- **BrasilAPI:** open source, public Brazilian data as JSON. Endpoints cover CEP, banks, national holidays by year, DDD, FIPE, CNPJ and ISBN. Free, no key. — [hexdocs BrasilAPI](https://hexdocs.pm/brasilapi/readme.html); [freepublicapis](https://www.freepublicapis.com/brasil-api); [brapi comparison](https://brapi.dev/blog/brasil-api-vs-brapi-apis-dados-brasil)
- **CNPJá:**

  | Plan | Price | Allowance | Rate limit |
  |---|---|---|---|
  | Free | R$ 0 | 100 live + 1,000 cached queries a month | 5 req/s |
  | Pro | R$ 50/month (yearly billing gives 2 months free) | 5,000 live + 50,000 cached | 50 req/s |
  | Enterprise | Negotiated | Set in contract | Up to 250 req/s |

  Enterprise reference prices are R$ 0.014 per live and R$ 0.0007 per cached query. Keyless public CNPJ/CEP lookups are offered as a "limited, revocable courtesy" at 5 req/s per IP. — [CNPJá pricing](https://cnpja.com/en-us/pricing)
- CNPJá credits are per source: a simultaneous query to Receita Federal plus Simples Nacional uses 2 credits. Payment is by card (PayPal), PIX or boleto. — [CNPJá docs](https://cnpja.com/en-us/docs/billing/plans)
- The market also has prepaid, no-contract CNPJ APIs (Direct Data) and CNPJ-monitoring SaaS (MonitorCNPJ). — [Direct Data](https://www.directd.com.br/guias/api-cnpj-pre-pago-sem-contrato); [MonitorCNPJ](https://monitorcnpj.com.br/planos/)

### Inferences
- Implement CPF/CNPJ check-digit validation as a free helper, including the upcoming alphanumeric CNPJ (Receita announced it for July 2026; general knowledge, not verified here). The alphanumeric CNPJ is a real migration pain for integrators and a good hook for content and free tooling.
- Monitoring CNPJ status changes or Simples Nacional exclusion and pushing them as webhooks fits the uptime/webhook/notification services. It is a small paid niche.
- Do not resell Serpro CPF data without legal review. CPF lookup is personal data under LGPD and Serpro access is contract-based.

### Gaps
- Serpro Consulta CPF/CNPJ prices, ReceitaWS paid tiers and ViaCEP terms were not fetched.
- The alphanumeric CNPJ start date was not verified in this research.

## 4. Messaging: WhatsApp Business Platform and SMS

### Takeaway
Since 1 Jul 2025 Meta charges per delivered template message. Brazil utility and authentication messages cost US$ 0.0068 each per Meta's own page. Marketing is about US$ 0.0625, or about R$ 0.32 per message per a BRL rate card quoted by a third party. From 1 Oct 2026 Meta also charges service messages after 1,000 free per number per month. BRL billing via Facebook Brasil opened in July 2026 and becomes mandatory for eligible accounts by 30 Jun 2027. A notification hub that routes across WhatsApp, SMS and email with Brazilian templates is a plausible product. Competing as a BSP against Zenvia, Blip or Twilio is not. Unofficial gateways (Z-API about R$ 97/month per instance, Evolution API open source) are popular but carry ban and terms-of-service risk.

### Cited Findings
- **Meta (official pricing doc):**
  - Per-message pricing since 1 Jul 2025, charged on delivered business-initiated messages by category and country.
  - From 1 Oct 2026 service messages are chargeable, with 1,000 free per phone number per month. Utility messages sent inside an open service window also become charged.
  - Businesses with no payment method by 30 Sep 2026 have service messages stopped.
  - Government and non-profit organisations are exempt until 31 Dec 2027.
  - BRL billing began 1 Jul 2026 and was fully available to eligible providers from 16 Jul 2026, invoiced by Facebook Brasil. Eligible accounts must migrate by 30 Jun 2027, and from 1 Jul 2027 non-BRL accounts stop delivering.
  - Brazil utility/authentication rate: US$ 0.0068 per message.
  — [Meta WhatsApp pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md)
- BRL rates from 1 Oct 2026, per ChatMaxima (third-party): marketing R$ 0.3217, utility R$ 0.0350, authentication R$ 0.0350. Unverified against Meta's BRL rate card. — [ChatMaxima](https://chatmaxima.com/pt-br/whatsapp-api-pricing/brazil/)
- A service-message rate of about R$ 0.035 in Brazil after Oct 2026 is reported by AiSensy (third-party). — [AiSensy](https://m.aisensy.com/blog/pt/atualizacao-preco-whatsapp-api-outubro-2026/)
- USD marketing rate: US$ 0.0625 per [Whautomate](https://whautomate.com/whatsapp-business-api-pricing-brazil); another aggregator says US$ 0.075 from 1 Jan 2026 ([AiSensy price guide](https://m.aisensy.com/blog/pt/preco-api-whatsapp/)). These conflict, so use Meta's rate card.
- Zenvia has published explainers on the 2026 WhatsApp charging rules. — [Zenvia](https://zenvia.com/novas-regras-cobranca-whatsapp-2026/)
- Z-API (unofficial WhatsApp Web gateway): from R$ 97/month per instance with unlimited messages. Undated comparison blog, unverified. — [CupomOnline](https://cupomonline.com.br/melhores-api-whatsapp/)
- SMS: an older Zenvia data point puts it at about R$ 0.09 per SMS (R$ 90 per 1,000). This is probably outdated, and Zenvia now quotes on request. — [MobileTime](https://www.mobiletime.com.br/?p=528413); [Zenvia SMS](https://zenvia.com/canais/sms/)

### Inferences
- At about R$ 0.035 per utility message, Brazilian integrators care about cost routing: WhatsApp utility first, then SMS fallback, then email. A notification hub that does routing, template management, delivery webhooks and LGPD-friendly opt-out tracking, billed with a small markup per message or a monthly fee, fits the existing notification-hub and webhooks services.
- Bring-your-own Meta WABA (Tech Provider model) avoids becoming a BSP. The 2027 BRL migration and the Oct 2026 service-message charges are good marketing hooks ("cost calculator / usage audit").
- Avoid building on unofficial gateways (Z-API, Evolution API). Meta bans numbers, and a paid API built on them carries reputational risk.

### Gaps
- Meta's official BRL rate card figures (CSV/PDF) were not read directly, and the marketing BRL rate is unverified.
- Current Take Blip, Twilio Brazil and Zenvia WhatsApp markups and current SMS prices: not found.
- Evolution API hosting costs: not researched.

## 5. LGPD obligations for an API processor, and billing Brazilian customers

### Takeaway
As a processor (operador) of customer data, the developer needs a DPA. For any transfer of data out of Brazil, an Art. 33 LGPD mechanism is required, and the ANPD standard contractual clauses (Res. CD/ANPD 19/2024) had to be incorporated verbatim by 23 Aug 2025. Cloudflare's global edge counts as an international transfer. Since 26-27 Jan 2026 there is mutual EU–Brazil adequacy, which simplifies EU-hosted processing (relevant if the developer is EU/UK-based; the UK is not covered by that decision). On billing: a Brazilian entity (MEI/ME) can collect via Asaas and similar gateways and must issue NFS-e, now through the national standard. A foreign entity selling SaaS/APIs to Brazilian companies pushes withholding and import taxes onto the buyer: IRRF 15%, PIS/Cofins-Importação 1.65%/7.6%, ISS, and possibly CIDE. That reduces B2B competitiveness against local vendors.

### Cited Findings
- Res. CD/ANPD 19/2024 gave 12 months from publication for agents to incorporate the ANPD standard contractual clauses. The deadline was 23 Aug 2025, and the clauses must be incorporated in full without changes. — [Mayer Brown](https://www.mayerbrown.com/pt/insights/publications/2025/08/end-of-grace-period-implementation-of-brazils-standard-contractual-clauses-in-international-transfers-of-personal-data); [Lefosse](https://lefosse.com/noticias/alerta/transferencia-internacional-de-dados-prazo-para-adocao-das-clausulas-padrao-da-anpd-se-encerra-em-23-de-agosto/)
- ANPD is monitoring international transfers. Failing to incorporate the clauses where they were chosen can trigger enforcement, though other Art. 33 mechanisms remain valid. — [Migalhas, Feb 2026](https://www.migalhas.com.br/quentes/449475/envio-de-dados-ao-exterior-entra-no-radar-fiscalizatorio-da-anpd)
- EU–Brazil mutual adequacy: the European Commission decided on 26 Jan 2026 and ANPD adopted Res. CD/ANPD 32/2026 on 27 Jan 2026. It covers the public and private sectors, and the Commission will review it after 4 years. — [White & Case](https://www.whitecase.com/insight-alert/mutual-adequacy-between-eu-and-brazil-new-era-transatlantic-data-transfers); [Mayer Brown](https://www.mayerbrown.com/en/insights/publications/2026/02/a-new-era-for-personal-data-transfers-brazil-and-european-union-establish-mutual-adequacy-decision); [European Commission](https://commission.europa.eu/news-and-media/news/joint-press-statement-michael-mcgrath-and-waldemar-goncalves-ortunho-junior-director-president-2026-01-28_en)
- An ANPD 2026 technical note lists the international transfer regulation among topics for the 2027-2030 agenda, so the rules may still change. — [ANPD NT 42/2026](https://www.gov.br/anpd/pt-br/acesso-a-informacao/participacao-social/outras-acoes/ts-05-2026-nota-tecnica-no-42-2026.pdf/@@display-file/file)
- Buyer-side taxes on importing software or services:
  - IRRF 15% on payments abroad for software licences and technical services.
  - PIS/Cofins-Importação at 1.65% and 7.6%, plus ISS on imported services.
  - Custom software paid abroad is treated as technical services (Cosit 183/2025).
  - CIDE on SaaS is contested. Cosit 177/2024 reportedly excludes it when no source code or technology is transferred, but other commentary says 10% CIDE applies.
  — [Tributo Devido](https://tributodevido.com.br/portal/tributacao-software-as-a-service/); [ITR](https://www.internationaltaxreview.com/Article/3730083/Levy-of-IRRF-and-CIDE-on-the-remuneration-of-software-as-a-service-SaaS.html); [Ledware 2026](https://www.ledware.com.br/2026/07/09/importacao-servicos-pis-cofins-irrf-cide-iss/); [Normas Legais Cosit 183/2025](https://www.normaslegais.com.br/legislacao/solucao-de-consulta-cosit-183-2025.htm)
- LC 214/2025 moves the taxation of imported services and digital goods into IBS/CBS during the transition. — [IBDT, Maito](https://congresso.ibdt.org.br/wp-content/uploads/2025/06/Ricardo-Maito.pdf)
- Brazilian vendors already accept PIX, boleto and card. CNPJá, for example, accepts card via PayPal, PIX and boleto. Local payment methods are expected. — [CNPJá docs](https://cnpja.com/en-us/docs/billing/plans)

### Inferences
- Minimum LGPD kit: a Portuguese DPA template, a sub-processor list (Cloudflare plus any AI model providers), the ANPD standard clauses as an annex (or reliance on EU adequacy if the entity is in the EU), a no-retention-by-default policy for OCR/STT payloads, and a named DPO (encarregado) contact. Small Brazilian buyers increasingly ask for these.
- For a non-Brazilian entity, the buyer's withholding burden (IRRF plus PIS/Cofins/ISS, often 25-40% gross-up) makes B2B sales hard. Options: sell to developers by card via a merchant of record (e.g. Paddle/Lemon Squeezy-type, which may not support Pix), or open a Brazilian entity (ME, not MEI, since MEI does not cover most software activities; verify) and bill via Asaas with NFS-e. The developer's own NFS-e issuance could even run through the national Emissor Nacional.

### Gaps
- Whether MEI can invoice software/API services: not verified. Simples Nacional Anexo III vs V rates were not researched.
- Merchant-of-record support for Pix/boleto, and Stripe Brazil availability to foreign entities: not researched.
- I did not confirm the current status of Cosit 177/2024 on CIDE for SaaS.

## 6. Portuguese-language AI gaps (OCR of Brazilian documents, pt-BR STT, CNH/RG KYC)

### Takeaway
Brazilian KYC is dominated by idwall (acquired by Serasa for about R$ 450m), Unico and BigDataCorp. All sell on enterprise contracts with no public prices. One competitor estimates idwall at about €14k+/year. Global usage-based KYC players such as Didit advertise US$ 0.33 per verification. Full biometric KYC is regulated and high-liability, so it is not a good solo play. The gap is document OCR/extraction for Brazilian layouts (CNH digital, RG/CIN, CRLV, comprovante de residência, boletos, DANFE, contracheque) sold per call. That fits the existing OCR and extraction services.

### Cited Findings
- idwall does not publish prices. Didit (a competitor) estimates about €14k+/year on annual custom contracts. Didit itself advertises US$ 0.33 per full KYC verification (document + biometrics + IP/device) and US$ 0.20 per AML check. Competitor-sourced, treat with caution. — [Didit vs idwall](https://didit.me/pt-br/blog/didit-vs-idwall)
- idwall was acquired by Serasa (about R$ 450m, cash) and is internationalising. — [Startups.com.br](https://startups.com.br/negocios/idtech/com-serasa-idwall-inicia-processo-de-internacionalizacao/)
- Serasa Experian sells an identity orchestration platform. — [Serasa Experian](https://www.serasaexperian.com.br/solucoes/plataforma-de-orquestracao/)

### Inferences
- A "Brazilian document extraction" API is a product a solo developer could ship. It would take CNH/RG/CIN, CRLV, DANFE, boleto, NFC-e receipt, utility bill and holerite, and return typed JSON with CPF/CNPJ check-digit validation, priced per page (for example R$ 0.05 to R$ 0.20). Upsell to KYC vendors is unlikely. Target SMB SaaS, accounting firms (escritórios contábeis), fintech back-offices and expense apps.
- Do not claim identity verification or liveness checks. Liveness and biometrics carry LGPD sensitive-data obligations (biometrics is "dado sensível", Art. 11) and fraud liability.
- For pt-BR STT and TTS, test the existing models on Brazilian accents and domain vocabulary (call centres, legal hearings, medical) before positioning. I found no benchmark data in this research.

### Gaps
- Unico and BigDataCorp prices: not found.
- No sourced benchmarks found for pt-BR STT word error rate (Whisper and others) or OCR accuracy on Brazilian documents. This needs dedicated testing or research.
- Market size or price points for Brazilian document OCR APIs (e.g. offerings from Brazilian OCR startups): not found.
