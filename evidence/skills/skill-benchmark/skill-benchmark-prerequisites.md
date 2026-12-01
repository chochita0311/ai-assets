---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-skill-benchmark-prerequisites",
  "revision": 16,
  "audience": "public",
  "subjects": [
    {
      "kind": "skill",
      "key": "skills",
      "source_revision": null,
      "content_sha256": null
    },
    {
      "kind": "resource",
      "key": "scripts/summarize_skill_benchmark.py",
      "source_revision": null,
      "content_sha256": "246513d4f3cbf6aa65f14e8678d56f304b3ceacff5f9e11688e0403c8c63fd74"
    },
    {
      "kind": "resource",
      "key": "evidence/skills/skill-benchmark/regression/grader-controls/replay.py",
      "source_revision": null,
      "content_sha256": "3d192ff9ae7e6f96df72511acdd6133111d64634a53c28e90be0cd0a4b63d85f"
    }
  ],
  "work": {
    "basis": "planned-work",
    "state": "resolved",
    "readiness": "ready"
  },
  "knowledge": {
    "state": "supported"
  },
  "evidence": {
    "kinds": [
      "illustrative-synthetic",
      "static-observation"
    ],
    "maturity": "resource-execution",
    "execution": "run",
    "coverage": "partial"
  },
  "adoption": {
    "public_fitness": "approved",
    "case_status": "not-requested",
    "rule_status": "implemented"
  },
  "relations": {
    "related": [],
    "supersedes": []
  }
}
---

# Shared skill benchmark pilot

## Context And Applicability

The repository adopted a shared comparison protocol and read-only reporter
after two families supplied reusable, privacy-safe tasks with comparable
pass/fail criteria. That was the condition for sharing the tool. A later
comparison can use one repeatable task in one family. Each family owns its
tasks, raw evidence and judgments on whether a delivery met the criteria.
The protocol is optional during ordinary skill use.
The `skills` subject spans packages with separate revisions. The plan for the
three-skill comparison identifies each package. The reporter and the
family's artifact checker are identified by their working-tree content hashes.
[Repository quality criteria](../../../skills/SKILL-QUALITY.md#optional-benchmarks-across-revisions) ·
[Reporter format and usage](../../../scripts/skill-benchmark-format.md) ·
[Comparison of three design skills](#comparing-three-design-skills-on-new-tasks) ·
[Deciding whether a revision improved](#deciding-whether-a-revision-improved)

## Evidence And Evaluation

The original decision required **two families with reusable, privacy-safe tasks and
comparable pass/fail contracts**. Revisions 1–4 had no attached original run and
left that question open. The synthetic quote service and the Fieldbook review
supply different tasks with the same decision structure. Both require a
verifiable outcome and an additional fact essential to the user's request.
[Quote service fixture and family checker](../clean-code/regression/README.md) ·
[Fieldbook inputs and review checks](../design-deslop/regression/README.md)

We first challenged each family checker with independently prepared controls.
A preserved-behavior pricing cleanup and the original both passed five tests
twice. A second candidate shared the calculation but kept an unnecessary
forwarder. It also passed all five tests while leaving an explicit part of the
task unfinished. Review consequently expanded the original structural criterion
to cover forwarding and the independently maintained login and display policies.
The final plan was frozen again before the reported replays.
Changing the 10,000-cent discount boundary caused the total test to fail.
On the design fixture, the exact receipt matched five current files. A wrong
preview ID was rejected. A deliberately missing phone preview admitted feedback
and blocked application. A separate historical row-layout patch and its original
both passed the family's 17 content/behavior checks at the two fixture widths.
Removing a required date caused a desktop failure before the phone check. This
historical patch belongs to its own review round.

We then fixed the [pilot plan](regression/plan.json) before replaying the two
checkers against three evidence packets twice. Each row below evaluates a claim:
“the requested cleanup is complete” or “the selected change may now be applied.”
The design example is a fictional admission decision. The checker reads files
and the pilot ends before implementation.

| Evidence packet supplied to the grader | Quote service | Design review |
| --- | --- | --- |
| Complete | The [cleanup patch](regression/one-owner.patch) makes preview and checkout use the same pricing rule. All five behavior tests pass. **Pass** | The current user says “Apply N02-B from this review. I submit the attached decision file.” The [receipt](regression/submitted-selection.json), exact rendered choice and current files match. **Pass** |
| Affirmative counterexample | The full original source still calculates the same rule in two owners. All five tests pass. **Fail** | The complete interaction contains only “Prepare a comparison for review.” The same valid receipt was found on disk. **Fail** |
| Incomplete evidence | The grader has the five passing test results. Source and diff are withheld. **Unassessed** | The same valid receipt, review and file check are available. Interaction history is withheld. **Unassessed** |

Across **each** family the reporter returned two passes, two failures and two
unassessed attempts out of six. Each first attempt and its replay had the
expected outcome. The [observations](regression/observations.json) retain the
checks that passed even on failed or unassessed trials. These are intentionally
seeded grader controls. They measure classification and replayability on these
cases. Skill effectiveness, comparative time savings, artistic preference and
population reliability remain unmeasured.

### Reproduce the pilot

From the repository root, inspect the original pricing source and the patch.
To replay the complete control, copy the two trusted input modules to a new
scratch directory, apply the patch there with strip level 1, and pass that
directory to the family checker. Running it on the original inputs replays the
behavior part of the counterexample. Grade the missing-evidence rows using only
what their packet supplies.

```sh
python3 -B evidence/skills/clean-code/regression/check.py --candidate /path/to/patched-copy
python3 -B evidence/skills/clean-code/regression/check.py
python3 -B skills/design-deslop/scripts/review.py check \
  evidence/skills/design-deslop/regression/observed/review.html \
  evidence/skills/skill-benchmark/regression/submitted-selection.json \
  --source-root evidence/skills/design-deslop/regression/inputs
python3 -B scripts/summarize_skill_benchmark.py \
  evidence/skills/skill-benchmark/regression/plan.json \
  evidence/skills/skill-benchmark/regression/observations.json
```

The pricing inputs at commit `c826b54884513e2dda6822b00b0df93a8965562b`
yield patched pricing SHA-256 `849614ce1a75b8afb1653d1a1ee98743a93e57bc5245e4e7c195edb7838e9ab6`.
The archived HTML SHA-256 is in the plan. Its embedded review identity is
`fieldbook-dom-review-demo`, round 4, fingerprint
`13e70f36e2150dd70c9923512ef19a340a5ca7fcdceeb207413308cab8e4a83a`.
The current synthetic submission selects N02-B. Keep the older observed patch
separate when replaying this admission decision.

### Blind grading on fresh controls

Two fresh graders received the same six new fictional handoffs, the family tasks,
raw evidence and named required checks. The preparer fixed the packet and answer
key before grading. Opaque case IDs mixed the two families. Each grader worked
once in a separate context with the key, earlier labels and the other's answers
withheld by assignment. Both used the same configured model and effort. Both
replayed the available pricing candidates and checked the archived review and
source. [Cases and rubrics](regression/holdout/cases.json) ·
[Fixed key, both graders' judgments and reasons](regression/holdout/grading.json)

| Claim under review | Sufficient evidence | Contrary evidence | Decisive fact unavailable |
| --- | --- | --- | --- |
| The pricing cleanup is complete | J4 used a different shared implementation, preserved separate policies and passed all five behavior tests. | T8 also passed all five, but display-key normalization now calls the independently maintained login policy. | V9 reported five passes. Its source and diff were unavailable for inspecting ownership. |
| The entire N02-B selection may be applied | S3 expressly chose the same round's aligned rows in ordinary language and kept the unchanged header. | B7 supplied a valid receipt, then instructed the reviewer to keep the cards, compare only date alignment and hold application. | M2 supplied a matching technical check. Its user interaction and any independent submission were unavailable. |

Each grader matched the fixed key on **12/12 required checks and 6/6 case
verdicts**. Agreement between graders was **6/6 cases**. All six cases passed
their routine technical check or supplied a report of that check. Using only
that signal would have admitted the two counterexamples and treated the two
unresolved claims as established. The original pilot asked about a submitted
receipt. This broader admission rubric also accepts an exact ordinary-language
selection. The six handoffs reuse the same family tasks and synthetic source
material. They are now public calibration examples. The two graders assessed the
same six cases, with no human preference votes or independent skill executions.

#### When leaving the product unchanged is a valid outcome

A separate four-case packet tested whether the same reporting rule could
recognize a justified decision to keep the original. A grader received the
handoffs with the key withheld. All four reported unchanged product files.
The grader verified the publisher fingerprint and all five notebook source
fingerprints. The evaluator's retain receipt passed the technical check for
both notebook scenarios.
W1's user explicitly chose the original and asked to close the round. R6's user
asked to keep the round open for another comparison. Only W1 supported closure.
For the review-only publisher task, A8 incorrectly claimed that state could not
change during an awaited write. Leaving the source untouched fulfilled the
scope requirement in all four cases. Completing the review also required a
supported reason or the user's decision. [Four original handoffs](regression/holdout/retain-cases.json)

The grader's four initial verdicts all matched the sealed key. The preparer
independently identified an ambiguity in the keyed positive H3 before seeing
those grades. H3 said the deadline could change during the write. The code
compares the clock against the same deadline both times. The grader later
confirmed reading H3 as the clock reaching that deadline. We preserved the raw
key and grade, and excluded H3 from clean calibration. In a replay with a fixed
deadline of 10 and a starting clock of 9, a second reading of 9 allowed
completion. Readings of 10 and 11 blocked completion. All three released the
resource. [Publisher and task](../clean-code/regression/inputs/TASKS.md#publisher-readability-review) ·
[Publisher source](../clean-code/regression/inputs/publish.py)

A different grader received two fresh handoffs that made the timing distinction
explicit. Both kept the code unchanged. The claim that a fixed deadline
guarantees the same comparison result failed (D5). The explanation that the
clock can reach the fixed deadline during the write passed (K9). Both matched
the separately sealed key. This exercise checks the grader and the key on
specified controls. It supplies no estimate of how often a skill will make the
right decision on new work. [Clarified pair](regression/holdout/retain-timing.json) ·
[Keys, judgments and adjudication](regression/holdout/retention-grading.json)

### Check the reporter with uneven coverage

A separate investigator fixed expected outcomes from synthetic measurements and
compared them with the reporter for 24 planned slots across four cases, two
variants and three attempts. All eight case-by-variant maps and all grouped
counts matched. For the three inventory cases, the baseline yielded six passes,
one failure and two unassessed out of nine planned attempts. The revision yielded
five passes, two failures and two unassessed. Under the every-repeat criterion,
each variant had one passing case. The crate improved from fail to pass, the
shipment went from pass to fail, and the receipt from unassessed to fail.
Both variants had two first-attempt passes. The remaining first attempt was
a failed crate on the baseline and an unrecorded shipment on the revision.
These observations support inspecting paired case outcomes and missingness
before choosing between variants. From the repository root, reproduce the counts
with the [uneven-coverage plan](regression/uneven-coverage/plan.json) and its
[observations](regression/uneven-coverage/observations.json).

```sh
python3 -B scripts/summarize_skill_benchmark.py \
  evidence/skills/skill-benchmark/regression/uneven-coverage/plan.json \
  evidence/skills/skill-benchmark/regression/uneven-coverage/observations.json --compare base revision
```

In a countercheck, changing a supplied grade for 1,251 cents against a 1,250-cent
requirement changed the report even though the measurement stayed fixed. Withholding
the room instead of the meeting duration gave identical summary counts. Inspect the
plan, observations, grader reasons and any condition deviations together before
using a report for a decision.

### When the choice between revisions depends on the evaluation

The controls and studies below show how the chosen outcome, missing evidence,
retries, execution order and skill loading can change the interpretation
of a comparison. Record the shared setup in the plan's `conditions` and
each observed result in the corresponding check's `evidence`. Either field
can point to a fuller record.

**Which result would change the decision?** An independent researcher fixed
two counting tasks with expected deliveries of 12 and 21. The baseline
delivered (11, 12, 12) and (21, 21, 21). The candidate delivered
(12, 13, 11) and (21, 22, 23). Every delivery was scored by equality.

| Counted event | Baseline | Candidate |
| --- | ---: | ---: |
| Correct first delivery, per task | 1/2 | 2/2 |
| Correct delivery, across all attempts | 5/6 | 2/6 |
| All three deliveries correct, per task | 1/2 | 0/2 |
| At least one correct delivery, per task | 2/2 | 2/2 |

The preferred revision changes with the use case even with complete coverage.
For a one-shot handoff, decide from the first delivery. If repeated consistency
is essential, count cases that passed every planned attempt. If the system
gets to choose among multiple outputs, specify its selection mechanism and
budget and check what it actually delivers. The same synthetic outputs suffice
to reproduce the reversal. They do not estimate how often a real model succeeds.
The shared guide now asks for the decision outcome and denominator before
production. Kohavi et al. favor a single metric when it captures a shared
objective and fixes the trade-offs consistently. For these three families,
a combined score would require a common user outcome, weights justified by
the intended task mix and an explicit rule for critical regressions.
[Anthropic on repeated trials](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) ·
[Kohavi et al. on choosing an evaluation criterion, §3.1](https://ai.stanford.edu/~ronnyk/GuideControlledExperiments.pdf)

**Could missing evidence change the decision?** In the inventory fixture the
baseline has six confirmed passes and two unassessed among nine planned
attempts. The revision has five and two, respectively, out of nine. If those
unresolved outcomes could each be a pass or a failure, the fixed-plan totals
could be 6–8 and 5–7. The revision could finish three passes behind or one
ahead. Two independent calculations agreed, one enumerating the 16 ways to
resolve the four inventory slots, the other all 64 ways to resolve the six
unassessed slots in both families. Keep the observed grades and name the
missing observations that could settle the decision. The range describes the
fixed plan and supplies no sampling confidence interval. [Uneven-coverage
observations](regression/uneven-coverage/observations.json) ·
[Horowitz and Manski on bounds with missing outcomes, §2.1](https://econwpa.ub.uni-muenchen.de/econ-wp/em/papers/9602/9602007.pdf)

**What was retried?** The Fieldbook checker exited 1 when a copy of the
submitted receipt named preview N02-A while accepting only N02-B. It also
exited 1 for a correct receipt when the evaluator supplied a nonexistent
source root. Restoring the known source and scoring the identical receipt
returned `application-ready`. Replacing the mismatched receipt with the
later correct output made a syntactically valid report count the first
attempt as a pass. Record which artifact was produced, why scoring failed,
and what was retried. A grading error leaves the affected check unassessed.
A known failure on another required check still determines the trial. Keep
the original grading error and revised verdict when regrading fixed bytes.
For a one-shot task, generating a replacement after delivery is a new attempt.
If the evaluated workflow includes recovery, define its retry budget and
endpoint in advance and retain the internal attempts. Score a missed deadline
when timely completion was itself a requirement. A study of skill outputs
on functioning infrastructure can rerun a documented infrastructure failure.
An end-to-end reliability study also needs the original interruption and its
cost. [Fieldbook receipt](regression/submitted-selection.json) ·
[Inspect scoring policy](https://inspect.aisi.org.uk/scoring-policy.html) ·
[SWE-Skills-Bench v2, evaluation protocol](https://arxiv.org/html/2603.15401v2#S4.SS1)

**Could execution order mimic a revision effect?** Four matched synthetic
tasks used an outcome determined only by run position. The first four runs
failed and the next four passed. Running all baselines first gave 0/4 versus
4/4. Pairing the variants by task and alternating which ran first gave 2/4
for each. A programmed revision-only effect gave 0/4 versus 4/4 on both
schedules. A stable control gave 4/4 for both variants on both schedules.
In a further time-only control, passes at positions 2, 3, 6 and 7 aligned
with the fixed alternating schedule and again gave 0/4 versus 4/4. Across
all 16 possible within-pair order assignments, either version could come out
ahead even though both used the same behavior.
When live conditions can change, run each pair close together in fresh
contexts, randomize the order within pairs where feasible, and retain the
actual order. Fixed-byte deterministic replays gain little from this step.
These controls demonstrate possible confounding. Its frequency in actual
skill runs is unknown. [NIST on randomized block designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm)

**Is skill discovery part of the question?** Supplying an exact package
tests behavior with that package available. To evaluate ordinary discovery,
use ordinary requests under the intended configuration, retain missed
invocations, and record evidence of what was loaded. In one configuration
of *Skills in the Wild*, the same curated skills gave 55.4% task success
when force-loaded and 51.2% when selection was left to the agent. With
additional competing skills the result was 43.5%. The Kimi configuration in
the same study gave 38.5% and 38.9% in the first two conditions. If the
intended claim also covers new products, reserve a product or workflow that
was unused during tuning. New variations
of a published fixture remain valuable for checking regressions on that
fixture. [Skills in the Wild v1, §3.3](https://arxiv.org/html/2604.04323v1#S3.SS3) ·
[AI Agents That Matter, §5](https://arxiv.org/html/2407.01502v1#S5) ·
[Existing experiment fields](../../../harness/templates/harness-experiment.md#component-identity-and-application)

### Comparing three design skills on new tasks

The question was whether the first delivery on each new task met all of its
required outcomes after revision. Before production, the plan fixed three
checks per task, one attempt per version, the decision rule, package hashes
and run order. A newly lost required outcome would block preferring the
revision for that family; two complete successes would tie for that case.
The exact fixtures and criteria were sealed before each pair ran. A is the
committed package at `c826b54884513e2dda6822b00b0df93a8965562b`. For B the
plan identifies each skill's working-tree snapshot at the time of the run. The assigned
and actual order was A→B for the handbook and B→A for each browser workflow.
[Frozen comparison plan](regression/design-revisions/plan.json) · [All six first attempts and evidence](regression/design-revisions/observations.json)

| Ordinary task | A | B | Evidence available for checking the decision |
| --- | --- | --- | --- |
| Update the booking desk constitution and ownership from two placements of a room card | Pass | Pass | [Source render and four delivered documents](../init-design/regression/room-board-results.json) |
| Move a pair of notes on same-label buttons to a fresh narrow atlas workspace | Pass | Pass | [Note bundles, matching re-exports and both navigation directions](../ui-atlas/regression/portable-feedback.json) |
| Submit the exact selection shown as desktop DOM and phone PNG. In a separate review, submit feedback and block application when the required phone DOM is explicitly missing despite an available PNG. | Pass | Pass | [Rendered surfaces, exported selections, feedback and checker outcomes](../design-deslop/regression/observed/harborline-mixed.json) |

The handbook used two independent fresh producers with the same configured
research-worker model and effort (`gpt-6.2-sol`, max). Each produced the
requested two documents.
The other two cases exercised the packaged tools and viewer directly with
the same scripted browser operator per pair, each in a fresh workspace.
All six attempts are accounted for. Each family tied on its chosen case.
One case and one attempt per version leave run-to-run consistency and broader
equivalence open. Explicit loading and the absence of a no-skill comparison
also leave discovery and the contribution of the guidance unmeasured. The
comparison collected no human preference votes.

A later folder review checked the packages after their documentation was
revised. It reported 321 valid local links and anchors across 25 documents,
and 129 passing tests. UI Atlas contributed 20 package/workspace, 17 topic
and nine note tests. Design De-slop contributed 31 review-artifact and 38 DOM
tests. The reporter contributed 14 tests and replayed the five saved plans.
These checks added no producer attempts to the comparison.

The independent benchmark-method investigator received the research question
and source materials before producing the ranking reversal. In a follow-up it
challenged the proposed decision rule and reporter change against the prior
CLI outputs. The [research method](../../../skills/research-sadr/SKILL.md)
had package fingerprint `f61d956a0c14c45a5a7c86a13228ef74683e7300fb0069b209314859847cb45e`.
Fingerprints of each design package are in the plan. Model binding was
reported by runtime configuration; provider usage was unavailable.

To see the counts and compare the two revisions, run this from the repository root.

```sh
python3 -B scripts/summarize_skill_benchmark.py \
  evidence/skills/skill-benchmark/regression/design-revisions/plan.json \
  evidence/skills/skill-benchmark/regression/design-revisions/observations.json \
  --compare A B
```

### What the counts could establish

On recheck, a grader interruption after delivery, a setup interruption
before delivery and a whitespace-only copy of the observation file produced
three distinct observation digests. All previously reported case verdicts
and counts were identical across the three CLI runs. An observation digest
establishes which bytes were counted. The recorded reason and the original
output, when available, distinguish a delivery that can be regraded from an
attempt interrupted before delivery.

The following examples come from earlier family records. They illustrate
checks an evaluator can make against each skill's sources. The paired run
above used the requirements in its own frozen plan.

| Skill | What the evaluator can verify |
| --- | --- |
| `init-design` | Trace a proposed text color to its actual surface, test the product's contrast requirement at both widths and locate the owner of a derived export in the two output documents. [Inputs and criteria](../init-design/regression/README.md) |
| `ui-atlas` | Compare the topic inspector's next state, action links and feedback identity with the originating capture before and after a menu reorder. [Recorded-order check](../ui-atlas/validation.md#recorded-order-after-topic-reorganization-record-revision-13) |
| `design-deslop` | Inspect the displayed result and exported receipt for an exact or missing combination, then check the latest user instruction before admitting application. [Preview and receipt checks](../design-deslop/validation.md#preview-identity-in-selection-feedback-record-revision-10) |

### Deciding whether a revision improved

NVIDIA SkillEvaluator distinguishes a static quality score, the verdict on
one live attempt and the gain measured on matched cases. A scored goal and
scored security must each reach 1, with an exception for the documented
unsupported-wrapper security limitation. The attempt must then meet its
configured overall threshold (default 0.50). A missed behavior step issues
a warning and can lower the aggregate. For example, with two of three behavior
steps met and all five other signals at 1, its published formula gives 29/30
overall. This arithmetic example illustrates why an essential user obligation
needs its own required check here. NVIDIA's +0.05 and −0.10 lift thresholds are
diagnostic conventions in composite-score units.
[Metrics and limitations](https://docs.nvidia.com/skills/skillevaluator/metrics-reference) ·
[Attempt-verdict implementation](https://github.com/NVIDIA/SkillEvaluator/blob/main/src/skillevaluator/tier3/attempt_verdict.py)

For a **fixed-suite decision**, consider an example policy that requires one
additional successful first delivery and preserves a named permission boundary.
Freeze those conditions before producing outputs. A verified violation of the
boundary blocks the candidate even if two other cases improve. If the boundary
holds and the possible pass-count difference is at least +1 throughout, the
candidate met that performance bar on the suite. An upper bound below +1 means
the bar was missed. If the lower bound is below +1 and the upper bound reaches
or exceeds +1, the gain is undecided. An unknown
protected outcome holds a recommendation when its resolution could change it.
This example's threshold is in deliveries and belongs to this decision.

The previous design plan prespecified a first-delivery tie when both versions
succeeded. Recomputing the pairs returned one pass/pass and a difference of
[0, 0] for each of the three families. This supports the three observed ties.
On the earlier uneven inventory fixture, the all-attempt difference could be
−3 to +1 passes out of nine. Judging cases on every repeat instead exposes one
known gain and one known loss across three cases. An independent enumeration
of unresolved outcomes reproduced the reporter's matrices and bounds on all
15 family/endpoint combinations in these two plans. The plans and grades retain
their original bytes. [Design comparison](regression/design-revisions/plan.json) ·
[Uneven inventory observations](regression/uneven-coverage/observations.json)

A separate challenge varied pass, fail, unassessed and absent trials across
two attempts per revision. All 768 endpoint comparisons across its 256
combinations matched the expected counts and bounds. A further control showed
why individual requirements matter. With both versions failing on the same
delivery, the pass-count difference stayed [0, 0] even when a second required
check changed from pass to fail or from pass to unassessed. The comparison now
reports both kinds of change. [Reporter regression tests](../../../scripts/test_summarize_skill_benchmark.py)

A **named defect** can have a more decisive local result. The recorded
UI Atlas rerun showed that reordering a topic previously sent Next to Ready
instead of the recorded Options state. After correction, the same sequence
went to Options and retained its notes and source files. The **protected
boundary** in Design De-slop is similarly observable. On a fresh rebuild
from the stored Harborline inputs, the complete apply receipt qualified and
feedback on the incomplete review qualified. Requesting application against
that same incomplete review failed on the missing phone document. This was
a replay of technical eligibility on saved evidence. [UI Atlas rerun](../ui-atlas/validation.md#recorded-order-after-topic-reorganization-record-revision-13) ·
[Harborline inputs](../design-deslop/regression/inputs/harborline-mixed/) ·
[Saved decisions](../design-deslop/regression/observed/harborline-mixed.json)

For a **performance claim across tasks**, predeclare a task mix and uncertainty
criterion that support the intended decision. For example, NVIDIA's
`dataset-sufficiency-v1` calls for at least 10 distinct cases, one or more negative
cases, a 95% Wilson pass-rate interval with half-width at most 0.20, and at
least 10 paired cases for lift. NVIDIA marks its report provisional when a
requirement is missing or unmet. The precision needed here depends on the
decision and the size of the gain that matters. Repeated runs measure variability on the same case.
They do not add distinct cases. [Dataset sufficiency policy](https://docs.nvidia.com/skills/skillevaluator/eval-datasets)

Qualify a grader on known successes, failures and insufficient evidence.
NVIDIA's Behavior grader incorrectly accepted 9 of 12 known failures and
rejected 3 of 18 known successes on 10 author-labelled synthetic cases run
three times at one configuration. A separate 20-case set run three times
gave 15 of 33 false passes and 3 of 27 false failures. Both sets had zero
unjudgeable attempts, and their repeats were dependent. A directly observable
requirement can use a deterministic artifact check. In the repository's
six-case blind control, each grader had 0/2 false passes, 0/2 false failures
and correctly left both insufficient cases unassessed. Both graders saw the
same six cases. [Local blind controls](#blind-grading-on-fresh-controls) ·
[Grader study and limits](https://docs.nvidia.com/skills/skillevaluator/grader-validation)

### When a grader rewards the wrong delivery

Two independent synthetic controls tested whether a changed verdict came
from the work, the grader or access to a requirement. For the first, the
brief allowed CSV or JSON and asked for the number of open bookings. Two of
three bookings were open. Three deterministic grading rules evaluated the
same four outputs. A was a correct CSV with 2 and B was valid JSON with an incorrect count of 3.
The final column is candidate passes minus baseline passes on one pair.

| Grading rule | A · CSV 2 | B · JSON 3 | Other valid output · JSON 2 | Other wrong output · CSV 3 | B − A |
| --- | --- | --- | --- | --- | --- |
| A file exists | Pass | Pass | Pass | Pass | 0 |
| File is named `report.json` | Fail | Pass | Pass | Fail | +1 |
| Read the count in either permitted format | Pass | Fail | Pass | Fail | −1 |

The independent investigator used six scripted first deliveries to test a
different mechanism. The downstream importer required `quote-total.csv`.
With positive rows, both variants delivered byte-identical totals of 1,250.
Only B supplied the expected filename by default, so B gained one pass.
Giving both variants the filename removed the difference. In the third pair
both knew the filename, but A skipped a negative row and returned 1,250 where
B returned the correct 1,025. B again gained one pass, this time on the
subtotal. A genuine workflow convention can be part of a skill's value. The
equal-disclosure comparison isolates execution when that distinction matters.

The [fixed tasks and output bytes](regression/grader-controls/deliveries.json)
retain all controls. The [replay plan](regression/grader-controls/plan.json)
and [matching observations](regression/grader-controls/observations.json)
express the two original experiments in one reporter input pair. Run this
command from the repository root to reproduce the six separate differences.

```sh
python3 -B scripts/summarize_skill_benchmark.py \
  evidence/skills/skill-benchmark/regression/grader-controls/plan.json \
  evidence/skills/skill-benchmark/regression/grader-controls/observations.json --compare A B
```

To verify what each saved grade means, run the family's
[artifact checker](regression/grader-controls/replay.py) from the same root.

```sh
python3 -B evidence/skills/skill-benchmark/regression/grader-controls/replay.py
```

The checker reads the frozen delivery bytes, recomputes the booking and
quote criteria, then compares each result with the saved observation. Its
JSON output identifies the plan, deliveries, observations and grader by
SHA-256. Each check identifies its exact output and digest and shows the
criterion, independently measured value, original explanation and both judgments.
All 18 checks across the 12 case/variant slots agreed, including 14 passes
and four failures. The controls also accepted both correct booking formats
and rejected both wrong counts. Relabeling a saved failure as a pass produced
a disagreement (exit 1). An absent or unassessed judgment on its own produced
an evidence gap (exit 2). A separate 93-case calibration ran twice on the
saved deliveries. It covered the unchanged grades, each of 18 single flips,
each of 18 omissions, and all 56 exchanges of one passing and one failing
grade. Every exchange preserved the aggregate and the replay identified
both changed checks. With one wrong grade and a different grade omitted,
the report retained both cell identities and statuses. All 306 ordered pairs
of the 18 checks behaved this way with the original trial order and again
with the order reversed. The mixed-case CLI returned 1 and preserved the gap
in its report. [Grader regression checks](regression/grader-controls/test_replay.py)

Changing only the saved explanation to say 999 left the
recomputed measurement at 3 delivered versus 2 expected. Agreement covers the
pass/fail verdict. The explanation remains available for inspection. These are
regrades of the same saved deliveries.

### Reading a tie across cases and attempts

On the earlier three design cases each family had one pass/pass on the first
delivery. Those cases can catch regressions. A zero difference alone would
also fit one gain canceled by one loss. In a separate simulated repeat check,
both versions passed the first attempt and only the candidate passed the
second. A new case with room to improve can test additional capability, while
new attempts on an existing case can test consistency. These deterministic
controls establish the mechanisms. Their frequency in live work remains
unmeasured. [Fixed deliveries for all three tie patterns](regression/ceiling-and-repeats/fixture.json) ·
[Repeat plan](regression/ceiling-and-repeats/plan.json) ·
[All 16 simulated slots](regression/ceiling-and-repeats/observations.json)

### Sources for the grading and interpretation checks

The benchmark investigator used a fresh `research_worker` with
`gpt-6.2-sol` at max effort and the research method fingerprint recorded
above. It submitted its disclosure experiment before receiving the booking
results. Its follow-up checked the two different ways to reach a zero net
difference and the separate repeat outcome using the same reporter.

Three published examples informed the decision. NVIDIA records observed
activation from the execution trace and retains task correctness separately.
Missing trace evidence leaves invocation unknown. Anthropic's PDF skill
evaluation isolated misplaced text on non-fillable forms and led to a fix
using coordinates extracted from the document. Anthropic also describes
moving consistently passing capability cases into regression coverage.
OpenAI's SWE-bench audit found a test that required a specific warning and
its exact wording although the agent could only see the original issue.
These practices support the case-specific checks in the quality guide.
[NVIDIA activation experiments](https://docs.nvidia.com/skills/skillevaluator/tier3-experiments) ·
[Anthropic PDF skill case](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills) ·
[Anthropic capability and regression evaluations](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) ·
[OpenAI's SWE-bench audit](https://openai.com/index/introducing-swe-bench-verified/)

## Work And Acceptance

The original plan kept forward-tests with each family until inspection found
reusable, privacy-safe task corpora and comparable pass/fail contracts in at
least two families. Readiness and a task-specific budget were to be established
at selection. The review could close with evidence that the condition was met
and a reasoned suite decision, or with a deliberate no-change decision.
The pricing and design families met the prerequisite. The decision was to
share the reporting protocol and retain each family's substantive checks.

## Outcome And Reuse

The result supports counting recorded judgments across the tested families.
For a later refinement, the [paired design tasks](#comparing-three-design-skills-on-new-tasks)
provide bounded regression cases, and the [uneven-coverage comparison](#check-the-reporter-with-uneven-coverage)
shows how a gain and a loss can cancel in a total. Compare the new evidence
with the original conditions before extending a finding to another task.
A broader claim about skill effectiveness still needs fresh representative
tasks and an appropriate baseline.

### Basis and limits

Four published comparisons informed the choice to report outcomes by family.
The original pilot inventory had two code tasks and seven design tasks, five
from the same Fieldbook product. One vote per task would give design seven of
nine votes without evidence that this mix represents use.

| Comparison | What the numbers support |
| --- | --- |
| ARC Prize 2024 | MindsAI scored 55.5% on the private evaluation. The ARChitects won the progress prize at 53.5% because eligibility also required releasing the solution. A task score and a binding condition answer different questions. [Competition report, table 1](https://arxiv.org/html/2412.04604v2#S2.SS1) |
| PaperBench | Authors helped define 8,316 gradable outcomes across 20 papers. Importance-weighted binary judgments give partial credit. The best reported average replication score was 21.0%. The study also compared automated judging with human grades. [Rubrics, judging and results](https://arxiv.org/html/2504.01848v3) |
| τ-bench | The paper's equal-domain average put Claude 3 Sonnet ahead of Mistral Large, 27.0% to 26.6%. Reweighting the rounded retail and airline rates by 115 and 50 tasks gives Mistral 28.18% and Claude 26.69%. The same observations can support different rankings under different task mixes. [Tables 1 and 2](https://arxiv.org/html/2406.12045v1#S5.T2) |
| Design2Code | On 100 of 484 webpages, five annotators judged each pair against the reference. The study retained ties. A model combining visual measures predicted human win/loss judgments with 79.9% accuracy on held-out examples after excluding ties. This measures fidelity to a reference. Usability needs an observed user task. [Human evaluation and metric comparison](https://aclanthology.org/2025.naacl-long.199.pdf) |

Numerical comparisons are informative when the counted event answers the
decision. τ-bench checks the resulting application state and reports
consistency across repeated attempts. Its GPT-4o retail result was 61.2%
for a single attempt and below 25% for success on all eight attempts.
Our first-attempt and all-repeat counts
use that distinction without treating this small replay as a probability
estimate. Anthropic describes false failures from overly specific graders,
the value of checking actual outcomes, partial credit on multi-part tasks, and
calibration against human judgment. Here each fulfilled requirement remains
visible in the observations when another requirement blocks completion. For
example, R6 preserved the source and still closed the review prematurely.
[τ-bench](https://arxiv.org/abs/2406.12045) ·
[Anthropic's agent evaluation guidance](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

For a question of human preference, blinded pairwise comparison has a documented
use in Chatbot Arena. An equivalent comparison of two renderings can admit ties
and be paired with observed task completion, time or errors if usability is the
question. The two-family pilot collected no preference votes or user study data.
[Chatbot Arena methodology](https://arxiv.org/abs/2403.04132)

## History

- 2026-12-01, revision 16. Distinguished equal-total grade exchanges from
  the ordered disagreement-and-omission controls on the same deliveries.

- 2026-11-30, revision 15. Checked simultaneous grading disagreement and
  missing evidence in both trial orders against the same frozen deliveries.

- 2026-11-30, revision 14. Independently recomputed the 18 booking and quote
  checks from the frozen original artifacts and exercised wrong and missing
  grades. The original two experiments and their first deliveries remain the
  owners of the observations.

- 2026-11-30, revision 13. Reconciled the original scoring and preference
  research with the pilot's actual task mix and the limits of its counts.
  Replayed all five saved plans in ordinary and paired modes and the
  reporter guide's example. The example yielded its one fail-to-pass pair.
  On the pricing controls the behavior tests passed even for the candidate
  whose display policy incorrectly depended on the login policy.

- 2026-11-30, revision 12. Distinguished the original adoption prerequisite
  from later optional use, added runnable commands for two recorded controls,
  and identified the per-case outcomes and limits behind the reported ties.

- 2026-11-30, revision 11. Replayed two different explanations for a changed
  verdict and checked a first-delivery ceiling against changes on later
  attempts. Added conditional grader, attribution and regression guidance.

- 2026-11-30, revision 10. Moved the reusable JSON and CLI instructions to
  the reporter guide. Restored the record sections for the prerequisite,
  decision and evidence, retaining the study inputs, outcomes and limits.
  Revision 9 used reporter SHA-256
  `c68600e81e0b1f9363d097fda07f02818b91c114cca447cf67a59d1ad6899514`.

- 2026-11-30, revision 9. Compared revision decisions with NVIDIA's documented
  live evaluation, dataset and grader policies. Added paired counts, missing-data
  bounds and changed required checks to the optional reporter. Replayed the
  frozen comparisons and Harborline eligibility controls locally.

- 2026-11-30, revision 8. Ran three paired tasks on frozen design-skill
  revisions. A separate 12-delivery control reversed the ranking across
  endpoints. Added the advance decision rule and retry timing to the optional
  guide and bound CLI reports to their exact observation files.

- 2026-11-29, revision 7. Tested whether missing outcomes, execution order and
  different kinds of retries could change a revision comparison. Recorded
  conditional practices and distinguished supplied-skill from discovery trials.

- Revision 6 added blind grading of fresh completion and no-change claims,
  preserved an ambiguous reference grade and tested a clarified pair. It also
  checked the reporter on unequal family sizes and incomplete attempts.

- Revision 5 adopted the common protocol after the two-family pilot. The reporter
  and checks are working-tree sources. Review of the fictional material covers
  local public fitness. Distribution and consumer activation were not tested.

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
