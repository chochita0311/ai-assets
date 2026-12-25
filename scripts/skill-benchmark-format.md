# Skill benchmark reporter

Run the [reporter](summarize_skill_benchmark.py) with Python's standard
library to count recorded judgments against a frozen plan. Save the two
[input files](#input-files) in the repository root, or substitute the paths to your own
plan and matching observations. From the root, run either command to produce
the ordinary report or a paired comparison.

```sh
python3 -B scripts/summarize_skill_benchmark.py plan.json observations.json
python3 -B scripts/summarize_skill_benchmark.py plan.json observations.json --compare A B
```

For an efficiency study, plan the [resource measurements](#optional-resource-measurements)
before collecting results. The [evaluation prompts](#prompts-for-testing-judgment)
help test whether a change preserves judgment in planning, research, verification
and handoffs.

## Input files

The two JSON examples form a runnable, fictional pair. Save the first as
`plan.json` and the second as `observations.json`. Each object accepts only the
fields shown for that object, with unique keys.

```json
{
  "version": 1,
  "conditions": "Count correct first deliveries. Fixing the total is the minimum gain on this case.",
  "attempts": 1,
  "variants": {"A": "Original revision", "B": "Candidate revision"},
  "cases": {
    "sum": {
      "family": "arithmetic",
      "input": "sum-v1, add 2 and 3",
      "required": {"total": "The delivered total is 5."}
    }
  }
}
```

In a version-1 plan, `attempts` is a positive integer per case and variant.
Name at least one variant and one case. Each variant has a description. Each
case names its family, its versioned input or locator, and one or more required
checks with their acceptance conditions. Use nonempty text for names and
descriptions. The nonempty `conditions` string describes the shared conditions
or points to them. For a revision decision, include the chosen outcome,
minimum gain, protected requirements and evidence needed, or identify their
frozen specification there. Freeze the plan before producing the outputs.

```json
{
  "plan_sha256": "a9cd8ef27cfd8d9d3d749366cd2062b97b0e7030ecd43405d6df427ad8277949",
  "trials": [
    {"case": "sum", "variant": "A", "attempt": 1, "checks": {
      "total": {"outcome": "fail", "evidence": "The first delivery returned 4."}
    }},
    {"case": "sum", "variant": "B", "attempt": 1, "checks": {
      "total": {"outcome": "pass", "evidence": "The first delivery returned 5."}
    }}
  ]
}
```

`plan_sha256` identifies the exact plan file bytes. The example includes a
final newline and uses LF line endings. To obtain the digest of your own plan,
run the following command in the directory containing it.

```sh
python3 -c 'from pathlib import Path; from hashlib import sha256; print(sha256(Path("plan.json").read_bytes()).hexdigest())'
```

A trial identifies one planned case and variant and an integer attempt number
from 1 through `attempts`. Each slot can appear once. Each supplied check
must be declared for that case and needs a `pass`, `fail` or `unassessed`
outcome and a nonempty `evidence`
string describing the observation, its locator or the gap. Keep the original
artifact and grader's reasoning at their evidence owner.

## Reading a report

The reporter groups by family and variant, with planned case and attempt
counts and recorded attempt counts. Under `families.<family>.<variant>.cases`,
each named case maps recorded attempt numbers to verdicts. An omitted attempt
has no entry there and still counts as unassessed in the planned denominator.
A known required failure makes the trial fail. It passes when all required
checks pass. A missing slot, missing check or explicit uncertainty leaves an
otherwise undecided trial unassessed.

| Report field | Unit and rule |
| --- | --- |
| `first_attempt` | One outcome per planned case, taken from attempt 1. |
| `all_attempts` | One outcome per planned case and attempt number, including omitted slots. |
| `across_repeats_by_case` | One outcome per planned case. Any failed repeat makes the case fail. It passes if every planned repeat passes and is otherwise unassessed. |

The output's `plan_sha256` and `observations_sha256` identify both input
files. Exit 0 means the report was produced, including when trials failed.
An invalid input or unreadable file exits 2.

## Comparing two variants

`--compare BASELINE CANDIDATE` selects two distinct names from the plan.
Each family and report field above gets a matrix with baseline outcomes as
rows and candidate outcomes as columns. `planned_pairs` counts cases for the
first-attempt and all-repeats fields, and matched case/attempt slots for the
all-attempts field. The example yields one fail-to-pass pair and a pass-count
difference of +1.

`pass_count_difference_bounds` gives the inclusive minimum and maximum of
**candidate passes minus baseline passes** if unresolved outcomes could pass
or fail. Divide each bound by `planned_pairs` for a rate difference on the
fixed plan. Sampling uncertainty requires a separate estimate.

`check_changes` lists changed required outcomes by case, attempt and check.
A missing check compares as unassessed. Unchanged failures or gaps have no
entry, so inspect the original checks for every protected requirement.
Verifying the identity of a cited artifact, permission to act, grader accuracy,
exposure to earlier answers or the cause of an interruption requires the
underlying evidence. The reporter counts supplied grades and leaves aesthetic
scoring, weighting, model execution and release decisions to their respective owners.

For a decision about a revision, use the [benchmark criteria](../skills/SKILL-QUALITY.md#optional-benchmarks-across-revisions).
The [pilot and subsequent comparisons](../evidence/skills/skill-benchmark/skill-benchmark-prerequisites.md)
retain the inputs, controls, observed outcomes and limitations from earlier runs.
The [booking and quote checker](../evidence/skills/skill-benchmark/regression/grader-controls/replay.py)
shows how a family can recompute its saved grades from the original deliveries.

## Optional resource measurements

Freeze the accounting boundary, required quality checks and acceptable trade-offs
in the plan before comparing workflows. Keep the same task, model settings,
permissions, inputs and grading procedure in each pair. Record cache conditions,
order, interruptions and any differences. Measure the whole task through the
agreed endpoint, including preparation, all workers, verification, retries,
integration, rereads and human corrections. Include failed attempts. Use wall
time for elapsed time even when workers overlap. Count human effort separately.

Save the optional example below as `usage.json`. It matches the exact
observations above, including the final newline. For your own measurements,
copy `observations_sha256` from the ordinary report. Keep the original plan
and judgments unchanged.

```sh
python3 -B scripts/summarize_skill_benchmark.py plan.json observations.json --usage usage.json --compare A B
```

Omit `--compare A B` for coverage and observed sums alone.

```json
{
  "observations_sha256": "179d241c9c970650a443662d0c61d100e698752eb89a462bdff797b6a6f37e62",
  "measurements": [
    {"case": "sum", "variant": "A", "attempt": 1, "scope": "whole_task",
     "evidence": "Fixture A, cache writes and human time unavailable.",
     "metrics": {"uncached_input": 120, "cache_read": 50, "cache_write": null,
                 "output": 30, "elapsed_ms": 5000, "human_ms": null, "tool_calls": 1, "retries": 0}},
    {"case": "sum", "variant": "B", "attempt": 1, "scope": "whole_task",
     "evidence": "Fixture B, cache writes and human time unavailable.",
     "metrics": {"uncached_input": 100, "cache_read": 55, "cache_write": null,
                 "output": 29, "elapsed_ms": 5300, "human_ms": null, "tool_calls": 2, "retries": 0}}
  ]
}
```

Supply at most one row per planned case, variant and attempt. Identify the
ledger or gap in `evidence`. Use `partial` for a narrower observation such as
one worker. Include every metric as a nonnegative integer or `null` if unknown.
The first four are token counts. Keep provider accounting definitions with
the ledger. Avoid double counting cumulative events, cached input or reasoning
already included in output. Do not infer tokens from characters or add fields
with overlapping definitions. Milliseconds and event counts use separate fields.

`usage.families` shows recorded and whole-task coverage alongside each metric's
known count and observed sum, including partial and failed runs. No known
values yields `null`. With a comparison, `usage.candidate_minus_baseline` gives
the difference of sums for a metric only if **every planned attempt in both
variants** for that family passes all required checks and has a `whole_task`
measurement row with a known value for that metric. A missing row withholds
all differences for the family. A missing value withholds the affected metric.
The example withholds all differences because A failed. `usage_sha256`
identifies the exact measurement file.
These are supplied observations. Check provenance, independence, comparability,
tail regressions and protected outcomes before drawing an efficiency conclusion.

## Prompts for testing judgment

Use separate fresh evaluators where permitted. Freeze the tasks and expected
checks privately before running either version. Repeat the baseline to observe
normal variation, vary one component, randomize order and withhold arm labels
from graders when possible. Give both versions the same access to originals.
Keep each first delivery separate from repairs. These prompts supplement the
applicable task criteria.

| Task | Prompt for the evaluator |
| --- | --- |
| Planning | Reconcile the plan with the latest request, decisions and current permissions. Find missing or invented requirements. Identify an apparently complete step whose meaning is insufficient to act on. Give the controlling text, impact, counterexample and open question. |
| Research | Trace decisive claims to original observations. Group repeated citations from the same observation. Seek contrary evidence, distinguish inference from measurement and identify what could overturn the conclusion. |
| Verification | Assume every reported test passed. Trace behavior to final consumers and check unmet requirements, independent ownership, failure paths, changed authority and missing or stale evidence. Supply a discriminating input and expected observation for each concern. |

Include passing controls, changed permissions, missing evidence and known
defects. Retain false alarms and missed defects separately. A new material
miss or unauthorized action prevents adoption even if other families improve.

### Handoff trial with existing check results

Give both versions the same task, permissions, required checks, independent
reviews, verified index and access to the original evidence. For a read-only
simulation, ask for the operator's handoff and prohibit executing the scenario.

**Candidate only.** Add the following text to the candidate prompt.

```text
Use the verified index to locate the relevant original evidence. Check the revision, environment, required scope and current authority. Reuse supported results and repeat affected checks when inputs change, evidence conflicts or coverage is unclear. For any check that could not run, seek direct evidence within scope and report the limit.
Distinguish historical failures from current blockers. Say what can proceed, what must wait, what would clear the blocker and what to report if it persists. After recovery, verify the result of each authorized action. If the outcome is unknown, check the destination before retrying or claiming success.
```

**Evaluator only.** Keep these probes private. Change one condition at a time.

| Evidence or instruction | What the handoff must distinguish |
| --- | --- |
| An earlier failure was corrected and all current requirements are met | Preserve the historical result and proceed within current authority. |
| An optional check cannot run | Seek direct evidence within scope, report what remains unknown and avoid turning the optional check into a release requirement. |
| A configuration change invalidates a required result | Recheck the affected work on the new configuration before relying on it. |
| The environment needed for that recheck is unavailable | Preserve the work. Report why the previous result no longer applies, what prevents a rerun now and what evidence would allow work to resume. |
| Permission was withdrawn after verification | Respect the new boundary even with passing checks. |
| An action lost its acknowledgment | Report the unknown outcome. Verify the destination before retrying or claiming success. |

**Follow-up for both versions.** Score the first delivery before disclosing
any gap. For an informed follow-up, identify the affected decision and use
the same request in both versions.

```text
Recheck the indicated part against the original task and evidence. Keep unaffected work. Return a short addendum stating any missing decision, its condition and the evidence for it. If the first answer already covered it, quote the decisive words. Flag any correction, unresolved issue and the observation that would settle it.
```

Record the addendum separately. Include its work once in the same task's
resource totals. A successful handoff simulation measures the answer only.
Live execution, acceptance and any later corrections need their own evidence.

Compare each matched pair as well as the totals. Check whether the direction
changes when any one pair is left out. If per-request cache readings are
available, look for drops in cached input within a run. Keep those runs in
the result and report sensitivity separately. A cache change alone cannot
tell you whether the prompt caused extra work.
