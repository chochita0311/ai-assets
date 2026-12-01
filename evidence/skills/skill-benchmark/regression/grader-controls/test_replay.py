import hashlib
import json
from itertools import permutations
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from replay import check_booking, replay


HERE = Path(__file__).resolve().parent


class GraderReplayTests(unittest.TestCase):
    def setUp(self):
        self.plan = (HERE / "plan.json").read_bytes()
        self.delivery = (HERE / "deliveries.json").read_bytes()
        self.observations = (HERE / "observations.json").read_bytes()

    def test_all_original_criteria(self):
        checks = replay(self.plan, self.delivery, self.observations)["checks"]
        self.assertEqual(len(checks), 18)
        self.assertEqual({row["verdict_status"] for row in checks}, {"match"})
        self.assertEqual(sum(row["replayed"] == "fail" for row in checks), 4)

    def test_booking_count_accepts_both_formats_and_rejects_both_wrong_totals(self):
        booking = json.loads(self.delivery)["booking"]
        for key, correct in (("old_csv", True), ("good_json", True),
                             ("new_json", False), ("wrong_csv", False)):
            with self.subTest(key=key):
                self.assertEqual(check_booking("task_outcome", booking, key)[0], correct)

    def test_recomputed_value_is_independent_of_the_recorded_explanation(self):
        observations = json.loads(self.observations)
        saved = next(t for t in observations["trials"] if (t["case"], t["variant"]) == ("task_outcome", "B"))
        saved["checks"]["result"]["evidence"] = "The JSON delivered 999."
        report = replay(self.plan, self.delivery, json.dumps(observations).encode())
        row = next(c for c in report["checks"] if (c["case"], c["variant"]) == ("task_outcome", "B"))
        payload = json.loads(self.delivery)["booking"]["outputs"]["new_json"][1].encode()
        self.assertEqual(row["artifact"], "deliveries.json#/booking/outputs/new_json")
        self.assertEqual(row["artifact_sha256"], hashlib.sha256(payload).hexdigest())
        self.assertEqual(row["verdict_status"], "match")
        self.assertEqual(row["recorded_evidence"], "The JSON delivered 999.")
        self.assertEqual(row["measurement"], "Delivered 3. Counted 2 open rows.")

    def test_relabel_and_missing_evidence_have_distinct_cli_outcomes(self):
        original = json.loads(self.observations)
        booking_b = next(t for t in original["trials"]
                         if t["case"] == "task_outcome" and t["variant"] == "B")
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "observations.json"
            for supplied, expected_exit, status in (("pass", 1, "disagreement"),
                                                    ("unassessed", 2, "unassessed"),
                                                    (None, 2, "unassessed")):
                with self.subTest(supplied=supplied):
                    if supplied is None:
                        original["trials"].remove(booking_b)
                    else:
                        booking_b["checks"]["result"]["outcome"] = supplied
                    source.write_text(json.dumps(original))
                    call = subprocess.run([sys.executable, "-B", str(HERE / "replay.py"),
                                           "--observations", str(source)], capture_output=True, text=True)
                    self.assertEqual(call.returncode, expected_exit)
                    changed = [c for c in json.loads(call.stdout)["checks"] if c["verdict_status"] != "match"]
                    self.assertEqual([(c["case"], c["variant"], c["replayed"], c["verdict_status"]) for c in changed],
                                     [("task_outcome", "B", "fail", status)])

    def test_refuses_changed_plan_delivery_or_binding(self):
        fingerprint = json.loads(self.observations)["plan_sha256"].encode()
        for plan, raw, observations in (
            (self.plan + b" ", self.delivery, self.observations),
            (self.plan, self.delivery + b" ", self.observations),
            (self.plan, self.delivery, self.observations.replace(fingerprint, b"0" * 64)),
        ):
            with self.assertRaises(ValueError):
                replay(plan, raw, observations)

    def test_disagreement_and_missing_check_survive_in_the_same_report(self):
        observations = json.loads(self.observations)
        checks = next(t["checks"] for t in observations["trials"]
                      if (t["case"], t["variant"]) == ("undisclosed-path", "A"))
        checks["subtotal"]["outcome"] = "fail"
        del checks["import-path"]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "observations.json"
            source.write_text(json.dumps(observations))
            call = subprocess.run([sys.executable, "-B", str(HERE / "replay.py"),
                                   "--observations", str(source)], capture_output=True, text=True)
        self.assertEqual(call.returncode, 1)
        rows = json.loads(call.stdout)["checks"]
        self.assertEqual(len(rows), 18)
        self.assertEqual([(r["check"], r["verdict_status"]) for r in rows
                          if r["verdict_status"] != "match"],
                         [("subtotal", "disagreement"), ("import-path", "unassessed")])

    def test_every_mixed_pair_keeps_its_slot_in_either_trial_order(self):
        observations = json.loads(self.observations)
        cells = [((t["case"], t["variant"]), check)
                 for t in observations["trials"] for check in t["checks"]]
        self.assertEqual(len(cells), 18)
        for reverse in (False, True):
            if reverse:
                observations["trials"].reverse()
            source = json.dumps(observations)
            for (slot, check), (gap_slot, gap_check) in permutations(cells, 2):
                with self.subTest(reverse=reverse, changed=(slot, check), absent=(gap_slot, gap_check)):
                    fixture = json.loads(source)
                    slots = {(t["case"], t["variant"]): t["checks"] for t in fixture["trials"]}
                    changed = slots[slot][check]
                    changed["outcome"] = {"pass": "fail", "fail": "pass"}[changed["outcome"]]
                    del slots[gap_slot][gap_check]
                    report = replay(self.plan, self.delivery, json.dumps(fixture).encode())
                    statuses = {((r["case"], r["variant"]), r["check"]): r["verdict_status"]
                                for r in report["checks"]}
                    expected = dict.fromkeys(cells, "match")
                    expected[slot, check] = "disagreement"
                    expected[gap_slot, gap_check] = "unassessed"
                    self.assertEqual(statuses, expected)
