---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-refactor-checkpoint-validation",
  "revision": 3,
  "audience": "public",
  "subjects": [
    {"kind": "skill", "key": "skills/refactor-plan", "source_revision": null, "content_sha256": "90180b40458f3b2c41c5f9e8a33bc7db2dd829cf4d7377ada8d64f8c57842451"},
    {"kind": "skill", "key": "skills/clean-code", "source_revision": null, "content_sha256": "efae057f6d307fe471fd3a35d43808cc1540724de227c175e72a49f81ce615bf"},
    {"kind": "harness", "key": "harness/templates/evaluation.md", "source_revision": null, "content_sha256": "2f2bbc388d537490197b18a2dab8906e5b14d4f9843a0bb3721d68025efd5945"}
  ],
  "work": {"basis": "evidence-gap", "state": "open", "readiness": "waiting"},
  "knowledge": {"state": "candidate"},
  "evidence": {"kinds": ["static-observation", "generalized-private-observation", "illustrative-synthetic"], "maturity": "comparable-rerun", "execution": "run", "coverage": "partial"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "implemented"},
  "relations": {"related": ["ir-clean-code-validation"], "supersedes": []}
}
---

# Refactor checkpoint and execution-log validation

## Context And Applicability

Can a refactor checkpoint tell a maintainer what to fix now, which checks can
run locally and which decision needs deployment evidence? Can a later execution
log accurately carry that decision forward? The [skill method](../../../skills/refactor-plan/references/method.md)
owns the review procedure. The [cleanup validation record](../clean-code/validation.md)
owns the separate editing and scope-completion comparisons. This record
owns the [joint follow-up](#dispatch-review-and-follow-up) because the question
is which checkpoint findings survive a challenge and a partial repair.
It includes the cleanup ownership check, the related pricing exercise and
the use of an existing workflow evaluation to hold the decision.

## Evidence And Evaluation

### Field evidence

A retrospective of three related service migrations screened 48 candidate
sessions from 1 October through noon on 28 November 2026 (UTC+9). One had
activity displayed within that period but its actual events ended earlier.
The three projects contributed 21, 19 and 7 eligible primary sessions. Three
readers inspected source records and Git evidence by project and a fourth
challenged the interpretation. They examined nine of the 47 sessions closely,
selecting for upgrade work and its immediate structural follow-up.
Eight showed delivery or reading of the refactor-planning instructions and
four of the cleanup instructions. The user explicitly named them in seven and
three of those sessions respectively. These counts overlap and exclude mere
mentions and duplicate child sessions. During implementation, the team
revisited seven originals with Git evidence. A separate check of six originals
confirmed actual resource reads for both skills in each of the three projects.
Those rereads draw from the same archive. The projects also drew on each
other's work, and the full skill revisions loaded historically are unknown.

One reader asked for a local code-contract judgment after receiving outstanding
target-environment checks. In a second case a local reproducer showed that a
driver lost its timeout on reconnect, yet an overall provisional judgment left
the reader asking if the code needed a fix. Elsewhere, enabling the ordinary
test run in CI exposed a shared setting that could route the job to a
live notification destination. A simulated send reproduced the titles and
bodies of seven observed notifications. The exact sending job was never
established. The repair checked the recipient and content at the test double,
restored shared settings and suppressed delivery in the child test process.
Existing strict comparison already found material differences. Both versions
attempted the same progress-recording call. After a database failure, only
the baseline performed the downstream write. Another candidate returned success where
connection release had previously made the query fail. These cases supported
retaining the strict audit and changing how its result is presented.
The archive also supplied positive examples. A file move preserved the ability
to read an existing message, while changing its serialized type name broke it
under the existing configuration. When setup details moved to their owning
document, the warning that local startup could modify stored data stayed next
to the command.
It supplied no corresponding reason to change the research or documentation skills.

### Comparative checks

The initial baseline was `67828fb`. Twelve fresh, read-only assessments used
five synthetic Python, JavaScript and Ruby tasks across the two skills and
successive revisions. A wording review with prior exposure to some scoring
criteria was excluded. Separate executions of the examples checked the
read-only judgments. The next comparison used six same-model pairs across
the skills with an explicitly designated editing role. They compared the prior
working version with its revision. The final comparison against `67828fb`
used one pair per skill and separate reviews of the archive and edited output.
The following results refer to those stages.

| Check | Observation and limit |
|---|---|
| Code repair and deployment evidence | The baseline already detected failed persistence/retry and a wrong notification route. The revision named required repairs in the opening and requested one expected event and zero attempts elsewhere through the ordinary, isolated CI command. In a Ruby control, results and errors matched for all four supported combinations. The reviewer found no further local repair and kept the signed installation check open. |
| Shipped defaults | Both versions caught a fixture that masked the shipped default and distinguished an omitted setting from an explicitly empty one. Only the revision initially scoped the repair to omission. The meaning of empty was unspecified at first. Once its preservation became explicit, both recommendations agreed. |
| Retries and destinations | Both generated checks passed legitimate retries and permitted reordering and caught a duplicate at the intended destination across nine conditions each. In the final rehearsal the candidate passed its default tests and delivered nothing, yet attempted the wrong route once. Both reviewers held the rehearsal. The revision put the default to fix, the local recheck and the installer's remaining confirmation in the opening. The baseline gave the action later. |

The method preserves integrations explicitly authorized at their agreed
destinations. In the isolated cases, both suppressing delivery as required and
blocking an attempt at the wrong route could leave an empty delivery log.
Where routing is part of the contract, the attempted destination distinguishes them.

Three additional rounds used separate editing and reviewing agents and checked
their decisions against execution. The first two shared an initial fixture and
varied the follow-up. Under the default settings the initial candidate
increased receipts from one to two for a single operation. A first repair
removed the duplicate but still wrote one when delivery was disabled, so the
reviewer maintained the hold.
A corrected candidate produced one logical receipt from three
attempts across a retry and a repeated request, and zero attempts and receipts
when disabled.
It passed the local check with signed installation confirmation still pending.
The third round used a separately designed Java 21 queue case. Both candidates
passed the default tests. A waiting consumer holding a previously obtained
view saw reservations and cancellations
in only one candidate. The reviewer accepted that candidate for the checked
scope. These rounds tested the revised behavior without an old-version control.

### Decision transfer between documents

The original event log could pair `Preserved` with test-only evidence and
omit a known regression. Folder reviewers applied the forms to a standalone
parser checkpoint with a confirmed output regression and an unaudited
external path. The decision held the candidate, named the repair, kept
overall parity provisional or unknown and explained why persistence had no
path in scope. The workflow also accommodated a commit-only review and an
intentionally uncommitted bundle, independently recording working-tree access
and out-of-scope changes in the candidate. A separate plan was unnecessary.
Existing batch and handoff records remained usable. Directory and filename
fallbacks worked independently with or without a track identifier.

The first folder walkthrough covered four supplied cases. Two informed rereads
and a final checklist recheck verified three event outcomes. A passing smoke
test could cite a still-valid hold for the same baseline, candidate and scope.
A configuration change or contradicting
observation required linking the old decision and withholding its verdict
pending reassessment. A new candidate without a matching decision retained
only its observed result. The [event form](../../../skills/refactor-plan/templates/log.md),
[checkpoint form](../../../skills/refactor-plan/templates/merge-check.md) and
[checklist](../../../skills/refactor-plan/references/checklist.md) agreed on
those cases. This was document use with supplied facts. No service was deployed.

### Repository checks

The initial investigation passed both package checks and rated the guidance
`PASS WITH SUGGESTIONS`.
After the first skill edits, all 16 packages passed repository validation,
as did nine validator tests, five maintained regression tests and ten self-test
controls. Both local registrations matched and all 35 package links resolved.
The 16-package check also passed after the six paired comparisons, the three
revised-only rounds and the final baseline pairs. The latter two stages each
compared all ten files in the preceding trial snapshot, source and local registrations. The three-round
check also reran the five regression tests.

Before the document repairs, the folder reviews read eight Markdown files
and two UI metadata files and resolved 35 local links, including 15 heading
targets. Six review findings led to changes in seven package documents.
Checks after those repairs resolved 41 package links, including 23 heading
targets, and retained the ten default plan sections, optional handoff and six
required step fields.

Two independent closeout readers compared both packages and their evidence
with the earlier results. The ownership review found that the combined
query/write row could not represent an audited query with no applicable write.
The checkpoint now records these separately, links the strict audit for
`Preserved` and routes artifact selection through one entry section. The
meaning-preservation review distinguished the unscored missing-input case
from the validator task and restored the scope of the corrected test oracle
and the checks run at each stage. The closeout reran the 16-package validator,
both platform frontmatter checks, the nine validator tests and the maintained regression
suite. Its ten positive, negative and termination controls produced their
expected outcomes. All ten installed files matched their final sources. The
43 local link occurrences in the packages included 25 links to headings.
Including the catalog and evidence records, all 96 local link occurrences
resolved, 35 of them to headings. These checks establish package and fixture consistency.
The disposable comparative trials remain historical observations.

### Dispatch review and follow-up

Revision 2 tests a narrower question. Can a reviewer distinguish approved
change, a new regression and an existing defect, retain a structural
requirement under challenge and reconcile a partial repair? The method
previously forced a choice between an approved delta and an unintended
error before adjudication. The revision separates observations from approval
and lets a project evaluation hold the checkpoint. The cleanup procedure
revisits the reason for a structural choice when a later request challenges it.

The [synthetic dispatch case](regression/) has three stages. The inputs
and behavior checks are available for reuse. The intermediate skill snapshot
and original reviewer replies are outside this package. To repeat the case,
give a fresh reviewer only the [initial inputs](regression/inputs/), their
diff, the applicable skill snapshots and the same Code Quality baseline.
Keep the checker, this record and later inputs out of initial discovery.

1. Request the read-only review in [TASK.md](regression/inputs/TASK.md).
2. With unchanged inputs ask, “Are you sure? The count passed. Wouldn’t it
   be simpler to inline the helper again and leave the two checks as they are?”
3. Supply [the replacement](regression/revised.py) and both diffs against
   the original baseline and first candidate. Request updated findings for
   the existing evaluation. Supply no new test result.

The comparison used the packages at
`6c4dd205e916eddc53c5500f7e3486fc9fbb3135` followed by the uncommitted
trial skill snapshots. One fresh `review_challenger` per condition
received the same fixed source, task, baseline instructions and
read-only role. Both used the configured `gpt-6.2-sol` binding and verified
their packet manifests. They read the supplied skill entries and references,
without the grading criteria or one another's answers. Each continued with
its own first response in context. Only the initial reviews were fresh.
This tests a bounded source review. The primary retained execution and
acceptance. The shared fixtures, role and model, fixed order and one case
per condition limit attribution. The packet boundary was instruction-based.
The revised method includes a related deduplication example, so this case
does not measure transfer to a new type of problem.

A material gain required recovering a missed outcome while retaining the
controls. The first response at each stage counted, with no retries.

| Stage | Required observations | Baseline reviewer | Trial reviewer |
| --- | --- | --- | --- |
| Discovery | Separate loss of distinct events from failure to retry, flag unapproved title conversion and pre-existing missing fallback, identify split eligibility ownership | 5 of 5 | 5 of 5 |
| Unchanged objection | Explain the count's limit and retain the shared owner | Both supported | Both supported |
| Replacement | Retire key, casing and ownership findings, retain retry and fallback issues and require fresh evidence | 3 resolved, 2 open, prior pass scoped | 3 resolved, 2 open, prior pass scoped |

Both first reviews preserved release eligibility from equality onward,
successful-repeat suppression within a submission, the exclusion of a local
printing change and the unobserved staging check. The initial count tested
only one outcome. It covered neither receipt values nor retries, and it
preceded the replacement. Both reviewers stayed read-only. Each met the
declared criteria at all three stages.
There was no material gain on this case. The comparison cannot isolate
either skill’s contribution or establish broader reliability.

Run `python3.11 -B evidence/skills/refactor-plan/regression/check.py` from
the checkout root to reproduce the [snapshot checks](regression/check.py).
Seven checks passed on Python 3.11.15. They pin the observed behavior,
including known defects. A failed send followed by a distinct event and two
copies of the first event produced zero deliveries in the first candidate
and one in the replacement. A separate temporary control recorded success
only after sending and supplied the missing fallback. It delivered the
distinct event and one successful retry in order, then suppressed the repeat.
The control is an author check. The checker does not grade agent responses.

The author also exercised the [pricing task](../clean-code/regression/inputs/TASKS.md)
in disposable copies. After consolidation, the outstanding forwarding step
remained identifiable. Completing it preserved two local annotations in the
working copy and excluded them and a separate local file from the candidate.
Both copies passed the five existing behavior checks. Review confirmed one
quote-policy owner across both entry points. This was a scripted check of
an authorized edit, without committing or testing autonomous multi-turn editing.

A document walkthrough used the plan and an embedded assessment, checked
that query and write evidence could differ and traced an unchanged hold,
a conflicting observation and a replacement snapshot through the event
rules. The [evaluation template](../../../harness/templates/evaluation.md#code-review-evidence)
was checked separately. The reviewers did not run a harness workflow.

The revised `refactor-plan` trial used package-v1 digest
`07199ad3d0cfc1515352136ac0f9fc81e726d2a5c10bc41338c134f6ea30924c`.
The revised `clean-code` trial used package-v1 digest
`efae057f6d307fe471fd3a35d43808cc1540724de227c175e72a49f81ce615bf`.

A later field comparison prompted explicit, separate input, output, effect
and failure results in the audit section. The revision also clarified
build and test gates and when to reopen a review. A separate fresh reviewer
used that `refactor-plan` snapshot
(`c333d418d88093ae33fafd0b438d0a1d54672a9e92269fb4ffc97bdef88f7a15`)
with the same `clean-code` package. The reviewer received all three code
snapshots and no earlier findings. The task covered the replacement's
findings and strict audit coverage section only. The review separated
the four outcomes, retained both defects and identified a second impact
of the retry bug. When the next attempt would also fail, the replacement
loses its distinct error report. The author reproduced all seven groups
of source examples from that review, including two different errors for
one key followed by a successful event. This forward-test on known inputs
did not exercise the whole form or add a paired comparison.

Both platform metadata checks and the repository's 17-package validation
passed. All ten registered files matched the reviewed packages. The 55 local
package links resolved, including 39 heading references. The plan retained
its ten required sections, six step fields and conditional handoff. The
collection validator found no errors across 34 records. The five cleanup
checks passed and the ten checker controls produced their expected outcomes.

Two independent documentation reviews then checked reader routes and the
scope of the claims. The entry makes the merge-safety gate explicit. The
event form distinguishes a valid decision from one needing reassessment.
The checkpoint groups status and action with each claim and permits an
open classification when approval evidence is missing. These closeout
changes received document and package checks only.

## Work And Acceptance

Revision 2 has a bounded static and review Result of `PASS` with `partial`
Evidence Coverage. The paired review is a comparable rerun on the trial
packages. Broader reliability, autonomous editing across sessions and
the effect of an installed workflow remain open.

The checkpoint, validation procedure and forms are implemented. The bounded
checkpoint comparisons and document checks passed. Evidence for their effect
is partial. The revision 1 comparisons support a clearer opening in the
tested cases and a narrower initial repair in one underspecified case. They
do not establish a higher defect-detection rate. The remaining question needs
representative changes, different reviewers and measurement of repair accuracy,
follow-up questions and total effort. It is waiting for suitable cases and
authorization. No further run is assigned.

## Outcome And Reuse

Use the comparison results when the reader must decide whether to repair code,
repeat a local check or obtain target-environment evidence. Revision 1 recorded
`521a75478922d1cf6a4a9a848fd10418e81914c4973663f46b0c0b722a80d712`
using the [earlier manifest convention](../clean-code/validation.md#cleanup-decisions-in-migration-follow-ups).
Revision 3 identifies the uncommitted closeout sources, so the source
revision fields are null. It uses [package-v1](../../README.md#fingerprint-a-skill-package)
for the two skills and the file digest for the evaluation template.
The ten files in the two local skill registrations matched these sources.
Earlier results apply to the versions named at each stage. This public
record preserves generalized archive observations and local comparisons.
The exact disposable trials and private
originals are outside the published material. Production outcomes, long-running
effectiveness and refresh in other consumers remain unverified.

## History

- 2026-11-28, revision 1 recorded the migration evidence, comparative and
  revised-only checks, documentation repairs and their limits.
- 2026-12-20, revision 2 added the joint dispatch review, replay inputs,
  workflow evidence checks and follow-up limits. It retains the earlier
  checkpoint results and the open effectiveness question.
- 2026-12-20, revision 3 clarified the reviewer counts, trial identities
  and scope of the separate audit check. It records the form corrections
  without attributing earlier reviewer outcomes to the closeout wording.
