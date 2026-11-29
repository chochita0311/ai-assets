---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-pr-review-live-validation",
  "revision": 11,
  "audience": "public",
  "subjects": [{"kind": "skill", "key": "skills/gh-review-pr", "source_revision": null, "content_sha256": "04d4691b0ee292a8972f738cf46c28849d06e41463a61576e250d995c9549764"}],
  "work": {"basis": "planned-work", "state": "open", "readiness": "not-assessed"},
  "knowledge": {"state": "not-assessed"},
  "evidence": {"kinds": ["generalized-private-observation", "public-execution"], "maturity": "observed-stage-execution", "execution": "run", "coverage": "partial"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "not-proposed"},
  "relations": {"related": ["ir-pr-review-semantic-corpus"], "supersedes": []}
}
---

# PR review controlled live validation

## Context And Applicability

Validate schema-v2 gh-review-pr publication, receipt accessibility, same-snapshot behavior and reply races on github.com and the current corporate GHES. These are controlled live checks whose individual writes retain explicit per-turn authorization.

## Evidence And Evaluation

The October 31 assessment performed no live review publication or reply. Its
uncommitted package fingerprint is preserved in the [semantic record](pr-review-semantic-corpus.md#source-identity-and-completed-corrections).
The earlier November 28 duplicate controls used the uncommitted package
`7632a0ae1517d48aeb1aedc9428984e0f74b3a990fa8790fa4412c411096dff9`.
The November 28 submission read-back checks used package
`bd4a6d75274131a163c3193690e31b75fbacec7ac25cad5cc96dd85778912ed7`.
The November 29 frozen-diff and overlapping-reply checks used package
`c510d7a56b09ae873c87de806473b2215f2bbe25e5060608b531c828c5885a46`.
The pending-review and comment-location checks used
`27b17d7ea6bacca299d216566f1a7334ddd2595616965bdb97bea36212e256e7`.
The subsequent input and finding-ownership checks used
`bd5e43cef42ee596289a56f106887e671d5fc62108f6c12d776afd1989ca2a03`.
The current subject clarifies how a reader checks a comment's location,
when skill ownership must be proved, and how recovery applies to resuming a
pending review. The helper and its tests are identical across these last
two packages.
The exact package bytes in the historical enterprise runs were unavailable.

### Ordinary enterprise use recovered from execution history

- An August 24 request to assess existing feedback, compare it with a
  subagent's review and report the result produced an unrequested summary-only
  review. The user objected. A later request to
  edit that review's body applied only to the later operation. In a November
  compound request, the authorized description was updated and the ordinary
  code review was returned as a draft.
- Four distinct enterprise PRs and frozen base/head pairs had a verified
  `COMMENT` submission on November 2, 6, 7 and 13. Inline counts were one,
  zero, zero and one, respectively. The November 2 run linked the user's
  publication request to the delegated writer and its read-back. The
  November 7 run stopped before writing while read-only preflight returned
  HTTP 503, then published following a retry request and fresh preflight.
- An earlier anchor verification failure occurred **after pending creation**.
  The owned pending review was cleaned up before submission. Later runs
  showed successful submission, an explicitly requested wording amendment
  and a reply to an owned finding. The reply evidence did not establish an
  advancing head or a preparation-time race.

These observations establish ordinary use on one provider, including a
historical authority failure. Counts are unique submissions in the selected
sample. Drafts, failed preflights, retries and re-read receipts for the same
review are not additional publications.

### Local duplicate and reply-count checks

The [transaction tests](../../../skills/gh-review-pr/scripts/test_gh_review_transaction.py)
exercise an exact rerun and changed proposals for an already submitted pair.
With zero submitted threads and one proposed, and with one submitted and zero
proposed, validation reported the two counts separately. Publication returned
`noop-existing-snapshot` with the existing review ID and inline count. Both
changed proposals made zero POST, PATCH and DELETE calls.

A separate regression reproduced one submitted thread plus a verified reply
carrying its parent's review ID. The old validation and no-op publication
receipts both reported two inline threads. After the correction both counted
one top-level comment and the rerun added no mutation. All 65 transaction
tests passed on Python 3.9 and 3.14. The [semantic record](pr-review-semantic-corpus.md#same-snapshot-draft-exercise)
owns the local exercise of preparing the corrected draft.

### Reply arriving before submission read-back

The simulated review was submitted once. When a reply to its verified root
appeared before the final read-back, the earlier verifier reported failure.
It also failed to reconcile an already applied submission whose response
was lost. In the same two cases the final helper returned `published` and
`published-reconciled`, respectively. Each reported one root thread. Each
made exactly two POSTs, one to create the pending review and one to submit
it, with no second submission or cleanup.

After submission the helper accepts a reply only when it can link the reply
to a returned root of the same review. The tests cover an unexpected root,
an unknown or malformed parent, a foreign review and a reused root ID. A
pending review with an extra reply still failed verification and its
ownership check prohibited cleanup. All 67 transaction tests passed on
Python 3.9.6 and 3.14.6. GitHub documents the parent field
`in_reply_to_id` on the [review-comments endpoint](https://docs.github.com/en/rest/pulls/reviews#list-comments-for-a-pull-request-review).
The local tests establish behavior for those returned rows. They do not
establish whether either target host returns such a reply in this interval.

### Frozen diff and overlapping reply checks

On November 29, the same simulated provider inputs were replayed against the
intake package `a157feba2ee9ca230a741516f7d748bc978919cb565416da7769f69124ec85ea`
and the revised package. In both versions the provider submitted one review.
When the base advanced immediately afterward, the intake helper checked a
legacy comment position against the newer diff and reported failure. The
revised helper verified the position from the PR patch captured before
submission. It returned `published` on the normal response and
`published-reconciled` when the response was lost. Neither case retried the
submission. Modern line/side and unchanged-pair legacy controls also passed.

A target patch missing its final context line or an entire changed line had
previously reached submission. Both inputs now stop before any write. Moving
either SHA while the PR file list was read previously caused a pending review
to be created and then deleted. Both now stop before creation. A resumed
legacy pending review used the captured positions through submission.

A further case returned a different patch while the base moved away and
back between the two SHA reads. Matching SHAs alone missed the substitution.
The revised helper stopped before creating a review in both forms of the
check. One used the patch fingerprint retained from review time. The other
used the repository comparison of the two full commit SHAs. A retained match
also allowed a target absent from the comparison to proceed. The current
[publishing protocol](../../../skills/gh-review-pr/references/github-publishing.md#validate-and-submit)
owns the evidence format and recovery conditions.

Two overlapping identical requests to reply to one finding previously posted
twice. With the revised helper and a shared local lock, the competing request
stopped before a provider read. The first posted one reply and a later retry
returned `noop-existing-reply`. A separate-process check exercised exclusion
and release for both locks on macOS. All 77 review transaction tests passed
on Python 3.9.6 and 3.14.6. The [coordination protocol](../../../skills/gh-review-pr/references/github-publishing.md#publication-concurrency)
defines the shared caller boundary. Live hosts and Windows remain untested
for these cases.

### Pending recovery and submitted comment locations

On the simulated provider, advancing the head during verification of an
existing pending review previously left that review blocking the next plan.
On the revised helper, read-only validation reports the pending review ID.
Publication cleans up the exact, exclusively owned draft on the same failure.
A different author, edited Markdown, or relocated marker leaves the draft in
place. If the provider becomes unavailable, the error retains the review ID,
provider cause and audit instruction. A genuine schema-v1 review rendered
from commit `ed4784c` was recognized on rerun and remained eligible for a
wording amendment and a reply in the supported submitted state.
On the package used for these pending-review and comment-location checks,
`27b17d7…`, all 90 helper tests passed on Python 3.9.6 and 3.14.6.

When a submitted comment's current line moved or became unavailable, the
original verifier failed even with the planned head and original line intact.
The revised verifier used the original location in both normal read-back and
lost-response reconciliation, with one submission and no replacement. Missing
or contradictory proof still failed. A base change visible to the last
pre-submit read stopped publication. A base change after that read could
still yield a successful receipt for the reviewed pair. These local controls
define the observable boundary of the [submission protocol](../../../skills/gh-review-pr/references/github-publishing.md#validate-and-submit).

### Local input errors and finding ownership

Non-UTF-8 requests and deeply nested JSON previously produced a Python
exception in `validate`, `publish`, `amend` and `reply`. All four now return
`invalid-plan` before provider access. Unreadable file errors omit the local
filename, and invalid CLI options and values return usage information without
echoing the supplied value. A JSON escape for an unpaired surrogate was
rejected at input. Valid escaped Korean and supplementary characters were
preserved.

With no pending review selected, a marked duplicate lacking its parent
review ID previously passed preflight. The helper now stops before creating a
review. An authenticated reply carrying a finding marker and a top-level
comment quoting the marker before its final paragraph previously qualified
as maintenance targets in local fixtures. The revised helper refuses both
amendments and replies to either target before a write. The
[audit output](../../../skills/gh-review-pr/references/github-publishing.md#read-only-audit)
also distinguishes candidate IDs from verified authorship. A plain pending
draft and one with duplicate markers appeared in the same candidate list.

The local helper published a finding with a one-character Korean title and
accepted a wording amendment with another one-character title. A finding
could also be titled `Scope` when that word appeared
as a label in the generated receipt. A repetition in the reviewer's own
summary was rejected. A malformed port in a PR URL returned a structured
CLI error. All 95 helper tests passed on Python 3.9.6 and 3.14.6. Six Korean
and English Markdown receipts matched the renderer, and the plan, amendment
and reply examples passed their respective input loaders.

Record coverage is **partial** for the disclosed historical and local
execution. The controlled live protocol below remains **not run** and its
result **not assessed**. A provider read-back does not establish visual or
assistive-technology accessibility. The [semantic record](pr-review-semantic-corpus.md#observed-resources-and-forward-tasks)
retains the October review-publication lock test and delegated drafts. The
[overlapping-reply checks](#frozen-diff-and-overlapping-reply-checks) above
cover the separate lock for replies to the same finding.

## Work And Acceptance

### Eligibility And Authority

Only when the user explicitly authorizes each relevant write in that turn, complete the controlled live checks below. Resolve each host and safe review target; preparation, a prior turn’s authorization or this record do not authorize a new write.

Readiness and task-specific budget must be established at selection. No active
task/run/performer is assigned by this record.

### Required Checks

- Only when the user explicitly authorizes each relevant write in that turn, complete controlled schema-v2 live checks on github.com and the current corporate GHES.
  - Publish one safe test review on each host and inspect the two-column receipt, conditional warning with one bullet per gap, blank-line hierarchy, linearized plain-text reading order, restrained `✅` semantics, and always-expanded evidence visually and with assistive-technology-oriented inspection.
  - Verify that an explicit publish request creates exactly one review and that an exact same-snapshot rerun returns `noop-existing-snapshot`.
  - Verify that a newly confirmed finding or summary-count change on an already reviewed same snapshot returns a corrected draft without writing or bypassing the snapshot guard.
    On the same submitted pair, also verify this outcome for a material summary correction that keeps the findings and counts unchanged. Record the supported findings and the genuinely new threads separately.
  - If a reply appears between submission and read-back during an authorized check, record its parent and review IDs, the verified root count and the result. Leave that timing unobserved on hosts where it does not occur.
  - If a host returns legacy comment positions, compare final read-back with the PR diff captured for that submission and record any base advance in the interval.
  - Forward-test `reply` after the PR head advances; the result must distinguish the original review head from the current head and stop on a preparation-time race.
- Exercise the [publication coordination boundary](../../../skills/gh-review-pr/references/github-publishing.md#publication-concurrency) with controlled overlapping callers sharing the supported local lock. Verify one submitted review, a competing safe stop, and a later same-snapshot no-op. For authorized overlapping replies on one finding, verify one reply, a competing safe stop and a later identical-reply no-op. Test Windows and other relevant lock-capable filesystems separately.
- For writers outside that shared user/home/filesystem boundary, establish caller-side coordination or keep the review in draft. No cross-host lock is supplied. Separately verify an explicitly publication-authorized full-task delegation while retaining reserved decisions and the original current-request authority.

### Completion

Completion requires observed results on both hosts for the publication/receipt checks, exact-snapshot no-op, corrected-draft-without-write and advanced-head reply/race branches above, plus the selected coordination/platform and delegated-publication controls. Retain untested host, accessibility or concurrency branches as gaps. Never infer live success from source/schema checks.

## Outcome And Reuse

Controlled live validation remains open. Historical receipts and local
duplicate controls can guide the next authorized trial. This retrospective
issued no live review or reply and grants no future publication authority.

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
- Revision 5, 2026-10-31: identified the revised source candidate, separated
  completed offline evidence from unrun live work, and retained local-writer,
  platform, cross-host and full-task publication controls. No live review or
  reply was executed or preauthorized; public-fitness review covers only the
  generalized source and pending checks.
- Revision 6, 2026-11-28: admitted generalized enterprise observations and the
  local duplicate and reply-count controls. Retained the historical authority
  failure and the host, accessibility, coordination, delegation and race checks.
  Extended the corrected-draft check to cover material summary corrections with
  unchanged findings and counts.
- Revision 7, 2026-11-28. Recorded normal and lost-response submission
  read-back with a concurrent reply, strict pending ownership and malformed
  rows. Both host checks remain open. The 67 tests used a simulated provider.
- Revision 8, 2026-11-29. Added paired local reproductions for legacy
  positions after a base advance, incomplete patch capture and overlapping
  replies. Kept live provider and cross-platform checks open.
- Revision 9, 2026-11-29. Recorded the offline pending-resume, modern comment
  position, duplicate-evidence and historical compatibility checks. Live
  results for these conditions remain open.
- Revision 10, 2026-11-29. Recorded the local input, duplicate and
  finding-ownership controls. The controlled live protocol remains open.
- Revision 11, 2026-11-29. Recorded the offline helper and example checks,
  clarified the original audit request and pending-review recovery, and kept
  the limits on hosted rendering and publication.
