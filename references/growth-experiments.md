# Growth experiments

Maximum three active experiments per week. One primary variable per experiment.

## Required fields

| Field | Rule |
|---|---|
| Goal | one sentence, tied to a metric |
| Baseline | measured value + window + source; `DATA_GAP` if absent |
| Hypothesis | "if X then Y because Z" |
| Change | exact change to one variable |
| Steps | numbered, reversible |
| Success metric | single primary metric + threshold |
| Observation window | days |
| Stop condition | explicit failure threshold |
| Review | what to record after the window |

## Examples of valid variables

CTA copy, CTA placement, UTM tagging on one channel, one internal link block, one FAQ addition, one page-title change.

## Invalid experiments

- Buying ads or traffic.
- Fabricating stars, comments, shares or citations.
- Changing several variables at once and attributing the result to one.
- Publishing externally without human approval.
- Using health, movement or assessment content as material.

## Review rule

Every experiment ends with `measured result`, `confidence` (high / medium / low) and `cost` (low / medium / high). No result → `UNAVAILABLE`, not "no effect".
