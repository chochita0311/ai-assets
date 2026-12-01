# Skill benchmark reporter

Run the [reporter](summarize_skill_benchmark.py) with Python's standard
library to count recorded judgments against a frozen plan. Save the two JSON
examples below in the repository root, or substitute the paths to your own
plan and matching observations. From the root, run either command to produce
the ordinary report or a paired comparison.

```sh
python3 -B scripts/summarize_skill_benchmark.py plan.json observations.json
python3 -B scripts/summarize_skill_benchmark.py plan.json observations.json --compare A B
```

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
