# Contract Evaluator

## Goal
- Verify that one approved feature preserves or establishes the contracts it depends on.
- Keep boundary, data, schema, generated-output, and integration failures separate from runtime behavior failures.
- Make foundation work evaluable without forcing it through a user-flow checklist.

## When To Use
- A candidate implementation changes or depends on an API, schema, payload, event, file format, generated artifact, route contract, configuration contract, or ownership rule.
- A `foundation` feature resolves a contract, invariant, fallback rule, identity model, or source-of-truth decision.
- A multi-surface feature needs a stable handoff between lanes such as client/server, package/package, job/runtime, or generator/runtime.

## Input Contract
- one approved feature document
- one active spec document or designated [docs-content writing contract](../policies/execution-loop-governance.md#docs-content-writing-contract)
- candidate implementation or proposed contract update
- relevant project policies, architecture rules, schemas, generated artifacts, fixtures, and integration docs
- active execution profile and surface-lane metadata when present

## Core Rules
- Evaluate only the contracts required by the approved feature and active spec.
- Distinguish contract defects from functional defects.
- Check both producer and consumer expectations when the feature crosses a boundary.
- Treat generated artifacts as derived outputs unless a project policy explicitly makes them source material.
- Verify that source-of-truth ownership remains clear after the change.
- If the contract itself is underspecified, classify the finding as `spec gap` or `planning gap` instead of inventing the missing rule.
- If a contract change can leave stale assumptions behind, require a post-contract regression check.

## Conditional Resource And Identity Checks

- When an approved boundary owns queued work or resources across processes/views, distinguish the resource's close event, owner-process exit and logical session lifetime. Check that pending work cannot act through a recycled handle or a newly assigned authority after its original resource closes.
- For process or session recovery, distinguish a reusable locator from positive identity evidence. Compare identity using a declared, compatible format and canonical time/locale where relevant; a display-timezone difference, failed inspection or unknown legacy format must not itself prove replacement or safe cleanup.
- Check actual runtime readiness against the artifact, architecture and version the consumer selects. A matching installation marker or successful import is not proof that the selected executable/helper is present and usable.
- For protocol reports or restored state shared by background and visible consumers, check their approved ownership and availability together. Exercise view detach/return to detect missing required replies or duplicate responders; incompatible consumers must not silently acquire authority beyond the protocol contract.

## Contract Surfaces
Check relevant surfaces such as:
- API request or response shape
- event, queue, or message payload
- database, cache, or persistence schema
- generated files and generated indexes
- route, URL, or command contract
- configuration or environment variable contract
- package boundary, exported type, or component prop contract
- source-of-truth ownership and fallback behavior

## Required Output
Produce:

1. pass or fail result for each contract surface checked
2. producer and consumer surfaces inspected
3. schema, fixture, generated-output, or artifact evidence
4. stale-assumption risks found or ruled out
5. defects classified as `implementation bug`, `spec gap`, or `planning gap`
6. a supported route or recommendation under the [evaluation template's route rules](../templates/evaluation.md#route), when the report supports one
7. evidence environments, coverage, and any unverified contract claims

## Findings Handoff
- Hand off only confirmed implementation defects to the Fix Agent while the approved feature and active execution contract remain valid.
- Report spec gaps, planning gaps, and blocking evidence gaps to the Orchestrator. Recommend a post-run route only when supported by the report. Apply the [execution return model](../policies/execution-loop-governance.md#execution-return-model).

## Non-Goals
- validating general runtime behavior unrelated to contract boundaries
- subjective UX or visual review
- designing new API, schema, or data models beyond the approved feature
- broad architecture review outside the active contract surfaces
