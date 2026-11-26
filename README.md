# growth-master · ZHUBAO Growth Master

An executable, verifiable growth-operations Skill for the ZHUBAO personal brand and open-source project matrix. Built on the uSkill two-layer convention (open-standard `SKILL.md` + enhanced `uskill.yaml`).

## Modes

`audit` · `project-seo` · `project-geo` · `keyword-research` · `content-create` · `release-marketing` · `distribution` · `monitor` · `monthly-report` · `content-refresh`

See `SKILL.md` for the workflow and `references/` for mode-specific guidance.

## Structure

```
growth-master/
├── SKILL.md              # open-standard entry point
├── uskill.yaml           # enhanced contract: workflow mode, approval gate, permissions
├── references/           # progressive-disclosure guidance (9 files)
├── templates/            # deliverable templates (8 files)
├── scripts/              # stdlib-only tooling (4 scripts)
├── assets/               # visual specs and OG template
├── evals/dataset.json    # trigger / no-trigger cases
└── tests/                # structural and script tests
```

## Run the checks

```
python3 -m pytest -q
python3 scripts/validate_output.py docs/growth/01-full-audit.md
python3 scripts/check_freshness.py --path ../site/src/data/projects.ts --days 180
```

## Design rules

- Facts must carry a source and date; unverified items are labelled `UNVERIFIED`.
- No fabricated search volumes, citations, stars, reviews or endorsements.
- Writes local Markdown only; external publishing always requires explicit human approval.
- Original / Modified / Upstream Research are never conflated.
- OAI-SearchBot (search discovery) and GPTBot (training) policies stay separate.

Status: local Skill package. It is **not** published as a GitHub repository and has not been installed into any external agent.
