"""Paired checks must expose a lost positive even when the totals are unchanged."""

from copy import deepcopy
import unittest

from check_pairs import blank, compare, unique_fields


def pair(a, b):
    return {"left": a + ".md", "right": b + ".md", "matches": [{"via": "term"}]}


def fixture():
    inputs = {c + ".md": c * 64 for c in "dcba"}
    report = dict(format="graph-atlas.analysis.v1", mode="concepts", inputs=inputs,
                  coverage=dict(read=4, failures=[], fingerprints=inputs.copy()),
                  accepted=[], reviews=[], warnings=[], candidates=[pair("b", "a"), pair("b", "c")],
                  overlaps=[pair("c", "a")], relations=[
                      {"from": "d.md", "to": "a.md", "label": "links", "source": "d.md:1", "status": "observed"},
                      {"from": "a.md", "to": "d.md", "label": "links", "source": "a.md:2", "status": "observed"}])
    rubric = blank(report)
    rubric["pairs"].update(AB="related", AC="related", AD="written", BC="unrelated",
                           BD="borderline", CD="unrelated")
    return rubric, report


class PairChecks(unittest.TestCase):
    def test_empty_sheet_exposes_only_names_hashes_and_pair_keys(self):
        _, report = fixture()
        sheet = blank(report)
        self.assertEqual(sheet["files"]["A"], ("a.md", "a" * 64))
        self.assertEqual(set(sheet), {"files", "pairs"})
        self.assertEqual(list(sheet["pairs"].values()), [""] * 6)
        with self.assertRaises(ValueError):
            compare(sheet, report, report)

    def test_equal_counts_can_hide_both_kinds_of_regression(self):
        rubric, old = fixture()
        new = deepcopy(old)
        new.update(candidates=[pair("c", "a"), pair("d", "c"), pair("b", "d")], overlaps=[])
        result = compare(rubric, old, new)
        self.assertEqual(result["lost_hits"], ["AB"])
        self.assertEqual(result["new_false_positives"], ["CD"])
        self.assertEqual(result["after"]["borderline"], ["BD"])
        self.assertEqual(result["before"]["missed_in_overlaps"], ["AC"])
        self.assertEqual(result["totals"], dict(related=2, written=1, unrelated=2, borderline=1))

    def test_refuse_incomplete_mismatched_or_assisted_runs(self):
        rubric, old = fixture()
        for patch in [dict(inputs={**old["inputs"], "aliases/x.json": "c" * 64}), dict(mode="cross"),
                      dict(reviews=[{}]), dict(relations=[]), dict(accepted=[{}]),
                      dict(relations=old["relations"][:1]), dict(relations=old["relations"] * 2),
                      dict(candidates=[{**pair("a", "b"), "matches": []}]),
                      dict(coverage={**old["coverage"], "failures": [{}]}),
                      dict(candidates=[pair("a", "d")]), dict(overlaps=[pair("a", "b")]),
                      dict(candidates=[pair("b", "c"), pair("c", "b")]),
                      dict(overlaps=[pair("a", "c"), pair("c", "a")])]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                compare(rubric, old, {**old, **patch})
        new = deepcopy(old)
        new["inputs"]["a.md"] = new["coverage"]["fingerprints"]["a.md"] = "f" * 64
        with self.assertRaises(ValueError):
            compare(rubric, new, new)
        with self.assertRaises(ValueError):
            unique_fields([("AB", "related"), ("AB", "borderline")])
        del rubric["pairs"]["AB"]
        with self.assertRaises(ValueError):
            compare(rubric, old, old)

    def test_preserve_letter_assignment_and_identify_label_edits(self):
        rubric, old = fixture()
        initial = compare(rubric, old, old)
        rubric["pairs"]["AB"] = "borderline"
        self.assertNotEqual(initial["rubric_sha256"], compare(rubric, old, old)["rubric_sha256"])
        files = rubric["files"]
        files["B"], files["C"] = files["C"], files["B"]
        with self.assertRaisesRegex(ValueError, "order"):
            compare(rubric, old, old)

    def test_legacy_fingerprint_collision_cannot_hide_an_assisted_match(self):
        rubric, report = fixture()
        for via in ("alias", "context"):
            aided = deepcopy(report)
            aided["candidates"][1]["matches"].append({"via": via})
            with self.assertRaisesRegex(ValueError, "Assisted"):
                compare(rubric, report, aided)
