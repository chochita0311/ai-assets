---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-pr-description-draft-snapshot",
  "revision": 1,
  "audience": "public",
  "subjects": [{"kind": "skill", "key": "skills/pr-descriptor", "source_revision": null, "content_sha256": "25f182f06568cd7595b3d02282ba030939165e2ea8d5cf5beb6d2c502d1f4867"}],
  "work": {"basis": "not-applicable", "state": "not-applicable", "readiness": "not-applicable"},
  "knowledge": {"state": "supported"},
  "evidence": {"kinds": ["static-observation", "illustrative-synthetic", "generalized-private-observation"], "maturity": "fresh-forward-test", "execution": "run", "coverage": "partial"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "not-proposed"},
  "relations": {"related": ["ir-pr-description-concurrency-validation"], "supersedes": []}
}
---

# PR descriptions for committed and proposed changes

## Context And Applicability

A passing check in the author's working directory can depend on a file that
the PR will never contain. Conversely, checking only the committed diff can
miss an error in a file explicitly selected for the next commit. This record
covers how a draft describes those inputs and the results they support.
The [evidence model](../../../skills/pr-descriptor/references/evidence-model.md#validation-acquisition)
owns the rule for selecting the tested tree and reporting a partial check.
The separate [publication record](publication-concurrency-validation.md)
owns evidence about overwriting an existing PR body.

## Evidence And Evaluation

Independent writers produced Korean PR descriptions for the same synthetic
SQL view change and an explicitly requested future draft. Each writer saw
the task, local files and its own skill revision. The table distinguishes
the supplied working-directory observation from checks run on the selected
inputs.

| Selected inputs | Observed result and treatment in the drafts |
| --- | --- |
| Committed change to a SQL view | The committed diff passed the whitespace check. A documented unit test failed on both base and head because an integer zero was returned where a string was expected. A control with the excluded local implementation change reproduced the reported working-directory pass. Both writers scoped the failure to the committed inputs. |
| Same change plus one untracked CSV explicitly selected for the next commit | CSV parsing succeeded and preserved three trailing spaces in the second line's label. The whitespace check including that file failed. The unit test still failed. Both writers identified the CSV as proposed and distinguished the two check results. |

The baseline writer used package
`23742e3fd08a8a8f0fdb410532fc5fce22ebcbe03024161ca11496d447043919` and
also queried the view in an in-memory SQLite database. The base returned the
label alone. The committed head and the proposed tree both returned the ID
and label for each of two records sharing a label. The other writer used the
revised package
`a466bf4a70c7bb764cb51a890f8c9e01067647320e012550d3d37abb2a127307`.
Neither writer established behavior on the target database or compatibility
with consuming applications. Each package fingerprint is SHA-256 over sorted
package-relative paths, a NUL, the file's hexadecimal SHA-256 and a newline
for each of eight files. The revision clarified which tree to check. Both
writers already identified the selected inputs and reported the check results
correctly. This comparison showed no improvement on those two decisions.

A further writer used the package identified in the metadata. It reproduced
the failing unit test on the base and both selected trees, the clean committed
whitespace check, and the whitespace failure on the proposed CSV despite
successful parsing. Its ordinary view-change description omitted `Migration`.
In a separate case, the request
added a proposed SQL script and transition plan to a view change. The
whitespace check passed on the committed change and across that full
selection. The draft included a
`Migration` section with the supplied order for adding the column, deploying writers,
backfilling existing rows, checking the remaining null count and then switching
readers. The proposed SQL placed the column addition and backfill next to each
other, so the writer recommended separating them to allow the writer deployment
in between. The draft marked the work as planned and the target database
execution and cutover as unverified.
The later package
`156f53561a9a33a3a161944db4d00926e07f4115d7cf6496c0cd05a29efe3960`
received a document and example review. Its clarification of when to include a
`Review Guide` was checked against a small change with one necessary path.
The final document check on
`2c364d95d3a7c69afc75e3e53f6a7330c17f16bf74240e487c593016164d048e`
also verified that a Korean summary keeps the existing limit of one to three
report-style clauses. The earlier draft outputs retain their original
package identities.

## Work And Acceptance

The bounded drafting checks are complete. This reference case assigns no
further trial. The synthetic repositories and original drafts were temporary.
This account preserves the test conditions and outcomes. Target database
execution, production rollout and a general accuracy comparison remain
unassessed.

## Outcome And Reuse

Use the committed tree for an existing PR and the explicitly selected tree for
a proposed change. A meaningful comparison needs the same sources, tests and
fixtures as that tree. Use the [project profiles](../../../skills/pr-descriptor/references/project-profiles.md#cross-profile-risk-triggers)
to decide whether a transition needs its own section. Revisit these cases if
the snapshot or section-selection rules change. Public-fitness review retained
the synthetic distinctions and omitted private repository and contributor details.

## History

- Revision 1, 2026-11-29. Recorded the matched snapshot checks and the separate
  staged-backfill draft, including the unchanged result in the comparison.
