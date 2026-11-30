---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-skill-distribution-contract",
  "revision": 6,
  "audience": "public",
  "subjects": [{"kind": "skill", "key": "skills", "source_revision": null, "content_sha256": null}],
  "work": {"basis": "planned-work", "state": "open", "readiness": "not-assessed"},
  "knowledge": {"state": "not-assessed"},
  "evidence": {"kinds": [], "maturity": "none", "execution": "unknown", "coverage": "not-assessed"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "not-proposed"},
  "relations": {"related": [], "supersedes": []}
}
---

# Open questions for skill distribution and removal

## Context And Applicability

This record tracks the open design of a skill adoption, synchronization and
removal contract for installation automation. The [skill quality guide](../../../skills/SKILL-QUALITY.md#14-canonical-source-and-distribution-lifecycle)
owns the shared lifecycle rules. Target-specific installation procedures belong
with the [runtime adapters](../../../agents/adapters/). Their discovery paths
and metadata must remain distinguishable from the portable skill content.

For an existing single-package procedure, see the Codex adapter's
[standalone research skill installation](../../../agents/adapters/codex/README.md#standalone-research-skill).
It covers the complete `research-sadr` package when local discovery is requested
and installation is approved. The cross-runtime design below is still open.

## Evidence And Evaluation

No original task output or comparable execution is attached to this item.
Historical execution and the source revision/content fingerprint are unknown;
current package bytes cannot establish past use. Result, Coverage and change
effect are not assessed for the requested work. The record supplies a work
question, not a proven defect, success or reusable technique.

## Work And Acceptance

### Eligibility And Authority

Before automating skill installation, review the skill-specific distribution requirements. Resolve the source packages, intended Codex/Claude destinations, existing path ownership and authorized installation scope; this record itself authorizes no installation.

Readiness and task-specific budget must be established at selection. No active
task/run/performer is assigned by this record.

### Required Checks

- Define a skill-specific adoption, synchronization, and removal contract before automating installation. Cover canonical symlinks versus copied targets, Codex and Claude discovery paths, target-specific metadata, pre-existing paths, cache refresh, and safe unlink behavior.

### Completion

Close the contract-design work when the distribution owner specifies all listed choices and collision/removal behavior. An import/export contract for improvement records alone does not satisfy skill-package installation requirements. Any claimed actual installation or discovery behavior still needs its own evidence.

## Outcome And Reuse

Pending distribution design. Reuse the completed contract in later authorized skill adoption; do not infer safe synchronization, cache refresh or unlink behavior from this open record.

## History

- Revision 1, 2026-10-21: retained the existing unresolved work and available
  historical evidence in the common record; no execution or closure occurred.
- Revision 2, 2026-10-21: resolved the item into its specific question, evidence,
  eligibility, required checks and closure conditions. Preserved original task
  predicates and any frozen baseline; removed dependence on a separate work list.
- Public fitness: author reviewed the generalized text and metadata for private
  identifiers, dependencies and revealing relationships. This is disclosure
  review, not validation of the pending work. Source editing establishes no
  publication, consumer refresh or observed runtime activation.
- Revision 3, 2026-10-23: moved to component-owned skill evidence with the
  same record ID, task conditions and assessment states. Updated discovery and
  applicable links; no execution, closure or new empirical support was added.
- Revision 4, 2026-10-23: moved into the repository-level evidence layer,
  retaining the same subject ownership, record ID, conditions and assessment
  states. This location change adds no execution, closure or empirical support.
- Revision 5, 2026-11-30. Identified the owners of shared lifecycle rules
  and target-specific procedures. The design question remains open.
- Revision 6, 2026-11-30. Linked the existing Codex procedure and identified
  its package and runtime scope. The shared design remains open.
