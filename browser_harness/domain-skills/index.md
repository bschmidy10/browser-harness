# Domain Skills Index

Generated from `domain-skills/*/*.md`. Run `browser-harness --skills --write` to refresh.

Total skills: 69

| Skill | Hosts | Freshness | Summary |
| --- | --- | --- | --- |
| `domain-skills/amazon/product-search.md` | amazon.com, www.amazon.com | 2026-04-27 | Search Amazon product listings and extract product detail data from a browser session. |
| `domain-skills/archive-org/scraping.md` | archive.org, web.archive.org | 2026-04-18 | https://archive.org / https://web.archive.org — all public data, no auth required. Every workflow here is pure http_get — no browser needed. |
| `domain-skills/arxiv/scraping.md` | arxiv.org, export.arxiv.org | unknown | https://arxiv.org — open-access preprint server. **Never use the browser for ArXiv.** All data is reachable via http_get using the Atom API or HTML meta tags. No API key required. |
| `domain-skills/arxiv-bulk/scraping.md` | oaipmh.arxiv.org, export.arxiv.org, www.openarchives.org, arxiv.org | unknown | Companion to domain-skills/arxiv/scraping.md. Use the **arxiv** skill for search-and-fetch workflows. Use **this skill** when you need: |
| `domain-skills/atlas/overview.md` | my.recruitwithatlas.com | unknown | Atlas recruitment platform routes, filters, and GraphQL bootstrap for authenticated UI probes. |
| `domain-skills/booking-com/scraping.md` | www.booking.com, reports.booking.com | 2026-04-18 | Field-tested against booking.com on 2026-04-18 using http_get and the |
| `domain-skills/capterra/scraping.md` | www.capterra.com | 2026-04-18 | Field-tested against capterra.com on 2026-04-18. All code blocks validated with live requests. |
| `domain-skills/centilebrain/generate-estimates.md` | centilebrain.org, centilebrain-app.shinyapps.io | unknown | URL: https://centilebrain.org/#/model |
| `domain-skills/coingecko/scraping.md` | api.coingecko.com | unknown | https://api.coingecko.com/api/v3 — no API key needed for free tier. Pure JSON REST API, no browser required. |
| `domain-skills/coinmarketcap/scraping.md` | coinmarketcap.com, api.coinmarketcap.com | unknown | https://coinmarketcap.com — crypto market data. Three access paths tested: internal JSON API (fastest, no auth required), __NEXT_DATA__ from HTML pages, and browser DOM. All real-money price data confirmed accurate again |
| `domain-skills/coursera/scraping.md` | api.coursera.org, d3njjcbhbojbot.cloudfront.net, coursera-course-photos.s3.amazonaws.com, www.coursera.org | 2026-04-18 | Field-tested against coursera.org and api.coursera.org on 2026-04-18. |
| `domain-skills/craigslist/scraping.md` | sfbay.craigslist.org, chicago.craigslist.org | 2026-04-18 | Field-tested against sfbay.craigslist.org and multiple city subdomains on 2026-04-18. |
| `domain-skills/crossref/scraping.md` | api.crossref.org, orcid.org | unknown | https://api.crossref.org — scholarly DOI and citation metadata. **Never use the browser for CrossRef.** Completely free, no auth required. All workflows use http_get. |
| `domain-skills/dev-to/scraping.md` | dev.to | unknown | https://dev.to — developer blogging platform. Everything useful is available via a public REST API with no auth required. No browser needed for any read task. |
| `domain-skills/duckduckgo/scraping.md` | api.duckduckgo.com, en.wikipedia.org, duckduckgo.com | unknown | https://api.duckduckgo.com — completely public, no auth, no API key. Returns Wikipedia-sourced abstracts, infoboxes, and instant answers for well-known entities, calculations, and utility queries. Not a search engine — i |
| `domain-skills/ebay/scraping.md` | www.ebay.com, i.ebayimg.com | 2026-04-18 | Field-tested against ebay.com on 2026-04-18 using uv run python with http_get. |
| `domain-skills/etsy/scraping.md` | datadome.co, ct.captcha-delivery.com, www.etsy.com, developer.etsy.com | 2026-04-18 | Field-tested against www.etsy.com on 2026-04-18 using http_get (no browser) and direct urllib probes. |
| `domain-skills/eventbrite/scraping.md` | www.eventbrite.com, img.evbuc.com, www.eventbriteapi.com | unknown | https://www.eventbrite.com — public event listings and detail pages, no auth required for HTML scraping. REST API requires an OAuth token. |
| `domain-skills/facebook/groups.md` | facebook.com, www.facebook.com, m.facebook.com | 2026-04-18 | Mine Facebook group feeds for posts and outbound URLs from an already-authorized browser session. |
| `domain-skills/facebook/pages.md` | facebook.com, www.facebook.com, m.facebook.com | 2026-04-18 | Mine public Facebook Page feeds for posts, metadata, and outbound URLs. |
| `domain-skills/framer/editor.md` | framer.com | unknown | Framer web editor DOM selectors, Monaco code-editor workflow, publish quirks, and automation limits. |
| `domain-skills/fred/scraping.md` | fred.stlouisfed.org, api.stlouisfed.org, www.bls.gov, api.bls.gov | unknown | https://fred.stlouisfed.org / https://api.stlouisfed.org — the canonical source for US macroeconomic time series (800,000+ series). The REST API at api.stlouisfed.org requires a free registered key. The web endpoints at |
| `domain-skills/g2/scraping.md` | www.g2.com, data.g2.com | unknown | Field-tested against g2.com on 2026-04-18. |
| `domain-skills/genius/scraping.md` | genius.com, images.genius.com, www.youtube.com | 2026-04-18 | Field-tested against genius.com on 2026-04-18. |
| `domain-skills/github/repo-actions.md` | github.com | 2026-04-18 | Submit GitHub repo action forms for star, unstar, watch, and unwatch. |
| `domain-skills/github/scraping.md` | github.com, api.github.com, raw.githubusercontent.com, docs.github.com | 2026-04-18 | Use GitHub REST/raw endpoints for repo data and the browser only for Trending. |
| `domain-skills/glassdoor/scraping.md` | www.glassdoor.com | 2026-04-18 | Field-tested against glassdoor.com on 2026-04-18. |
| `domain-skills/goodreads/scraping.md` | www.goodreads.com, openlibrary.org, covers.openlibrary.org | 2026-04-18 | Field-tested against goodreads.com on 2026-04-18 via http_get (no browser required). |
| `domain-skills/gutenberg/scraping.md` | www.gutenberg.org, gutendex.com | unknown | https://www.gutenberg.org — 78 000+ free public-domain ebooks. Every workflow here is pure http_get — no browser needed. |
| `domain-skills/hackernews/scraping.md` | news.ycombinator.com, hn.algolia.com, hacker-news.firebaseio.com | unknown | https://news.ycombinator.com — YCombinator's link aggregator. Three access paths tested: http_get DOM scraping, Algolia search API, and the official HN Firebase API. All work without a browser. |
| `domain-skills/howlongtobeat/scraping.md` | howlongtobeat.com | 2026-04-18 | Field-tested against howlongtobeat.com on 2026-04-18. All code blocks validated with live requests. |
| `domain-skills/itch-io/scraping.md` | itch.io, gbpatch.itch.io, img.itch.zone | 2026-04-18 | Field-tested against itch.io on 2026-04-18. All code blocks validated with live requests. |
| `domain-skills/job-boards/indeed-glassdoor.md` | www.indeed.com, www.glassdoor.com, www.stepstone.de, www.indeed.co.uk | unknown | Covers: indeed.com, glassdoor.com, stepstone.de |
| `domain-skills/letterboxd/scraping.md` | letterboxd.com, a.ltrbxd.com | 2026-04-18 | https://letterboxd.com — film logging, rating, and review site. Film pages and user profile root pages are publicly accessible via http_get (~200–350ms). Most sub-pages (reviews, ratings, user film lists, browse/genre pa |
| `domain-skills/linkedin/invitation-manager.md` | www.linkedin.com | unknown | Accept or ignore pending connection invitations in bulk from |
| `domain-skills/macrotrends/scraping.md` | www.macrotrends.net | unknown | https://www.macrotrends.net — long-term historical financial and economic charts. Three access patterns depending on page type; all work with plain http_get, no browser required. |
| `domain-skills/medium/article-hydration.md` | medium.com | unknown | Extract a Medium article's body as clean markdown using the logged-in browser. Use this when API paths in scraping.md are blocked or truncated: |
| `domain-skills/medium/scraping.md` | medium.com, karpathy.medium.com | unknown | https://medium.com — blogging platform. Three access paths tested and validated: the undocumented ?format=json endpoint (fastest for article + publication data), the undocumented GraphQL API (best for targeted metric loo |
| `domain-skills/metacritic/scraping.md` | backend.metacritic.com, www.metacritic.com | 2026-04-18 | Field-tested against metacritic.com on 2026-04-18. All code blocks validated with live requests. |
| `domain-skills/musicbrainz/scraping.md` | musicbrainz.org, coverartarchive.org | 2026-04-18 | https://musicbrainz.org — open music encyclopedia with a fully free JSON API. |
| `domain-skills/nasa/scraping.md` | api.nasa.gov, apod.nasa.gov, epic.gsfc.nasa.gov, exoplanetarchive.ipac.caltech.edu | unknown | https://api.nasa.gov — open NASA data APIs. **Never use the browser.** All endpoints return JSON via http_get. DEMO_KEY works for low-volume use; register for a free personal key at https://api.nasa.gov/ to raise limits. |
| `domain-skills/news-aggregation/multi-source.md` | techcrunch.com, feeds.arstechnica.com, feeds.bbci.co.uk, www.theguardian.com | 2026-04-18 | Field-tested against TechCrunch, The Verge, Ars Technica, BBC, Guardian, Wired, NPR, HN, Reuters, CNN, NYT (2026-04-18). |
| `domain-skills/open-library/scraping.md` | openlibrary.org, covers.openlibrary.org | unknown | https://openlibrary.org — Internet Archive's free book catalog. All endpoints are public JSON APIs — no auth, no browser, no scraping required. |
| `domain-skills/openalex/scraping.md` | api.openalex.org, openalex.org | unknown | https://api.openalex.org — open academic knowledge graph covering 260M+ works, 90M+ authors, 110K+ institutions. **Never use the browser for OpenAlex.** The entire API is JSON over HTTPS, completely free, no API key requ |
| `domain-skills/openstreetmap/scraping.md` | nominatim.openstreetmap.org, overpass-api.de, overpass.openstreetmap.fr | unknown | Two fully public, no-auth APIs. Everything is a direct HTTP call — never need a browser. |
| `domain-skills/package-registries/npm-pypi.md` | registry.npmjs.org, api.npmjs.org, pypi.org, pypistats.org | 2026-04-18 | https://registry.npmjs.org · https://api.npmjs.org · https://pypi.org · https://pypistats.org |
| `domain-skills/producthunt/scraping.md` | www.producthunt.com | 2026-04-18 | Field-tested against https://www.producthunt.com on 2026-04-18. |
| `domain-skills/pubmed/scraping.md` | pubmed.ncbi.nlm.nih.gov, eutils.ncbi.nlm.nih.gov, www.ncbi.nlm.nih.gov | unknown | https://pubmed.ncbi.nlm.nih.gov — 37 M+ biomedical citations. **Never use the browser for PubMed.** All data is reachable via http_get using the NCBI E-utilities REST API. No API key required; a free key raises the rate |
| `domain-skills/quora/scraping.md` | www.quora.com, spacename.quora.com | unknown | https://www.quora.com — Q&A platform. One reliable access path: http_get with a Chrome UA against question, answer, topic, and profile pages. Quora SSR-renders all public data into window.ansFrontendGlobals.data.inlineQu |
| `domain-skills/rawg/scraping.md` | rawg.io, api.rawg.io, thewitcher.com, media.rawg.io | 2026-04-18 | Field-tested against rawg.io on 2026-04-18. |
| `domain-skills/reddit/scraping.md` | reddit.com, www.reddit.com, old.reddit.com | 2026-04-18 | Extract Reddit posts and comments via JSON for public content or browser DOM for logged-in/gated surfaces. |
| `domain-skills/rest-countries/scraping.md` | restcountries.com, flagcdn.com | unknown | https://restcountries.com — open JSON API for country data. **Never use the browser.** All data is reachable via http_get. No auth required, no API key. |
| `domain-skills/sec-edgar/scraping.md` | www.sec.gov, data.sec.gov, efts.sec.gov | unknown | https://www.sec.gov / https://data.sec.gov / https://efts.sec.gov — all public data, no auth required. Every workflow here is pure http_get — no browser needed. |
| `domain-skills/soundcloud/scraping.md` | soundcloud.com, i1.sndcdn.com, w.soundcloud.com, wave.sndcdn.com | 2026-04-18 | Field-tested against soundcloud.com on 2026-04-18. |
| `domain-skills/spotify/scraping.md` | open.spotify.com, image-cdn-ak.spotifycdn.com, spotify.com, i.scdn.co | 2026-04-18 | Field-tested against open.spotify.com on 2026-04-18. |
| `domain-skills/stackoverflow/scraping.md` | stackoverflow.com, api.stackexchange.com, do | unknown | https://stackoverflow.com — all public read-only data is available via the Stack Exchange API v2.3. No auth, no browser required for any read operation. API is fast, returns gzip-compressed JSON, and works transparently |
| `domain-skills/steam/scraping.md` | store.steampowered.com, steamcommunity.com | 2026-04-18 | Prefer Steam appdetails and store APIs for game, price, review, and catalog data. |
| `domain-skills/thetechgeeks/pricing.md` | thetechgeeks.com | unknown | https://thetechgeeks.com — Shopify Online Store 2.0, AU Ubiquiti reseller. Prices GST-inclusive ("All Prices Include Australian GST At 10%" in footer). |
| `domain-skills/tiktok/upload.md` | www.tiktok.com | unknown | URL: https://www.tiktok.com/tiktokstudio/upload?from=upload&lang=en (always append &lang=en) |
| `domain-skills/tradingview/scraping.md` | www.tradingview.com, scanner.tradingview.com, symbol-search.tradingview.com, news-headlines.tradingview.com | unknown | https://www.tradingview.com — charting platform with multiple internal REST APIs. Stock/crypto/forex screener and symbol search work without auth. Use http_get or raw urllib for all workflows except JS-rendered chart pag |
| `domain-skills/trello/boards-and-lists.md` | trello.com | 2026-04-18 | Read Trello boards, lists, and cards from an already-authorized browser session. |
| `domain-skills/trustpilot/scraping.md` | www.trustpilot.com, www.amazon.com, user-images.trustpilot.com, api.trustpilot.com | 2026-04-18 | Field-tested against trustpilot.com on 2026-04-18. |
| `domain-skills/walmart/scraping.md` | www.walmart.com | 2026-04-18 | Field-tested against walmart.com on 2026-04-18 using http_get (no browser required). |
| `domain-skills/wayback-machine/scraping.md` | web.archive.org, archive.org | 2026-04-18 | https://web.archive.org — all public data, no auth or API key required. Everything here is pure http_get — no browser needed. |
| `domain-skills/weather/scraping.md` | wttr.in, geocoding-api.open-meteo.com, api.open-meteo.com, archive-api.open-meteo.com | unknown | Three free, no-auth weather APIs tested: **wttr.in** (simplest), **Open-Meteo** (most complete), **weather.gov / NWS** (US only, official). |
| `domain-skills/wellfound/scraping.md` | wellfound.com, ct.captcha-delivery.com | 2026-04-18 | Field-tested against wellfound.com on 2026-04-18. |
| `domain-skills/world-bank/scraping.md` | api.worldbank.org | unknown | https://api.worldbank.org/v2 — free REST API for global development indicators. No API key, no auth, no browser needed. All data via http_get. |
| `domain-skills/youtube/scraping.md` | www.youtube.com, i.ytimg.com, yt3.googleusercontent.com, youtu.be | 2026-04-21 | Field-tested against youtube.com on 2026-04-21. |
| `domain-skills/zillow/scraping.md` | www.zillow.com, www.redfin.com | 2026-04-18 | Field-tested against www.zillow.com on 2026-04-18 using http_get (no browser). |
