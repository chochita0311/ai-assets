# Docs Content Profile

## Purpose
- Guide documentation, content, policy, guide, and information-architecture work.
- Keep document ownership, source fidelity, and navigation checks explicit.

## Default Role Sequence
1. Orchestrator
2. Spec Agent when the active spec or compact writing contract still needs preparation
3. Builder or document updater
4. Contract Evaluator when durable policy, ownership, or source-of-truth rules change
5. Functional Evaluator when selected by the [default evaluator matrix](../policies/execution-profiles.md#default-evaluator-matrix)
6. Fix Agent when confirmed defects remain

## Required Inputs
- approved feature and parent PRD
- current docs map, entrance docs, policy docs, and relevant source documents
- active spec or designated compact writing contract before build or evaluation, following [Docs-Content Writing Contract](../policies/execution-loop-governance.md#docs-content-writing-contract)

## Required Evidence
- source preservation evidence
- ownership and navigation evidence
- link or rendered-output evidence when docs are generated or published
- duplication and stale-reference check for nearby docs

## Default Evaluators
- `contract` when durable rules, ownership, or source-of-truth routing changes
- `functional` when required checks cover generated docs, links, commands, rendered output or published output

## Split Triggers
- The work mixes durable policy changes with active planning artifacts.
- A docs-tree ownership change is larger than one approved feature.
- Content rewriting starts to change product or technical meaning instead of preserving source intent.
