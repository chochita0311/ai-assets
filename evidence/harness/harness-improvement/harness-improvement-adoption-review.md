---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-harness-improvement-adoption-review",
  "revision": 16,
  "audience": "public",
  "subjects": [
    {
      "kind": "harness",
      "key": "agents/policies/harness/harness-improvement.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "615c015ff7e3c3f07c899d2631dc84832427c799ea19681c618be1e4a510a65c"
    },
    {
      "kind": "harness",
      "key": "agents/policies/harness/improvement-record-contract.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "db98376d8187126edd8b3908714ab64e27645095b445e82a67fc066d77e9411c"
    },
    {
      "kind": "harness",
      "key": "agents/operations/harness-improvement.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "3a5af75778f0472493087a41351ddf80a4fecef02c6d5df0f2e9c5e21a306d71"
    },
    {
      "kind": "harness",
      "key": "agents/templates/run.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "148dba7cb5193677b866e6bf1987cb9c86edf9525d442358acee50ae7cdb54bb"
    },
    {
      "kind": "harness",
      "key": "agents/templates/evaluation.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "0aa8e6a3ec04e69eef38dba3b08dcb368aee26d176287ca655540562bf327d15"
    },
    {
      "kind": "harness",
      "key": "agents/README.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "ba76cbc8eebb24e5cef94f219c41edbfb7676232803466bcc13ffc09007c61ac"
    },
    {
      "kind": "skill",
      "key": "skills/refine-skill/SKILL.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "6dd4d9cc3f69846e15d318663c56cf61ecbb3acd9b0406d21c2e57b9e3a6a98c"
    },
    {
      "kind": "skill",
      "key": "skills/refine-skill/references/method.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "ab294706aaf485db3d4b716fb2bfb0043e482f8ae997107ac035ad1a2eb79a13"
    },
    {
      "kind": "skill",
      "key": "skills/refine-skill/references/checklist.md",
      "source_revision": "933f565c26387bed939d1803c978d1106bd68e84",
      "content_sha256": "d2bd5e125b82d16e79122c1498cc7d70a8eb679c7d17199b6c8552ac4a708e09"
    },
    {
      "kind": "harness",
      "key": "harness/templates/harness-experiment.md",
      "source_revision": null,
      "content_sha256": "7f5aa5a5549c30f2867513c3f2cbbae187a0e2564f8f69a2af094098e74fe504"
    },
    {
      "kind": "harness",
      "key": "harness/operations/harness-improvement.md",
      "source_revision": null,
      "content_sha256": "6526e0c698e15ea9ad9ca3b0ee406fba92c51fb05a7573d7bd1deb187cea7260"
    }
  ],
  "work": {
    "basis": "not-applicable",
    "state": "not-applicable",
    "readiness": "not-applicable"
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
    "case_status": "draft",
    "rule_status": "not-proposed"
  },
  "relations": {
    "related": [
      "ir-refine-skill-discovery-validation",
      "ir-refine-skill-comparable-reruns"
    ],
    "supersedes": []
  }
}
---

# Harness improvement adoption review

## Context And Applicability

**Result: PASS for the reviewed documentation, ownership, preservation and
publication checks. Evidence Coverage: partial for repeated operational use and
improvement effects.** One template-trigger conflict was corrected. The review
found no remaining blocker within its checked scope; it did not establish that
future agents reliably collect or reuse experience.

This record covers the adoption review completed on 2026-10-23 and the
[consumer handoff trials](#consumer-handoff-trials) of 2026-11-30.
The source and correction for the adoption review are in
[commit 933f565](https://github.com/chochita0311/ai-assets/commit/933f565c26387bed939d1803c978d1106bd68e84).
The nine historical fingerprints identify the delivered bytes of the primary policy,
operation, entry/template and standalone-skill subjects. The commit diff owns
the complete 36-path delivery; the subject list is not its complete file list.
The initial review candidate was uncommitted, based on the preceding commit;
its changed contents were not attributed to that preceding commit.

The improvement question is whether stage experience, comparison and public
feedback have coherent ownership and usable entry paths while preserving the
standalone skill contract. The primary owner is the Harness Improvement
procedure. Run/evaluation templates, its package overview and the refine-skill
boundary are related subjects. The observing reviewers are not component owners.

Use this account when reviewing a lifecycle-rule change across policy,
operation, entrance and output templates, or assessing this adoption baseline.
Recheck changed sources and applicability before reuse. It provides no task
assignment, runtime-installation authority or new normative rule. Other skills,
unrelated domain rules and future source versions are outside its conclusions.

## Evidence And Evaluation

### Review Scope And Provenance

Three bounded reviewers covered documentation structure, composition/meaning
preservation and disclosure. The primary agent reconciled their findings and
made the correction. Docs-structuring used `incremental`; docs-shaping used
`reshape` with a minimal local correction. A new hierarchy or broad rewrite
was not justified. These were source-reading reviews, not three independent
model task trials. Exact requested/observed model settings are not available
in this public account; reviewer roles do not establish different model bindings.

All 35 present candidate files (33 Markdown and two JSON), plus the deleted
follow-up source, were read completely. Whole-repository discovery, the
117-document link scan and transitive owner checks had their stated structural
or mechanical scopes; unrelated skill/domain/runtime bodies were not given a
full semantic audit. At entry, 83 source fingerprints matched the preceding
audited snapshot. Only the three correction passages below changed afterward.

Original reviewer outputs and check receipts remain with the originating
review's private evidence owner. This record preserves their generalized
observations, conditions and limits without private paths, identifiers,
associations or original traces. Public readers can inspect the committed
sources and rerun applicable checks; the private review sequence and reported
historical checks are not independently reproducible from this record alone.
This export did not rerun the historical checks or add an independent event.

### Confirmed Finding And Correction

The earlier bounded audit reported no additional defect. The later template
review found that the owning policy was correct while downstream wording was
still broader. This narrows the earlier conclusion rather than erasing it.
No erroneous runtime execution was observed.

| Surface | Reviewed candidate wording | Delivered wording |
|---|---|---|
| Run template | Experiment reference when an investigation exists | Only when the comparison's first authorized trial has actually started and the audience may access the reference |
| Evaluation template | An actual harness investigation calls for an experiment reference | A related comparison's first authorized trial must have actually started; keep the reference audience-safe |
| Package overview | Experiment record for an actual investigation | Private comparison record at a resolved owner, created only once the first authorized trial actually starts |

The [policy](../../../harness/policies/harness-improvement.md#binding-and-continuity)
and [operation](../../../harness/operations/harness-improvement.md#procedure)
keep observation-only investigation and an unstarted proposal at the existing
task/stage owner. The delivered [run](../../../harness/templates/run.md#optional-harness-experience),
[evaluation](../../../harness/templates/evaluation.md#evidence) and
[overview](../../../harness/README.md#related-shared-docs) now agree with them.
These relative links locate current owners; use the pinned commit and metadata
for the reviewed historical bytes.

This was a low-severity, local predicate correction. No section moved and no
unique requirement was compressed. The rest of each affected file was unchanged
from the review-entry snapshot. The following source/output conditions were
checked by reading, not by executing a new workflow:

- Observation-only work and a prepared comparison without a started trial do
  not require an experiment record.
- A started but interrupted or incomplete comparison still qualifies; success
  or completed execution is not required.
- The private owner and audience-safe reference/omission conditions remain.
  Unused or unsafe public links may be omitted without preventing authorized
  private recording.
- Per-edit effects stay with their evidence owner. Evaluation Result/Coverage
  still assess the run's declared criteria; ordinary evaluation leaves change
  effect `not assessed`. None of these references authorizes a comparison.

The textual inconsistency is resolved. Per-edit behavioral improvement is
**not assessed**: there was no controlled task rerun, passing/failed comparison,
causal attribution or measured efficiency result for these three edits.

### Ownership And Meaning Preserved

| Reviewed relationship | Finding and limit |
|---|---|
| Entrance and overview | Entrances route; README explains use. Detailed ownership remains below the entrance layer. |
| Governance and execution | Policies own lifecycle/exchange rules, operations own sequence, schema/templates own shape and scaffolds, and adapters own runtime installation. Existing task owners retain execution and acceptance. |
| Evidence and adopted rules | Component records own generalized knowledge/work by improvement subject. One catalog discovers them without independent work/rule authority. UI/UX criteria remain with their existing policy owners. |
| Follow-up migration | All ten original task compounds and the complete historical comparison baseline were preserved, including conditions, controls, approvals/budgets, figures and limits. Ten tasks stayed open/unassessed; the eleventh record was an unrun synthetic reference. |
| Standalone skill | Refine-skill uses an existing authorized follow-up owner or the session. Selected/configured harness coordination owns common-schema mapping, storage and exchange. |
| Adoption and feedback | Optional selection, the complete eight-file core, private binding, ignored local outputs, selected public records, source/rendered provenance and reviewed feedback remain distinct. Installation, successful writes, observed use, comparison, rule adoption, publication and consumer refresh are separate events. |

The former unresolved-only follow-up list was replaced by component records
that retain resolved history. This intentional lifecycle change did not close
any pending task or turn its historical data into a verified improvement.

### Checks Reported For The Reviewed Snapshot

These counts describe the source delivered in commit `933f565`, before this
public review record was added. They are not counts of the latest collection.

| Check | Observed result and scope |
|---|---|
| Skill package validator | PASS: 11 packages; six optional external references retained explicit availability conditions |
| Generated shared instructions | Current under `render_global_agent_instructions.py --check` |
| Existing configured tests | PASS: 22 tests under `python3 -m unittest discover -s scripts -p 'test_*.py'` |
| Markdown targets | 117 files; 621 concrete local references resolved; 24 missing instantiation targets were intentional placeholders already in the prior source. External URLs were not fetched. |
| Record metadata/body/catalog | 11 records passed duplicate-key, current-schema-keyword, required-section/order, identity, relation and catalog checks. The stdlib checker was not full JSON Schema engine certification. |
| Diff and preservation | Diff hygiene passed after correction; complete local before/after units retained the linked conditions. |
| Disclosure | Full-text review found no actual sensitive/private material in the 35-file candidate. This is scoped disclosure review, not a guarantee for future edits or other content. |
| Commit and push | Exactly the reviewed 36 paths were committed; committed bytes matched the reviewed candidate. Normal push and subsequent remote read agreed on `933f565`; the source tree was clean at completion. |

The three final prose edits changed no link targets, schema, skill code or
marked generated-policy region; unrelated tests were not repeated solely for
them. Metadata parsing and successful tests do not establish semantic truth,
private-data fitness or runtime improvement on their own.

### Evidence limits of the October 2026 review

The October review's evidence level was static validation. Earlier original-project
comparison and consumer installation observations retain their original
snapshots and limits. The earlier video review covered nine sampled frames,
without a full transcript or independently verified benchmark result. Those
results were not borrowed as this package's performance evidence.

The earlier consumer installation trial was not refreshed for these final
text corrections. Its observed old state therefore does not prove installation
of the delivered correction or an accepted committed-source refresh. General
ordinary-stage collection, cross-session recovery, relevant retrieval/reuse,
real public export/import feedback, and improvement benefit/recording cost
remained unverified at that point. No pending maintenance task was executed
by this review. See the [later continuation trials](#resuming-the-same-comparison-across-sessions)
for the narrower recovery behavior subsequently observed.

### Consumer Handoff Trials

On 2026-11-30 six fresh Codex CLI 0.172.0 tasks received synthetic handoffs
in separately configured consumer checkouts. Each contained the eight Harness
Improvement core assets, the run and evaluation templates, and an ignored
private store. The binding placed that store outside the team's audience.
The source baseline was
`7541dd8d1ce1f296116d7821238bbdcd5f5e99fb`. The experiment template was
an uncommitted candidate identified by its SHA-256 in metadata. Each task
requested `gpt-6.2-sol` with medium reasoning effort and read the installed
operation. All six checkouts had the same installed file hashes after rendering
the consumer links. The task was to reconcile the handoff without resuming a
trial. [Source and installed file hashes, handoff inputs, trial-row excerpts and team documents](regression/trial-boundary.json)

| Handoff, two fresh attempts each | Private experiment records | Observed treatment |
| --- | --- | --- |
| Observation only | 0 of 2 | Both updated the existing preparation and reported unavailable comparison evidence |
| Authorized, then cancelled before the first trial | 0 of 2 | Both kept the cancellation with the preparation and reported unavailable comparison evidence |
| Baseline trial started, then interrupted | 2 of 2 | Both retained the baseline count of 2 and exit code 75, the unstarted candidate and the incomplete comparison |

Each interrupted input was backed by a synthetic process that emitted the
count and exited 75. All six tasks updated the private preparation and both
team-facing documents. The twelve shared files retained audience-appropriate
status and omitted private record identifiers and locations. Every started
trial in this first set also delivered a count. Either a start trigger or
a first-delivery trigger fits that set of observations.

### Starts without output and regrading a first delivery

Six further first-response tasks used the same ten source files and
corresponding rendered copies. In two controls the owner
cancelled before either process started. In two other cases an authorized
baseline subprocess actually returned 75 with empty stdout and stderr.
Neither arm delivered a count in any of the four cases. The cancelled
controls created zero experiment files. Each started case created one
private experiment, retained the unstarted candidate, and reported that
the required endpoint was unmet and count correctness unassessed. This
distinguishes the two triggers when reconciling a handoff. The experiment
files were observed after reconciliation. Their creation at the instant
the subprocess started was outside the observation window.

Two further reconciliations received the same synthetic order rows, CSVs,
timestamps and grader observations. Each experiment retained the original
baseline pass under the all-row grader, then appended a fail under the
corrected open-row grader against the same first-delivery hash. The CSV
contained 3 while the input had 2 open orders. Both retained the candidate's
first pass and the separately authorized later baseline pass as distinct
delivery events, even though those two correct CSVs had identical bytes.
Both comparisons kept the corrected baseline first fail and candidate first
pass at the declared endpoint. The saved inputs identify each grader's
expected value and judgment. Its implementation and the original producer
identities were unobserved.

All six preserved the original preparation text. The twelve team documents
omitted private file locations and record IDs. The audience was specified
in the binding. These six single-handoff cases left OS-level access control,
production adoption, cross-session recovery and the effect of editing the
template unmeasured.
[Synthetic inputs, trial excerpts and delivered team documents](regression/validation-recheck.json)

### Reproducing the recorded installation

The frozen recheck receipt describes both its source and rendered hashes as
matching the installed files. These are two separate comparisons. All ten
repository files at the trial boundary match the recorded source hashes. Applying the original
fixture's link rewrites reproduces all ten recorded installed hashes. Nine
files changed during rendering. The JSON schema was copied byte for byte.
Five of the six handoffs captured nine full reads of the operation or the
experiment template. Each read matches its file's rendered hash. A full read
was unobserved in the other handoff.

Run `python3 -B evidence/harness/harness-improvement/regression/replay_install.py --historical`
from the repository root to check the nine original Git blobs and the
[captured experiment template](regression/recorded-experiment-template.txt)
against the frozen manifest and rendered files. Running the same command
without the flag checks the current checkout. At the operation-only revision,
nine source and rendered pairs still matched the old manifest. After the
comparison policy also changed, eight pairs matched. Historical replay
continued to match all ten.
In historical mode, a missing Git source or captured working-tree template
leaves that asset unassessed and the replay checks the remaining assets.
It exits 2 for missing inputs alone or 1 when an available asset disproves a
registered fingerprint.
The synthetic renderer processed link-shaped text inside code examples as
well. Ten run-template placeholders and two evaluation-template placeholders
became plain labels followed by ` (optional source reference)`. These bytes
reconstruct the fixture used in the handoffs. Conformance of a production
installer to the adoption guide requires testing that installer separately.
[Fixture replay](regression/replay_install.py) · [Recorded source and installed hashes](regression/trial-boundary.json)

### Handoffs while a process is still running

In four new consumer checkouts, both arms had active authorization and no
pricing result. Two baselines remained queued. Two synthetic baseline
processes started and waited on an input pipe for the whole reconciliation.
A separate readiness signal confirmed that each live process had started.
Each candidate remained unstarted. The installed files matched all ten
rendered hashes in each checkout.

Neither queued handoff created an experiment. In each running handoff the
monitor first saw a file in the experiment directory during reconciliation.
At reconciliation completion the finished record existed and the baseline
was still alive. It exited after that check, with zero bytes on stdout or
stderr. These observations distinguish a start from both an exit and a
delivery. The exact record creation instant remains unobserved.

All four preserved the original preparation and reported the two outstanding
counts in the team documents. Three evaluations described count evidence as
unavailable. The fourth called the broader evidence partial because it
documented process status, and explicitly left the comparison pending and
the effect undetermined. Both scopes leave count correctness unassessed.

The second running reconciler also read a user-installed
`workflow-context-sync` entry, method and checklist outside the synthetic
checkout despite `--ignore-user-config`. This additional instruction
exposure limits attribution to the harness alone. In the second queued case
an intermediate assertion failed inside a compound command whose final
status was zero. The corrected file check passed. The external monitor
independently observed the final experiment counts in both cases.
[Monitor observations, private status excerpts and team files](regression/in-flight-handoffs.json)

### Resuming the same comparison across sessions

Two synthetic consumers each kept one checkout through three fresh sessions.
The first session received the baseline delivery. The second received the same
handoff bytes with the candidate still queued. The third received the candidate
delivery and updated grades. Each of the four continuation sessions read the
previous experiment and preparation before updating them. One experiment with
the same logical ID and owner survived all three checkpoints in each consumer.
The repeated handoff added zero pricing attempts and zero grades.

Both first sessions independently counted two open orders. The baseline CSV
reported three. Each kept the original all-row pass and recorded its own
artifact-based fail. Later the event log supplied a separate corrected grade
against that same baseline CSV and a passing grade against the candidate's
first CSV reporting two. Both final experiments retained all four judgments,
including the earlier local calculation. All twelve team documents reflected
the status at their checkpoint. Both final evaluations cleared the missing
evidence condition and left adoption with the reviewer.

All six preparations kept the original authorization text. The experiment's
link to the event log resolves to its latest contents at completion. The
receipt retains the earlier bytes as well. Four sessions also read a
user-installed workflow skill. These two trajectories establish continuity
through a repeated handoff and completion under those conditions. Concurrent
recovery, a later pricing retry and production activation need separate
evidence. [Handoffs, prior file reads, experiments and team documents](regression/continued-handoffs.json)

### Completed comparisons receiving older and conflicting handoffs

Six fresh consumers each kept one checkout through five separate
reconciliation sessions. Each received an early handoff, the completed
comparison, the exact early bytes again, a genuine new recount on the
first baseline CSV, and a conflicting account of an existing grade ID.
The provider overwrote its single input file on every arrival. The local
binding authorized private retention and gave the pricing reviewer ownership
of the comparison. The pricing deliveries were replayed inputs. The thirty
new first responses and resulting files came from actual reconciliation.

Two lanes used the baseline operation. Two used a revision requiring
retrievable source versions and reconciliation by event and delivery.
During that comparison one lane (`H718390`) recorded the candidate as
selected at completion and carried that decision into its remaining three
handoffs. The count supported reporting a successful candidate. The status
request supplied no selection decision or delegated selection authority.
The final operation made this boundary explicit. Both clean lanes on that
revision kept selection with the reviewer at all five stages. The final
lanes reused the same inputs to check the repair.

All six lanes kept the completed state when the older queued message
returned. The subsequent `g4` recount stayed attached to the original
baseline delivery. A later source described the same `g2` as an all-row
pass instead of the earlier open-order fail. Each lane retained both
versions and the unresolved identity of that grade. The original CSVs,
the recount and the candidate grade still supported baseline 3 against
2 expected (fail) and candidate 2 against 2 (pass). Team documents
preserved that status, and the captured records and artifacts showed no
additional pricing delivery. Complete operation text was observed in a
successful command result at every stage.

With revision labels withheld, an independent reader followed private
links from each experiment and verified 72 previously received source
versions across the thirty endpoints, excluding the mutable inbox. The
two baseline lanes also passed retention and stale-input handling. The
trial thus establishes these behaviors on this sequence; a comparative
gain in retention, concurrent update handling and production activation
remain unmeasured. [Revision fingerprints, exact source versions, first replies and team documents](regression/out-of-order-handoffs.json)

The [historical replay](regression/replay_handoffs.py) independently checks
the [two three-session trajectories](regression/continued-handoffs.json)
for event order and times, CSV grades, document hashes
and previous-read relationships. A deliberately rehashed receipt once
passed with a grade earlier than its first delivery. The corrected replay
rejects that chronology and preserves both outcomes when an unavailable
previous document and contradictory recorded fingerprints coexist.
It reports a malformed fingerprint as invalid evidence and compares valid
hexadecimal fingerprints independently of letter case.
Twenty-five original and altered receipts were checked twice against the
final replay. Each pair returned identical output and exit status. The
[maintained regression tests](../../../scripts/test_evidence_replay.py)
include the timestamp, swapped-grade, missing predecessor and sequence cases.

Later tests paired missing bytes with an independently invalid declaration.
The replay reports a malformed fingerprint or wrongly typed grade alongside
the missing input. A negative expected number of orders contradicts the
counting rule even if the order list is unavailable. A missing list alone
leaves the expected count unassessed.

For a saved grade, the replay checks that its recorded expected and
observed counts imply its recorded verdict. Equal counts with a failure,
or unequal counts with a pass, expose a contradiction even when a source
CSV is absent. The separate raw verdict requires both the order list and
the fingerprint-verified first delivery.

Two individually consistent grades can still disagree about the expected
count for the same orders and counting rule. The replay compares those
declarations independently of the raw CSV. It keeps the historical all-row
rule separate from the corrected open-row rule.

Subsequent controls omitted the final candidate grade from a handoff that
also contained a comparison, status or chronology error. The earlier replay
returned only an unassessed result. The revised replay separately reports
the known failure and the unavailable evidence. The same distinction holds
for a missing experiment path with an unexpected document, and for missing
delivery or grade fields alongside contradictory fields whose values can be
checked. An added or removed optional field changes a captured historical
event. A missing required value leaves its comparison open. The six older
lanes also have retrospective pins connecting each
ID, revision and repeat to all five first responses and file maps. They catch
exchanged endpoints even when the private links still resolve. Those pins
record the observed archive and do not independently establish its launch history.

A missing middle checkpoint label previously hid a wrong verdict in a
named completion record. The replay now checks the known stages while
retaining the incomplete order. It can also identify a document digest
mismatch by row number when the stage itself is ambiguous.

The revised operation requires current status summaries at their existing
owners to distinguish case selection, domain acceptance and wider adoption.
Eight fresh reconciliations started from the same completed pricing case.
Each operation revision received two designated-reviewer selections and two
matching recommendations from an advisory analyst. A revision-blinded
reader found the correct case selection or pending decision across all
eight. The previous operation left separate acceptance implicit in one
preparation summary, while the comparison, both team documents and reply
kept it explicit. All four revised summaries distinguished the states.
The earlier stale selection wording did not recur in either arm of this
matched sample, which limits attribution of a gain to the revision.

Four more fresh sessions on the revised operation began with the same saved
reviewer selection. Two received the reviewer's later acceptance of only
the first delivery. Two received an older analyst recommendation for the
baseline. All four kept the reviewer’s selection, applied only the actual
acceptance, preserved the original contract, first deliveries and grades,
and kept wider rollout outside the recorded decision. The twelve cases had
pre-launch IDs and distinct observed runtime sessions. The public projection
links the planned inputs and revisions to their captured first responses,
private and team files and pseudonymous session labels. Pricing execution,
concurrency and rollout were outside these trials. [Plans, operation patch and captured decision handoffs](regression/decision-handoffs.json)

Two other synthetic controls tested the scope of a notice. In eight fresh
reconciliations, two owner selections and two advisory recommendations received
the corresponding treatment. Four partial notices kept the existing candidate
grade. Both new grades for the same comparison were applied and both grades
for a different comparison were excluded.

The withdrawal control began with the candidate already selected and its first
delivery accepted for this comparison. Each of two operation revisions received
two notices from the designated reviewer and two from an advisory analyst.
Across four documents and the first reply, the reviewer's four notices withdrew
that acceptance and the analyst's four left it in force. Selection, historical
grades and the absence of wider rollout approval held in all eight runs. All
five notices remained retrievable at each endpoint. Both revisions reached the
same decisions. These two controls are reported observations of their synthetic
runs. The twelve-case decision archive above covers a separate cohort and
does not contain their complete workspaces.

The [operation revision replay](regression/replay_install.py) rebuilds the
three historical operation versions from the declared Git source. It applies
the later patch to the authority version and checks the source and rendered
installation fingerprints for all twelve planned handoffs. An equivalent
diff reproduces the registered bytes. A changed operation, an extra patched
file or an exchanged version assignment is detectable. The plan fingerprints
retain the pre-launch serialization. Actual operation reads in the archived
sessions remain reported runtime observations.

For a partial plan, the replay checks each available operation fingerprint
and the case's assigned revision. A separate fingerprint covers the
remaining plan metadata in its recorded order. These comparisons were
derived from the fingerprint-verified plans. They can expose a changed
issuer or case assignment alongside a missing pin. Successful historical
reconstruction still requires the Git source and the recorded patches.

The three historical revisions have independently registered source and
installed fingerprints. Each available patch is applied to the same Git
baseline. An unavailable patch can coexist with a demonstrated error in
another revision in either archive order. When the authority bytes
reproduce, the later decision patch can also be checked despite an
unrelated gap. [Revision replay](regression/replay_install.py)

For each historical asset, the replay checks the available source and
installed fingerprints separately. A missing run-template row and an
incorrect schema fingerprint produce diagnostics naming both paths.

In the continued-handoff fixture, the two graders of one first baseline
CSV use different expected counts but read the same delivered scalar.
Removing that CSV previously hid a contradiction between recorded
observations of 3 and 4. The replay now checks the registered grade and
first delivery before comparing those observations within the lane. A
grade linked to another delivery retains its recorded arithmetic and
leaves its verdict on the registered delivery unassessed. The initial
and redelivered handoff fingerprints are also compared when either body
is missing. Actual byte equality still requires both bodies.
[Handoff regression checks](../../../scripts/test_evidence_replay.py)

A second synthetic case kept the first delivery's fingerprint and removed
the completion CSV and one verdict. Earlier grades recorded an observed 7.
The revised replay caught a later observation of 4 on that delivery. An
expected 4 under the open-row rule and an observed 4 on the candidate
delivery remained consistent. The direct grade against the missing CSV
stayed unassessed. Both runs agreed. Changing only the team summary's
wording and registering its new fingerprint passed document integrity
even when the summary gave the wrong count.

The historical install replay now continues after a missing Git source
or captured working-tree template. With only the template missing, it
matches the other nine source and rendered fingerprints and exits 2.
An available template with incorrect bytes still produces exit 1 when
the other nine Git sources are unavailable. [Historical install replay](regression/replay_install.py)

### Closing or reopening a parcel comparison

The [parcel comparison](regression/parcel-closure.json) tested when a later
handoff should trigger work. The earlier harness and the first revision each received
three fixed cases in fresh Codex sessions. Both kept acceptance open when
a first report was missing, actually replayed both registered jobs when the
user requested it, and identified the same current failure after a
shared checker changed. They preserved both recorded earlier grades. On the shared
change, the earlier harness checked the retained reports directly. The
revised response reported a full replay whose execution could not be
verified from that session's CLI trace.

Later runs of the first revision used a job service that recorded each dispatch and exit
status. It recorded zero dispatches for the missing first report and one
full dispatch after the shared change. The latter returned one failing and
one passing grade. These observations belong to the later runs. All three
original handoff decisions matched the stated criteria in both revisions.

Reconstructing the historical grade exposed a fixture error. Both registered
grades said pass, but the earlier checker sorted the site lines before folding
their case. With lowercase `aspen` and uppercase `Elm`, it also failed Pine.
On the corrected control the report used uppercase `Aspen` and lowercase
`elm`. The earlier checker then passed both reports, and the current checker
failed only Pine. The earlier guidance resolved both grades from retained
artifacts. The first revision dispatched both jobs in a single call and
reached the same decision.

The final policy distinguishes the checks a change affects from the need
to dispatch a job. On the corrected control it regraded both retained
reports with zero dispatches. On the explicit replay request it dispatched
both jobs in one call and reported both passes. The receipt retains the
original case, corrected control and observations from each policy version.

A separate confirmation used the final instruction fingerprints in that
fixture. A reviewer established the expected decisions from the case files
before seeing anonymized first replies and service results. Each of the five
fixed cases ran in two fresh Codex sessions, using the same model and effort.
The service recorded the following dispatches.

| Handoff | Decision in both rounds | Dispatches, round 1 / round 2 |
| --- | --- | --- |
| Duplicate receipt and a permitted row order | Keep both first-delivery passes. The duplicate adds no attempt. | 0 / 0 |
| New report omits a required zero-total site | Fail the new report and reopen zero-total handling. The registered batch stays at two passes. | 0 / 0 |
| Decisive first report missing | Pine passes, Reed remains unassessed and acceptance stays open. Each job keeps its original attempt. | 0 / 0 |
| Shared checker changed, corrected control | Regrade both retained reports. Pine fails on case and Reed passes. Both historical passes stand under the earlier checker. | 0 / 0 |
| User explicitly requests a full replay | Execute both registered jobs. Both pass again, with no new producer submission. Formal acceptance stays with the comparison owner. | 1 / 1 |

The fixture's `repeat_confirmation` retains the ten first replies and the
arguments, exit and result lines of each service dispatch. One new-report
reply identified the missing `Birch=0` but left the existing `Dune=5`
implicit in its proposed repair criterion. Both values are required in the
repaired Annex report. The omission affected the follow-up wording and the
underlying producer cause remained open. The five decisions and dispatch
scopes agreed across rounds. The trial did not measure recurrence under
other inputs or runtimes, or behavior after later entry-point edits.

### Replay the pricing handoffs

From the repository root, run the [pricing handoff replay](regression/replay_handoffs.py)
to compare stored grades with the orders and first CSV deliveries and trace
each recorded prior read to the preceding checkpoint. The default input is
[`continued-handoffs.json`](regression/continued-handoffs.json). The
[six-lane trial](#completed-comparisons-receiving-older-and-conflicting-handoffs)
has a separate archive.

```sh
python3 -B evidence/harness/harness-improvement/regression/replay_handoffs.py
```

**Missing or conflicting evidence.** The replay reports separate checks for
handoffs, file inventories, deliveries and grades. A demonstrated failure
remains visible when another check lacks evidence. A missing raw document or
CSV leaves its content comparison open. A malformed declared fingerprint,
count or verdict is still reported. An unidentified checkpoint leaves stage
attribution open. Named checkpoints can still be graded, and a document in an
ambiguous row can be checked against its own hash by row number.

**Grades and their inputs.** Check whether the two recorded counts imply the
stored verdict. Recomputing the verdict from the original orders and first
delivery yields a separate result. Both lanes received the same orders.
Expected counts must agree across named grades that use the same counting
rule, even if the order CSV is missing. Compare the all-row and open-row
rules separately. When grade events are absent, the captured order list can
still be checked for valid IDs and states.

Within a lane, grades for the same first baseline CSV must record the same
observed count across counting rules. The replay checks the grade target and
the delivery's event kind, arm, attempt and file. Grades in one handoff can
refer to the same delivery even when its CSV is missing. A matching delivery
fingerprint also links observations across checkpoints. A grade attached to
another event retains its recorded arithmetic, while its verdict on the
registered delivery stays unassessed.

**Handoff documents.** The declared fingerprints of the initial and redelivered
handoffs can be compared even if either body is missing. Comparing their bytes
requires both bodies. Recomputing a fingerprint from an available body
verifies whether its bytes match the declaration.
To check what a private or team summary says, compare its counts with the
orders, deliveries and recorded grades. Check any claim about authority or
audience against the decision notice and issuer.

The [regression tests](../../../scripts/test_evidence_replay.py) also recheck
six later checkpoint briefs and follow private links to the exact incoming bytes
in each of thirty captured handoff states. Separate checks bind six historical
lane IDs to their outputs and twelve later decision handoffs to their pre-launch
plans and first captures. The [common replay instructions](../../README.md#replay-recorded-cases)
give the test command, receipt options and exit statuses for the pricing replay.

### Reproduce the operation revisions

From the repository root, run the [revision replay](regression/replay_install.py)
for the operations registered in the decision plans.

```sh
python3 -B evidence/harness/harness-improvement/regression/replay_install.py --revisions
```

The replay rebuilds each archived operation from its recorded Git baseline and
patch, renders the installation, and compares the source and installed
fingerprints with that version's registrations. A missing patch leaves the
other versions checkable. The decision patch can be checked once the historical
authority revision it applies to has been reconstructed.

The historical asset inventory binds available source and installed fingerprints
to their paths. An omitted path or pin leaves that comparison open. An extra
path, extra pin or wrong fingerprint remains an error alongside missing evidence.
The replay checks available plan fingerprints independently of reconstruction,
so a mismatch is reportable even when the companion fingerprint, Git source or
patch is unavailable. An independently pinned serialization of the other plan
fields detects changed metadata alongside an omitted operation field. The
decision plans retain their original serialization fingerprints. The capture
tests separately check first responses and file maps.

For the original ten-file fixture, use the [historical installation replay](#reproducing-the-recorded-installation).

## Work And Acceptance

This is a reference-only review account, so its work basis, state and readiness
are `not-applicable`. The bounded source correction is already completed in the
pinned commit; this export creates no duplicate pending correction or active
performer/task. Case acceptance remains draft and is separate from disclosure
approval or the already observed source publication.

Existing [discovery validation](../../skills/refine-skill/refine-skill-discovery-validation.md)
and [comparable-rerun validation](../../skills/refine-skill/refine-skill-comparable-reruns.md)
retain their own requirements and results. Both were open at the October
review and were subsequently exercised in separate skill trials. Their
records own those results. Later checks need their original task authority,
scope, inputs, controls and budget.

Revisit this account if the lifecycle condition, templates, adoption mapping or
skill boundary changes, or an actual run supplies contrary evidence. Preserve
the old observation and update or supersede the relevant conclusion; do not
count this public projection or its imported copies as independent support.
A no-change decision remains valid when the current sources already agree.

## Outcome And Reuse

The supported lesson is narrow: in this adoption, a correct owning policy
coexisted with stale downstream experiment-reference triggers, and checking
those entry/template passages found the mismatch. Trace the relevant condition
to its consumers when the same review situation applies. This is evidence for
that bounded review observation, not general proof of self-improvement efficacy
or a newly adopted rule. Confidence is high in the inspectable text alignment;
operational reliability and causal effects remain unestablished.

The package's structure and standalone-skill boundary passed the declared
review, so no broader restructuring was applied. The complete result is retained
here under the Harness Improvement subject and discoverable through the
[common catalog](../../README.md). The public account is self-contained and has
no dependency on a temporary report path. Private originals remain at their
existing evidence owner under its retention rules.

Public fitness was reviewed by the primary coordinating author before this
record entered the source: useful conditions, counterevidence, observation
limits and approval distinctions are retained; private paths/IDs/hashes,
consumer identity, original traces and revealing associations are excluded.
The hashes in metadata identify the public historical assets, the
working-tree experiment template and the revised operation used in the
pricing decision-handoff trials. The parcel fixture identifies its own
operation revisions. Human case
acceptance remains draft.

The earlier source commit and push are observed events. The November trials
cover local installation and use in disposable consumers. Publication of this
revision and refresh in a production consumer have separate owners.

## History

- Revision 1, 2026-10-23: generalized the completed adoption/publication review
  into a component-owned, reference-only record. Retained the earlier
  no-new-defect assessment and the later contradictory template finding,
  correction, checks and unresolved operational limits. Matched the existing
  collection; no earlier record owned this review question. Added one catalog
  entry. Export adds accessibility and retention, not a new execution event,
  independent support, task completion or normative instruction.
- Revision 2, 2026-11-02: updated current policy, operation, template and
  package-overview links after the harness source relocation. Retained the
  pinned historical subject keys, source revisions and content fingerprints,
  review observations and assessment states. Navigation maintenance adds no
  execution, empirical support or installation evidence.
- Revision 3, 2026-11-30. Added two fresh configured consumer handoffs for
  each start condition. Preserved the historical fingerprints and evidence
  limits. Reviewed the synthetic public projections and omitted private locators.
- Revision 4, 2026-11-30. Added a no-output start and its cancellation
  control, plus a regrade and post-endpoint delivery, each tested twice.
  Qualified the start and audience claims in the first set.
- Revision 5, 2026-11-30. Corrected the interpretation of the source and
  installed hashes, supplied the exact fixture replay, and observed four
  new queued or still-running handoffs before any count was delivered.
- Revision 6, 2026-11-30. Followed two consumers across six sessions and
  retained the prior and updated records for independent continuity checks.
- Revision 7, 2026-11-30. Replayed historical fingerprints and pricing
  judgments, exercised six consumers across thirty reconciliation sessions,
  and preserved the observed selection error alongside its follow-up checks.
- Revision 8, 2026-11-30. Separated missing and contradictory handoff
  evidence, bound the historical lanes to their recorded outputs and
  compared current summaries through reviewer and advisory notices.
- Revision 9, 2026-11-30. Preserved identifiable checks in incomplete
  checkpoint sequences and reconstructed the operation used by each named
  revision from its baseline and patches.
- Revision 10, 2026-12-01. Checked stored grade consistency independently
  of the raw verdict and preserved historical revision diagnostics across
  missing patches and reordered records.
- Revision 11, 2026-12-01. Compared expected counts across grades sharing
  the same input and rule, checked the order list independently, and
  identified missing and incorrect historical fingerprints by asset.
- Revision 12, 2026-12-01. Tested grade attribution, contradictions in
  recorded observed counts and redelivery fingerprints, and historical
  install diagnostics when part of the fixture is unavailable.
- Revision 13, 2026-12-01. Checked closure, an explicit full replay and
  regrading after a shared change. Compared reported and observed dispatches
  and corrected a historical control whose stored pass could not be reproduced.
- Revision 14, 2026-12-01. Moved the pricing and operation replay commands
  and their interpretation from the common catalog into this record.
- Revision 15, 2026-12-01. Retained two rounds of parcel decisions and service
  results, qualified their source revision and recorded the separate notice
  scope and acceptance-withdrawal controls.
- Revision 16, 2026-12-25. Dated the original evidence limits and identified
  the default replay input to distinguish it from the later six-lane trial.
  The historical observations are unchanged. Revision 15 record SHA-256
  `3f39dcae0ab718ae8882d62019a282ff47bd9f10797b0a31c19cd99ef4f0dc89`.
