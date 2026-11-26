# Evidence boundaries

Every statement belongs to one of four classes. Label it.

| Class | Meaning | Example |
|---|---|---|
| FACT | verified from a named source | "292 tests passed locally, 2026-11-26, `pytest -q`" |
| INFERENCE | reasoned from facts | "Docs site is likely indexed" (only if sitemap+robots verified) |
| ESTIMATE | approximate, source named | "About 2 minutes of recording" |
| UNAVAILABLE | cannot be verified now | "Search volume — needs GSC" |

Prohibited claims:

- Search volume, ranking or CTR without tool data.
- AI citation / ChatGPT recommendation without tool evidence.
- User counts, downloads, stars, testimonials or revenue that do not exist.
- "Tested" when no test was run.
- Published status for a manuscript or a planned feature.
- Upstream work described as original.

If a fact is unclear, write `UNVERIFIED` and name the access needed. Never resolve ambiguity by guessing.
