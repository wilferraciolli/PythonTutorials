# AI / Document-Processing APIs: Competitors, Prices and Paying Demand (as of Dec 2026)

Scope: OCR, invoice/receipt extraction, doc-to-markdown, speech-to-text (STT), text-to-speech (TTS), translation, text intelligence, image tagging, RAG-as-a-service, web reader/scraper. Research was done 2026-12-04. Prices are in their original currency, which is USD unless stated. Many figures come from third-party aggregators because vendor pages render prices client-side. Those are flagged where found. Treat every price as indicative until it is checked against the live vendor page.

## Q1. Who are the leaders and what exactly do they charge?

### Takeaway
Every category has well-funded leaders with transparent self-serve pricing. Raw OCR, document parsing, STT, translation and web-to-markdown now cost between a fraction of a cent and about 1 cent per unit. Structured invoice extraction (US$0.16–$0.30+ per document, with $500–$1,500 monthly minimums) and voice (ElevenLabs) still carry real margins.

### Cited Findings

**OCR / doc-to-markdown / parsing**
- Mistral OCR 4/4.1: $4 per 1,000 pages standard, $2 per 1,000 with the batch API (50% off), $5 per 1,000 annotated pages. Older OCR 1/2 (2025) was $1 per 1,000 and OCR 3 (Dec 2025) was $2 per 1,000. Prices were checked 2026-11-10. — [Activepieces, 2026-11-22](https://www.activepieces.com/blog/mistral-ocr-pricing-2026-cost-per-1000-pages)
- LlamaParse: credit-based, 1–25 credits per page depending on tier. One reading of the pricing page gives $1.25–$5 per 1,000 pages. LlamaIndex's own benchmark recorded $31.20 per 1,000 pages for "Extract Agentic" and $75 per 1,000 for "Agentic Plus" (vendor-authored). — [LlamaIndex pricing docs](https://developers.llamaindex.ai/python/cloud/general/pricing); [LlamaIndex comparison](https://www.llamaindex.ai/agents/llamaparse-vs-mistral-ocr-and-docling-comparing-cost-per-usable-document)
- Reducto: one reading gives Parse $10, Extract $20, Deep Extract $40, Classify $7.50 and Edit $60 per 1,000 pages. Another describes $0.015 per credit at 1 credit per page, which is about $15 per 1,000. The sources conflict, and LlamaIndex notes inconsistent wording on chart surcharges. — [Reducto llms page](https://llms.reducto.ai/best-document-processing-apis-2026); [LlamaIndex vs Reducto](https://www.llamaindex.ai/agents/reducto-vs-llamaparse-and-llamaextract-pricing-quality-per-accepted-document)
- Azure Document Intelligence: Read about $1.50 per 1,000 pages; Layout and prebuilt Invoice about $10 per 1,000 pages. These are third-party figures; Microsoft's own page rendered blank cells. Azure bills every page of a submitted document unless a page range is set. — [Activepieces Azure DI 2026](https://www.activepieces.com/blog/azure-document-intelligence-pricing-per-model-in-2026); [Azure pricing page](https://azure.microsoft.com/pricing/details/ai-document-intelligence/)
- Azure Computer Vision OCR: $1.50 per 1,000 transactions. ABBYY Cloud OCR SDK: $99 per month for 5,000 pages. — [Mindee blog (last updated Jan 2025)](https://www.mindee.com/blog/ocr-api-pricing-free-vs-paid)

**Invoice / receipt extraction**
- Mindee: Starter is 44/month and Pro is 116/month, both billed annually (529/yr and 1,393/yr; currency appears to be USD). Credit tiers run from 6k to 300k per month. 1 page = 1 credit, or 1.5 credits with a confidence score. Overage is the unit rate plus 20%. Credits do not roll over. There is no free tier, only a 14-day trial. "Data processing localization" comes only with Pro and above. Custom SLAs are Enterprise-only, with a minimum of 500k+ credits per year. — [Mindee pricing](https://www.mindee.com/pricing)
- A third party estimates Mindee at about $0.044 per page. — [apicostcalc](https://apicostcalc.com/document-ai-ocr-cost-calculator.html)
- Veryfi: $0.16 per invoice document (charged per document, not per page), with a $500/month minimum. Effective cost is $3.33 per invoice at 150 invoices/month and $0.33 at 1,500. — [ImageToTable, 2026-09-10](https://imagetotable.ai/blog/invoice-extraction-tools-price-comparison-2026); [Veryfi pricing](https://veryfi.com:443/pricing)
- Nanonets: $0.30 per page pay-as-you-go. The Pro plan is $499/month. Billing is per workflow block ($0.02 simple, $0.10 standard AI, $0.30 complex AI), so a full workflow costs roughly $0.36–$1.80 per invoice. — [ImageToTable](https://imagetotable.ai/blog/invoice-extraction-tools-price-comparison-2026); [dev.to cost comparison](https://dev.to/kyisaiah47/what-1000-invoices-a-month-actually-costs-across-five-document-ai-apis-2613)
- Rossum: annual contract from $1,500/month ($18k/yr). That is about $10 per invoice at 150/month and about $0.15 at 10k+/month (author's estimate). — [ImageToTable](https://imagetotable.ai/blog/invoice-extraction-tools-price-comparison-2026)
- Affinda: about $0.20 per page (third-party figure). ABBYY FlexiCapture and Klippa publish no self-serve price. — [ImageToTable](https://imagetotable.ai/blog/invoice-extraction-tools-price-comparison-2026)

**Speech-to-text**
- Soniox's comparison table (Sept 2026; Soniox is a competitor):
  - Speechmatics Enhanced: $0.50/hr batch, $0.54/hr real-time
  - AssemblyAI Universal-3.5 Pro: $0.33/hr batch, $0.62/hr real-time
  - Deepgram Nova-3 Multilingual: $0.39/hr batch, $0.75/hr real-time

  — [Soniox compare](https://soniox.com/compare/stt/pricing)
- Lower tiers: AssemblyAI Universal-2 about $0.15/hr; Speechmatics "Melia 1" $0.12/hr; Deepgram Nova-3 about $0.258/hr; Gladia Starter real-time $0.75/hr. Add-ons such as speaker ID and sentiment cost about +$0.02/hr each on AssemblyAI. — [startupik](https://startupik.com/speech-to-text-api-pricing-2026/); [CostBench](https://costbench.com/compare/assemblyai-vs-deepgram/)
- Gladia bundles all features into its headline rate, so it is not directly comparable to add-on pricing. — [Gladia blog](https://www.gladia.io/blog/assemblyai-pricing)
- OpenAI: gpt-4o-transcribe about $0.006/min ($0.36/hr) and gpt-4o-mini-transcribe about $0.003/min ($0.18/hr). These are launch-era figures. — [Neowin](https://www.neowin.net/news/openai-announces-next-generation-audio-models-to-power-voice-agents/); [OpenAI model page](https://developers.openai.com/api/docs/models/gpt-4o-mini-transcribe)

**Text-to-speech**
- ElevenLabs API: the sources conflict.
  - $0.10 per 1k characters for Multilingual v2/v3 and $0.05 for Flash/Turbo (checked 2026-09-23). — [ModelsLab](https://modelslab.com/elevenlabs-api-pricing)
  - $0.08 per 1k for v4/v3/Multilingual and $0.04 for v4 Turbo/Flash (2026-11-18). — [Wireflow](https://www.wireflow.ai/blog/elevenlabs-api-pricing)
  - Official page: [elevenlabs.io/pricing/api](https://elevenlabs.io/pricing/api)
- OpenAI: tts-1 $0.015 per 1k characters ([Activepieces](https://www.activepieces.com/blog/elevenlabs-pricing-2026-plans-credits-and-costs)); gpt-4o-mini-tts about $0.015/min ([Neowin, launch-era](https://www.neowin.net/news/openai-announces-next-generation-audio-models-to-power-voice-agents/)).

**Translation**
- DeepL API Pro: $5.49/month plus $25 per 1M characters (G2, updated 2026-01-20). — [G2](https://www.g2.com/products/deepl-api/pricing); [DeepL billing support](https://support.deepl.com/hc/en-us/articles/360020685720-Usage-count-and-billing-in-DeepL-API)
- One guide claims DeepL API Free/Pro were closed to new signups in mid-2026. This is unverified. — [Activepieces DeepL guide](https://www.activepieces.com/blog/deepl-api-pricing-free-vs-pro-plans-2026-guide)
- Google Cloud Translation: Basic NMT $20 per 1M characters with 500k characters/month free. The LLM option is $10 per 1M input plus $10 per 1M output. — [Google pricing](https://cloud.google.com/translate/pricing?authuser=3); [SimpleLocalize](https://simplelocalize.io/blog/posts/ai-machine-translation-cost-comparison/)
- Microsoft Translator: $10 per 1M characters. — [SimpleLocalize](https://simplelocalize.io/blog/posts/ai-machine-translation-cost-comparison/)

**Web reader / scraper**
- Firecrawl plans:

  | Plan | Price | Credits/month |
  |---|---|---|
  | Free | $0 | 1k |
  | Hobby | $19 (or $16 billed annually) | 5k |
  | Standard | $99 | 100k |
  | Growth | $399 | 500k |
  | Scale | $749 | 1M |

  1 credit per page, including PDF pages. JSON output costs +4 credits per page. Search is 2 credits per 10 results. Zero Data Retention is Enterprise-only. — [Firecrawl pricing](https://www.firecrawl.dev/pricing)
- Tavily: 1,000 free credits/month; pay-as-you-go $0.008 per credit. Prices were stable from Jan to May 2026. — [codenote](https://codenote.net/en/posts/tavily-alternatives-cost-comparison-search-extract-api/); [usagepricing](https://usagepricing.com/blueprint/tavily)
- Exa contents: $1 per 1k pages, with $10/month free credit. Jina Reader: token-based. A test of 20k pages/month cost $94 on Firecrawl, $30 on Tavily, $20 on Exa and $1.51–$15.77 on Jina. — [DevToolLab](https://devtoollab.com/blog/firecrawl-alternatives)
- Apify Website Content Crawler: about $0.20 per 1k pages on the raw HTTP crawler and $0.50–$5 per 1k with a headless browser. — [use-apify.com](https://use-apify.com/docs/best-apify-actors/best-ai-data-actors)

**Image tagging**
- Imagga: free tier of 100 requests; paid from about $79/month (one source says that covers 1,000 requests); Pro about $349/month. — [PulseSignal](https://getpulsesignal.com/pricing/imagga); [Eden AI](https://www.edenai.co/post/best-image-recognition-apis)
- Clarifai: about $0.0012 per request for custom classifiers and a free tier of 1,000 operations. These are older figures. A 2026 list says Clarifai's platform is discontinued and its domains are not resolving, so the sources conflict. — [Eden AI](https://www.edenai.co/post/best-image-recognition-apis); [Mixpeek 2026](https://mixpeek.com/curated-lists/best-image-tagging-apis.md)

**RAG-as-a-service**
- Pinecone Assistant: moved to usage-based pricing in April 2026 and removed the $0.05/hour per-assistant fee. Builder, Standard and Enterprise plans have monthly minimums; Starter has none. — [Pinecone blog](https://www.pinecone.io/blog/assistant-managed-knowledge-layer/); [Pinecone docs](https://docs.pinecone.io/guides/assistant/pricing-and-limits)
- Ragie: free developer tier; about $100/month for roughly 10k pages and about $500/month for roughly 60k pages. Each additional connector costs $250/month. — [guptadeepak](https://guptadeepak.com/tools/top-5-rag-as-a-service-platforms-2026/); [kapa.ai](https://www.kapa.ai/library/ragie-alternatives-6-managed-retrieval-platforms-compared)
- Vectara: reported $100k/year SaaS minimum, which one review could not confirm; 30-day trial with 10k credits. — [techsy](https://techsy.io/en/blog/best-rag-as-a-service-platforms)
- A Pinecone community thread titled "Why is Pinecone Assistant so expensive?" shows price sensitivity among small users. — [Pinecone community](https://community.pinecone.io/t/why-is-pinecone-assistant-so-expensive-any-tips-to-reduce-the-cost/8111)

**Demand evidence (funding / revenue / popularity)**
- ElevenLabs: $500M Series D at an $11B valuation (Feb 2026). A tender in Sept 2026 reportedly valued it at $22B. Sacra estimates $600M annualised revenue in June 2026, up from $330M at end-2025. CB Insights gives $190M for 2025 revenue (an ARR vs recognised-revenue conflict). — [ElevenLabs Series D](https://elevenlabs.io/blog/series-d); [Sacra](https://sacra.com/research/elevenlabs); [Multiples](https://multiples.vc/private-comps/elevenlabs)
- Tavily: acquired by Nebius for $275M (Feb 2026) after raising about $25M. Jina AI has been part of Elastic since Oct 2025. — [Sacra Tavily](https://sacra.com/research/tavily)
- Firecrawl: Series A of $14.5M (July 2025). A later $82M round was reported but is unconfirmed. — [CB Insights](https://www.cbinsights.com/company/sideguide-1/financials); [RuntimeWire](https://runtimewire.com/article/scoop-firecrawl-raises-82m-after-its-14-5m-series-a-warm-up)
- Apify Store snapshot (2026-09-09): RAG Web Browser had about 169k users (#6) and Website Content Crawler about 155k users (#7). Other sources give different counts. — [use-apify.com popular actors](https://use-apify.com/docs/best-apify-actors/most-popular-actors)
- IDP market estimates for 2026:
  - $3.17B, 17.8% CAGR to $7.18B in 2031 — [Mordor](https://www.mordorintelligence.com/industry-reports/intelligent-document-processing-market)
  - $3.62B, 23.9% CAGR — [GMI](https://www.gminsights.com/industry-analysis/intelligent-document-processing-market)
  - $4B, 33% CAGR — [Research and Markets](https://www.researchandmarkets.com/reports/5806873/intelligent-document-processing-market-report)
  - $2.8B — [GII](https://www.giiresearch.com/report/ires1997386-intelligent-document-processing-market-by.html)
  - North America has about 46% share.

### Inferences
- The developer's backends are on free tiers (Groq Whisper, Workers AI, Gemini, OCR.space). Their retail ceilings are low: OCR and parsing are anchored at $1–$5 per 1k pages (Mistral, Azure Read), STT at $0.18–$0.40/hr, and translation at $10–$25 per 1M characters. A reseller cannot undercut Mistral or OpenAI on price. It can only beat them on packaging: simple keys, no minimums, local currency or Pix, and a single bill for many services.
- The best price gap is in structured invoice/receipt extraction. Incumbents charge $0.16–$0.30 per document and have $500–$1,500 monthly minimums (Veryfi, Nanonets, Rossum). An LLM-based extractor costing well under $0.01 per page could sell at $0.02–$0.05 per document with no minimum, which undercuts Mindee's roughly $0.044 per page entry level.
- Web-to-markdown has proven high-volume indie demand (Apify user counts, Firecrawl free tier, Tavily exit). But Jina Reader prices near zero, and Cloudflare itself offers Browser Rendering. Margin is thin unless the product targets a niche.

### Gaps
- Official AWS Textract, Google Document AI, Klippa, Unstructured, Speechmatics, Cartesia, Cohere and OpenAI moderation/classification price pages were not retrieved within this pass's tool budget. Commonly cited hyperscaler OCR rates of about $1.50 per 1k pages are unverified here.
- No reliable 2026 revenue figures were found for DeepL, Deepgram, AssemblyAI, Mindee or Veryfi.
- RapidAPI popularity data for OCR/STT APIs was not retrieved.

## Q2. Which categories are growing fastest and which are commoditised?

### Takeaway
Voice (TTS and voice agents) and AI-agent web access (search, scrape and extract for LLMs) show the strongest money and growth signals. Plain OCR, STT batch transcription, machine translation and generic text intelligence are commoditised by hyperscalers and LLM vendors, with per-unit prices falling every model generation.

### Cited Findings
- Mistral OCR stepped up from $1 per 1k (2025) to $2 per 1k (OCR 3) to $4 per 1k (OCR 4). Batch remains $2 per 1k. A quality tier at $4 per 1k pages is still very low compared with legacy IDP. — [Activepieces](https://www.activepieces.com/blog/mistral-ocr-pricing-2026-cost-per-1000-pages)
- STT batch now costs $0.12–$0.50/hr across Speechmatics, AssemblyAI and Deepgram, and OpenAI mini-transcribe costs about $0.18/hr. — [Soniox](https://soniox.com/compare/stt/pricing); [startupik](https://startupik.com/speech-to-text-api-pricing-2026/)
- Google's LLM translation costs about the same as NMT ($10+$10 per 1M), and Microsoft charges $10 per 1M. — [Google pricing](https://cloud.google.com/translate/pricing?authuser=3); [SimpleLocalize](https://simplelocalize.io/blog/posts/ai-machine-translation-cost-comparison/)
- ElevenLabs grew from $330M to about $600M annualised revenue in roughly six months (Sacra estimate), and its valuation went from $11B to $22B within 2026. — [Sacra](https://sacra.com/research/elevenlabs)
- Agent web data: Nebius bought Tavily for $275M, Elastic bought Jina, Firecrawl raised money, and Apify's RAG crawlers rank in the top 10 actors. — [Sacra Tavily](https://sacra.com/research/tavily); [use-apify](https://use-apify.com/docs/best-apify-actors/most-popular-actors)
- IDP growth forecasts range from 11% to 36% CAGR depending on the analyst. — see the IDP market sources under Q1
- The RAG-as-a-service middle tier is under pressure. Pinecone dropped its hourly assistant fee, while Vectara's enterprise minimum is about $100k/yr. — [Pinecone blog](https://www.pinecone.io/blog/assistant-managed-knowledge-layer/); [techsy](https://techsy.io/en/blog/best-rag-as-a-service-platforms)
- Image tagging looks stagnant. Clarifai is reportedly discontinued, and Imagga's pricing has not changed much. — [Mixpeek](https://mixpeek.com/curated-lists/best-image-tagging-apis.md)

### Inferences
- Commoditised, so sell only as a bundle or loss-leader: raw OCR, STT, translation, sentiment/classify/NER, image captioning. Multimodal LLMs (Gemini, GPT) do all of these in one call for fractions of a cent.
- Still differentiated: vertical extraction schemas (invoices, receipts, IDs, local tax docs), voice quality and latency, and agent-ready web data.
- Image tagging as a standalone product is a declining category because vision LLMs replace it.

### Gaps
- No Google Trends or search-volume data was collected.
- No direct growth figures were found for STT vendors in 2026.

## Q3. What features do buyers expect that a minimal API might lack?

### Takeaway
Paid tiers are differentiated less by price than by:
- async/batch processing and webhooks
- confidence scores and bounding boxes
- SLAs
- data residency or localisation
- zero-data-retention, usually sold only at Enterprise level
- SSO and IP restrictions
- language coverage

A minimal Workers API built on free upstream providers will struggle to give retention and residency guarantees, because the upstream providers control them.

### Cited Findings
- Mindee advertises:
  - confidence scores at 1.5 credits per page
  - bounding boxes, classification and chaining
  - "data processing localization" on Pro only
  - custom SLAs on Enterprise only

  — [Mindee pricing](https://www.mindee.com/pricing)
- Firecrawl reserves for Enterprise: Zero Data Retention, SSO/SCIM, API-key IP restrictions, static egress IPs, and an SLA. Even Hobby buyers get concurrency and rate-limit guarantees. — [Firecrawl pricing](https://www.firecrawl.dev/pricing)
- Batch discounts are standard: Mistral batch is 50% off. — [Activepieces](https://www.activepieces.com/blog/mistral-ocr-pricing-2026-cost-per-1000-pages)
- STT buyers compare real-time vs batch rates and per-feature add-ons (diarisation, sentiment). Gladia sells "all features included". — [Soniox](https://soniox.com/compare/stt/pricing); [Gladia](https://www.gladia.io/blog/assemblyai-pricing)
- Buyers care about cost per accepted document, not cost per page. Vendors now benchmark on that basis. — [LlamaIndex](https://www.llamaindex.ai/agents/llamaparse-vs-mistral-ocr-and-docling-comparing-cost-per-usable-document)
- Line-item accuracy is the hardest part of invoice extraction. — [ImageToTable PT blog](https://imagetotable.ai/pt/blog/what-is-invoice-data-extraction)
- Azure bills all pages unless a page range is given, so buyers look for page-range controls. — [Azure pricing](https://azure.microsoft.com/pricing/details/ai-document-intelligence/)

### Inferences
- Minimum viable "paid" features:
  - async jobs with a webhook callback (Cloudflare Queues)
  - a batch endpoint
  - per-field confidence scores
  - idempotency keys
  - usage dashboard and metering
  - published rate limits
  - a clear data-handling statement
- Retention and residency are a liability. Groq, Gemini free tier and OCR.space are mostly US-hosted, and free tiers may train on or log data; Gemini's free tier terms permit use for product improvement. EU/UK B2B buyers will ask for a DPA and sub-processor list.
- Upgrading to paid upstream tiers, or routing to EU endpoints (Mistral is EU-based, Azure has EU regions), is the prerequisite for any "EU-hosted / zero-retention" claim. Cloudflare Workers itself can be jurisdiction-restricted.

### Gaps
- The terms of service of the free providers (Groq, OCR.space, Gemini free tier) on resale and data retention were not checked in this pass. This is critical before selling.
- Accuracy benchmarks for Portuguese and Greek were not gathered.

## Q4. Are there under-served niches?

### Takeaway
The most credible niches are:
1. Brazilian fiscal documents: NF-e, NFC-e, NFS-e, CF-e SAT, plus receipt and boleto extraction with Pix/BRL billing. Global vendors don't target these, and local offerings are fragmented and per-municipality.
2. Cheap, no-minimum invoice/receipt extraction for indie developers and SMEs, where incumbents have $500+/month floors.
3. Bundled EU-hosted APIs with Greek/Portuguese quality claims.

Evidence for paying demand in 2 and 3 is indirect.

### Cited Findings
- Brazil has many distinct fiscal document types (NF-e, NFC-e, NFS-e, CF-e SAT, CT-e, MDF-e, NFA-e), and they can be told apart by keywords. — [nfe-web crate](https://docs.rs/crate/nfe-web/latest/source/src/pdf/reader.rs)
- Infosimples sells per-municipality NFS-e OCR APIs (São Paulo, Recife) returning JSON, and admits OCR reliability is not total. This shows fragmented paid demand. — [Infosimples SP](https://infosimples.com/imagens/ocr-nfse-sp-sao-paulo/); [Infosimples Recife](https://infosimples.com/imagens/ocr-nfse-pe-recife/)
- A public HF dataset for Brazilian document extraction exists, which is useful for evaluation. — [HF br-doc-extraction](https://huggingface.co/datasets/CLMARRARA/br-doc-extraction/viewer/default/train)
- Incumbent minimums: Veryfi $500/month, Nanonets Pro $499/month, Rossum $1,500/month. Mindee has no free tier, its entry price is 44/month billed annually, and its credits expire. — [ImageToTable](https://imagetotable.ai/blog/invoice-extraction-tools-price-comparison-2026); [Mindee pricing](https://www.mindee.com/pricing)
- Small-user complaints about RAG-service cost exist (Pinecone community thread). — [Pinecone community](https://community.pinecone.io/t/why-is-pinecone-assistant-so-expensive-any-tips-to-reduce-the-cost/8111)
- Ragie charges $250/month for each additional connector. — [kapa.ai](https://www.kapa.ai/library/ragie-alternatives-6-managed-retrieval-platforms-compared)
- DeepL is reportedly restricting new API signups in 2026. If true, this opens a gap for EU-quality translation APIs. Unverified. — [Activepieces DeepL](https://www.activepieces.com/blog/deepl-api-pricing-free-vs-pro-plans-2026-guide)

### Inferences
- Best bet: a BR fiscal-document extractor, positioned as "NFC-e/SAT receipt or NFS-e PDF to JSON", with BRL pricing per document and a free tier. The target buyers are Brazilian accounting, expense and ERP integrators. Many NF-e documents carry a QR code or access key (chave de acesso), so an API that combines OCR with key/QR parsing could beat generic LLM extraction on accuracy. This needs validation.
- Second: a "no-minimum receipts/invoices API" for UK/EU indie devs at about £/€0.02–0.05 per document, sold via RapidAPI or Apify Store, where discovery is built in.
- Greek is a thin market. Use it as a quality claim within an EU bundle rather than a standalone product.
- Image tagging and standalone text intelligence are weak standalone products. Bundle them.

### Gaps
- No pricing was found for Brazilian local providers such as Infosimples, and no accuracy benchmarks of global vendors on NFC-e/SAT receipts.
- No hard data on demand for Greek-language document/STT APIs.
- No survey data on indie-dev willingness to pay for EU-resident AI APIs.
