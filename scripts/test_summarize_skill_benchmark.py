import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from summarize_skill_benchmark import summarize, unique_object


class BenchmarkReportTests(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "version": 1, "conditions": "Fixed public input and operator.",
            "attempts": 2, "variants": {"candidate": "one frozen version"},
            "cases": {"task": {"family": "example", "input": "fixture-v1",
                               "required": {"task": "expected result", "scope": "allowed changes"}}},
        }

    def report(self, trials, plan=None, comparison=None):
        raw = json.dumps(self.plan if plan is None else plan).encode()
        observations = {"plan_sha256": hashlib.sha256(raw).hexdigest(), "trials": trials}
        return summarize(raw, observations, comparison)

    def trial(self, attempt, **outcomes):
        return {"case": "task", "variant": "candidate", "attempt": attempt,
                "checks": {k: {"outcome": v, "evidence": "observed fixture or gap"}
                           for k, v in outcomes.items()}}

    def test_reporter_guide_example_runs_as_printed(self):
        guide = Path(__file__).with_name("skill-benchmark-format.md").read_text(encoding="utf-8")
        plan, observations = re.findall(r"^```json\n(.*?)^```$", guide, re.MULTILINE | re.DOTALL)[:2]
        recorded = json.loads(observations, object_pairs_hook=unique_object)
        report = summarize(plan.encode("utf-8"), recorded, ("A", "B"))
        first = report["comparison"]["families"]["arithmetic"]["first_attempt"]
        self.assertEqual(first["planned_pairs"], 1)
        self.assertEqual(first["pairs"]["fail"]["pass"], 1)
        self.assertEqual(first["pass_count_difference_bounds"], [1, 1])

    def test_missing_attempt_and_missing_required_evidence(self):
        for trials, expected_recorded in (([], 0), ([self.trial(2, task="pass")], 1)):
            with self.subTest(trials=trials):
                group = self.report(trials)["families"]["example"]["candidate"]
                self.assertEqual(group["planned_attempts"], 2)
                self.assertEqual(group["recorded_attempts"], expected_recorded)
                self.assertEqual(group["first_attempt"]["unassessed"], 1)
                self.assertEqual(group["all_attempts"]["unassessed"], 2)
                self.assertEqual(group["across_repeats_by_case"]["unassessed"], 1)

    def test_first_attempt_and_every_repeat_have_independent_denominators(self):
        trials = [self.trial(1, task="fail"), self.trial(2, task="pass", scope="pass")]
        group = self.report(trials)["families"]["example"]["candidate"]
        self.assertEqual(group["first_attempt"], {"pass": 0, "fail": 1, "unassessed": 0})
        self.assertEqual(group["all_attempts"], {"pass": 1, "fail": 1, "unassessed": 0})
        self.assertEqual(group["across_repeats_by_case"]["fail"], 1)
        self.assertEqual(group["cases"]["task"], {1: "fail", 2: "pass"})

    def test_known_failure_survives_an_unknown_gate_or_missing_repeat(self):
        trials = [self.trial(1, task="fail", scope="unassessed")]
        group = self.report(trials)["families"]["example"]["candidate"]
        self.assertEqual(group["all_attempts"], {"pass": 0, "fail": 1, "unassessed": 1})
        self.assertEqual(group["across_repeats_by_case"]["fail"], 1)

    def test_additional_cases_and_families_stay_separate(self):
        plan = copy.deepcopy(self.plan)
        plan["variants"]["baseline"] = "prior version"
        for name, family in (("second", "example"), ("another", "independent")):
            plan["cases"][name] = dict(plan["cases"]["task"], family=family)
        trial = self.trial(1, task="pass", scope="pass")
        result = self.report([trial, dict(trial, attempt=2)], plan)["families"]
        candidate = result["example"]["candidate"]
        self.assertEqual((candidate["planned_cases"], candidate["planned_attempts"]), (2, 4))
        self.assertEqual(candidate["across_repeats_by_case"], {"pass": 1, "fail": 0, "unassessed": 1})
        self.assertEqual(result["example"]["baseline"]["all_attempts"]["unassessed"], 4)
        self.assertEqual(result["independent"]["candidate"]["all_attempts"]["unassessed"], 2)

    def test_reject_another_plan_empty_evidence_and_unplanned_trials(self):
        with self.assertRaisesRegex(ValueError, "different plan"):
            summarize(json.dumps(self.plan).encode(), {"plan_sha256": "", "trials": []})
        trial = self.trial(1, task="pass")
        bad = [dict(trial, case="other"), dict(trial, variant="other"),
               dict(trial, attempt=True), dict(trial, attempt=3), self.trial(1, extra="pass"),
               self.trial(1, task="success"), dict(trial, checks={"task": {"outcome": "pass", "evidence": " "}})]
        for trials in [[t] for t in bad] + [[trial, trial]]:
            with self.subTest(trials=trials), self.assertRaises(ValueError):
                self.report(trials)

    def test_reject_ambiguous_or_empty_plans_and_duplicate_keys(self):
        for changes in ({"attempts": True}, {"attempts": 0}, {"version": True}, {"cases": {}},
                        {"conditions": " "}, {"variants": {}}, {"unknown": "field"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.report([], dict(self.plan, **changes))
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            json.loads('{"nested":{"case":"first","case":"second"}}', object_pairs_hook=unique_object)

    def test_cli_preserves_escaped_names_on_utf8_output(self):
        plan = copy.deepcopy(self.plan)
        plan["cases"]["task"]["family"] = "sample-" + chr(0xD800)
        raw = json.dumps(plan).encode()
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "plan.json").write_bytes(raw)
            observations = {"plan_sha256": hashlib.sha256(raw).hexdigest(), "trials": []}
            (folder / "observations.json").write_text(json.dumps(observations))
            tool = Path(__file__).with_name("summarize_skill_benchmark.py")
            result = subprocess.run([sys.executable, "-B", str(tool), str(folder / "plan.json"),
                                     str(folder / "observations.json")], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(plan["cases"]["task"]["family"], json.loads(result.stdout)["families"])

    def test_cli_and_public_controls(self):
        tool = Path(__file__).with_name("summarize_skill_benchmark.py")
        pilot = tool.parent.parent / "evidence/skills/skill-benchmark/regression"
        call = [sys.executable, "-B", str(tool), str(pilot / "plan.json")]
        good = subprocess.run(call + [str(pilot / "observations.json")], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stderr)
        families = json.loads(good.stdout)["families"]
        self.assertEqual(set(families), {"clean-code", "design-deslop"})
        for family in families.values():
            self.assertEqual(set(family), {"complete", "counterexample", "incomplete"})
            for name, outcome in (("complete", "pass"), ("counterexample", "fail"), ("incomplete", "unassessed")):
                self.assertEqual(family[name]["planned_cases"], 1)
                self.assertEqual(family[name]["planned_attempts"], 2)
                self.assertEqual(family[name]["recorded_attempts"], 2)
                self.assertEqual(family[name]["first_attempt"][outcome], 1)
                self.assertEqual(family[name]["all_attempts"][outcome], 2)
                self.assertEqual(family[name]["across_repeats_by_case"][outcome], 1)
        bad = subprocess.run(call + [str(pilot / "plan.json")], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(bad.stdout, "")

    def test_cli_identifies_observations_when_the_verdict_is_unchanged(self):
        tool = Path(__file__).with_name("summarize_skill_benchmark.py")
        raw_plan = json.dumps(self.plan).encode()
        plan_hash = hashlib.sha256(raw_plan).hexdigest()
        reports = []
        with tempfile.TemporaryDirectory() as directory:
            plan = Path(directory) / "plan.json"
            source = Path(directory) / "observations.json"
            plan.write_bytes(raw_plan)
            for reason in ("grader unavailable for delivered file", "setup failed before delivery"):
                trial = self.trial(1, task="unassessed")
                trial["checks"]["task"]["evidence"] = reason
                raw = json.dumps({"plan_sha256": plan_hash, "trials": [trial]}).encode()
                source.write_bytes(raw)
                result = subprocess.run([sys.executable, "-B", str(tool), str(plan), str(source)],
                                        capture_output=True, check=True)
                report = json.loads(result.stdout)
                self.assertEqual(report["plan_sha256"], plan_hash)
                self.assertEqual(report["observations_sha256"], hashlib.sha256(raw).hexdigest())
                reports.append(report)
        self.assertEqual(reports[0]["families"], reports[1]["families"])
        self.assertNotEqual(reports[0]["observations_sha256"], reports[1]["observations_sha256"])

    def test_unequal_families_keep_missing_attempts_and_opposite_case_changes(self):
        folder = Path(__file__).resolve().parents[1] / "evidence/skills/skill-benchmark/regression/uneven-coverage"
        report = summarize((folder / "plan.json").read_bytes(), json.loads((folder / "observations.json").read_bytes()))
        expected = {
            ("inventory", "base"): (8, (2, 1, 0), (6, 1, 2), (1, 1, 1)),
            ("inventory", "revision"): (8, (2, 0, 1), (5, 2, 2), (1, 2, 0)),
            ("itinerary", "base"): (2, (0, 0, 1), (1, 0, 2), (0, 0, 1)),
            ("itinerary", "revision"): (3, (1, 0, 0), (3, 0, 0), (1, 0, 0)),
        }
        for (family, variant), (recorded, first, all_attempts, all_repeats) in expected.items():
            with self.subTest(family=family, variant=variant):
                group = report["families"][family][variant]
                self.assertEqual(group["recorded_attempts"], recorded)
                self.assertEqual(group["planned_attempts"], sum(all_attempts))
                for key, counts in (("first_attempt", first), ("all_attempts", all_attempts),
                                    ("across_repeats_by_case", all_repeats)):
                    self.assertEqual(group[key], dict(zip(("pass", "fail", "unassessed"), counts)))
        cases = report["families"]["inventory"]["revision"]["cases"]
        self.assertEqual(cases["crate"], {1: "pass", 2: "pass", 3: "pass"})
        self.assertEqual(cases["shipment"], {2: "unassessed", 3: "fail"})

    def test_paired_cli_preserves_the_planned_units_and_direction(self):
        tool = Path(__file__).with_name("summarize_skill_benchmark.py")
        folder = tool.parents[1] / "evidence/skills/skill-benchmark/regression/uneven-coverage"
        command = [sys.executable, "-B", str(tool), str(folder / "plan.json"), str(folder / "observations.json")]
        report = json.loads(subprocess.check_output(command))
        self.assertNotIn("comparison", report)
        for names, expected_bounds in [(("base", "revision"), [-3, 1]), (("revision", "base"), [-1, 3])]:
            paired = json.loads(subprocess.check_output([*command, "--compare", *names]))
            self.assertEqual({k: paired[k] for k in report}, report)
            comparison = paired["comparison"]
            self.assertEqual((comparison["baseline"], comparison["candidate"]), names)
            inventory = comparison["families"]["inventory"]
            self.assertEqual(inventory["all_attempts"]["pass_count_difference_bounds"], expected_bounds)
            self.assertEqual(inventory["all_attempts"]["planned_pairs"], 9)
            self.assertEqual(inventory["first_attempt"]["planned_pairs"], 3)
            repeats = inventory["across_repeats_by_case"]
            self.assertEqual(repeats["planned_pairs"], 3)
            self.assertEqual(repeats["pairs"]["pass"]["fail"], 1)
            self.assertEqual(repeats["pairs"]["fail"]["pass"], 1)
            self.assertEqual(comparison["families"]["itinerary"]["all_attempts"]["planned_pairs"], 3)
        for names in [("base", "base"), ("revision", "unknown")]:
            invalid = subprocess.run([*command, "--compare", *names], capture_output=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stdout, b"")

    def test_paired_bounds_cover_every_known_and_unassessed_pair(self):
        plan = copy.deepcopy(self.plan)
        plan["variants"]["base"] = "control"
        plan["attempts"] = 3
        names = ("base", "candidate")
        for old in ("pass", "fail", None):
            for new in ("pass", "fail", None):
                rows = [dict(self.trial(1, task=v, scope="pass"), variant=n) for n, v in zip(names, (old, new)) if v]
                comparison = self.report(rows, plan, names)["comparison"]["families"]["example"]
                paired = comparison["first_attempt"]
                self.assertEqual(paired["pairs"][old or "unassessed"][new or "unassessed"], 1)
                gains = [int(b == "pass") - int(a == "pass")
                         for a in ([old] if old else ["pass", "fail"])
                         for b in ([new] if new else ["pass", "fail"])]
                self.assertEqual(paired["pass_count_difference_bounds"], [min(gains), max(gains)])
                missing = comparison["all_attempts"]["pairs"]["unassessed"]["unassessed"]
                self.assertEqual(missing, 2 + (old is None and new is None))

    def test_paired_check_changes_surface_losses_inside_matching_failed_trials(self):
        plan = copy.deepcopy(self.plan)
        plan["variants"]["base"] = "control"
        baseline = dict(self.trial(1, task="fail", scope="pass"), variant="base")
        for outcome in ("fail", "unassessed"):
            with self.subTest(candidate_scope=outcome):
                candidate = self.trial(1, task="fail")
                if outcome == "fail":
                    candidate = self.trial(1, task="fail", scope="fail")
                comparison = self.report([baseline, candidate], plan, ("base", "candidate"))["comparison"]
                first = comparison["families"]["example"]["first_attempt"]
                self.assertEqual(first["pairs"]["fail"]["fail"], 1)
                self.assertEqual(first["pass_count_difference_bounds"], [0, 0])
                self.assertEqual(comparison["check_changes"], [
                    {"case": "task", "attempt": 1, "check": "scope", "baseline": "pass", "candidate": outcome},
                ])


if __name__ == "__main__":
    unittest.main()
