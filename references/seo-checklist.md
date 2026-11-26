# L1 technical SEO checklist

- [ ] Static HTML contains the main content; no JS-only essential text.
- [ ] Unique `<title>` and meta description per indexable page.
- [ ] Canonical absolute URL matches the page URL.
- [ ] Robots meta present; noindex pages excluded from sitemap.
- [ ] `robots.txt`: general allow, explicit OAI-SearchBot policy, separate GPTBot decision, correct Sitemap line.
- [ ] Sitemap contains only canonical, indexable URLs.
- [ ] One `<h1>` per page; H2/H3 follow real questions.
- [ ] Every `<img>` has an `alt` attribute (empty allowed for decorative images).
- [ ] Internal links resolve; breadcrumbs reflect real hierarchy.
- [ ] Open Graph / Twitter Card complete; social image has meaningful alt.
- [ ] JSON-LD parses and matches visible content.
- [ ] No fabricated ratings, reviews, prices, offers or endorsements.
- [ ] Mobile widths checked: 1440 / 1280 / 768 / 390 / 375.
- [ ] 404 page is noindex and not in sitemap.
- [ ] Freshness: lastVerified dates not silently stale.

Run `npm run check && npm run build && npm run test:links && npm run test:seo` in the Astro site before claiming any of the above as passing.
