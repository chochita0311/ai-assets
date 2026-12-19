---
name: refactor-plan
description: Create or update refactoring plans, phased tracks, and tracking documents for structural, behavioral, or intentional semantic changes. Use when the task needs explicit refactoring scope, invariants, phase boundaries, validation gates, or a refactor parity or merge checkpoint. Do not use for ordinary implementation or cleanup that needs no planning artifact or parity/merge decision, general code reviews, or PR publication.
---

# Refactor Plan

Plan a refactor, record tracked execution, or assess parity or merge safety. A standalone assessment needs no new plan, harness, runtime adapter, or particular reviewer.

## Workflow

1. Read the request, target repository's guidance, applicable decisions, plans, architecture notes and affected code. Establish what the baseline does, what the current agreement requires and which differences are authorized. Investigate unclear contracts and paths before setting step boundaries.
2. Classify the work as `Structural`, `Behavioral` or `Semantic`. Separate preservation from intentional change. Keep proposals and unresolved assumptions provisional.
3. Choose the [artifact role](#artifact-roles) for each requested output. Follow the relevant sections of the [method](references/method.md) and use the existing owner where possible. Keep a conversation-only assessment in the response unless the task or repository requires a durable record.
4. For a completion, parity or merge judgment, apply [section 4](references/method.md#4-review-for-behavior-parity) on frozen comparison, risk-based independent challenge, adjudication and re-review. Apply [Parity-Strict Mode](#parity-strict-mode) for parity or merge judgments. Finish with the applicable [checklist](references/checklist.md) questions.

A request for explanation or review alone authorizes no edits. Continue already authorized fixes within scope. Respect the active workflow's approval, retry, return and acceptance rules. [Reuse its evidence](references/method.md#artifact-selection-and-logging) where valid. A refactor judgment supplies evidence to that workflow and grants no new authority.

## Artifact Roles

- **Active plan.** Use [sections 0–3](references/method.md#0-planning-and-organization-rules) and [5–7](references/method.md#5-validation-gates) to extend or start a track. Follow the [plan template](templates/plan.md) exactly unless a stronger mandatory local format applies. Preserve existing location, naming, history and rationale. Record a handoff when work moves to another track.
- **Execution log.** Follow the [logging method](references/method.md#artifact-selection-and-logging) for a step, batch, blocker, runtime check, wrap-up or handoff. Use the [log template](templates/log.md) when the event needs its own record. A passing event alone establishes no parity or merge decision.
- **Merge-check.** For a parity or merge decision on a step, batch or track, use [section 4](references/method.md#4-review-for-behavior-parity), [sections 5–7](references/method.md#5-validation-gates) and the [checkpoint form](templates/merge-check.md). Identify the scope and link the active plan if one exists. The checkpoint may be an identifiable section of an existing evaluation.

## Parity-Strict Mode

Use this mode when behavioral parity, no drift or merge safety is requested or clearly implied. In exploratory planning without a judgment, plan the proof and keep parity provisional.

- [Freeze both sides](references/method.md#40-freeze-the-comparison-and-review-allowance), including the actual candidate. A complete immutable uncommitted bundle is allowed.
- Apply the [strict baseline audit](references/method.md#47-strict-baseline-audit-gate-required-for-parity-claims) to the full affected flow. Report the observed comparison, compliance with current requirements and the requested decision separately.
- Require recorded strict comparison evidence before claiming preservation, no drift or merge safety. `Preserved` requires equivalence, including effects and failures. Any unaudited relevant path makes overall parity `Unknown` or `Provisional`. Still identify confirmed regressions and required repairs. Withhold unqualified completion or merge safety if required coverage or independence is missing or a material objection remains unresolved.
- Report drift immediately. Explicitly retract and correct any contradicted preservation or safety claim.
