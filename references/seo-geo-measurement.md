# SEO / GEO measurement

## GSC (Search Console API)

Metrics: impressions, clicks, CTR, average position, queries, landing pages, indexing.
Endpoint: `POST /webmasters/v3/sites/{url}/searchAnalytics/query`, dimensions `date / page / query`, OAuth2 required.
Dates are Pacific Time; record `timezone: UTC` for collection time but note the PT date basis.
Caveat: impressions are not rankings; a page in the sitemap is not necessarily indexed.

## Bing Webmaster (JSON/REST)

Metrics: top queries and top pages clicks/impressions/positions via `GetQueryStats`, `GetPageStats`, `GetRankAndTrafficStats`. API key required.
Bing-only; not a proxy for all search engines. Newly verified sites may return empty data for ~48 hours. Empty result with `status: ok` is a real measurement, not missing data.

## Bing AI Performance (GEO)

Citations, cited pages, grounding queries, citation share. **No public API** — export CSV from Webmaster Tools and use `ingest_search_export.py`.
Caveats: sampled aggregate data; does not cover all AI platforms; a citation is not a referral, click or conversion; grounding queries are generalized phrases, not user prompts.

## One property, many sites

A single GSC URL-prefix property and a single Bing site verification cover **all paths** under `https://zhubao315.github.io/`. Do not verify `/uRead/`, `/uSkill/` etc. separately. `normalize_analytics.py` maps each `page` / `cited_page` URL to a `site_id` using the website registry, longest prefix first, so one API result can be reported per site. Unmapped pages are labelled `unknown`, never guessed.

PostHog is different: the SDK must be injected into each independently deployed repository, but all sites share one project and are separated by `site_id`.

## Collection state (2026-11-27)

GSC: needs OAuth2 refresh token. Bing search API: live, no data yet. Bing GEO: `unavailable` until CSV export. All records use `status` rather than invented numbers.
