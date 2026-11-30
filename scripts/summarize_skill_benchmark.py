#!/usr/bin/env python3
"""Summarize recorded skill benchmarks against a fixed plan. Uses only the standard library."""

import argparse
import hashlib
import json
from pathlib import Path


OUTCOMES = ("pass", "fail", "unassessed")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def fields(value, names, label):
    if not isinstance(value, dict) or set(value) != set(names):
        raise ValueError(f"{label} requires fields: {', '.join(names)}")


def nonempty_text(value):
    return isinstance(value, str) and bool(value.strip())


def descriptions(value, label):
    if not isinstance(value, dict) or not value or not all(
            nonempty_text(k) and nonempty_text(v) for k, v in value.items()):
        raise ValueError(f"{label} requires named, nonempty descriptions")


def validate_plan(plan):
    fields(plan, ("version", "conditions", "attempts", "variants", "cases"), "plan")
    if type(plan["version"]) is not int or plan["version"] != 1:
        raise ValueError("unsupported plan version")
    if type(plan["attempts"]) is not int or plan["attempts"] < 1:
        raise ValueError("attempts must be a positive integer")
    if not nonempty_text(plan["conditions"]):
        raise ValueError("record the shared conditions or their locator")
    descriptions(plan["variants"], "variants")
    if not isinstance(plan["cases"], dict) or not plan["cases"]:
        raise ValueError("declare at least one case")
    for case_id, case in plan["cases"].items():
        fields(case, ("family", "input", "required"), f"case {case_id}")
        if not all(nonempty_text(v) for v in (case_id, case["family"], case["input"])):
            raise ValueError("each case needs an ID, family and input reference")
        descriptions(case["required"], f"{case_id} required checks")


def verdict(outcomes, complete):
    if "fail" in outcomes:
        return "fail"
    if complete and all(outcome == "pass" for outcome in outcomes):
        return "pass"
    return "unassessed"


def trial_outcomes(plan, trials):
    if not isinstance(trials, list):
        raise ValueError("trials must be an array")
    recorded = {}
    for trial in trials:
        fields(trial, ("case", "variant", "attempt", "checks"), "trial")
        case_id, variant, attempt = trial["case"], trial["variant"], trial["attempt"]
        if not nonempty_text(case_id) or case_id not in plan["cases"]:
            raise ValueError(f"unknown case: {case_id}")
        if not nonempty_text(variant) or variant not in plan["variants"]:
            raise ValueError(f"unknown variant: {variant}")
        if type(attempt) is not int or not 1 <= attempt <= plan["attempts"]:
            raise ValueError(f"unplanned attempt: {attempt}")
        by_attempt = recorded.setdefault((case_id, variant), {})
        if attempt in by_attempt:
            raise ValueError(f"duplicate trial: {case_id}, {variant}, {attempt}")
        required = plan["cases"][case_id]["required"]
        checks = trial["checks"]
        if not isinstance(checks, dict) or set(checks).difference(required):
            raise ValueError(f"unplanned check for {case_id}")
        outcomes = []
        for name, check in checks.items():
            fields(check, ("outcome", "evidence"), f"{case_id}.{name}")
            if check["outcome"] not in OUTCOMES or not nonempty_text(check["evidence"]):
                raise ValueError(f"{case_id}.{name} needs a known outcome and evidence or gap reason")
            outcomes.append(check["outcome"])
        by_attempt[attempt] = verdict(outcomes, len(checks) == len(required))
    return recorded


def counts():
    return dict.fromkeys(OUTCOMES, 0)


def paired_counts(baseline, candidate, repeat_count):
    matrices = {name: {outcome: counts() for outcome in OUTCOMES}
                for name in ("first_attempt", "all_attempts", "across_repeats_by_case")}
    for case_id, old in baseline["cases"].items():
        new = candidate["cases"][case_id]
        matrices["first_attempt"][old.get(1, "unassessed")][new.get(1, "unassessed")] += 1
        old_repeats = verdict(old.values(), len(old) == repeat_count)
        new_repeats = verdict(new.values(), len(new) == repeat_count)
        matrices["across_repeats_by_case"][old_repeats][new_repeats] += 1

        attempts = old.keys() | new.keys()
        all_pairs = matrices["all_attempts"]
        for attempt in attempts:
            all_pairs[old.get(attempt, "unassessed")][new.get(attempt, "unassessed")] += 1
        all_pairs["unassessed"]["unassessed"] += repeat_count - len(attempts)

    result = {}
    for endpoint, matrix in matrices.items():
        old_counts, new_counts = baseline[endpoint], candidate[endpoint]
        known_difference = new_counts["pass"] - old_counts["pass"]
        # A pass among unresolved baseline outcomes lowers the difference.
        # A pass among unresolved candidate outcomes raises it.
        result[endpoint] = {
            "planned_pairs": sum(old_counts.values()),
            "pairs": matrix,
            "pass_count_difference_bounds": [
                known_difference - old_counts["unassessed"],
                known_difference + new_counts["unassessed"],
            ],
        }
    return result


def paired_check_changes(trials, baseline, candidate):
    observed = {}
    for trial in trials:
        variant = trial["variant"]
        if variant in (baseline, candidate):
            slot = observed.setdefault((trial["case"], trial["attempt"]), {})
            slot[variant] = {name: check["outcome"] for name, check in trial["checks"].items()}

    changes = []
    for (case_id, attempt), slot in sorted(observed.items()):
        old, new = slot.get(baseline, {}), slot.get(candidate, {})
        for name in sorted(old.keys() | new.keys()):
            before, after = old.get(name, "unassessed"), new.get(name, "unassessed")
            if before != after:
                changes.append({"case": case_id, "attempt": attempt, "check": name,
                                "baseline": before, "candidate": after})
    return changes


def summarize(plan_bytes, observations, comparison=None):
    plan = json.loads(plan_bytes, object_pairs_hook=unique_object)
    validate_plan(plan)
    fields(observations, ("plan_sha256", "trials"), "observations")
    fingerprint = hashlib.sha256(plan_bytes).hexdigest()
    if observations["plan_sha256"] != fingerprint:
        raise ValueError("observations refer to a different plan SHA-256")
    records = trial_outcomes(plan, observations["trials"])
    families = {}
    for case_id, case in plan["cases"].items():
        family = families.setdefault(case["family"], {})
        for variant in plan["variants"]:
            if variant not in family:
                family[variant] = {
                    "planned_cases": 0, "planned_attempts": 0, "recorded_attempts": 0,
                    "first_attempt": counts(), "all_attempts": counts(),
                    "across_repeats_by_case": counts(), "cases": {},
                }
            group = family[variant]
            attempts = records.get((case_id, variant), {})
            group["cases"][case_id] = dict(sorted(attempts.items()))
            group["planned_cases"] += 1
            group["planned_attempts"] += plan["attempts"]
            group["recorded_attempts"] += len(attempts)
            group["first_attempt"][attempts.get(1, "unassessed")] += 1
            for observed in attempts.values():
                group["all_attempts"][observed] += 1
            group["all_attempts"]["unassessed"] += plan["attempts"] - len(attempts)
            combined = verdict(attempts.values(), len(attempts) == plan["attempts"])
            group["across_repeats_by_case"][combined] += 1
    result = {"plan_sha256": fingerprint, "families": families}
    if comparison is not None:
        baseline, candidate = comparison
        if baseline == candidate or baseline not in plan["variants"] or candidate not in plan["variants"]:
            raise ValueError("--compare requires two distinct variants in the plan")
        result["comparison"] = {
            "baseline": baseline,
            "candidate": candidate,
            "families": {name: paired_counts(groups[baseline], groups[candidate], plan["attempts"])
                         for name, groups in families.items()},
            "check_changes": paired_check_changes(observations["trials"], baseline, candidate),
        }
    return result


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="See skill-benchmark-format.md beside this script for the JSON format and a runnable example.",
    )
    parser.add_argument("plan", type=Path, help="frozen version-1 JSON plan")
    parser.add_argument("observations", type=Path, help="JSON trial judgments for that plan")
    parser.add_argument("--compare", nargs=2, metavar=("BASELINE", "CANDIDATE"),
                        help="pair two named variants by case and planned attempt within each family")
    args = parser.parse_args()
    try:
        raw_observations = args.observations.read_bytes()
        observations = json.loads(raw_observations, object_pairs_hook=unique_object)
        result = summarize(args.plan.read_bytes(), observations, args.compare)
        result["observations_sha256"] = hashlib.sha256(raw_observations).hexdigest()
    except (OSError, ValueError) as error:
        parser.exit(2, f"Invalid benchmark record: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
