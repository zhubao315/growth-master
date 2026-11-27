# Privacy governance

## Never send to third-party analytics

- Health metrics (sleep, HRV, resting heart rate, stress)
- Movement traces / GPS routes / activity records
- MBTI64 answers or result type
- Memoir stories, photos, names, emails
- Email, phone, password, token, authorization headers
- Any non-UTM query parameter

The unified browser SDK enforces this with `property_denylist` plus a `before_send` scrubber. The rule is also documented at `growth-master/references/metrics.md:23`.

## Collection rules

- Only public write-only PostHog project tokens live in client code.
- API keys / refresh tokens / GitHub tokens only via environment variables and GitHub Actions Secrets.
- Secrets never appear in reports, snapshots, logs, docs or chat.
- `.env.local` is gitignored and chmod 600.
- Respect DNT; default off in development and preview.
- Session replay, autocapture, surveys and console logging stay disabled.

## Data handling

Raw GitHub responses and CSV exports stay in the **private** `growth-data` repo. Aggregated, non-sensitive summaries may be published on the homepage only after human review. Search queries are business data — private by default.

## Review gate

Any output that includes numbers must end with Evidence / Unverified / Review gate sections. External publishing requires explicit approval; default is no.
