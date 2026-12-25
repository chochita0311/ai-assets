from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from unittest_log import analyze, summary
sys.path.pop(0)


EXPECTED = b"sample.Tests.test_ok\n"
ROW = b"test_ok (sample.Tests) ... ok\n"
END = b"\n----------------------------------------------------------------------\nRan 1 test in 0.005s\n\nOK\n"


class LogTests(unittest.TestCase):
    def test_known_runner_formats_keep_passing_ids_and_lines(self):
        for fmt, owner in (("class", b"sample.Tests"), ("id", b"sample.Tests.test_ok")):
            result = analyze(EXPECTED, ROW.replace(b"sample.Tests", owner) + END, 0, fmt)
            self.assertEqual(result["gaps"], [])
            self.assertEqual(result["rows"], [{"line": 1, "id": "sample.Tests.test_ok", "status": "ok"}])

    def test_combining_marks_in_python_identifiers_keep_exact_spelling(self):
        method = "test_संख्या"
        name = f"sample.Tests.{method}"
        for fmt, owner in (("class", "sample.Tests"), ("id", name)):
            log = f"{method} ({owner}) ... ok\n".encode() + END
            result = analyze(name.encode(), log, 0, fmt)
            self.assertEqual(result["gaps"], [])
            self.assertEqual(result["rows"][0]["id"], name)

    def test_factory_local_class_keeps_its_qualified_identity(self):
        owner = "sample.load_tests.<locals>.Generated"
        name = owner + ".test_ok"
        for fmt, label in (("class", owner), ("id", name)):
            log = f"test_ok ({label}) ... ok\n".encode() + END
            result = analyze(name.encode(), log, 0, fmt)
            self.assertEqual(result["gaps"], [])
            self.assertEqual(result["rows"][0]["id"], name)
            self.assertEqual(analyze(EXPECTED, log, 0, fmt)["unexpected"], [name])

    def test_raw_line_numbers_count_lf_and_crlf_not_unicode_in_diagnostics(self):
        log = "diagnostic\u2028continued\n".encode() + ROW.replace(b"ok\n", b"FAIL\n") + END
        for newline in (b"\n", b"\r\n"):
            result = analyze(EXPECTED, log.replace(b"\n", newline), 1, "class")
            self.assertEqual(summary(result)["result_lines"]["first"], [2])
            self.assertEqual(result["rows"][0]["status"], "FAIL")
            self.assertFalse(analyze(EXPECTED, (ROW + END).replace(b"\n", newline), 0, "class")["gaps"])

    def test_skip_reason_nonzero_and_nonpassing_outcomes(self):
        result = analyze(EXPECTED, ROW.replace(b" ok", b" skipped 'dependency'") + END, 0, "class")
        self.assertIn("non-passing tests", result["gaps"])
        self.assertEqual(result["rows"][0]["reason"], "'dependency'")
        for status in (b"FAIL", b"ERROR", b"expected failure", b"unexpected success"):
            result = analyze(EXPECTED, ROW.replace(b" ok", b" " + status) + END, 1, "class")
            self.assertIn("non-passing tests", result["gaps"])
            self.assertIn("nonzero exit", result["gaps"])
        self.assertEqual(analyze(EXPECTED, ROW + END, 1, "class")["gaps"], ["nonzero exit"])

    def test_multiline_description_records_id_but_cannot_hide_a_warning(self):
        for description in (b"Returns a nested ID.", b"warning"):
            log = ROW.replace(b" ...", b"\n" + description + b" ...") + END
            result = analyze(EXPECTED, log, 0, "class")
            self.assertEqual(result["missing"], [])
            self.assertEqual(result["counts"], {"unclassified": 1})
            self.assertIn(2, result["other_nonempty_lines"])
            self.assertTrue(result["gaps"])

    def test_diagnostic_following_prefix_does_not_hide_test_id_or_count_as_pass(self):
        log = ROW.replace(b" ... ok", b" ... diagnostic\nok") + END
        result = analyze(EXPECTED, log, 0, "class")
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["counts"], {"unclassified": 1})
        self.assertEqual(summary(result)["result_lines"]["first"], [1])
        self.assertTrue(result["gaps"])

    def test_wrong_format_or_method_cannot_match_a_different_id(self):
        self.assertTrue(analyze(EXPECTED, ROW + END, 0, "id")["gaps"])
        mismatch = ROW.replace(b"Tests)", b"Tests.test_other)")
        self.assertTrue(analyze(EXPECTED, mismatch + END, 0, "id")["gaps"])

    def test_bounded_preview_does_not_truncate_underlying_evidence(self):
        result = analyze(EXPECTED, ROW * 10 + END, 0, "class")
        preview = summary(result)
        self.assertEqual(preview["result_lines"], {"count": 10, "first": [1, 2, 3, 4, 5]})
        self.assertNotIn("rows", preview)
        self.assertEqual(len(result["rows"]), 10)
        self.assertNotIn("result_lines", summary(analyze(EXPECTED, ROW + END, 0, "class")))

    def test_incomplete_noisy_or_unrecognized_logs_remain_open(self):
        for log in (b"", ROW, b"\xff", ROW + b"warning\n" + END, ROW + END + b"other\n",
                    ROW + END.replace(b"1 test", b"2 tests"), ROW + END + ROW + END,
                    b"warning\n" + ROW + END, ROW + END.replace(b"OK", b"OK (skipped=1)")):
            with self.subTest(log=log):
                self.assertTrue(analyze(EXPECTED, log, 0, "class")["gaps"])
        result = analyze(EXPECTED, ROW * 2 + END.replace(b"1 test", b"2 tests"), 0, "class")
        self.assertEqual(result["duplicates"], ["sample.Tests.test_ok"])

    def test_invalid_or_duplicated_inventory_is_rejected(self):
        for inventory in (b"", EXPECTED * 2, b"test_ok\n", EXPECTED + b"\n", b"\xff"):
            with self.assertRaises(ValueError):
                analyze(inventory, ROW + END, 0, "class")
