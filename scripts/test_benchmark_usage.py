import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from summarize_skill_benchmark import METRICS, summarize, summarize_usage


class UsageTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.dumps({
            "version": 1, "conditions": "Same frozen inputs, separate first deliveries.",
            "attempts": 2, "variants": {"A": "raw", "B": "indexed"},
            "cases": {name: {"family": family, "input": name, "required": {"scope": "scope preserved"}}
                      for name, family in (("one", "review"), ("two", "review"), ("ref", "research"))},
        }).encode()
        self.observations = {"plan_sha256": hashlib.sha256(self.plan).hexdigest(), "trials": []}
        self.observations_hash = "fixture"
        self.usage = {"observations_sha256": self.observations_hash, "measurements": []}
        for case in ("one", "two", "ref"):
            for v in ("A", "B"):
                for i in (1, 2):
                    key = {"case": case, "variant": v, "attempt": i}
                    self.observations["trials"].append(dict(
                        key, checks={"scope": {"outcome": "pass", "evidence": "fixture check"}}))
                    self.usage["measurements"].append(dict(
                        key, scope="whole_task", evidence="fixture ledger",
                        metrics=dict.fromkeys(METRICS, 10 if v == "A" else 8)))

    def report(self, compare=("A", "B")):
        report = summarize(self.plan, self.observations, compare)
        report["observations_sha256"] = self.observations_hash
        return summarize_usage(report, self.usage)

    def test_sums_only_matching_families_and_repeats(self):
        self.assertEqual(self.report()["candidate_minus_baseline"]["review"]["output"], -8)
        self.assertEqual(self.report(("B", "A"))["candidate_minus_baseline"]["research"]["output"], 4)
        self.assertNotIn("candidate_minus_baseline", self.report(None))

    def test_unknown_metric_is_not_zero(self):
        for row in self.usage["measurements"]:
            row["metrics"].update(cache_write=None, retries=0)
        result = self.report()
        metrics = result["families"]["review"]["B"]["metrics"]
        self.assertEqual(metrics["cache_write"], {"known": 0, "observed_sum": None})
        self.assertEqual(metrics["retries"], {"known": 4, "observed_sum": 0})
        deltas = result["candidate_minus_baseline"]["review"]
        self.assertIsNone(deltas["cache_write"])
        self.assertEqual(deltas["retries"], 0)
        self.assertEqual(deltas["elapsed_ms"], -8)

    def test_failures_and_missing_grades_keep_usage_and_block_deltas(self):
        for verdict in ("fail", "unassessed"):
            self.observations["trials"][2]["checks"]["scope"]["outcome"] = verdict
            result = self.report()
            self.assertEqual(result["families"]["review"]["B"]["metrics"]["output"]["observed_sum"], 32)
            self.assertIsNone(result["candidate_minus_baseline"]["review"]["output"])
            self.assertEqual(result["candidate_minus_baseline"]["research"]["output"], -4)
        del self.observations["trials"][2]
        self.assertIsNone(self.report()["candidate_minus_baseline"]["review"]["output"])

    def test_partial_or_absent_measurement_preserves_denominator(self):
        self.usage["measurements"][0]["scope"] = "partial"
        self.assertIsNone(self.report()["candidate_minus_baseline"]["review"]["output"])
        del self.usage["measurements"][0]
        result = self.report()
        self.assertEqual(result["families"]["review"]["A"]["recorded"], 3)
        self.assertIsNone(result["candidate_minus_baseline"]["review"]["output"])

    def test_rejects_mismatched_duplicate_and_unplanned_data(self):
        row = self.usage["measurements"][0]
        for change in ({"attempt": True}, {"attempt": 3}, {"variant": "C"}, {"case": "unknown"},
                       {"scope": "unknown"}, {"evidence": ""}, {"metrics": {}}, {"extra": 10}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.usage["measurements"][0] = dict(row, **change)
                self.report()
        self.usage["measurements"][0] = row
        self.usage["measurements"].append(row)
        with self.assertRaisesRegex(ValueError, "duplicate measurement"):
            self.report()
        self.usage["measurements"].pop()
        for n in (True, -1, "0", 1.0):
            with self.assertRaises(ValueError):
                row["metrics"]["elapsed_ms"] = n
                self.report()
        self.usage["observations_sha256"] = "other"
        with self.assertRaisesRegex(ValueError, "different observations"):
            self.report()

    def test_usage_example_preserves_failed_trial(self):
        guide = Path(__file__).with_name("skill-benchmark-format.md").read_text(encoding="utf-8")
        plan, grades, usage = re.findall(r"^```json\n(.*?)^```$", guide, re.MULTILINE | re.DOTALL)[:3]
        report = summarize(plan.encode(), json.loads(grades), ("A", "B"))
        report["observations_sha256"] = hashlib.sha256(grades.encode()).hexdigest()
        result = summarize_usage(report, json.loads(usage))
        self.assertIsNone(result["candidate_minus_baseline"]["arithmetic"]["output"])
        self.assertEqual(result["families"]["arithmetic"]["A"]["whole_task"], 1)

    def test_cli_binds_exact_bytes_and_is_optional(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            plan, grades, usage = (root / name for name in ("plan", "grades", "usage"))
            plan.write_bytes(self.plan)
            grades.write_text(json.dumps(self.observations))
            self.observations_hash = hashlib.sha256(grades.read_bytes()).hexdigest()
            self.usage["observations_sha256"] = self.observations_hash
            usage.write_text(json.dumps(self.usage))
            cmd = [sys.executable, "-B", str(Path(__file__).with_name("summarize_skill_benchmark.py")),
                   str(plan), str(grades), "--compare", "A", "B"]
            plain = json.loads(subprocess.check_output(cmd))
            self.assertNotIn("usage", plain)
            cmd.extend(["--usage", str(usage)])
            result = json.loads(subprocess.check_output(cmd))
            self.assertEqual(result.pop("usage_sha256"), hashlib.sha256(usage.read_bytes()).hexdigest())
            self.assertEqual(result.pop("usage"), self.report())
            self.assertEqual(result, plain)
            grades.write_bytes(grades.read_bytes() + b"\n")
            invalid = subprocess.run(cmd, capture_output=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn(b"different observations", invalid.stderr)
