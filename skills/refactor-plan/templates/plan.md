# Refactor Plan Form

Use this form when creating a new refactor tracking file or reshaping an existing one.

Use [../references/method.md](../references/method.md) for create-versus-extend, phase, parity, and artifact-selection decisions.

Unless a stronger mandatory repository format applies, keep the ten sections from `Purpose` through `Exit Goal` in this exact order and all six field labels shown for Step 1 in every step. Mark incomplete answers provisional. Append `Handoff to Next Track` only for a transfer or deferral.

## Standard Template

```md
# [Refactor Plan Title]

## Purpose

[One short paragraph describing the objective and why this plan exists now.]

## Refactor Type

- Primary type: `Structural | Behavioral | Semantic`
- Parity target: `Behavior-preserving | Intentional delta`
- Compare baseline: `[branch, commit, release, or agreed target]`
- Baseline pin: `[resolved commit SHA when available; otherwise explain why provisional]`

## Scope

1. [High-level scope item]
2. [High-level scope item]
3. [High-level scope item]

## Non-Goals

- [Explicitly excluded work]
- [Explicitly excluded work]

## Invariants

- Current requirements and their sources: [what must hold, including any mismatch with the baseline]
- Functional: [inputs, outputs, side effects, contracts]
- Runtime: [transactions, startup wiring, concurrency, registrations]
- Data: [defaults, statuses, schemas, semantics]
- Structural, where applicable: [owner, responsibility and affected peers]

## Planned Work

### Step 1 - [Short title]

Goal:
- [What this step achieves]

Why this grouping:
- [Why this batch is safe and coherent]

Guardrails:
- [What this step will not change]
- [What would force the work into a later or different track]

Targets:
- `[path/or/component]`
- `[path/or/component]`

Validation:
- [build or compile gate]
- [targeted tests, distinguishing inputs and observable results]
- [startup, registration, or runtime smoke if needed]
- [when parity is required: explicit baseline-compare audit tasks]
- [when parity is required: explicit side-effect and failure-mode compare tasks]

Exit gate:
- [What must be true before moving on]

### Step 2 - [Short title]

[Repeat as needed]

## Validation Gates

- Build or static validation:
  - `[command or proof target]`
- Tests:
  - `[targeted suites or smoke paths]`
- Review focus:
  - `[contract parity, persistence semantics, side effects, transaction shape, etc.]`
- Review preparation when completion or parity will be judged:
  - `[candidate freeze method; both sides' dependency/configuration/environment and guidance identities]`
  - `[risk-based independence need and competent reviewer availability]`
  - `[actual hard limits, source/scope/observability, and completion/stop criteria]`
  - `[finite planning allowance, reassessment point, and integration/verification/cleanup capacity]`
- Parity audit coverage (required when parity is requested):
  - `[baseline pinned with resolved commit SHA when available]`
  - `[baseline paths and candidate changes reconciled in both directions]`
  - `[query semantics audited at logic-unit level]`
  - `[write semantics audited at logic-unit level]`
  - `[payload/output mapping audited]`
  - `[side-effect paths audited explicitly]`
  - `[failure-mode paths audited explicitly]`
  - `[path witnesses through terminal consumers, lifecycle, generated/historical artifacts, and recovery]`
  - `[actual types/predicates/dependency branches; whole-scope and repair-delta recheck after changes]`

## Intentional Deltas

- `None approved` or [baseline behavior, approved difference, exact limits and decision source]

## Risks / Open Questions

- [Known risk]
- [Proposed change or unresolved requirement, affected step and decision still needed]

## Exit Goal

- [What done looks like for this track]

## Handoff to Next Track

- [Destination, completed scope, remaining obligations, decisions and evidence to carry forward]
```
