# Delivery Runner

## Contents

- [Purpose](#purpose)
- [Ownership](#ownership)
- [When To Use](#when-to-use)
- [Core Rule](#core-rule)
- [Required Inputs](#required-inputs)
- [Run Artifact](#run-artifact)
- [Default Invocation Order](#default-invocation-order)
- [Invocation Rules](#invocation-rules)
- [Default Closing Sequence](#default-closing-sequence)
- [Optional Harness Improvement](#optional-harness-improvement)
- [Prompt Frame](#prompt-frame)
- [Role Prompts](#role-prompts)
- [Invocation Examples](#invocation-examples)
- [Continuation Rule](#continuation-rule)

## Purpose
- Define how a human or harness starts and continues one execution run using prompts.
- Keep execution startup and continuation consistent without requiring repo-local automation scripts.

## Ownership
- This document owns delivery invocation.
- [Workflow Governance](../policies/workflow-governance.md) owns shared selection, transitions, authority and resources.
- Use it when you need the operator-facing entry pattern for one approved feature run.
- It does not own the overall sequence model.
- It does not own the Orchestrator role contract itself.
- In a consuming repo, use `docs/agents/flows/delivery.md` for the sequence model.
- In a consuming repo, use `docs/agents/roles/orchestrator.md` for common control and `docs/policies/harness/execution-loop-governance.md#delivery-control-contract` for delivery control inputs, decisions and required outputs.
- In a consuming repo, use `docs/policies/harness/execution-profiles.md` for profile and lane routing rules.
- In a consuming repo, use `docs/policies/harness/execution-loop-governance.md` for run-unit boundaries, active-feature concurrency, return timing, and post-run review.

## When To Use
- A feature document has already been approved.
- You want to begin or continue the execution loop from that approved boundary.
- You want reusable invocation prompts that work even when no local script or special runtime wrapper exists.

## Core Rule
- Start execution from the approved feature and parent PRD, not from the original request.
- Treat this document as the operator-facing execution entry guide.
- Do not generate ad hoc startup flows per run unless the project explicitly needs them.
- Apply the execution-loop governance policy instead of redefining lifecycle, return, or review timing in invocation guidance.

## Required Inputs
- one approved feature document
- its parent PRD
- execution profile and surface lanes when already declared
- relevant golden sources
- relevant project policies and contracts
- current implementation context
- actual hard limits with source, units, scope and observability; planning checkpoints, observed usage, commitments and closeout needs when relevant

## Run Artifact
- Record one active run document under `docs/plans/run/`.
- Use one run identifier such as `run-YYYYMMDD-01` for each active execution pass.
- If the same run loops or is corrected materially, record attempts inside the run document rather than implying one uninterrupted straight-line pass.
- Put that run identifier into:
  - the run document
  - the dedicated active spec document, when used
  - evaluator reports
  - fix logs
  - heuristic backlog entries
- For a designated `docs-content` writing contract, use its stable ID and file or section locator in `Active Spec`. Keep any needed reverse link with the feature's existing harness trace under the [writing-contract rule](../policies/execution-loop-governance.md#docs-content-writing-contract).

## Default Invocation Order
Apply this order to the evaluators selected by the Orchestrator under the [default evaluator matrix](../policies/execution-profiles.md#default-evaluator-matrix).

1. Orchestrator
2. Spec Agent
3. Builder
4. Contract Evaluator
5. Design Evaluator
6. Functional Evaluator
7. UX Heuristic Evaluator
8. Fix Agent when the route calls for an in-loop fix
9. Re-run the needed evaluators

For `docs-content`, apply the [writing-contract route](../policies/execution-loop-governance.md#docs-content-writing-contract): omit a separate Spec Agent pass only when the Orchestrator has designated a sufficient contract. Use that contract's ID and locator in the `Active spec` prompt field and all downstream reports.

## Invocation Rules
- Fresh execution should start with `Orchestrator`, not directly with `Builder`, evaluators, or `Fix Agent`.
- Invoke one role at a time. The human owner may allow [independent surface lanes](../policies/execution-profiles.md#surface-lane-rules) to run in parallel.
- Always include:
  - run ID
  - active feature path
  - active PRD path
  - active spec ID and repository-relative file or section anchor once designated
  - execution profile
  - surface lane when relevant
- Keep the role prompt anchored to approved docs.
- Do not restate the original request as the primary source once the feature is approved.
- Evaluator outputs must record `Result` and `Evidence Coverage` separately, name unverified claims, and state whether each gap blocks acceptance under the owning feature, spec, or profile.
- Record reported `spec gap` and `planning gap` findings, their evidence, and the recommended post-run route in the run report. Retain established findings when a [technical block](../policies/execution-loop-governance.md#technical-block-exception) or [resource block](../policies/execution-loop-governance.md#resource-block-exception) prevents required continuation.
- Record the block reason, evidence coverage, and unmet acceptance separately. Preserve existing evaluator `Result` values and classify defects on their own evidence.
- After post-run human review sends work upward and that layer is corrected, start a new run from the corrected layer rather than continuing as if the earlier attempt remained valid. After a resource block, follow the same new-run model from a verified permissible unblock point: recheck feature/spec validity, link the blocked run, and carry cumulative task usage and commitments without resetting them.
- After the run exists, prefer continuing from the run document plus active spec and latest reports instead of re-invoking only from the feature path.
- Direct role invocation without `Orchestrator` is an exception path for tightly controlled continuation work, not the default operating pattern.
- Use optional skills or MCP tools when available and relevant; each role remains operable through its base contract when they are unavailable.
- Apply shared resource governance before dispatch or continuation. Reaching a planning checkpoint or worker return boundary calls for reassessment; preserve actual hard limits, usage and commitments. Record justified planning revisions without changing delivery approval or acceptance gates.

## Default Closing Sequence
- When all related runs for the active feature or PRD increment are complete, do not jump straight to acceptance.
- Confirm that required evaluator reports are present and that any partial or unavailable evidence is recorded with its acceptance impact.
- First summarize any reusable `design` or `interaction` evaluation candidates discovered during the run set.
- When Harness Improvement is configured, include supported common-harness promotion candidates in this same review, with their intended owners. Complete local stage recording independently of the promotion decision.
- Ask the human owner whether each candidate should be added or discarded.
- After that decision, report that the related runs are complete and ask for:
  - PRD or feature acceptance when relevant
  - run acceptance
  - final close or follow-up direction

## Optional Harness Improvement

When the capability is selected and its private binding is ready, perform
[ordinary stage work](harness-improvement.md#ordinary-stage-work) around every
actual role invocation, including controlled direct continuation, fixes and
evaluator reruns. Retrieve relevant improvement records before the role works; record
observed components and task outcomes during and after it. The performer
supplies evidence and the coordinator owns the write. Reuse an existing
stage/attempt identity on resume or duplicate hook entry. Logical roles need
not be separate runtime agents.

This requires no extra improvement prompt from the user. If persistence is
unresolved, use session-only observations and report the gap. Keep audience-safe
references rather than duplicating private records in the run. An improvement
request or relevant problem may warrant the operation's bounded comparison;
ordinary completion does not. Export a common lesson only through its authorized
source-owner route. Capability absence requires no migration and the existing
closing sequence, design/interaction decisions and human acceptance remain.

## Prompt Frame
Use this base frame for every execution-role prompt in a consuming repo. For `Orchestrator` and initial `Spec Agent` prompts, set `Active spec` to `none yet` when no contract has been designated. For `docs-content`, use the writing contract’s real ID and repository-relative file or section anchor once designated; do not create a spec file just to fill a prompt.

```text
Run ID:
- run-YYYYMMDD-##

Active feature:
- docs/plans/feature/feat-####-slug.md

Parent PRD:
- docs/plans/prd/prd-####-slug.md

Active spec:
- <active-spec-ID> — <repo-relative path or path#section>

Execution profile:
- profile-name

Surface lane:
- lane-name or none

Resources:
- actual hard limits: source, units, scope, observability and enforcement, or none known
- planning checkpoints/allocations and rationale; observed usage and commitments
- closeout reserve, remaining capacity, and justified revisions

Stage evidence (when the optional improvement hook applies):
- return authorized observations about inputs received and used, results and gaps to the coordinator for the stage record

Task:
- perform only this role
- do not redefine scope
- classify actual defects as implementation bug, spec gap, or planning gap
- handle technical and resource blocks under docs/policies/harness/execution-loop-governance.md; a block alone does not establish a defect
```

## Role Prompts

Combine the [prompt frame](#prompt-frame) with the chosen role below. Fill
shared fields once. Keep the frame's limits and any applicable evidence request.

### Orchestrator
```text
Run the execution loop for the approved feature below.

Role contract:
- docs/agents/roles/orchestrator.md
- docs/policies/harness/workflow-governance.md

Selected flow and control contract:
- docs/agents/flows/delivery.md
- docs/policies/harness/execution-loop-governance.md#delivery-control-contract

Run ID:
- run-YYYYMMDD-##

Active feature:
- docs/plans/feature/feat-####-slug.md

Parent PRD:
- docs/plans/prd/prd-####-slug.md

Task:
1. Confirm feature type.
2. Confirm execution profile.
3. Confirm surface lanes and lane order when relevant.
4. Confirm the evaluator set.
5. Confirm the next role to run.
6. Classify any established defect as implementation bug, spec gap, or planning gap. Handle technical and resource blocks under the execution governance contract without inventing a defect.
7. Apply delivery control outputs, retry escalation, evidence gates and post-run return rules.
8. Check actual resource limits and closeout capacity; reassess planning checkpoints under shared governance.
9. Do not redefine scope.
```

### Spec Agent
```text
Read and execute as Spec Agent.

Role contract:
- docs/agents/roles/spec-agent.md

Run ID:
- run-YYYYMMDD-##

Inputs:
- docs/plans/feature/feat-####-slug.md
- docs/plans/prd/prd-####-slug.md
- relevant golden sources
- relevant implementation files
- relevant policy docs
- relevant execution profile docs

Task:
Write the executable spec for this approved feature.
Define execution profile, surface lanes, contract surfaces, and evaluator focus when relevant.
Do not expand scope.
Write to:
- docs/plans/spec/spec-####-slug.md
```

### Builder
Before dispatch, tell the Builder how the [foundation prerequisite](../policies/prd-feature-management.md#feature-approval-rule-extension)
applies. A product build should wait for the required foundation features to
pass when the dependency affects data shape, ownership or acceptance logic.

```text
Read and execute as Builder.

Role contract:
- docs/agents/roles/builder.md

Run ID:
- run-YYYYMMDD-##

Inputs:
- docs/plans/feature/feat-####-slug.md
- <active-spec-ID> — <repo-relative path or path#section>
- Execution profile: profile-name
- Surface lane: lane-name or none

Task:
Implement exactly the active spec.
Do not broaden scope.
Stay inside the assigned surface lane when one is declared.
Report changed files and blocker classification if needed.
```

### Contract Evaluator
```text
Read and execute as Contract Evaluator.

Role contract:
- docs/agents/roles/contract-evaluator.md

Run ID:
- run-YYYYMMDD-##

Inputs:
- docs/plans/feature/feat-####-slug.md
- <active-spec-ID> — <repo-relative path or path#section>
- Execution profile: profile-name
- Surface lane: lane-name or none
- relevant schemas, payloads, generated artifacts, fixtures, commands, route contracts, config, or policy docs
- current implementation

Task:
Evaluate only the approved contract surfaces.
Classify actual defects as implementation bug, spec gap, or planning gap.
Handle technical and resource blocks under docs/policies/harness/execution-loop-governance.md; a block alone does not establish a defect.
Write findings to:
- docs/plans/evaluation/eval-####-contract-slug.md
```

### Design Evaluator
```text
Read and execute as Design Evaluator.

Role contract:
- docs/agents/roles/design-evaluator.md

Run ID:
- run-YYYYMMDD-##

Inputs:
- docs/plans/feature/feat-####-slug.md
- <active-spec-ID> — <repo-relative path or path#section>
- relevant golden sources
- relevant design policies
- active execution profile and surface lane when relevant
- current implementation

Task:
Evaluate only the approved visual scope.
Write findings to:
- docs/plans/evaluation/eval-####-design-slug.md
```

### Functional Evaluator
```text
Read and execute as Functional Evaluator.

Role contract:
- docs/agents/roles/functional-evaluator.md

Run ID:
- run-YYYYMMDD-##

Inputs:
- docs/plans/feature/feat-####-slug.md
- <active-spec-ID> — <repo-relative path or path#section>
- relevant architecture and contract docs
- active execution profile and surface lane when relevant
- current implementation

Task:
Check runtime behavior, state handling, workflows, and regression surfaces.
Write findings to:
- docs/plans/evaluation/eval-####-functional-slug.md
```

### UX Heuristic Evaluator
```text
Read and execute as UX Heuristic Evaluator.

Role contract:
- docs/agents/roles/ux-heuristic-evaluator.md

Run ID:
- run-YYYYMMDD-##

Inputs:
- docs/plans/feature/feat-####-slug.md
- <active-spec-ID> — <repo-relative path or path#section>
- Execution profile: profile-name
- Surface lane: lane-name or none
- current implementation

Task:
Check clarity and friction within the approved scope.
Record non-blocking suggestions separately from blocking failures.
Write to:
- docs/plans/evaluation/eval-####-ux-slug.md
- docs/plans/heuristic/heur-####-slug.md when suggestions should accumulate
```

### Fix Agent
```text
Read and execute as Fix Agent.

Role contract:
- docs/agents/roles/fix-agent.md

Run ID:
- run-YYYYMMDD-##

Inputs:
- docs/plans/feature/feat-####-slug.md
- <active-spec-ID> — <repo-relative path or path#section>
- Execution profile: profile-name
- Surface lane: lane-name or none
- relevant evaluator reports
- current implementation

Task:
Fix only reported defects.
Do not absorb new scope.
Write fix notes to:
- docs/plans/fix/fix-####-slug.md
```

## Invocation Examples
- Use short operator examples that point at the approved artifact directly.
- Prefer the feature document as the primary run target.
- Treat these examples as run-start or run-continuation triggers, not as replacements for the underlying role prompts.
- After the run starts, continue from the active feature, active spec, and latest execution artifacts.
- Common forms:
  - `run docs/plans/feature/feat-####-slug.md`
  - `continue docs/plans/feature/feat-####-slug.md`
  - `run docs/plans/feature/feat-####-slug.md as product loop`
  - `continue docs/plans/feature/feat-####-slug.md from fix`

### Fresh Run
```text
run docs/plans/feature/feat-0001-example-feature.md

Run ID:
- run-YYYYMMDD-01

Active feature:
- docs/plans/feature/feat-0001-example-feature.md

Parent PRD:
- docs/plans/prd/prd-0001-example-increment.md

Task:
- start the execution loop from the approved feature
- run only the Orchestrator role first
- confirm execution profile and surface lanes
- confirm the evaluator set
- do not redefine scope
```

### Continue Existing Run
Use this while the current run remains active. After a technical-only local
unblock, it may also retry as a new attempt in the same run under the
[execution return model](../policies/execution-loop-governance.md#execution-return-model)
after the required human routing decision if the approved feature and active
execution contract remain valid. Follow the
[resource resumption rule](../policies/execution-loop-governance.md#resource-block-exception)
for a resource-blocked run, which requires a new linked run.

```text
continue docs/plans/feature/feat-0001-example-feature.md from fix

Run ID:
- run-YYYYMMDD-01

Active feature:
- docs/plans/feature/feat-0001-example-feature.md

Parent PRD:
- docs/plans/prd/prd-0001-example-increment.md

Active spec:
- docs/plans/spec/spec-0001-example-feature.md

Latest reports:
- docs/plans/evaluation/eval-0001-contract-example-feature.md
- docs/plans/evaluation/eval-0001-design-example-feature.md
- docs/plans/evaluation/eval-0001-functional-example-feature.md

Task:
- confirm this run can continue under its actual resource limits
- for a technical-only block, confirm local unblock under the required human routing decision and that the approved feature and active execution contract remain valid; record the retry as a new attempt
- continue the same run as Fix Agent only while active or after that governed technical-only unblock; a resource-blocked run requires a new linked run
- fix only reported defects
- keep the same approved feature boundary
- keep the same execution profile and surface lane unless the Orchestrator changes routing
```

### Continue From Run Record
```text
continue docs/plans/run/run-YYYYMMDD-01-example-feature.md

Run ID:
- run-YYYYMMDD-01

Task:
- inspect the current run state and any actual resource block before choosing work
- resume an active run from its record and latest linked spec/evaluator/fix artifacts
- for a resource-blocked run, reuse its valid block report and human routing decision; report and resolve missing routing before resumption
- for resource resumption, after the required decision and verified permissible capacity/authority, recheck feature/spec validity and start a new linked run
- in that new run, carry cumulative task usage and pending commitments; do not reset them
- run Orchestrator first for resource resumption or if the next role is not already explicit
```

## Continuation Rule
- Continue the loop from the latest approved feature, active spec, and latest evaluator or fix artifacts.
- A resource-blocked run requires the governed report, human routing decision and verified permissible capacity/authority before a new linked run starts; preserve cumulative task usage and commitments and recheck feature/spec validity. An agent planning checkpoint never creates this block, and a scoped cap permits unrelated feasible work.
- Do not restart from the raw request unless the work has been explicitly returned to planning.
