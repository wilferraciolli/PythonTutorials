# 2026 trends, distribution channels and billing for a solo seller of small APIs

Context: one developer with 19 small HTTP APIs on Cloudflare Python Workers (OCR, invoice extraction, doc-to-markdown, web reader, STT/TTS, translation, text intelligence, QR, URL shortener, notifications, uptime, webhooks, PDF/screenshot, image tools, RAG search, feeds, file drop), selling into the UK, Cyprus, Brazil and the EU. Research date: 4 Dec 2026. Many sources are vendor blogs or competitor comparison pages. Where only a secondary source exists, that is flagged.

## Q1. 2026 demand trends: agents, MCP, agent payments, document AI and usage pricing

### Takeaway
The clearest 2026 tailwind is AI agents calling tools through MCP. Distribution through MCP directories is mature, but payment for MCP tool calls is still early. x402 per-call stablecoin payments now have Cloudflare, Vercel and Coinbase behind them, yet most MCP servers are not monetised. A solo seller should make every API callable as an MCP tool and agent-friendly, while billing through conventional API keys and subscriptions for now.

### Cited Findings
**Agents as API consumers**
- Postman's 2025 State of the API report (published 8 Oct 2025, more than 5,700 respondents) found that 89% of developers use AI but only 24% design APIs for AI agents. 13% design equally for humans and agents. — [BusinessWire / Postman](https://www.businesswire.com/news/home/20251008162423/en); [Postman report](https://www.postman.com/state-of-api/2025/)
- The top worry in the same survey was rogue agents: 50.8% cited unauthorised or excessive API calls. Rate limits and key scoping are therefore selling points. — [BusinessWire / Postman](https://www.businesswire.com/news/home/20251008162423/en)
- A 2026 edition of the Postman report exists, but I did not retrieve its findings. — [Postman search result](https://www.postman.com/state-of-api/2025/)

**MCP directories (distribution)**
- Smithery: according to third-party roundups, its connection-management (hosting) services end on 31 Oct 2026. smithery.ai continues as a directory run by Arcade.dev, and paid-plan charges since 5 Aug 2026 are being refunded. The homepage reportedly lists "27,365+ MCPs". I did not verify this against Smithery's own notice. — [Glasp: MCP directories compared, Nov 2026](https://glasp.co/posts/mcp-directories-compared); [tooldirectory.ai](https://tooldirectory.ai/blog/mcp-server-survival-guide-2026)
- Glama is the largest directory. One snapshot gives about 124,960 entries (Nov 2026); another gives 113,204 open-source servers plus 40,151 remote connectors (31 Oct 2026). Glama earns money from hosting and its gateway. Glama's own pages showed about 21,000 servers in April 2026, so counting methods differ a lot. — [Glasp](https://glasp.co/posts/mcp-directories-compared); [Glama page, Apr 2026](https://glama.ai/mcp/servers/spec-score-mcp)
- mcp.so calls itself "an independent community directory, not the official MCP Registry". It lists about 20,846 servers, 1,565 of them remote, and has no monetisation. — [Glasp](https://glasp.co/posts/mcp-directories-compared)
- Official MCP Registry: one blog reports 30,375 servers (99,114 version records) as of 10 Sep 2026. This comes from a single source and is unverified. A mid-2026 analysis argues that "one upstream won", meaning the official registry is the canonical feed other directories pull from. — [dev.to: registry by the numbers](https://dev.to/amareswer/the-mcp-registry-by-the-numbers-38nc); [Towards AI](https://pub.towardsai.net/mcp-registries-in-mid-2026-one-upstream-won-2ce541b92036)
- Anthropic Connectors Directory: only remote MCP servers are accepted. Submission goes through a portal in Claude.ai admin settings and needs a Team or Enterprise org with directory-management access (Owner role by default). Submissions are scanned automatically and listed as "Community" by default, with "Verified" as a deeper review. — [Claude docs: submission](https://claude.com/docs/connectors/building/submission); [Claude MCP directory FAQ](https://support.claude.com/en/articles/11596036-anthropic-mcp-directory-faq)
- One developer wrote up getting an MCP server into the Claude directory, giving "20 days" and "EU52/month" (presumably the plan cost) in the title. This is an anecdote. — [dev.to](https://dev.to/tantuc/how-to-get-an-mcp-server-into-the-claude-directory-20-days-eu52month-and-everything-the-docs-1nj2)
- The OpenAI ChatGPT apps directory opened to submissions on 17 Dec 2025, and approved apps rolled out in early 2026. Early rules banned selling digital goods or subscriptions inside the app; developers could only link out. An Oct 2026 WorkOS post says the in-ChatGPT payment sheet is limited to select beta partners. — [OpenAI](https://openai.com/index/developers-can-now-submit-apps-to-chatgpt/); [WorkOS](https://workos.com/blog/ai-era-app-store-moment-openai-plugins)
- Rapid (RapidAPI) reportedly added MCP support to its hub in 2026. — [Geekflare](https://geekflare.com/guides/sell-apis/)

**Monetising MCP and agent payments (x402)**
- Cloudflare announced the Monetization Gateway on 1 Jul 2026. It is meant to charge "any caller for any resource" protected by Cloudflare: web pages, datasets, APIs or MCP tools. Examples include per-route pricing ("$0.01 for every GET or POST request to /api/premium/*"), variable pricing, and turning origin 401 responses into 402. Payments settle in stablecoins (USDC, Open USD) over x402 and can be redeemed for fiat. Access was through a waitlist, and no fee was published. Cloudflare calls it "the next step" after Pay Per Crawl. — [Cloudflare blog](https://blog.cloudflare.com/monetization-gateway/)
- The Monetization Gateway beta post says payments settle in USDC on Base. US-based Cloudflare customers can pay for inference per request with a `PAYMENT-METHOD: x402` header, and Ceramic.ai uses fixed pricing so agents can pay per search with no API key. — [Cloudflare beta blog](https://blog.cloudflare.com/monetization-gateway-beta/)
- The Cloudflare Agents SDK has a `paidTool` wrapper for per-call payment on MCP tools, and one server can mix free and paid tools. This is directly relevant to an existing Workers stack. — [Cloudflare docs: Charge for MCP tools](https://developers.cloudflare.com/agents/x402/charge-for-mcp-tools/)
- Vercel's `x402-mcp` package adds paid tools on top of `mcp-handler`. — [Vercel blog](https://vercel.com/blog/introducing-x402-mcp-open-protocol-payments-for-mcp-tools)
- Coinbase figures cited by a third party: about 165M x402 transactions across 69,000 active agents, with a median price of $0.028 per call (as of Apr 2026). A separate blog claims fewer than 5% of MCP servers are monetised. — [systemprompt.io](https://systemprompt.io/guides/monetize-mcp-server-x402); [dev.to](https://dev.to/kirothebot/the-state-of-mcp-monetization-in-2026-where-builders-actually-get-paid-34k9)
- A dev.to headline: "15,000 MCP servers, 97M monthly downloads, and almost no one getting paid". This is a headline claim only. — [dev.to](https://dev.to/t49qnsx7qtkpanks/15000-mcp-servers-97m-monthly-downloads-and-almost-no-one-getting-paid-4g7b)
- Practitioners advise launching free and adding payment later. They also warn that "a thin wrapper around a public API" will not justify payment, and that production x402 needs "more than npm install". — [dev.to MCP monetisation](https://dev.to/kirothebot/the-state-of-mcp-monetization-in-2026-where-builders-actually-get-paid-34k9); [dev.to marketoracle](https://dev.to/marketoracle/i-tried-monetizing-my-mcp-server-with-x402-production-needs-more-than-npm-install-210d)
- One report says AWS shipped a comparable pay-per-request feature for CloudFront, and that the MCP 2026-07-28 spec "made a similar move for tool calls" (payment-required signalling). These come from secondary sources and are unverified. — [dev.to / search summary](https://dev.to/kirothebot/the-paid-mcp-server-wave-why-x402-is-the-missing-money-layer-ja4); [AAIF blog](https://aaif.io/md/blog/402-payment-required-what-enterprise-mcp-servers-owe-the-agents-that-pay-them); [HackerNoon](https://hackernoon.com/cloudflare-and-aws-want-ai-agents-to-pay-for-the-web)
- Zuplo offers x402 payments for MCP and APIs at its gateway. — [Zuplo blog](https://zuplo.com/blog/mcp-api-payments-with-x402)
- Apify accepts per-request agentic payments through Skyfire on pay-per-event Actors. Actors with "pay per event + usage" switched on are excluded. — [Apify docs: PPE](https://docs.apify.com/platform/actors/publishing/monetize/pay-per-event)

**What is earning money (revenue evidence)**
- Apify Store (web data and scraping Actors, increasingly sold as MCP tools to agents): more than $4M paid out to developers in total up to Nov 2025, and over $563K in September 2025 alone, about 6x the prior year. — [Apify press release, Nov 2025](https://natlawreview.com/press-releases/apify-bets-1m-independent-developers-building-ais-missing-tools)
- Apify's site banner (seen Dec 2026) says "$1.4M paid out last month. Many developers earn over $3k." An undated Apify Discord post claims more than $1M in one month. — [Apify blog](https://blog.apify.com/standardizing-actor-pricing); [Apify Discord](https://discord.apify.com/m/1215263302406504499)
- Apify company metrics: $27M ARR, more than 25,000 customers and 46,000 active developers. Apify says its top independent creators make more than $10K MRR, but this claim is undated. — [Natlawreview / Apify](https://natlawreview.com/press-releases/apify-bets-1m-independent-developers-building-ais-missing-tools); [Apify help](https://help.apify.com/en/articles/8684010-how-does-actor-monetization-work)
- Rapid (RapidAPI) was acquired by Nokia in Nov 2024 (the technology assets). It is now positioned as "Rapid / Nokia API Hub" with telco APIs. — [TechCrunch](https://techcrunch.com/2024/11/13/nokia-acquires-rapid-the-api-company-once-valued-at-1b/); [rapidapi.com/telco](https://rapidapi.com/telco)
- I found no published MRR for an indie OCR, document-parsing or scraping API outside Apify. Solo-founder benchmarks I did find are not API businesses: a survey tool at about $125K MRR in 2026, a developer tool (Shift) above $50K MRR, and an AI API reseller netting about $2.7K/month. — [IndieHackers $125K](https://www.indiehackers.com/post/hitting-125k-mrr-as-a-solo-founder-by-doubling-down-on-the-right-segment-c4o2Tfs6mjdpip5yZhaO); [IndieHackers $50K](https://www.indiehackers.com/post/9GL6b2gcc31LXjx7g3yC); [dev.to reseller](https://dev.to/silentdeck/how-i-bootstrapped-a-32kmonth-ai-api-reseller-business-and-why-its-my-favorite-side-hustle-in-1h5o)

### Inferences
- The highest-value products in the portfolio are probably the ones agents need to work with the outside world: web reader / web-to-markdown, doc-to-markdown / OCR / invoice extraction, screenshot/PDF, and RAG search. That matches where Apify payouts are growing (web data for AI) and Cloudflare's own pay-per-crawl push. Commodity utilities (QR, URL shortener, uptime) face many free competitors. A user of the APIs is better served by them as a bundle or lead magnet than as standalone revenue lines.
- Because the APIs already run on Workers, exposing them as a single remote MCP server costs little: Cloudflare's Agents SDK supports remote MCP and `paidTool`. Listing it in the official MCP Registry (which feeds Glama, mcp.so and others) and in the Anthropic Connectors Directory is likely the cheapest distribution available in 2026.
- x402 looks best treated as an extra option rather than the main revenue line. Settlement is in USDC on Base, buyer volume is unclear, and fiat customers in the UK, EU or Brazil will still expect card or Pix billing.

### Gaps
- No independent data on revenue per MCP server, or on how many MCP servers make any money at all. The "<5%" figure comes from a blog.
- I did not retrieve the specific findings of Postman's 2026 State of the API report or the a16z/Bessemer 2026 reports.
- Cloudflare Monetization Gateway fees and GA status were not published in the sources I read. Pay Per Crawl pricing was not retrieved.
- I did not research Stripe's agent toolkit or Stripe's own "agentic commerce" payment rails in this pass.

## Q2. Marketplaces: fees and health

### Takeaway
Apify is the most active marketplace for creator revenue in 2026, but it charges a 20% commission on profit after platform costs, and Actors run on Apify's infrastructure, not on Workers. RapidAPI (Nokia) now takes 25% and has provider complaints. Zyla pays 80/20 with a 60-day payout delay. AWS Marketplace charges only 3% but suits enterprise SaaS more than small APIs.

### Cited Findings
**Apify Store**
- Commission: for pay-per-result and pay-per-event Actors, Apify deducts the platform costs of runs and then takes 20% of the profit. Payouts are monthly. — [Apify help](https://help.apify.com/en/articles/8684010-how-does-actor-monetization-work); [Apify docs: monetize](https://docs.apify.com/platform/actors/publishing/monetize)
- Pricing standardisation (blog post dated 14 Apr 2026): about 2,000 Actors have already moved from pay-per-result to pay-per-event (PPE). Rental (a flat monthly fee) is being retired: no new rental Actors from 1 April, and rental fully retired on 1 October. The year is not stated, but in context it is presumably 2026. Actors that are not migrated move to pay-per-usage. — [Apify blog](https://blog.apify.com/standardizing-actor-pricing); [Apify docs](https://docs.apify.com/actors/monetize)
- With the "pay per event + usage" toggle, creators can pass platform costs on to users, but those Actors are excluded from Skyfire agentic payments. — [Apify PPE docs](https://docs.apify.com/platform/actors/publishing/monetize/pay-per-event)
- Payout evidence is listed under Q1: more than $4M cumulative by Nov 2025, $563K in Sep 2025, and $1.4M in a recent month according to the site banner.

**RapidAPI / Rapid (Nokia)**
- The fee is a flat 25% on every subscription and overage payment, effective 15 Nov 2025. Rapid's terms say a transaction fee is kept but give no percentage in the excerpt I saw. — [Geekflare](https://geekflare.com/guides/sell-apis/); [Rapid terms](https://rapidapi.com/terms)
- Health signal: a March 2026 Trustpilot review from a provider complains that the fee went from 20% to 25% "without any warning". Rapid's replies acknowledge concerns about the fee and payout timing. — [Trustpilot](https://pl.trustpilot.com/review/rapidapi.com)
- Firecrawl published "RapidAPI alternatives for AI agents", a sign that agent-focused buyers are moving elsewhere (and also self-interested marketing). — [Firecrawl](https://www.firecrawl.dev/blog/rapidapi-alternatives)

**Zyla API Hub**
- Uploading is free. The split is 80% to the provider and 20% to Zyla, calculated after Stripe fees and refunds, and the share can vary with monthly uptime. Payout comes 60 days after Zyla receives payment. The uptime requirement is stated as 99.8% on one Zyla page and 99.7% on another. — [Zyla monetize](https://www.zylalabs.com/monetize-your-api); [Zyla help](https://help.zylalabs.com/article/18-what-is-the-cost-of-uploading-my-api-to-zyla-api-hub)

**APILayer**
- The revenue split is not published; it is disclosed during application review. Providers set their own prices and are paid monthly. — [Geekflare](https://geekflare.com/guides/sell-apis/)

**AWS Marketplace**
- Public SaaS listings carry a flat 3% fee, with no setup or monthly fees. For private offers under $1M TCV the fee is 3%, falling to 2% for $1M–10M and 1.5% for $10M and above. Regional offers can add 1%, as in AWS's South Korea example. The listing fee may attract VAT. — [AWS docs: listing fees](https://docs.aws.amazon.com/marketplace/latest/userguide/listing-fees.html); [AWS 2024 announcement](https://aws.amazon.com/about-aws/whats-new/2024/01/aws-marketplace-simplified-reduced-listing-fees); [Clazar, Aug 2026](https://clazar.io/blog/aws-marketplace-fees)

**Postman API Network, Make/Zapier/n8n**
- My search returned nothing on Postman API Network monetisation, or on Make/Zapier/n8n partner terms and fees.

### Inferences
- Effective take rates: Rapid 25%; Zyla 20% plus Stripe fees plus a 60-day delay; Apify 20% of profit after compute; AWS 3%, but it needs enterprise buyers and AWS seller onboarding.
- Apify fits best for the web reader, screenshot and feed APIs, re-packaged as Actors. It does not natively host Cloudflare Workers, so an Actor would be a thin client calling the Worker. In that case Apify's platform costs are small, but the developer pays the Workers costs.
- Marketplaces are mainly a discovery channel. A seller's own site plus a merchant of record keeps 90–95% of revenue.

### Gaps
- Postman API Network: whether it offers any paid listing or billing. I found no evidence that it does; listing appears to be free discovery only, but this was not verified in this pass.
- Zapier, Make and n8n: no verified data on integration-partner economics. These are generally free to list and act as distribution only, but that is not cited here.
- No current traffic or GMV numbers for Rapid after the Nokia acquisition.

## Q3. Billing, metering and API-key infrastructure: fees and merchant-of-record coverage (UK/EU VAT, Brazil)

### Takeaway
A solo seller in Cyprus or the UK selling to consumers and businesses in the EU, UK and Brazil benefits most from a merchant of record (MoR), which handles VAT/GST and Brazil's new CBS/IBS. In 2026 the realistic choices are Paddle (5% + 50¢), Polar (5% + 50¢ on the free plan, cheaper with paid plans) and Stripe Managed Payments (Stripe processing plus 3.5%). Lemon Squeezy closed to new sign-ups and shuts down on 31 Mar 2027. Plain Stripe is cheaper but leaves tax registration and filing to the seller. Stripe now points usage-based billing to Metronome, which it acquired.

### Cited Findings
**Merchants of record**
- Lemon Squeezy: the 28 Jan 2026 update says it is "no longer accepting new sign-ups and will shut down on March 31, 2027". Its successor is being built on Stripe Managed Payments, which supports merchants in more than 35 countries. Third-party sources date the close of sign-ups to 16 Nov 2026. Lemon Squeezy's fee was 5% + 50¢ (verified 3 Nov 2026 by a third party). Migrating merchants reportedly get a 1.5% Managed Payments fee through 1 Dec 2027; this is from a secondary source. — [Lemon Squeezy 2026 update](https://www.lemonsqueezy.com/blog/2026-update); [Checkoutpage calculator](https://checkoutpage.com/tools/lemon-squeezy-fee-calculator); [Dodo Payments review](https://dodopayments.com/blogs/lemonsqueezy-review)
- Stripe Managed Payments (Stripe's MoR) costs the normal payment-method processing fee plus 3.5% of the full amount including tax. That covers global indirect-tax handling, fraud and disputes, and transaction support; filing and remittance apply only in supported countries. Stripe pages variously claim tax compliance in 75+ or 80+ countries. Subscription billing is charged separately. A competitor estimates the all-in US card cost at 6.4% + $0.30. — [Stripe support: Managed Payments pricing](https://support.stripe.com/questions/managed-payments-pricing); [Stripe Managed Payments](https://stripe.com/en-se/managed-payments); [Dodo Payments](https://dodopayments.com/blogs/stripe-managed-payments-fees-explained)
- Standard Stripe card processing: 2.9% + a fixed fee for US domestic cards, as of Oct 2026. UK and EEA rates are lower but were not retrieved. — [Search summary / Stripe pricing](https://stripe.com/pricing)
- Paddle: 5% + 50¢ per checkout transaction, pay-as-you-go with no monthly fee. That covers checkout, subscriptions, tax, fraud and billing support. Sub-$10 transactions are priced differently; one source says 10%, another says "talk to sales". Chargebacks reportedly cost $20. Paddle as MoR registers for, collects and remits Brazil's CBS/IBS under the new dual-VAT regime. — [Paddle pricing](https://paddle.com/pricing); [Paddle Brazil](https://www.paddle.com/blog/payments-in-brazil); [Checkoutpage](https://checkoutpage.com/blog/paddle-pricing)
- Polar.sh (MoR, aimed at developers; plans announced 20 May 2026): Starter 5% + 50¢; Pro $20/month at 3.8% + 40¢; Growth $100/month at 3.6% + 35¢; Scale $400/month at 3.4% + 30¢. These were checked by a third party on 18 Nov 2026. Organisations created before 27 May 2026 keep the grandfathered 4% + 40¢, plus 0.5% on subscriptions. Reviews report a 1.5% surcharge on non-US cards. — [Polar blog](https://polar.sh/blog/introducing-polar-plans); [Checkoutpage Polar](https://checkoutpage.com/blog/polar-sh-pricing); [Polar fees docs](https://polar.sh/docs/fees); [Fungies review](https://fungies.io/polar-sh-review-2026)

**Metering and usage billing**
- Stripe's docs now say: "Unless you maintain an existing Billing Meters integration, use Metronome, Stripe's primary usage-based billing platform". Stripe completed its Metronome acquisition in Jan 2026, and Metronome has separate commercial terms. — [Stripe docs: usage-based](https://docs.stripe.com/billing/subscriptions/usage-based/how-it-works); [Orb: Stripe Billing pricing](https://www.withorb.com/blog/stripe-billing-pricing)
- Stripe Billing is priced pay-as-you-go on billing volume and Stripe Tax is priced separately. Unverified recollection puts them at 0.7% and 0.5% respectively; neither figure was confirmed in this pass.
- Orb, Lago and OpenMeter: pricing not retrieved in this pass.

**API keys, rate limits and gateway monetisation**
- Zuplo: API monetisation entered public beta on 26 Mar 2026. It supports flat fees, usage-based pricing, graduated tiers, overages, entitlements and free tiers, and is free to try in beta; production needs contact with sales. The MCP Gateway, AI Gateway and developer portal are included in every plan. Zuplo also supports x402. — [Zuplo changelog](https://zuplo.com/changelog/2026/03/26/api-monetization-beta); [Zuplo pricing](https://zuplo.com/pricing.md)
- Unkey: in Q2 2026 it pivoted to compute-based "Deploy" plans (Starter $5, Pro $25, Business $50) according to the PricingSaaS tracker, and the free tier was reportedly removed. Unkey's own docs still mention a free API tier, and an older figure gives 1K keys and 150K verifications per month. Sources conflict on this. — [PricingSaaS](https://pricingsaas.com/companies/unkey/diffs/2026Q2); [Unkey pricing](https://www.unkey.com/pricing); [Unkey billing docs](https://unkey.com/docs/platform/workspaces/billing)
- Kong: not researched in this pass.

### Inferences
- For a Cyprus-based seller selling to EU consumers, without an MoR the seller has to handle EU VAT OSS, UK VAT registration for B2C digital services, and Brazilian digital-services taxes. Paddle states Brazil CBS/IBS coverage explicitly. Stripe Managed Payments and Polar coverage of Brazil was not confirmed, and neither was whether Cyprus and UK merchants are among the supported merchant countries.
- Cheapest compliant path at low volume: Polar Starter or Paddle (about 5% + 50¢). The 50¢ fixed fee is heavy on small top-ups, so a minimum credit pack of about £5–10 is advisable. Once volume is meaningful, a Polar paid plan or Stripe Managed Payments (about 3.5% plus processing) becomes cheaper.
- Because the APIs already run on Cloudflare, a simple metering setup is to count usage in Workers (KV, Durable Objects or D1) and push usage or credits to the MoR. A paid gateway (Zuplo) is optional.

### Gaps
- Not confirmed: whether Stripe Managed Payments or Polar collect and remit Brazilian taxes; Stripe Managed Payments' list of supported merchant countries (including Cyprus and the UK).
- Not retrieved in this pass: Orb, Lago, OpenMeter, Metronome and Kong pricing; the official percentages for Stripe Billing and Stripe Tax.

## Q4. Pricing norms for APIs in 2026 (free tiers, credits, per-call, tiers, conversion)

### Takeaway
The norm in 2026 is a hybrid: a small free tier or free credits, tiered monthly plans with included quotas plus overage, and increasingly per-event or per-call pricing for agents (an x402 median of about $0.03 per call). Hard data on free-to-paid conversion for APIs was not found.

### Cited Findings
- A Zuplo guide (Feb 2026) says 60–70% of revenue at most indie API businesses comes from the middle tier. It recommends self-serve key management plus Stripe billing. — [Zuplo learning centre](https://zuplo.com/learning-center/from-zero-to-1m-mrr-api-monetization-indie-hackers)
- An example free tier from Zuplo's material: "Basic" at $0/month with 1,000 requests per month. This is illustrative, not a market benchmark. — [Zuplo blog](https://zuplo.com/blog/2026/03/30/monetize-your-api-in-10-mins)
- Apify is standardising on pay-per-event: one price per action, such as per page or per result, replacing rental plus usage. This is evidence that per-unit pricing is winning on marketplaces. — [Apify blog, 14 Apr 2026](https://blog.apify.com/standardizing-actor-pricing)
- x402 agent payments: median price $0.028 per call (Coinbase data as of Apr 2026, cited by a third party). Cloudflare's example price is $0.01 per request on premium routes. — [systemprompt.io](https://systemprompt.io/guides/monetize-mcp-server-x402); [Cloudflare blog](https://blog.cloudflare.com/monetization-gateway/)
- Zuplo lists eight API pricing models (free, pay-as-you-go, tiered, freemium, and others). — [Zuplo](https://zuplo.com/blog/8-types-of-api-pricing-models)
- Stripe content on usage-based pricing strategy covers choosing a metric and migrating without churn. — [Stripe resources](https://stripe.com/resources/more/pay-as-you-go-and-usage-based-pricing-examples)

### Inferences
- A practical template: a free tier of about 100–1,000 calls per month per API, or a shared credit balance across all 19 APIs. Prepaid credit packs fit MoR fixed fees and Brazil/EU buyers who avoid subscriptions. Two or three monthly plans would sit on top, with the middle tier as the anchor. Expensive calls (OCR, STT, extraction) would be priced per page or minute, and cheap utilities bundled.
- Per-call prices for agents around $0.01–$0.03 look market-consistent for document, web and OCR calls, but this needs checking against competitor price lists (for example Firecrawl or LlamaParse), which I did not retrieve.

### Gaps
- No reliable 2025–2026 data on free-to-paid conversion rates for developer APIs.
- No survey-level data on typical free-tier sizes. Competitor price sheets for OCR, scraping, STT or translation APIs were not collected in this pass.
