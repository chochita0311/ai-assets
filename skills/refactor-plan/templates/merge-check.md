# Refactor Merge Check Form

Use this form for a scoped parity or merge decision, including a hold, with or without an active plan. For an execution event use the [log form](log.md). Follow the [review gates](../references/method.md#4-review-for-behavior-parity) and the [location and naming rules](../references/method.md#artifact-selection-and-logging).

Use an existing evaluation section when it can own the decision. Reference identifiable, still-valid evidence instead of transcribing it. Supply missing facts and keep gaps visible. A standalone response can use the same structure without creating files.

## Canonical Merge Check Template

```md
# [Merge Check Title]

## Merge Assessment

[Answer the requested decision for this candidate first. Identify confirmed regressions, required code repairs, the next local check and the decision waiting on target-environment evidence, as applicable. Say when the checked scope establishes no required repair.]

- Safe to merge: Yes | No | Not yet | Not requested
- Behavioral parity vs baseline: Preserved | Intentional deltas present | Known regression | Provisional | Unknown
- External contract parity: Preserved | Intentional deltas present | Known regression | Provisional | Unknown
- Client-visible change: No | Yes | Unknown
- Basis: Strict audit complete | Partial audit | Test-only evidence | Runtime-only evidence
- Current requirements met, violated or still open, including structural obligations:
- Required fixes before merge and any remaining acceptance conditions:
- Existing workflow result, evidence coverage and route, if applicable:

## Scope

- Question, reviewed scope and related plan or evaluation, if any:
- Current requirements, approved differences with exact limits and sources, pending decisions:
- Requested baseline and resolved immutable revision, certainty and any assumption:
- Candidate full commit SHA or immutable bundle and complete manifest:
- Dependency, configuration and environment identities for each side:
- Guidance source, authority, revision and content fingerprint for each side:
- Observation time, access limits and reproduction locators:
- Moving reference rechecked at close, change and reconciliation, or fixed reference:
- Added, updated, moved/renamed and removed paths:
- Working tree inspected and observations, or reason unavailable:
- Changes outside scope in frozen diff or manifest: None found | Present (list) | Unknown (gap)
- Differences between local verification inputs and reviewed content:

## Strict Parity Audit Coverage

[Give the comparison result and evidence locator for each item or name the gap. Report input, output, side-effect and failure parity separately. Use Not applicable only when the scope contains no such path, with the reason. Keep separate outcomes where paths differ.]

- Baseline pinned and both sides identified:
- Baseline paths traced forward and candidate changes traced back, including unmatched paths:
- Terminal consumers, lifecycle, generated/historical, helper and recovery paths:
- Input contract, types, predicates, boundary combinations and dependency branches:
- Query semantics at logic-unit level:
- Write semantics at logic-unit level:
- Payload/output mapping field by field:
- Side effects, including order and counts where relevant:
- Failures, partial progress, retries and subsequent actions:
- Unaudited paths and effect on the decision:

| Old and new source locators | Contract / branch | Input or state and method | Baseline and candidate outcomes | Observed values, effects or limits |
| --- | --- | --- | --- | --- |
| ... | ... | ... | ... | ... |

## Candidate Adjudication

[Repeat this block for each claim. Reference path evidence above. Keep distinct triggers and impacts even for a shared cause.]

### [Claim and source locations]

- Trigger, reachability, causal change, impact and decision affected:
- Support, counterevidence, fixture validity, severity and confidence:
- Current requirement and category: New regression | Pre-existing defect | Authorized intentional delta | Unproven concern
- If classification depends on missing approval evidence, record the observed facts and leave that classification open.
- Claim status: Supported | Refuted | Unresolved
- Action, reason, approval evidence and remaining uncertainty: Fixed | Accepted intentional delta | Retained | Deferred
- Significant dispute or self-adjudication conflict, informed adjudication or discriminating validation, or why unnecessary:

## Validation Run

[Supply command or method, who observed it, result, evidence locator and limits for each. Name skipped checks and their impact.]

- Build / compile:
- Targeted tests, including the failure trigger and a nearby valid case:
- Full test suite:
- Wiring, startup, runtime smoke or manual verification:

## Review Receipt

- Risk, independent challenge decision, required independence or execution gaps and acceptance impact:
- Review stage, packet identity, initial return and later dispute locators:
- Reviewer, actual history/instruction exposure, tools, permissions and unknown runtime fields:
- Independence and limits of context, method, source lineage and validation data:
- Actual hard limits, sources, scope, observability and remaining capacity:
- Current and remaining planning allowance, reassessment, any revisions, new information and rationale:
- Cumulative observed use and attempts across sessions including stale/interrupted attempts, outstanding commitments and closeout reserve:
- Worker return boundary and remaining overall acceptance work:

## Changed-Input Reconciliation

- Previous candidate or first review:
- Baseline to current across the full scope and, after a change, previous candidate to current:
- Changed inputs or assumptions, contradictory observations, retained, invalidated and renewed witnesses:
- Carried claim statuses, actions and unresolved issues, corrected or retracted conclusions and why:

## Residual Risks And Next Action

- Unmet requirements, missing observations, risks and acceptance impact:
- Stop or return reason, next bounded check and resume condition:
```

## Usage Rules

- Ask for an ambiguous baseline when needed and available evidence cannot resolve it. If it remains uncertain, state the assumption and mark the comparison provisional.
- Select `Preserved` only with equivalent behavior under the complete [strict baseline audit](../references/method.md#47-strict-baseline-audit-gate-required-for-parity-claims). Internal reordering must preserve observable behavior outside approved deltas. Require passing build and test gates as part of the evidence. They cannot establish equivalence alone.
- Any unaudited relevant path makes overall parity `Unknown` or `Provisional` and rules out an unqualified `Yes` for merge safety. Keep confirmed regressions in the opening assessment. If a decision is on hold, say what blocks it and what can resolve it.
