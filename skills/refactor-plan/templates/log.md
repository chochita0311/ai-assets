# Refactor Log Form

Use this template for a step, batch, blocker, runtime-smoke, wrap-up, or handoff event. Use the [checkpoint form](merge-check.md) for parity or merge safety, including when an existing evaluation holds the decision. The [logging method](../references/method.md#artifact-selection-and-logging) explains when an event can carry its verdict forward.

## Canonical Log Template

```md
# [Log Title]

## Log Type

- Type: `Step | Batch | Blocker | Runtime Smoke | Wrap-Up | Handoff`
- Date: `YYYY-MM-DD`
- Related track: `[path/to/existing-plan.md] | None`
- Scope: `[step, batch, slice, or decision scope]`

## Summary

- Goal:
  - `...`
- Outcome:
  - `Pass | Partial | Blocked | Reverted`
- Short conclusion:
  - `...`

## What Changed

- Added:
  - `...`
- Updated:
  - `...`
- Moved/Renamed:
  - `...`
- Removed:
  - `...`

## Behavior / Parity Notes

- Behavior-preserving intent:
  - `...`
- Approved deltas and decision source:
  - `None` or `...`
- Important compatibility or contract notes:
  - `...`
- Applicability of prior checkpoints (choose one):
  - `No relevant checkpoint. Record observations only.`
  - `[Still-valid decision for the same question, baseline, candidate and scope] — [verdict, evidence basis and material qualifications, including any confirmed regression]`
  - `[Prior checkpoint affected by a change or contradiction] — Verdict withheld pending reassessment. [What changed, what remains established, and the next check.]`

## Validation

- Baseline or compare target:
  - `...`
- Baseline resolved commit SHA (if available):
  - `...`
- Candidate used for this event:
  - `[commit, immutable bundle, or observed artifact identity and evidence locator] | Unknown | No candidate involved`
- Build / compile:
  - command: `...`
  - result: `...`
- Targeted tests:
  - command: `...`
  - result: `...`
- Runtime / smoke / manual verification:
  - `...`

## Risks / Limitations

- Known residual risks:
  - `...`
- What this log does not prove:
  - `...`

## Next Action

- Next step:
  - `...`
- Handoff note:
  - `None` or `[outstanding obligations, pending decisions and destination]`
```
