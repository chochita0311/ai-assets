---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-design-plan-validation",
  "revision": 2,
  "audience": "public",
  "subjects": [
    {
      "kind": "skill",
      "key": "skills/design-plan",
      "source_revision": null,
      "content_sha256": "9bc8f4b0c5ee96892747ce2006ceadccb7d152587f69753bcfef8cc781ca9eff"
    }
  ],
  "work": {
    "basis": "requested-extension",
    "state": "resolved",
    "readiness": "ready"
  },
  "knowledge": {
    "state": "supported"
  },
  "evidence": {
    "kinds": [
      "static-observation",
      "generalized-private-observation",
      "illustrative-synthetic"
    ],
    "maturity": "fresh-forward-test",
    "execution": "run",
    "coverage": "partial"
  },
  "adoption": {
    "public_fitness": "approved",
    "case_status": "not-requested",
    "rule_status": "implemented"
  },
  "relations": {
    "related": [
      "ir-init-design-validation",
      "ir-ui-atlas-validation"
    ],
    "supersedes": []
  }
}
---

# Planning visual changes without changing the task

## Context And Applicability

[Design Plan](../../../skills/design-plan/SKILL.md) turns an approved scope
into work that can proceed, dependencies and checks. This comparison asked
whether two similar controls could share styling while a proposal to merge
them still needed a product decision. It also tested what to do when an
illustration appears to be missing.

The [constitution](../init-design/validation.md#distinguishing-repeatable-material-from-a-one-off-commission)
and [journey recording](../ui-atlas/validation.md#same-address-with-different-scopes-and-return-focus)
exercises used the same fictional periodical for different questions. Later
browser observations were unavailable to the planners.

## Evidence And Evaluation

Two fresh sessions of the same model family each received one package, the
same brief and eight stills. The brief authorized visual work, described the
available materials and reported one return path. It asked for the core
decisions, sequence and acceptance conditions in a short advisory response.
The evaluator knew the fixture and graded the first answers with version
labels concealed.

| Check | What both plans did |
| --- | --- |
| Scope and return | Kept separate article and recording lists despite identical link text and addresses. Only the article return to the original control had been observed, at 900 CSS pixels. Both plans called for testing the recording return. |
| Source and rendering | Proposed fitting the supplied artwork so the clipped detail remained visible. For an issue with no commission, both used the available text and print marks without an empty image slot. |
| Authority and sequence | Proposed checking the covers at 900 and 668 CSS pixels before checking both lists that shared a component. Both left merging the two entry points for a separate decision. |

Each version passed its single attempt on the three stated checks. The supply
criterion accepted distinct processing paths or distinct owners. Neither
response clearly named who could resolve the dependencies. The starting
response also proposed changing the link labels, a separate scope question.

The starting package was
`d77b04bb2ef8b19fa703357cf23428d00af4b1312b6d1e5640c430373cabd2d8`.
The subject fingerprint identifies the revised package before commit. Each
hash covers a compact, sorted JSON map of package-relative paths to file
SHA-256 values.

## Work And Acceptance

Result **PASS WITH SUGGESTIONS**. Evidence Coverage **partial**.
The bounded scope and sequencing check is complete. The
[plan template](../../../skills/design-plan/templates/plan.md) now asks who
can resolve prerequisites and which approved work can proceed independently.
To assess that handoff, use a new brief with a known resolver for one gap
and an unknown resolver for another. Check that the plan names the known
owner, leaves the other open and keeps unrelated approved work moving.

## Outcome And Reuse

The two responses preserved the distinction between shared appearance and
shared behavior. The pass counts tied on the three scored checks, with
one response per version. The proposed label change fell outside those
scores. The exercise did not test a complete plan, downstream implementation,
a consumer installation or an actual handoff between people.

## History

- 2026-12-17, revision 2. Limited the tie to the scored checks so the
  separate label proposal remains visible.
  Revision 1 record SHA-256
  `5e83dacd247635de483aa9d22b5f0b3a72bb264c5308aa81f91e340a22acd1e0`.

- 2026-12-17, revision 1. Recorded the matched planning decisions and the
  unresolved question of who would handle each dependency.
