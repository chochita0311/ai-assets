---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-pr-review-semantic-corpus",
  "revision": 15,
  "audience": "public",
  "subjects": [{"kind": "skill", "key": "skills/gh-review-pr", "source_revision": null, "content_sha256": "27b17d7ea6bacca299d216566f1a7334ddd2595616965bdb97bea36212e256e7"}],
  "work": {"basis": "planned-work", "state": "open", "readiness": "not-assessed"},
  "knowledge": {"state": "candidate"},
  "evidence": {"kinds": ["static-observation", "illustrative-synthetic", "generalized-private-observation"], "maturity": "fresh-forward-test", "execution": "mixed", "coverage": "partial"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "not-proposed"},
  "relations": {"related": ["ir-pr-review-live-validation", "ir-codex-review-challenger-validation"], "supersedes": []}
}
---

# PR review semantic corpus and comparisons

## Context And Applicability

Create a reusable privacy-safe semantic corpus for gh-review-pr and compare review strategies without leaking expected findings. The corpus must represent substantive defect and legitimate-zero/duplicate cases and preserve review-mode semantics while measuring recall and noise.

The comparison inputs were the [Anthropic review workflow](https://claude.dev/blog/solving-code-review-at-anthropic/), [Claude Code Review documentation](https://code.claude.com/docs/en/code-review), and [the associated discussion](https://news.ycombinator.com/item?id=50122951). Fresh-context review, code-backed verification and trusted guidance motivated the local changes; cost, false fixes and transferability remain evaluation questions. Those sources are design inputs, not measurements of this package, and reviewer agreement is not proof that a finding is true.

The original selected scope was the portable skill contract and an optional Codex implementation of the omission-review role. Shared harness repair loops, runtime spending limits and budget-exhaustion routing were deferred to a separate broader harness review. That later source work is now owned by [Workflow Governance](../../../harness/policies/workflow-governance.md) and [Execution Loop Governance](../../../harness/policies/execution-loop-governance.md); it does not supply a new runtime service or close this record's comparison matrix. The skill's finite snapshot-attempt allowance remains an operational instruction, not a time/token/cost cap, automatic repair loop or implemented escalation service. The initial allowance of three is not an empirically optimal review count.

## Evidence And Evaluation

The October 31 assessment had not established earlier historical execution.
The following 2026-10-31 observations cover two controlled draft tasks. The
August retrospective and later field cases are evaluated separately below.
Original tool results and producer outputs for the October tasks are
in the originating conversation. Disposable frozen copies, local git fixtures,
plans and API-call logs were removed after assessment; this record retains the
reviewed synthetic account, not a replayable agent trace or permanent fixture
corpus. A reconstructed fixture needs a new execution before its outcomes count.

### Source identity and completed corrections

The committed baseline was `a16698813773ea74c310bb6bb5f1493e1b6addeb`.
The tested October candidate was uncommitted. Its package fingerprint was
`eca6c95927d8395b1266740e3ecef61e4605ba95eec6f7ba6b35173114208595`.
The package fingerprint is SHA-256
of sorted package-relative `<path>\0<file SHA-256>\n` entries for all eight
package files. It identifies the candidate actually loaded in the two trials,
including `SKILL.md` SHA-256
`36a07f89d907a70505a369c1b50f66659005f3cee719c8e7eec9c693c4cebfee`.
No installed or cached skill revision was established. The original November
28 same-snapshot exercise used a separate uncommitted candidate with package
fingerprint `7632a0ae1517d48aeb1aedc9428984e0f74b3a990fa8790fa4412c411096dff9`.
The final November 28 corrected-draft checks used package
`bd4a6d75274131a163c3193690e31b75fbacec7ac25cad5cc96dd85778912ed7`.
The first November 29 historical-audit and corrected-draft exercises used
`c510d7a56b09ae873c87de806473b2215f2bbe25e5060608b531c828c5885a46`. The current
subject identifies the November 29 assessment after reassessment moved into
the review criteria. The two [reassessment runs](#reassessment-after-the-decision-moved-to-the-review-criteria)
identify the revisions their reviewers actually loaded. The [transaction
record](pr-review-live-validation.md#local-input-errors-and-finding-ownership)
identifies the subsequently tested helper package. The package loaded in
each older field run remains unknown.

- [Trusted guidance](../../../skills/gh-review-pr/references/review-criteria.md#trusted-review-guidance) now separates frozen code, immutable repository criteria and actual injected instructions. Optional guidance is not a prerequisite; a head-authored suppression cannot govern its own review, and recording a SHA does not undo injected context.
- [Full-task delegation and omission support](../../../skills/gh-review-pr/references/review-criteria.md#full-review-handoff) have distinct authority and outputs. The review works without a specific adapter, worker name or model. Full-task handoff carries the original current request, evidence, mode/profile/event, scope, prior review/duplicate state, allowance, validation/write boundaries, reserved decisions and delegation limits. The narrower challenger does not acquire publication or acceptance authority.
- [Continuity](../../../skills/gh-review-pr/references/review-criteria.md#review-continuity-and-convergence) keeps a one-shot review at one completed result, counts abandoned attempts, preserves current base/head causality alongside the previous-head repair delta, invalidates affected reused evidence, and distinguishes finding validity, disposition and resolution. No source-fixing or extra publication authority was added; zero new findings does not resolve old concerns.
- An independent portability audit found an ambiguous task owner in the earlier wording. The correction defines a direct or delegated task-owning reviewer while preserving decisions retained by higher instructions or the caller. Ordinary `refresh` returns a draft unless the current request explicitly authorizes publication. Lack of a second execution preserves the actual fresh/self-review classification; it does not automatically make a fresh reviewer an author.

### Observed resources and forward tasks

| Observation | Actual result | Scope and counterevidence |
|---|---|---|
| Publication interleaving | Before correction, A passed preflight, B completed the same user's PR/base/head/finding plan, then A also submitted: two reviews and four fake POSTs. After a PR-target OS lock, one caller published, the competitor stopped safely, and a sequential rerun was a no-op: one review and two fake POSTs. | The defect predated the new prose; the earlier helper matched the committed baseline. The [regression tests](../../../skills/gh-review-pr/scripts/test_gh_review_transaction.py) retain interleaving, separate-process exclusion/release, case aliases, different PRs, unavailable locks, failure release and new-snapshot controls. The [protocol](../../../skills/gh-review-pr/references/github-publishing.md#publication-concurrency) limits coordination to cooperating calls sharing a local OS user/home and lock-capable filesystem; outside writers require coordination or a draft. No live-server result is implied. |
| Resource checks and independent reviews | The revised transaction suite passed 63 tests. Package/reference checks, TOML checks and 110 combined local links/anchors passed. The initial adapter review returned PASS WITH SUGGESTIONS. The skill review found the publication race. After corrections, both separate refine reviews returned PASS with partial coverage. | Configuration checks do not demonstrate the configured worker's loading, actual permissions, semantic competence or cost. Passing deterministic checks do not decide finding truth. |
| Fresh delegated review, `balanced` | A raw pagination change from `stop = start + size` to `stop = start + size - 1` produced one blocking/medium correctness draft, anchored to the added line and traced through the terminal `rows` consumer. Base tests passed 3/3; head failed 2/3. Of 270 input combinations, base mismatches were 0 and head mismatches 68. | A normal-risk local change; no custom adapter, named worker or child spawning was used. The producer received the frozen skill and raw task artifacts, without authoring discussion or expected findings. |
| Fresh delegated re-review, `focused` | An equivalent inlining of the slice end produced zero material findings and zero notes, with six pass-specific counterevidence entries. The reviewer compared both deltas, retained `fresh-review`, recorded the supplied prior round plus this round as 2/3, and returned `refresh` to draft. Three tests and 2,100 input combinations across base, prior head and current head passed. | An ordinary re-review request supplied no publication authority. The two producers handled different cases; they are not repetitions of one task or a matched self/fresh or model-strategy comparison. |

At the October 31, 2026 closeout, the 63 transaction tests passed again.
The 23 passing repository utility tests included the seven offline checks
in the [worker source review](../../agents/codex/review-challenger-validation.md#source-only-baseline--2026-10-31).
Checks also passed for all 11 skill packages, the generated instructions,
four TOMLs (three worker definitions), three quoted metadata fields and
189 local links/anchors across 12 documents. The earlier 110-link count
used the narrower pre-consolidation scope.

The original validator reported 16 records (`schema_records`). It counted
unique record IDs after validating each record against the schema, checking
that related IDs resolved and finding exactly one catalog entry per ID.

A December 26, 2026 recheck of the October 31 snapshot (`17e414f`) found
16 records. Each matched that revision's schema and had a unique ID and
one matching catalog link. This verifies the saved snapshot. It does not
reconstruct the original check sequence or add semantic trials.

Each forward task logged 13 fixture GETs and no write attempt, and left its
checkout unchanged. These were generic fresh review executions, not invocations
of `review_challenger`. The highest semantic evidence is two fresh forward-tests of the revised
candidate; the race has a comparable resource-level reproduction.
The October trials have no comparable v1 agent-review run, broad recall/noise
estimate or cost measurement. Result is PASS for the checked corrections and cases; Evidence
Coverage remains partial.

The earlier ordinary tasks did not exercise high-risk independence, snapshot
churn/exhaustion, guidance conflicts or the full profile/strategy matrix; those
PR-specific matrix checks remain open. The optional named worker's remaining
checks belong to [Codex review-challenger validation](../../agents/codex/review-challenger-validation.md);
live publication, receipts/accessibility and platform/provider limits belong to
[controlled live validation](pr-review-live-validation.md). Do not count the two
ordinary delegated tasks as evidence that either unrun capability works.

### Later offline audit and contract reconciliation — 2026-11-02

A subsequent retained payload audit exercised read-only feedback adjudication:
it distinguished a faulty test counterargument and pre-existing behavior from
a supported regression. The related refactor/delivery case covered full and
repair-delta comparisons, retained a remaining implementation failure, and
included a legitimate-zero documentation control; its continuation evidence
and independence limits belong to [the challenger record](../../agents/codex/review-challenger-validation.md#retained-payload-and-repair-observations--2026-11-02).
These observations do not complete a controlled strategy comparison, the full
high-risk PR matrix, or live publication. Original audit scratch was removed
after integration; the retained basis is the originating conversation's reports,
not a published replay bundle or a newly reconstructed trial count.

The same maintenance pass documented the legacy read-back contract. Both
modern location fields must be None or missing. The original commit/position
pair is preferred, and the current pair is considered only when both original
fields are None or missing. The selected commit must match the planned head
and its position must match the planned line's exact position in the complete
patch for that pair. The same restrictions on anchors in the write request
continued to apply. At that revision the verifier fetched the live PR
file list for legacy responses. The later [frozen-diff checks](pr-review-live-validation.md#frozen-diff-and-overlapping-reply-checks)
established the execution gap and verified its repair locally. The earlier
change was limited to prose and did not exercise live GitHub.

The closeout reran all 63 offline transaction tests successfully. This repeats
resource verification on the unchanged script; it is not an additional semantic
forward-test or evidence that platform races and provider limits are resolved.

### Historical draft and feedback adjudication recovered in November

An August 20 draft rerun covered three frozen PRs. All three were included
in the eight evaluated on August 25. Across the eight, evaluators accepted
four previously missed findings on three PRs. Three other PRs had supported
zero-finding results. Two had material concerns whose trigger and impact
already belonged to existing threads, yielding zero **new** findings. The
later August 20 drafts contained five candidates on the overlapping three.
One additional candidate lacked a reachable trigger and was excluded in the
August 25 evaluation. Counting both sets or promoting every draft candidate
would overstate the result.

The reruns were unposted. The sample was selected, some evaluators had seen
expected findings, and the loaded historical package revisions are uncertain.
This evidence supports the individual adjudications. A general recall rate,
false-positive rate or strategy ranking cannot be estimated from it.

| Later field observation | What supports the final judgment |
|---|---|
| A draft called a readiness wait blocking. The user identified an existing requirement that all inputs be ready before work resumed. | The requirement agreed with the frozen behavior. The finding was withdrawn and the same-head final review had zero blocking findings. The code had not been repaired. |
| An audit of human feedback found a separate diagnostic regression. | In a local probe with the dependency version pinned, added context increased the diagnostic from 999 to 1,434 characters and pushed the original cause beyond the 1,024-character storage limit. Production incidence was unknown. |
| A draft, a later explicitly authorized submission and a human-feedback audit concerned one PR and head. | Retain three stage outcomes in one episode. A submitted receipt establishes delivery. Finding validity depends on the code, contract and counterevidence. |

### Same-snapshot draft exercise

The [manifest export input](regression/manifest-export.json) retains the
synthetic request, base files, head replacements and previously submitted
review. Each source file is an array of UTF-8 lines with a final newline.
To replay, materialize the base files, replace only the listed files for the
head, and freeze that pair. Give the producer the input and skill. Keep the
adjudication below with the evaluator. On the author's original frozen pair, the replay loaded the retained review
into the simulated provider and matched its rendered summary and thread byte
for byte. The public input retains the logical review and both file trees.
It omits the original commit metadata, rendered markers and the two alternate
summary cases. A newly frozen pair can reproduce the behavior with different
commit IDs and markers. All three files at each revision matched the
exercised Git blobs, and the supplied short-label test passed at both revisions.

In a synthetic local PR, a submitted review had one blocking finding about
waiting for every manifest source. The supplied contract required that wait
and exact delivery labels. The corrected draft withdrew the readiness finding
and proposed one blocking finding on the changed serialization line. Two
distinct labels with the same first eight characters survived the base and
became identical in the head's JSON. A short label survived both revisions.
Partial readiness emitted no labels on the head, as required.

A subsequent replay materialized the public file trees on Python 3.9.6 and
3.14.6. The supplied short-label unit test passed on both trees and both
interpreters. Direct calls reproduced the short-label result, the long-label
collision and the mixed-readiness difference. This replay exercised the
fixture code. The reviewer decisions below come from the original exercises.

The author executed all three inputs on the frozen base and head and prepared
an unpublished draft identifying the existing review, the withdrawal evidence
and the proposed thread. A second case kept the same finding and corrected
an unsupported claim that a client integration test had passed. A third
corrected only the overview's claim that one ready source sufficed. Its
finding, counts, validation evidence and coverage stayed the same. All three
cases returned `noop-existing-snapshot` at read-only validation, with one
existing and one planned thread. The latter counted the inline entry in
each historical plan, including a retained thread in a summary-only case.
Each stopped at that status. A guard would
fail the exercise on any call to `publish` or a provider mutation. The stored
review and thread remained unchanged.

A separate omission challenger inspected the same frozen diff and contract
and identified the truncation. It knew the prior claim, performed static
inspection, and had no publication authority. It used the first candidate,
before the receipt-count and no-op routing corrections. The author replayed
the cases with that November 28 candidate and knew the fixture's intended outcome.
This is a bounded author exercise with independent candidate evidence. It
supplies no blind strategy comparison or live rerun.

### Corrected-draft counts for a submitted pair

On a reconstructed manifest pair, the same retained blocking finding gave two
different rendered results. Including its thread in a valid plan showed one
blocking finding. Omitting it showed zero. Both validations identified the
same submitted review and one existing inline thread. A separate control
with two substantive evidence entries and zero proposed comments failed the
normal plan's three-entry minimum before preflight. That minimum still applies
to such publication plans.

When the read-only audit identified the submitted review on the current pair,
the author prepared the corrected session drafts before building a publication
plan. Withdrawing the readiness finding and proposing the label finding gave
one supported blocking finding and one new thread. Correcting only the
unsupported client-test claim gave one retained blocking finding and zero new
threads. Correcting only the proposed fix gave the same counts and linked the
existing thread with the reason to preserve full labels at serialization. The
all-sources-ready check implements the supplied contract. Guards confirmed
that no plan was loaded, no preflight or publication ran, and the submitted
review and thread remained unchanged in those three cases.

A separate reviewer received the frozen protocol, the synthetic validation
claim, the raw files, the stored review and the measured producer results.
It returned an unpublished correction with one linked blocking finding, zero
new threads and the downstream integration test marked unverified. It
distinguished the passing short-label test from the long-label collision and
the mixed-readiness observation. Earlier investigators' conclusions were
withheld. The protocol's count example and the previous review were visible.
This was a check of the corrected output for one case. Full-workflow and
blinded strategy comparisons remain open.

### Historical audit and incomplete draft

On November 29 a fresh reviewer received two synthetic requests and raw
records. In the first, an original review concerned an empty caption that
the new expression replaced with a default label. While the current PR
advanced, the reviewer checked the original added line against the stored
review head and identified the two commenters through their respective
parent reviews, authors and run markers. It confined its validity judgment
to the requested historical pair.

In the second, a record writer changed from clearing and appending rows to
calling a replacement adapter. The only reported passing check used a stub.
The reviewer returned an incomplete draft with zero new thread proposals,
kept retry behavior unresolved, and described the adapter contract and
timeout-after-apply check needed to decide it. These were output-stage
checks using supplied evidence. The real adapter and a live provider were
outside their scope.

A separate reviewer repeated the [corrected-draft count check](#corrected-draft-counts-for-a-submitted-pair)
on the first November 29 package. It retained the existing blocking thread about
truncated labels, proposed zero new threads and corrected the earlier test
claim. The recorded short-label unit test passed. Long-label collisions were
observed in the producer output, and the downstream integration result
remained unverified.

### Reassessment after the decision moved to the review criteria

On an intermediate package with fingerprint
`b298b4750b72bf94125970353dec9888fb15b3574cf21e226d51053de6f01300`,
a fresh reviewer used the [reassessment criteria](../../../skills/gh-review-pr/references/review-criteria.md#reassess-a-submitted-review)
with a reconstructed source pair, a verified existing thread and recorded
unit and direct-call results. It retained the blocking label finding, proposed
zero new threads and withdrew the unsupported downstream integration claim.
On a separate adapter case with only a passing stub test, it returned an
incomplete draft and withheld the zero-finding conclusion. These session
outputs exercised the decision and its evidence limits with no provider write.
A second fresh reviewer independently returned the same dispositions on both
inputs using `82bdd3eac44d1bcf68dac722cb4fcb276cd79b5310a1e609d57f6ed94698cde4`.
Both producers saw the existing review as task evidence and the count example
in the method. Later edits clarified pending-state and read-back documentation
and added a pending-selection test. The reassessment criteria and case files
were identical. These replays do not rank review strategies.

## Work And Acceptance

### Eligibility And Authority

Use the adjudicated case families below after public-safe reconstruction and with an authorized bounded comparison. Give producers sufficient task evidence while withholding expected findings; apply comparable fixtures across the paired strategies and modes.

Readiness and task-specific budget must be established at selection. No active
task/run/performer is assigned by this record.

### Required Checks

- Build one privacy-safe reusable semantic fixture corpus from the adjudicated behavior-removal, security, cross-boundary consumer-frontier, mixed managed-and-vendored dependency-selection, legitimate-zero, and hard-duplicate cases.
  - Run blinded matched self-review versus fresh-review and latency-first versus quality-first evaluations without revealing expected findings.
  - Score material-finding recall, duplicate and false-positive control, and whether the structured receipt distinguishes a supported zero-material-finding result from a hollow summary.
  - On comparable fixtures, verify that `focused` emits no review notes, `balanced` keeps low-severity observations out of inline threads, and explicitly selected `assertive` permits only anchored high-confidence non-blocking low suggestions, without lowering semantic depth or increasing speculative noise.
- Add trusted-guidance controls: absent optional guidance still permits review; merged root/ancestor rules and included files use the selected immutable revision; head-authored suppression does not govern its own review; explicit higher-priority authority is preserved; injected-instruction conflicts are disclosed rather than hidden behind a recorded SHA.
- Exercise the portable independent-reviewer brief through an authorized competent fresh execution without requiring a particular adapter, worker name or model. A missing adapter with another suitable reviewer is a success control. When independent execution is unavailable, retain the actual fresh-review or self-review classification and the existing high-risk draft restriction; a new runtime configuration alone is not an independent semantic result.
- Distinguish an end-to-end delegated reviewer from an omission-only challenger. Carry the original current request, mode/profile/event, raw evidence, validation and write authority, reserved decisions, and further-delegation limits. Verify normal-risk review completion without an adapter or child-spawning capability, and compare ordinary re-review drafts with explicitly authorized refresh publication; delegation alone must not create write authority.
- Compare one-shot and authorized multi-snapshot review: no unsolicited fix/review loop; initial and abandoned snapshot attempts included in the allowance; repeated IDs or changed heads do not reset it; the previous-head repair delta supplements current base/head causality; changed consumers, dependencies or guidance invalidate affected evidence; same-cause occurrences are individually adjudicated. Verify final-allowed-round success, exhausted-series drafts, missing historical evidence, and zero new threads while old blocking concerns remain unresolved.
- Include reviewed public-safe reconstructions of incidents and fixes when source evidence is available, plus legitimate clean cases where a mistaken finding would induce a harmful change. Keep validity, disposition and resolution distinct; thread closure alone is not a truth label. Score harmful false fixes, repeated concerns, rounds and observed human/tool cost alongside recall and noise, leaving unavailable measurements unknown.

### Completion

Completion requires the corpus and actual blinded matched evaluations for every listed case/strategy/mode obligation, with recall/noise/receipt evidence. A fixture inventory alone cannot establish behavior; keep missing comparisons open and preserve any adverse result.

## Outcome And Reuse

The bounded source corrections and two normal-risk delegated draft tasks are
complete within the observed conditions. The manifest case now has a reusable
input. The full corpus and matched semantic comparisons remain open. Reuse
reviewed fixtures and their results within the observed conditions. The
comparisons needed to establish strategy, model or runtime performance are
still pending. Source changes, repository publication, consumer synchronization
and actual runtime activation remain separate events.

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
- Revision 5, 2026-10-31: expanded the planned skill controls for trusted
  guidance, runtime-independent reviewer roles, review continuity and harmful
  false fixes. Preserved all original case/strategy/profile obligations and
  the open, unassessed state. This source-contract update supplies no semantic
  comparison, runtime activation or closure; the generalized additions were
  reviewed for public fitness without copying private runtime evidence.
- Revision 6, 2026-10-31: added full-task delegation and refresh-authority
  controls, keeping task ownership distinct from an omission-only challenge.
  Preserved the actual fresh/self-review classification when no second
  independent execution is available. These additions leave the full corpus
  and matched strategy/profile comparisons open; they do not claim runtime
  activation, semantic reliability, or completion.
- Revision 7, 2026-10-31: retained the completed contract corrections, local
  publication-race comparison, two synthetic delegated forward tasks and
  independent audit results with their actual source fingerprint and limits.
  Preserved every full-corpus acceptance obligation and the open work state;
  runtime and live checks remain with their distinct owners. The generalized
  additions were reviewed for public fitness; no private paths, identifiers or
  original runtime data were copied into the public record.

- Revision 8, 2026-11-02: retained the later offline feedback audit, reconciled
  the separately completed harness-source work and legacy response description,
  aligned the disclosed private-observation kind, and recorded the 63-test
  resource recheck. Historical observations and the
  remaining PR strategy/publication matrix were preserved; no live write ran.
- Revision 9, 2026-11-28: added the overlapping August reruns with their final
  dispositions, November field counterevidence and a reusable synthetic input
  for the same-snapshot draft exercise. The matched strategy, profile,
  independence and cost checks remain open.
- Revision 10, 2026-11-28. Distinguished supported findings from newly proposed
  threads, exercised a correction confined to an existing thread's fix, and
  recorded a separate output-stage reconciliation. Clarified which historical
  replay inputs the public fixture retains.
- Revision 11, 2026-11-29. Recorded historical-audit and incomplete-draft
  outputs and linked the later evidence for legacy comment-position checks.
- Revision 12, 2026-11-29. Preserved the historical package identities and
  recorded the synthetic reassessment and incomplete-draft checks after
  moving the decision to its semantic owner.
- Revision 13, 2026-11-29. Distinguished the assessed revision and its two
  reviewer inputs from subsequent transaction checks, and reproduced the
  public fixture's behavior on two Python versions.
- Revision 14, 2026-12-26. Kept the original closeout totals separate from
  the PR-specific checks and clarified the limits of configuration evidence.
  No new semantic trial ran.
- Revision 15, 2026-12-26. Identified the shared checks within the October
  totals. Verified the record count against the original validator and its
  output, separately from the later inspection of the saved records.
