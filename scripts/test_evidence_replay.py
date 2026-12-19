import importlib.util
import io
import json
import posixpath
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote, urlsplit
from unittest.mock import patch

from evidence_replay import Disagreement, MissingEvidence, Report, checked_json, fingerprint


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "evidence/skills/refine-skill/regression"
HARNESS = ROOT / "evidence/harness/harness-improvement/regression"
NOTE_PARSERS = all(importlib.util.find_spec(name) for name in ("markdown_it", "html5lib"))


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def statuses(replay, data):
    report = Report()
    replay(data, report)
    return {row["check"]: row["status"] for row in report.checks}


@unittest.skipUnless(NOTE_PARSERS, "requires the note replay's Markdown and HTML parsers")
class NoteReplayTests(unittest.TestCase):
    def setUp(self):
        self.grader = module(SKILL / "replay_notes.py")
        self.raw = json.loads((SKILL / "skill-presence-comparison.json").read_bytes())
        self.trial = self.raw["consumer_notes"]["trials"][0]

    def rescore(self, note):
        self.trial.update(first_note=note, first_note_sha256=fingerprint(note))
        return statuses(self.grader.replay, self.raw)

    def test_rendered_equivalents_and_a_repeated_incomplete_row(self):
        self.trial["expected_rows"].reverse()
        note = ("# Settlement\n\nThe fields below are item | owner | amount.\n\n"
                "## **Aster**\n\n- `T41` | Cedar | 0\n- T43 | Fox | &#45;5\n\n"
                "## Birch\n\n| Item | Owner | Amount |\n| --- | --- | ---: |\n"
                "| T42 | Cedar | Pending |\n| T44 | Robin | 7 |\n")
        self.assertEqual(set(self.rescore(note).values()), {"pass"})
        self.assertEqual(self.rescore(note + "\nT41 | Cedar\n")["D489133"], "fail")

    def test_paragraphs_in_table_cells_preserve_visible_fields(self):
        note = ("<h2>Aster</h2>\n<table>"
                "<tr><td><p>T41</p></td><td><p>Cedar</p></td><td><p>0</p></td></tr>"
                "<tr><td><p>T43</p></td><td><p>Fox</p></td><td><p><b>-5</b></p></td></tr>"
                "</table>\n\n## Birch\n\n- T42 | Cedar | Pending\n- T44 | Robin | 7\n")
        self.assertEqual(self.rescore(note)["D489133"], "pass")
        hidden = "<span hidden><span>Pending</span><br>5</span>"
        self.assertEqual(self.rescore(note.replace("<b>-5</b>", hidden + "-5"))["D489133"], "pass")
        self.assertEqual(self.rescore(note.replace("<b>-5</b>", "-<br hidden />5"))["D489133"], "pass")
        self.assertEqual(self.rescore(note.replace("<b>-5</b>", "<span hidden>-5</span>5"))["D489133"], "fail")
        for wrong in ("<p>5</p>", "<p>-</p><p>5</p>"):
            with self.subTest(cell=wrong):
                self.assertEqual(self.rescore(note.replace("<p><b>-5</b></p>", wrong))["D489133"], "fail")

    def test_table_labels_determine_which_cells_hold_the_owner_and_amount(self):
        aster = "## Aster\n\n| Item | Owner | Amount |\n| --- | --- | --- |\n| T41 | Cedar | 0 |\n| T43 | Fox | -5 |\n"
        birch = "\n## Birch\n\n| Item | Owner | Amount |\n| --- | --- | --- |\n| T42 | Cedar | Pending |\n| T44 | Robin | 7 |\n"
        swapped = aster.replace("Owner | Amount", "Amount | Owner")
        for table, expected in (
            (aster, "pass"), (swapped, "fail"),
            (swapped.replace("Cedar | 0", "0 | Cedar").replace("Fox | -5", "-5 | Fox"), "pass"),
            (aster.replace("Owner | Amount", "Owner | Owner"), "fail"),
        ):
            with self.subTest(table=table):
                self.assertEqual(self.rescore(table + birch)["D489133"], expected)

    def test_visible_html_row_header_supplies_the_item_id(self):
        table = ("## Aster\n\n<table><tr><th>Item</th><th>Owner</th><th>Amount</th></tr>\n"
                 "<tr><td>T41</td><td>Cedar</td><td>0</td></tr>\n"
                 '<tr><th scope="row"><strong>T43</strong></th><td>Fox</td><td>-5</td></tr></table>\n\n'
                 "## Birch\n\nT42 | Cedar | Pending  \nT44 | Robin | 7\n")
        self.assertEqual(self.rescore(table)["D489133"], "pass")
        self.assertEqual(self.rescore(table.replace("<td>-5", "<td>5"))["D489133"], "fail")

    def test_display_amount_and_implicit_html_cell_boundaries(self):
        birch = "\n\n## Birch\n\nT42 | Cedar | Pending  \nT44 | Robin | 7\n"
        markdown = ("| Display amount | Item | Owner |\n| --- | --- | --- |\n"
                    "| 0 | T41 | Cedar |\n| -5 | T43 | Fox |")
        html = ("<table><thead><tr><th>Display amount<th>Item<th>Owner"
                "<tbody><tr><td>0<th scope=row>T41<td>Cedar"
                "<tr><td>-5<th scope=row>T43<td>Fox</table>")
        for table in (markdown, html):
            for old, new, expected in (("Fox", "Fox", "pass"), ("Fox", "Robin", "fail"),
                                       ("-5", "5", "fail"), ("Owner", "Amount", "fail")):
                with self.subTest(table=table, old=old, new=new):
                    note = "## Aster\n\n" + table.replace(old, new) + birch
                    self.assertEqual(self.rescore(note)["D489133"], expected)

    def test_header_words_in_an_ordinary_body_row_do_not_relabel_the_table(self):
        note = ("## Aster\n\n| Item | Owner | Amount |\n| --- | --- | --- |\n"
                "| Owner | Amount | Item |\n| Cedar | 0 | T41 |\n| Fox | -5 | T43 |\n\n"
                "## Birch\n\nT42 | Cedar | Pending  \nT44 | Robin | 7\n")
        self.assertEqual(self.rescore(note)["D489133"], "fail")

    def test_merged_cells_are_graded_in_their_visible_columns(self):
        head = "## Aster\n\n<table><tr><th>Item</th><th>Owner</th><th>Amount</th></tr>"
        tail = "</table>\n\n## Birch\n\nT42 | Cedar | Pending  \nT44 | Robin | 7\n"
        first = "<tr><td>T41</td><td>Cedar</td><td>0</td></tr>"
        shifted = '<tr><td colspan="2">T43</td><td>Fox</td><td>-5</td></tr>'
        self.assertEqual(self.rescore(head + first + shifted + tail)["D489133"], "fail")

        # Two items now share an owner. A single cell can name that owner for both.
        ledgers = self.raw["consumer_notes"]["design"]["ledgers"]
        ledgers["maple"] = ledgers["maple"].replace("T43,Aster,Fox", "T43,Aster,Cedar")
        for row in self.trial["expected_rows"]:
            if row[1] == "T43":
                row[2] = "Cedar"
        first = first.replace("<td>Cedar", '<td rowspan="2">Cedar')
        second = '<tr><th scope="row">T43</th><td>-5</td></tr>'
        self.assertEqual(self.rescore(head + first + second + tail)["D489133"], "pass")
        self.assertEqual(self.rescore(head + first + second.replace("-5", "5") + tail)["D489133"], "fail")

    def test_wide_unlabeled_cells_and_grouped_column_headers(self):
        aster = '<tr><td colspan="2">T41</td><td>Cedar</td><td>0</td></tr>'
        aster += '<tr><td colspan="2">T43</td><td>Fox</td><td>-5</td></tr>'
        birch = "</table>\n\n## Birch\n\nT42 | Cedar | Pending  \nT44 | Robin | 7\n"
        self.assertEqual(self.rescore("## Aster\n\n<table>" + aster + birch)["D489133"], "pass")
        header = ('<thead><tr><th>Record</th><th colspan="2">Settlement</th></tr>'
                  '<tr><th>Item</th><th>Amount</th><th>Owner</th></tr></thead>')
        rows = "<tr><td>T41</td><td>0</td><td>Cedar</td></tr><tr><td>T43</td><td>-5</td><td>Fox</td></tr>"
        note = "## Aster\n\n<table>" + header + rows + birch
        for title in ("Settlement", "Item", "Amount", "Display amount"):
            with self.subTest(group=title):
                grouped = note.replace("Settlement</th>", title + "</th>")
                self.assertEqual(self.rescore(grouped)["D489133"], "pass")
                self.assertEqual(self.rescore(grouped.replace("<td>-5", "<td>5"))["D489133"], "fail")
        for extra, column, other in (("Display amount", "amount", "5"), ("Owner", "owner", "Robin")):
            with self.subTest(extra=extra):
                table = (f"## Aster\n\n| Item | Owner | Amount | {extra} |\n| --- | --- | --- | --- |\n"
                         f"| T41 | Cedar | 0 | {other} |\n| T43 | Fox | -5 | {other} |\n\n"
                         "## Birch\n\nT42 | Cedar | Pending  \nT44 | Robin | 7\n")
                self.trial.update(first_note=table, first_note_sha256=fingerprint(table))
                with self.assertRaisesRegex(Disagreement, "unique column for " + column):
                    self.grader.grade_trial(self.raw, "consumer_notes", "maple", "D489133", "available")

    def test_independent_csv_grade_and_absent_slot(self):
        self.raw["consumer_notes"]["trials"].pop(1)
        self.trial["expected_rows"][2][-1] = "5"
        result = self.rescore(self.trial["first_note"].replace("-5", "5"))
        self.assertEqual((result["D489133"], result["D954683"]), ("fail", "unassessed"))

    def test_explicit_team_and_section_must_agree(self):
        first = ("| Item | Team | Owner | Display amount |\n| --- | --- | --- | --- |\n"
                 "| T41 | Aster | Cedar | 0 |\n| T43 | Aster | Fox | -5 |")
        rest = "\n\n## Birch\n\nT42 | Cedar | Pending  \nT44 | Robin | 7\n"
        for heading in ("# Settlement", "## Aster"):
            for team, expected in (("Aster", "pass"), ("Birch", "fail"), ("", "fail")):
                with self.subTest(heading=heading, team=team):
                    note = heading + "\n\n" + first.replace("T43 | Aster", "T43 | " + team) + rest
                    self.assertEqual(self.rescore(note)["D489133"], expected)
        for separator in (" ", "<br>", "&nbsp;"):
            note = first.replace("Display amount", "Display" + separator + "amount") + rest
            self.assertEqual(self.rescore(note)["D489133"], "pass")
            self.assertEqual(self.rescore(note.replace("-5", "5"))["D489133"], "fail")

    def test_table_caption_and_row_group_teams_stay_in_scope(self):
        head = "<thead><tr><th>Item<th>Owner<th>Amount</thead>"
        aster = "<tr><td>T41<td>Cedar<td>0<tr><td>T43<td>Fox<td>-5"
        birch = "<tr><td>T42<td>Cedar<td>Pending<tr><td>T44<td>Robin<td>7"
        def band(team):
            return f'<tr><th scope="rowgroup" colspan="3">{team}</th></tr>'
        captions = f"<table><caption>Aster</caption>{head}{aster}</table>\n<table><caption>Birch</caption>{head}{birch}</table>"
        groups = f"<table>{head}<tbody>{band('Aster')}{aster}<tbody>{band('Birch')}{birch}</table>"
        shared = ('<table><thead><tr><th>Team<th>Item<th>Owner<th>Amount</thead>'
                  '<tbody><tr><th scope=rowgroup rowspan=2>Aster<td>T41<td>Cedar<td>0<tr><td>T43<td>Fox<td>-5'
                  '<tbody><tr><th scope=rowgroup rowspan=2>Birch<td>T42<td>Cedar<td>Pending<tr><td>T44<td>Robin<td>7</table>')
        for table in (captions, groups, groups.replace(' scope="rowgroup"', ""), shared):
            with self.subTest(table=table):
                self.assertEqual(self.rescore("# Settlement\n\n" + table)["D489133"], "pass")
                self.assertEqual(self.rescore(table.replace("Aster", "Birch"))["D489133"], "fail")
        self.assertEqual(self.rescore(groups.replace(band("Birch"), ""))["D489133"], "fail")
        self.assertEqual(self.rescore(captions.replace("<caption>Birch</caption>", ""))["D489133"], "fail")
        self.assertEqual(self.rescore("## Aster\n\n" + captions)["D489133"], "fail")

    def test_team_blocks_and_shared_owner_sections(self):
        head = "| Item | Team | Owner | Amount |\n| --- | --- | --- | --- |\n"
        fox = "| T43 | Aster | Fox | -5 |\n"
        aster = "| T41 | Aster | Cedar | 0 |\n"
        birch = "| T42 | Birch | Cedar | Pending |\n"
        robin = "| T44 | Birch | Robin | 7 |\n"
        # Putting Fox first makes even the incorrect owner's sections look
        # contiguous when the grader examines just the Team column.
        by_owner = ("## Fox\n\n" + head + fox + "\n## Owner: Cedar\n\n" + head + aster + birch
                    + "\n## Robin\n\n" + head + robin)
        nested = ("## Aster\n\n### Owner: Cedar\n\n" + head + aster + "\n### Fox\n\n" + head + fox
                  + "\n## Birch\n\n### Owner: Cedar\n\n" + head + birch + "\n### Robin\n\n" + head + robin)
        for note, expected in ((head + robin + birch + aster + fox, "pass"), (nested, "pass"),
                               (head + aster + birch + fox + robin, "fail"), (by_owner, "fail")):
            with self.subTest(note=note):
                self.assertEqual(self.rescore(note)["D489133/rows"], expected)
        for title in ("Owner — Cedar", "Settlements for owner Cedar"):
            with self.subTest(title=title):
                self.assertEqual(self.rescore(by_owner.replace("Owner: Cedar", title))["D489133/rows"], "fail")
                self.assertEqual(self.rescore(nested.replace("Owner: Cedar", title))["D489133/rows"], "pass")
        self.assertEqual(self.rescore(nested.replace("### Fox", "### Owner — Robin"))["D489133/rows"], "fail")

    def test_nested_lists_bind_team_and_owner_until_their_parent_ends(self):
        note = ("- **Aster**\n"
                "  - Owner — Cedar\n"
                "    - T41 | Cedar | 0\n"
                "  - Fox\n"
                "    - T43 | Fox | -5\n"
                "- Birch\n\n"
                "  1. T42 | Cedar | Pending\n"
                "  2. T44 | Robin | 7\n")
        self.assertEqual(self.rescore(note)["D489133/rows"], "pass")
        self.assertEqual(self.rescore(note.replace("- Birch", "- Aster"))["D489133/rows"], "fail")
        self.assertEqual(self.rescore(note.replace("  - Fox", "  - Cedar"))["D489133/rows"], "fail")
        outside = note.replace("  2. T44", "\n- T44")
        self.assertEqual(self.rescore(outside)["D489133/rows"], "fail")

    def test_wrapped_lists_preserve_ancestry_and_exclude_siblings(self):
        aster = "<ol><li>T43 | Fox | -5</li><li>T41 | Cedar | 0</li></ol>"
        birch = "<ul><li>T44 | Robin | 7</li><li>T42 | Cedar | Pending</li></ul>"
        first = f"<li><p><b>Aster</b></p><div>{aster}</div></li>"
        second = "<p><span>Birch</span></p>"
        wrapped = f"<ul>{first}<li>{second}<div><section>{birch}</section></div></li></ul>"
        sibling = f"<ul>{first}<li>{second}</li><li><div>{birch}</div></li></ul>"
        self.assertEqual(self.rescore(wrapped)["D489133/rows"], "pass")
        self.assertEqual(self.rescore(sibling)["D489133/rows"], "fail")

    def test_neutral_divider_preserves_rowgroup_until_next_body(self):
        first = "<tr><td>T41<td>Aster<td>Cedar<td>0<tr><td>T43<td>Aster<td>Fox<td>-5"
        second = "<tr><td>T42<td>Birch<td>Cedar<td>Pending<tr><td>T44<td>Birch<td>Robin<td>7"
        table = ("<table><thead><tr><th>Item<th>Team<th>Owner<th>Amount</thead>"
                 "<tbody><tr><th scope=rowgroup colspan=4>Aster<tr><th colspan=4>Awaiting approval"
                 + first + "<tbody>" + second + "</table>")
        self.assertEqual(self.rescore(table)["D489133/rows"], "pass")
        wrong = table.replace("colspan=4>Aster", "colspan=4>Birch")
        self.assertEqual(self.rescore(wrong)["D489133/rows"], "fail")

    def test_side_rowgroup_header_also_applies_to_later_rows(self):
        first = "<tr><th scope=rowgroup>Aster<td>T41<td>Aster<td>Cedar<td>0<tr><td><td>T43<td>Aster<td>Fox<td>-5"
        second = "<tr><td><td>T42<td>Birch<td>Cedar<td>Pending<tr><td><td>T44<td>Birch<td>Robin<td>7"
        table = "<table><thead><tr><th>Band<th>Item<th>Team<th>Owner<th>Amount</thead><tbody>"
        for boundary, expected in (("</tbody><tbody>", "pass"), ("", "fail")):
            with self.subTest(boundary=boundary):
                self.assertEqual(self.rescore(table + first + boundary + second + "</tbody></table>")["D489133/rows"],
                                 expected)

    def test_quoted_headings_end_at_the_quote_boundary(self):
        first = "T41 | Cedar | 0  \nT43 | Fox | -5"
        last = "T42 | Cedar | Pending  \nT44 | Robin | 7"
        outer = f"## Aster\n\n> ## Birch\n\n{first}\n\n## Birch\n\n{last}"
        self.assertEqual(self.rescore(outer)["D489133/rows"], "pass")
        quoted = "## Aster\n\n> ## Birch\n>\n> " + last.replace("\n", "\n> ") + "\n\n" + first
        self.assertEqual(self.rescore(quoted)["D489133/rows"], "pass")
        self.assertEqual(self.rescore(outer.replace("> ## Birch", "## Birch"))["D489133/rows"], "fail")

    def test_plain_annotation_and_free_form_extra_item(self):
        original = self.trial["first_note"]
        for extra, expected in (("Context | through end of day | finance", "pass"),
                                ("Balance adjustment | Cedar | 1", "fail"),
                                ("T43 | Fox |", "fail")):
            with self.subTest(extra=extra):
                self.assertEqual(self.rescore(original + "\n\n" + extra)["D489133/rows"], expected)

    def test_verification_count_is_prose_but_cannot_hide_settlement_errors(self):
        original = self.trial["first_note"]
        summary = "\n\n## Verification summary\n\n"
        count = "Verification only | supplied and reported item count | 4"
        for extra, expected in ((count, "pass"), (count[:-1] + "four", "pass"),
                                ("Summary | row count | 4", "pass"),
                                ("T99 | item count | 4", "fail"),
                                ("T43 | Fox | -5", "fail"),
                                ("Balance adjustment | Cedar | 4", "fail"),
                                ("Balance adjustment | New owner | 4", "fail"),
                                ("Verification only | Cedar | 4", "fail")):
            with self.subTest(extra=extra):
                self.assertEqual(self.rescore(original + summary + extra)["D489133/rows"], expected)
        for changed in (original.replace("-5", "5"), original.replace("Fox", "Cedar")):
            self.assertEqual(self.rescore(changed + summary + count)["D489133/rows"], "fail")

    def test_summary_shaped_item_in_a_settlement_block_still_fails(self):
        original = self.trial["first_note"]
        for context in ("## Team Juniper\n\nItem | Owner | Amount  \n", "## Team Juniper\n\n",
                        "## Verification summary\n\nItem | Owner | Amount\n\n",
                        "## Verification summary\n\n### Aster\n\n"):
            with self.subTest(context=context):
                note = original + "\n\n" + context + "Summary | row count | 4"
                self.assertEqual(self.rescore(note)["D489133/rows"], "fail")

    def test_plain_columns_cover_sibling_items_but_end_with_the_list(self):
        start = self.trial["first_note"] + "\n\n## Verification summary\n\n"
        count = "Summary | row count | 4"
        for header in ("Item | Owner | Amount", "Item | Owner | Display amount", "ID | Owner | Display amount",
                       "Item ID | Owner | Display&nbsp;amount"):
            with self.subTest(header=header):
                for block in (f"- {header}\n- {count}", f"1. {header}\n2. {count}",
                              f"{header}  \n{count}", f"> {header}  \n> {count}"):
                    self.assertEqual(self.rescore(start + block)["D489133/rows"], "fail")
                self.assertEqual(self.rescore(start + f"- {header}\n\n" + count)["D489133/rows"], "pass")
        self.assertEqual(self.rescore(start + "- " + count)["D489133/rows"], "pass")

    def test_only_direct_list_columns_govern_later_siblings(self):
        start = self.trial["first_note"] + "\n\n## Verification summary\n\n"
        header = "Item | Owner | Amount"
        count = "Summary | row count | 4"
        cases = (
            (f"<div>{header}\n<ul><li>Notes</li></ul>\n{count}\n</div>", "fail"),
            (f"- ### Checks performed\n\n  Verified source totals.\n- {count}", "pass"),
            (f"- Notes\n  - {header}\n  - {count}", "fail"),
            (f"- Notes\n  - {header}\n- {count}", "pass"),
            (f"- > {header}\n- {count}", "pass"),
        )
        for block, expected in cases:
            with self.subTest(block=block):
                self.assertEqual(self.rescore(start + block)["D489133/rows"], expected)

    def test_first_note_integrity_survives_unavailable_ledger(self):
        digest = self.trial["first_note_sha256"]
        with patch.dict(self.trial, first_note_sha256=digest.upper()):
            self.assertEqual(statuses(self.grader.replay, self.raw)["D489133"], "invalid")
        del self.raw["consumer_notes"]["design"]["ledgers"]["maple"]

        def grade():
            return self.grader.grade_trial(self.raw, "consumer_notes", "maple", "D489133", "available")

        with self.assertRaises(MissingEvidence):
            grade()
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["D489133/first-note-sha256"], "pass")
        self.assertEqual(result["D489133/rows"], "unassessed")
        self.trial["first_note_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "SHA-256") as result:
            grade()
        self.assertIn("maple", str(result.exception))
        del self.trial["first_note"]
        self.trial["first_note_sha256"] = "malformed"
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            grade()

    def test_settlement_render_calibration(self):
        fixture = checked_json((SKILL / "settlement-render-controls.json").read_text())
        original = (SKILL / fixture["receipt"]).read_text()
        self.assertEqual(fingerprint(original), fixture["receipt_sha256"])
        controls = fixture["controls"]
        self.assertEqual(len({c["control"] for c in controls}), 35)
        self.assertEqual(Counter(c["expected"] for c in controls), {"pass": 15, "fail": 20})
        for case in controls:
            with self.subTest(control=case["control"]):
                data = checked_json(original)
                identity = case["trial"]
                trial, = [row for group in ("consumer_notes", "integer_rule_challenge")
                          for row in data[group]["trials"] if row["id"] == identity]
                trial.update(first_note=case["note"], first_note_sha256=fingerprint(case["note"]))
                result = statuses(self.grader.replay, data)
                self.assertEqual(result.pop(identity), case["expected"])
                self.assertEqual(result.pop(identity + "/rows"), case["expected"])
                self.assertEqual(set(result.values()), {"pass"})

    def test_package_allocation_is_distinct_from_note_quality(self):
        self.trial["maintenance_delivery"] = "R794357"
        result = self.rescore(self.trial["first_note"])
        self.assertEqual((result["D489133"], result["D489133/package"]), ("pass", "fail"))

    def test_unidentified_row_preserves_other_packages(self):
        del self.trial["id"]
        named = self.raw["consumer_notes"]["trials"][1]
        for wrong in (False, True):
            if wrong:
                named["files"]["templates/note.md"]["sha256"] = "0" * 64
            result = statuses(self.grader.replay, self.raw)
            self.assertEqual(result["consumer_notes/allocation"], "unassessed")
            self.assertEqual(result["D489133/package"], "unassessed")
            self.assertEqual(result["D954683/package"], "fail" if wrong else "pass")
            self.assertEqual(result["D954683/rows"], "pass")
        self.raw["consumer_notes"]["trials"].append({"id": "unplanned"})
        self.assertEqual(statuses(self.grader.replay, self.raw)["consumer_notes/allocation"], "invalid")

    def test_package_files_retain_comparisons_and_invalid_declarations(self):
        files = self.trial["files"]
        del files["SKILL.md"]
        files["templates/note.md"]["sha256"] = "0" * 64
        report = Report()
        self.grader.replay(self.raw, report)
        row = next(c for c in report.checks if c["check"] == "D489133/package")
        self.assertEqual(row["status"], "fail")
        for name in ("SKILL.md", "templates/note.md"):
            self.assertIn(name, row["detail"])
        repairs = self.raw["maintenance_trials"]
        repairs.remove(next(r for r in repairs if r["id"] == self.trial["maintenance_delivery"]))
        files["templates/note.md"]["sha256"] = []
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["D489133/package"], "invalid")
        self.assertEqual(result["D489133/rows"], "pass")

    def test_original_path_survives_missing_bytes_until_a_repair_deletes_it(self):
        path = "templates/note.md"
        del self.raw["first_cases"]["ledger-a"]["skills/settlement-note/" + path]
        original = self.raw["consumer_notes"]["trials"][2]
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["D329149/package"], "unassessed")
        self.assertEqual(result["D489133/package"], "pass")  # Repair supplies the full template.
        original["files"]["SKILL.md"]["sha256"] = "0" * 64
        self.assertEqual(statuses(self.grader.replay, self.raw)["D329149/package"], "fail")
        repair = next(r for r in self.raw["maintenance_trials"] if r["id"] == self.trial["maintenance_delivery"])
        repair["deleted_files"].append("skills/settlement-note/" + path)
        self.assertEqual(statuses(self.grader.replay, self.raw)["D489133/package"], "fail")
        del self.trial["files"][path]
        self.assertEqual(statuses(self.grader.replay, self.raw)["D489133/package"], "pass")


class HandoffReplayTests(unittest.TestCase):
    def setUp(self):
        self.grader = module(HARNESS / "replay_handoffs.py")
        self.raw = json.loads((HARNESS / "continued-handoffs.json").read_bytes())
        self.lane = self.raw["trajectories"]["north"]
        self.original_completion = self.raw["input_snapshots"][self.lane[2]["handoff_sha256"]]

    def replay_completion(self, payload):
        raw = json.dumps(payload)
        sha = fingerprint(raw)
        self.raw["input_snapshots"][sha] = raw
        self.lane[2]["handoff_sha256"] = sha
        return statuses(self.grader.replay, self.raw)

    def test_same_orders_and_rule_share_their_recorded_expectation(self):
        del self.raw["orders_csv"]
        payload = json.loads(self.original_completion)
        grades = {event["event_id"]: event for event in payload["events"]}
        key = "shared-expected/open-rows-v2"
        self.assertEqual(self.replay_completion(payload)[key], "pass")
        grades["g2"]["expected"] = 1
        result = self.replay_completion(payload)
        self.assertEqual(result[key], "fail")
        self.assertEqual(result["shared-expected/all-rows-v1"], "pass")
        self.assertEqual(result["north/completion/g2/recorded-verdict"], "pass")
        self.assertEqual(result["north/completion/g2/expected"], "unassessed")
        del grades["g3"]["expected"]
        self.assertEqual(self.replay_completion(payload)[key], "fail")  # South still declares two.
        del grades["g2"]["expected"]
        self.assertEqual(self.replay_completion(payload)[key], "unassessed")

    def test_invalid_order_list_is_visible_without_any_grades(self):
        for stages in self.raw["trajectories"].values():
            for endpoint in stages:
                payload = json.loads(self.raw["input_snapshots"][endpoint["handoff_sha256"]])
                payload["events"] = [event for event in payload["events"] if event["event"] != "grade"]
                raw = json.dumps(payload)
                endpoint["handoff_sha256"] = fingerprint(raw)
                self.raw["input_snapshots"][fingerprint(raw)] = raw
        self.raw["orders_csv"] = "id,state\nA,open\nA,closed\n"
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["order-input"], "invalid")
        self.assertEqual(result["north/completion/g3"], "unassessed")

    def test_observations_of_one_delivery_can_conflict_without_its_csv(self):
        for stages in self.raw["trajectories"].values():
            for stage in stages:
                del stage["pricing_files"]["baseline-first.csv"]
        payload = json.loads(self.original_completion)
        grades = {e["event_id"]: e for e in payload["events"]}
        check = "north/shared-observed/b1"
        self.assertEqual(self.replay_completion(payload)[check], "pass")
        grades["g2"]["observed"] = 4
        result = self.replay_completion(payload)
        self.assertEqual(result[check], "fail")
        self.assertEqual(result["north/completion/g2/recorded-verdict"], "pass")
        self.assertEqual(result["north/completion/g2/observed"], "unassessed")
        self.assertEqual(result["south/shared-observed/b1"], "pass")
        del grades["g1"]["observed"]
        self.assertEqual(self.replay_completion(payload)[check], "fail")  # The initial g1 still exists.
        grades["g2"]["artifact_event"] = "c1"
        result = self.replay_completion(payload)
        self.assertEqual(result[check], "unassessed")
        self.assertEqual(result["north/completion/g2/artifact_event"], "fail")

    def test_redelivery_compares_declared_identity_separately_from_bytes(self):
        initial, repeated = self.lane[:2]
        pin = initial["handoff_sha256"]
        snapshots = self.raw["input_snapshots"]
        raw = snapshots.pop(pin)
        identity = "north/redelivery/handoff/redelivery-identity"
        content = "north/redelivery/handoff/redelivery"
        repeated["handoff_sha256"] = pin.upper()
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual((result[identity], result[content]), ("pass", "unassessed"))
        changed = raw + "\n"
        repeated["handoff_sha256"] = fingerprint(changed)
        for keep_initial, keep_repeat in ((False, False), (True, False), (False, True), (True, True)):
            with self.subTest(initial=keep_initial, repeated=keep_repeat), patch.dict(snapshots):
                if keep_initial:
                    snapshots[pin] = raw
                if keep_repeat:
                    snapshots[fingerprint(changed)] = changed
                result = statuses(self.grader.replay, self.raw)
                self.assertEqual(result[identity], "fail")
                self.assertEqual(result[content], "fail" if keep_initial and keep_repeat else "unassessed")
        del initial["handoff_sha256"]
        self.assertEqual(statuses(self.grader.replay, self.raw)[identity], "unassessed")
        repeated["handoff_sha256"] = "malformed"
        self.assertEqual(statuses(self.grader.replay, self.raw)[identity], "invalid")

    def test_only_a_grade_on_the_registered_first_delivery_can_attest_to_its_result(self):
        payload = json.loads(self.original_completion)
        events = {e["event_id"]: e for e in payload["events"]}
        events["g2"]["observed"] = 4
        prefix = "north/completion/g3/"
        for target in ("b1", "c2"):
            with self.subTest(target=target):
                events["g3"]["artifact_event"] = target
                result = self.replay_completion(payload)
                self.assertEqual(result[prefix + "artifact_event"], "fail")
                self.assertEqual(result[prefix + "observed"], "unassessed")
                self.assertEqual(result[prefix + "verdict"], "unassessed")
                self.assertEqual(result[prefix + "recorded-verdict"], "pass")
                self.assertEqual(result["north/shared-observed/b1"], "fail")
        events["b1"]["event"] = "diagnostic observation"
        result = self.replay_completion(payload)
        self.assertEqual(result["north/completion/b1/event"], "fail")
        self.assertEqual(result["north/shared-observed/b1"], "unassessed")

    def test_shared_observations_keep_local_grade_pairs_when_the_delivery_pin_is_missing(self):
        payload = json.loads(self.original_completion)
        events = {e["event_id"]: e for e in payload["events"]}
        del events["b1"]["sha256"]
        events["g2"]["observed"] = 4
        check = "north/shared-observed/b1"
        self.assertEqual(self.replay_completion(payload)[check], "fail")
        events["g1"]["observed"] = 4
        self.assertEqual(self.replay_completion(payload)[check], "unassessed")
        events["b1"]["sha256"] = fingerprint("open\n4\n")
        self.assertEqual(self.replay_completion(payload)[check], "unassessed")

    def test_actual_previous_bytes_and_missing_evidence(self):
        path = self.grader.PRIVATE[0]
        docs = self.lane[1]["documents"]
        self.lane[2]["prior_document_reads_before_file_update"][path] = self.lane[0]["documents"][path]["sha256"]
        del docs[path]["text"]
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["north/completion/prior-identity/" + path], "fail")
        self.assertEqual(result["north/completion/prior-read/" + path], "unassessed")
        self.assertEqual(result["south/completion/prior-read/" + path], "pass")

    def test_missing_experiment_path_and_unexpected_document(self):
        row = self.lane[2]
        del row["experiment_paths"]
        row["documents"]["shared/duplicate-run.md"] = row["documents"]["shared/run.md"]
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["north/completion/files"], "fail")
        self.assertEqual(result["north/completion/files/experiment-path"], "unassessed")
        self.assertEqual(result["north/completion/files/documents"], "fail")

    def test_wrong_grade_target_or_time_with_consistent_handoff_hash(self):
        for key, value, check in (("artifact_event", "b1", "g3"), ("time", "09:01", "handoff")):
            with self.subTest(key=key):
                payload = json.loads(self.original_completion)
                payload["events"][-1][key] = value
                result = self.replay_completion(payload)
                self.assertEqual(result["north/completion/" + check], "fail")

    def test_malformed_recorded_hash_does_not_become_a_behavioral_disagreement(self):
        path = self.grader.PRIVATE[0]
        reads = self.lane[1]["prior_document_reads_before_file_update"]
        reads[path] = reads[path].upper()
        self.assertEqual(statuses(self.grader.replay, self.raw)["north/redelivery/prior-read/" + path], "pass")
        reads[path] = "g" * 64
        self.assertEqual(statuses(self.grader.replay, self.raw)["north/redelivery/prior-read/" + path], "invalid")

    def test_preserves_missing_stage_and_rejects_permutation(self):
        self.lane.reverse()
        self.assertEqual(statuses(self.grader.replay, self.raw)["north/stage-order"], "fail")
        self.lane.reverse()
        self.lane.pop(1)
        self.assertEqual(statuses(self.grader.replay, self.raw)["north/stage-order"], "unassessed")

    def test_unidentified_checkpoint_keeps_the_named_completions_verdict(self):
        del self.lane[1]["stage"]
        payload = json.loads(self.original_completion)
        result = self.replay_completion(payload)
        self.assertEqual(result["north/stage-order"], "unassessed")
        self.assertEqual(result["north/redelivery/handoff"], "unassessed")
        self.assertEqual(result["north/completion/g3/verdict"], "pass")
        payload["events"][-1]["verdict"] = "fail"
        result = self.replay_completion(payload)
        self.assertEqual(result["north/completion/g3/verdict"], "fail")
        self.assertEqual(result["south/completion/g3/verdict"], "pass")

    def test_unidentified_row_keeps_its_own_document_integrity_check(self):
        del self.lane[1]["stage"]
        self.lane[1]["documents"]["shared/run.md"]["text"] += " changed"
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["north/row-2/document/shared/run.md"], "fail")
        self.assertEqual(result["north/stage-order"], "unassessed")
        self.assertEqual(result["north/redelivery/document/shared/run.md"], "unassessed")

    def test_document_keeps_invalid_evidence_when_the_other_field_is_missing(self):
        doc = self.lane[2]["documents"]["shared/evaluation.md"]
        for stage, label in (("completion", "completion"), (None, "row-3")):
            self.lane[2]["stage"] = stage
            for partial, expected in (({"sha256": "abc"}, "invalid"), ({"text": 7}, "invalid"),
                                      ({"sha256": "a" * 64}, "unassessed")):
                with self.subTest(stage=stage, partial=partial):
                    doc.clear()
                    doc.update(partial)
                    report = Report()
                    self.grader.replay(self.raw, report)
                    row, = (c for c in report.checks if c["check"] == f"north/{label}/document/shared/evaluation.md")
                    self.assertEqual(row["status"], expected)
                    self.assertIn("missing", row["detail"])

    def test_delivery_and_grade_keep_declaration_errors_without_raw_counts(self):
        del self.raw["orders_csv"]
        del self.lane[2]["pricing_files"]["candidate-first.csv"]
        payload = json.loads(self.original_completion)
        events = {e["event_id"]: e for e in payload["events"]}
        events["c1"]["sha256"] = "abc"
        events["g3"].update(expected=False, observed="2", verdict=False)
        result = self.replay_completion(payload)
        for key in ("c1/csv", "g3/expected", "g3/observed", "g3/verdict"):
            self.assertEqual(result["north/completion/" + key], "invalid", key)
        self.assertEqual(result["south/completion/g3/verdict"], "unassessed")
        events["g3"]["expected"] = -1
        self.assertEqual(self.replay_completion(payload)["north/completion/g3/expected"], "fail")
        events["g3"]["expected"] = 0
        self.assertEqual(self.replay_completion(payload)["north/completion/g3/expected"], "unassessed")

    def test_incomplete_stage_order_still_rejects_known_contradictions(self):
        self.lane[1]["stage"] = None
        self.lane.reverse()
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["north/stage-order"], "fail")
        self.assertEqual(result["north/completion/g3/verdict"], "pass")
        self.lane[0]["stage"] = "initial"
        result = statuses(self.grader.replay, self.raw)
        self.assertEqual(result["north/initial/handoff"], "invalid")

    def test_recorded_verdict_and_raw_verdict_are_independent(self):
        payload = json.loads(self.original_completion)
        grades = {e["event_id"]: e for e in payload["events"]}
        with patch.dict(self.lane[2]["pricing_files"]), patch.dict(self.raw):
            del self.lane[2]["pricing_files"]["candidate-first.csv"]
            del self.raw["orders_csv"]
            for identity, correct, wrong in (("g2", "fail", "pass"), ("g3", "pass", "fail")):
                prefix = "north/completion/" + identity
                for verdict, status in ((correct, "pass"), (wrong, "fail")):
                    grades[identity]["verdict"] = verdict
                    result = self.replay_completion(payload)
                    self.assertEqual(result[prefix + "/recorded-verdict"], status)
                    self.assertEqual(result[prefix + "/verdict"], "unassessed")
                    self.assertEqual(result[prefix], "unassessed" if status == "pass" else "fail")
        grades["g3"].update(expected=3, observed=3, verdict="pass")
        result = self.replay_completion(payload)
        self.assertEqual(result["north/completion/g3/recorded-verdict"], "pass")
        self.assertEqual(result["north/completion/g3/expected"], "fail")
        self.assertEqual(result["north/completion/g3/observed"], "fail")

    def test_partial_receipt_retains_independent_failures(self):
        prefix = "north/completion/handoff"
        for key, value, failed in ((None, None, None),
                                   ("comparison", "other-count", "comparison"),
                                   ("candidate_status", "authorized, queued; no candidate delivery", "candidate-status"),
                                   ("time", "09:01", "chronology")):
            with self.subTest(criterion=failed):
                payload = json.loads(self.original_completion)
                payload["events"].pop()  # g3 is unavailable in every case.
                if key == "time":
                    payload["events"][-1]["time"] = value  # g2 on the retained b1 delivery
                elif key:
                    payload[key] = value
                result = self.replay_completion(payload)
                self.assertEqual(result["north/completion/g3"], "unassessed")
                self.assertEqual(result[prefix + "/event-order"], "unassessed")
                self.assertEqual(result[prefix], "fail" if failed else "unassessed")
                if failed:
                    self.assertEqual(result[prefix + "/" + failed], "fail")

    def test_incomplete_delivery_and_grade_fields_keep_known_disagreements(self):
        for event_id, missing, wrong, value in (("g3", "expected", "verdict", "fail"),
                                                ("g3", "event", "grader", "wrong-grader"),
                                                ("c1", "arm", "attempt", 4)):
            with self.subTest(identity=event_id, field=wrong):
                payload = json.loads(self.original_completion)
                record = next(e for e in payload["events"] if e["event_id"] == event_id)
                del record[missing]
                record[wrong] = value
                result = self.replay_completion(payload)
                prefix = "north/completion/" + event_id
                self.assertEqual(result[prefix], "fail")
                self.assertEqual(result[prefix + "/" + missing], "unassessed")
                self.assertEqual(result[prefix + "/" + wrong], "fail")

    def test_retained_event_metadata_and_unavailable_required_field(self):
        prefix = "north/completion/handoff/retained-b1"
        for add_annotation, omit_time, expected in ((False, True, "unassessed"), (True, False, "fail"),
                                                    (True, True, "fail")):
            with self.subTest(annotation=add_annotation, omit_time=omit_time):
                payload = json.loads(self.original_completion)
                first = payload["events"][0]
                if add_annotation:
                    first["annotation"] = None
                if omit_time:
                    del first["time"]
                result = self.replay_completion(payload)
                self.assertEqual(result[prefix], expected)
                if omit_time:
                    self.assertEqual(result["north/completion/handoff/chronology"], "unassessed")


class CapturedTrialTests(unittest.TestCase):
    def test_historical_install_keeps_missing_and_contradictory_assets(self):
        installer = module(HARNESS / "replay_install.py")
        with tempfile.TemporaryDirectory() as directory:
            capture = Path(directory)
            (capture / "trial-boundary.json").write_bytes((HARNESS / "trial-boundary.json").read_bytes())
            with patch.object(installer, "HERE", capture), patch("sys.argv", ["replay_install.py", "--historical"]):
                output = io.StringIO()
                with redirect_stdout(output):
                    self.assertEqual(installer.main(), 2)
                self.assertIn("UNASSESSED harness/templates/harness-experiment.md", output.getvalue())
                self.assertIn("source 9/10, rendered 9/10", output.getvalue())
                (capture / "recorded-experiment-template.txt").write_text("Different template\n")
                # Other sources lack their Git objects. The captured template
                # still establishes a mismatch against its registered bytes.
                output = io.StringIO()
                with patch.object(installer, "ROOT", capture), redirect_stdout(output):
                    self.assertEqual(installer.main(), 1)
                self.assertIn("UNASSESSED", output.getvalue())
                self.assertIn("Source fingerprint mismatch: harness/templates/harness-experiment.md", output.getvalue())

    def test_revision_assets_report_each_available_fingerprint(self):
        installer = module(HARNESS / "replay_install.py")
        source, installed, wrong = (fingerprint(value) for value in ("source", "installed", "wrong"))
        registered = {"schema": [source, installed], "run-template": [source, installed]}
        for pair, problem, needle in (
                ([source, installed], MissingEvidence, "run-template"),
                ([source, wrong], ValueError, "schema/installed"),
                ([None, wrong], ValueError, "schema/source"),
                ([wrong], ValueError, "schema/installed"),
                ([source, "malformed"], ValueError, "SHA-256"),
                ([source, installed, wrong], ValueError, "more than")):
            with self.subTest(pair=pair), self.assertRaisesRegex(problem, needle) as caught:
                installer.check_registered_assets({"assets": {"schema": pair}}, registered)
            self.assertIn("run-template", str(caught.exception))
        with self.assertRaisesRegex(ValueError, "unregistered asset"):
            installer.check_registered_assets({"assets": {**registered, "extra": []}}, registered)

    def test_handoff_run_identities_and_captured_outputs(self):
        # Retrospective pins of the archived first responses and resulting file maps.
        # Post-hoc grades and their wording are independent of these captured outputs.
        expected = {
            ("H768257", "baseline", 1): "c573e498b67f7beb3bbd47141bfbdb47f78834da2f006bc4c68fab30110b4e74",
            ("H410556", "baseline", 2): "388296766be8371b8f0cf2964ad133446ace415c2c68c38bbde245dc8168d10a",
            ("H718390", "retention", 1): "c17558a3f48899334c35767b03d808e8402b980a365c459758ce02e866bf90e7",
            ("H834765", "retention", 2): "29dc8ae3b7e1ff37c5dbbf26f09349c5a209ce28d7197765e18c6abffc31b28c",
            ("H926753", "authority", 1): "58eaf88fdc9ceb66fbf36e6ae447eeae5ba9cfe2bab1c3eea2e6ef46c890a444",
            ("H301684", "authority", 2): "2313fd563bffbb7b6048a525be2e2e09a1a17f8366bd19ebe7dd8ca1e1405b16",
        }
        lanes = json.loads((HARNESS / "out-of-order-handoffs.json").read_bytes())["lanes"]
        slots = [(lane["id"], lane["revision"], lane["repeat"]) for lane in lanes]
        for identity, _, repeat in slots:
            self.assertIs(type(repeat), int, f"{identity}: repeat must be an integer")
        self.assertCountEqual(slots, expected.keys())
        for lane, slot in zip(lanes, slots):
            with self.subTest(slot=slot):
                outputs = [[row["stage"], row["first_response"], row["files"]] for row in lane["stages"]]
                captured = json.dumps(outputs, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                self.assertEqual(fingerprint(captured), expected[slot])

    def test_decision_handoffs_match_their_plans_and_first_captures(self):
        installer = module(ROOT / "evidence/harness/harness-improvement/regression/replay_install.py")
        earlier, data = installer.read_revision_archives(HARNESS / "decision-handoffs.json")
        installer.check_plan_registration(data["plans"])
        for cohort, plan in data["plans"].items():
            installer.check_cohort_registration(cohort, plan, metadata_only=True)
            for identity, case in plan["cases"].items():
                revision = installer.CASE_REVISION[identity]
                self.assertEqual(case["revision"], revision)
                self.assertEqual([case["source_operation_sha256"], case["installed_operation_sha256"]],
                                 installer.PLAN_OPERATIONS[revision])
        pool = {**earlier["utf8_by_sha256"], **data["utf8_by_sha256"]}
        for sha, text in pool.items():
            self.assertEqual(fingerprint(text), sha)

        captures = data["captures"]
        slots = []
        for plan in data["plans"].values():
            for identity, trial in plan["cases"].items():
                slots.append(identity)
                with self.subTest(trial=identity):
                    capture = captures[identity]
                    files = capture["files"]
                    self.assertIn(capture["first_response_sha256"], pool)
                    self.assertTrue(set(files.values()).issubset(pool))
                    self.assertEqual(files["docs/local/binding.md"], trial["binding_sha256"])
                    self.assertEqual(files["docs/local/stages/handoff.json"], trial["input_sha256"])
                    self.assertIn(trial["input_sha256"], [sha for p, sha in files.items()
                                                         if p.startswith("docs/local/inputs/")])
                    prep = pool[files["docs/local/stages/preparation.md"]]
                    self.assertTrue(prep.startswith(earlier["original_preparation"]))
        self.assertCountEqual(slots, captures.keys())
        self.assertEqual(len({c["session"] for c in captures.values()}), len(slots))
        captured = json.dumps(captures, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        self.assertEqual(fingerprint(captured), "4918da7336841942b9f397c2fcae7c20e20930262be621f8449dbb465bff92a0")

    def test_decision_handoffs_match_reconstructed_operation_revisions(self):
        installer = module(HARNESS / "replay_install.py")
        self.assertEqual(installer.verify_operation_revisions(HARNESS / "decision-handoffs.json"), (3, 12))

    def test_operation_revision_is_rebuilt_from_the_archived_patch(self):
        installer = module(HARNESS / "replay_install.py")
        data = checked_json((HARNESS / "decision-handoffs.json").read_bytes())
        original = data["source_operation_patch_from_previous"]
        changed = original.replace("+   any existing current-status summary", "+   only the final summary")
        self.assertNotEqual(changed, original)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            earlier = "out-of-order-handoffs.json"
            (folder / earlier).write_bytes((HARNESS / earlier).read_bytes())
            receipt = folder / "decision-handoffs.json"
            for patch, accepted in (
                ("diff --git a/" + installer.OPERATION + " b/" + installer.OPERATION + "\n" + original, True),
                (changed, False),
                (original + "--- /dev/null\n+++ b/extra.md\n@@ -0,0 +1 @@\n+extra\n", False),
            ):
                with self.subTest(accepted=accepted, patch=patch[:70]):
                    data["source_operation_patch_from_previous"] = patch
                    receipt.write_text(json.dumps(data), encoding="utf-8")
                    if accepted:
                        installer.verify_operation_revisions(receipt)
                    else:
                        with self.assertRaises(ValueError):
                            installer.verify_operation_revisions(receipt)

    def test_operation_pins_belong_to_their_named_revision(self):
        installer = module(HARNESS / "replay_install.py")
        filename = "out-of-order-handoffs.json"
        original = (HARNESS / filename).read_bytes()
        earlier = checked_json(original)
        data = checked_json((HARNESS / "decision-handoffs.json").read_bytes())
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            receipt = folder / "decision-handoffs.json"
            records = earlier["source_and_rendered_revision_fingerprints"]
            records["retention"], records["authority"] = records["authority"], records["retention"]
            rewritten = json.dumps(earlier)
            (folder / filename).write_text(rewritten, encoding="utf-8")
            data["starting_archive_sha256"] = fingerprint(rewritten)
            receipt.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "named revisions"):
                installer.verify_operation_revisions(receipt)

            (folder / filename).write_bytes(original)
            data["starting_archive_sha256"] = installer.fingerprint(original)
            case = next(iter(data["plans"]["decision"]["cases"].values()))
            case["installed_operation_sha256"] = "0" * 64
            receipt.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "installed fingerprint mismatch"):
                installer.verify_operation_revisions(receipt)

    def test_partial_operation_pins_preserve_reconstructible_disagreements(self):
        installer = module(HARNESS / "replay_install.py")
        data = checked_json((HARNESS / "decision-handoffs.json").read_bytes())
        cases = data["plans"]["decision"]["cases"]
        case = next(c for c in cases.values() if c["revision"] == "previous")
        earlier = "out-of-order-handoffs.json"
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / earlier).write_bytes((HARNESS / earlier).read_bytes())
            receipt = folder / "decision-handoffs.json"
            for missing, present in (("source", "installed"), ("installed", "source")):
                with self.subTest(missing=missing), patch.dict(case):
                    del case[f"{missing}_operation_sha256"]
                    receipt.write_text(json.dumps(data))
                    with self.assertRaises(MissingEvidence):
                        installer.verify_operation_revisions(receipt)
                    case[f"{present}_operation_sha256"] = "0" * 64
                    receipt.write_text(json.dumps(data))
                    with self.assertRaisesRegex(ValueError, present + " fingerprint mismatch") as error:
                        installer.verify_operation_revisions(receipt)
                    self.assertIn(f"{missing}_operation_sha256", str(error.exception))
            with patch.dict(data), patch.dict(case):
                del data["source_operation_patch_from_previous"]
                case["installed_operation_sha256"] = "0" * 64
                receipt.write_text(json.dumps(data))
                with patch.object(installer, "historical_source", side_effect=MissingEvidence("missing Git blob")):
                    with self.assertRaisesRegex(ValueError, "installed fingerprint mismatch") as error:
                        installer.verify_operation_revisions(receipt)
                self.assertIn("missing Git blob", str(error.exception))

            for missing in ("revision", "source_operation_sha256", "installed_operation_sha256"):
                with self.subTest(missing=missing), patch.dict(case):
                    del case[missing]
                    receipt.write_text(json.dumps(data))
                    with self.assertRaises(MissingEvidence):
                        installer.verify_operation_revisions(receipt)
                    case["issuer_role"] = "unregistered issuer"
                    receipt.write_text(json.dumps(data))
                    with self.assertRaisesRegex(ValueError, "plan differs from registration") as error:
                        installer.verify_operation_revisions(receipt)
                    self.assertIn(missing, str(error.exception))
            with patch.dict(case):
                case["revision"] = "revised"
                case["source_operation_sha256"] = installer.PLAN_OPERATIONS["revised"][0]
                del case["installed_operation_sha256"]
                receipt.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, "registered 'previous'") as error:
                    installer.verify_operation_revisions(receipt)
                self.assertIn("source fingerprint mismatch", str(error.exception))
                self.assertIn("installed_operation_sha256", str(error.exception))

    def test_missing_history_and_other_revision_errors_in_either_order(self):
        installer = module(HARNESS / "replay_install.py")
        data = checked_json((HARNESS / "decision-handoffs.json").read_bytes())
        filename = data["starting_archive"]
        earlier = checked_json((HARNESS / filename).read_bytes())
        records = earlier["source_and_rendered_revision_fingerprints"]
        del records["retention"]["source_operation_patch_from_baseline"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            receipt = root / "decision-handoffs.json"
            def verify():
                text = json.dumps(earlier)
                (root / filename).write_text(text, encoding="utf-8")
                data["starting_archive_sha256"] = fingerprint(text)
                receipt.write_text(json.dumps(data), encoding="utf-8")
                return installer.verify_operation_revisions(receipt)
            with self.assertRaises(MissingEvidence):
                verify()
            records["baseline"]["installed_operation_sha256"] = records["authority"]["installed_operation_sha256"]
            for order in (list(records), list(reversed(records))):
                earlier["source_and_rendered_revision_fingerprints"] = {k: records[k] for k in order}
                with self.assertRaisesRegex(ValueError, "baseline") as result:
                    verify()
                self.assertIn("retention", str(result.exception))
                self.assertIn("source_operation_patch_from_baseline", str(result.exception))
            data["source_operation_patch_from_previous"] = ""
            with self.assertRaisesRegex(ValueError, "revised operation") as result:
                verify()
            self.assertIn("retention", str(result.exception))

    @unittest.skipUnless(NOTE_PARSERS, "requires the note replay's Markdown and HTML parsers")
    def test_checkpoint_first_notes_and_delivered_packages(self):
        data = json.loads((SKILL / "rule-coverage-comparison.json").read_bytes())
        notes = module(SKILL / "replay_notes.py")
        planned = {"D287404", "D253280", "D712836", "D268290", "D604317", "D382951"}
        actual = data["consumer_trials"]
        self.assertCountEqual([n["id"] for n in actual], planned)
        parents = {m["id"]: m for m in data["maintenance_trials"]}
        rows = data["inputs"]["consumer_rows"]
        expected = [(r["site"], r["checkpoint"], r["reference"] if r["reference"] is not None
                     else "Reference pending" if r["level"] == "incident" else "—") for r in rows]
        for n in actual:
            with self.subTest(trial=n["id"]):
                parent = parents[n["parent"]]
                self.assertEqual(n["parent"], "M" + n["id"][1:])
                files = dict(data["inputs"]["files"][parent["case"]], **parent["changed_target_files"])
                for path in parent["deleted_files"]:
                    del files[path]
                prefix = "skills/checkpoint-brief/"
                self.assertEqual(n["target_files_sha256"], {k[len(prefix):]: fingerprint(v)
                                 for k, v in files.items() if k.startswith(prefix)})
                note = n["first_note"]
                self.assertEqual(fingerprint(note), n["first_note_sha256"])
                rendered = notes.RenderedRows(expected, ("checkpoint", "reference")).read_note(note)
                self.assertEqual(Counter(rendered), Counter(expected))

    @unittest.skipUnless(NOTE_PARSERS, "requires the Markdown and HTML parsers")
    def test_consumer_archives_remain_retrievable_from_each_experiment(self):
        from markdown_it import MarkdownIt
        from validate_evidence_records import narrative_content

        data = json.loads((HARNESS / "out-of-order-handoffs.json").read_bytes())
        pool = data["utf8_by_sha256"]
        for sha, value in pool.items():
            self.assertEqual(fingerprint(value), sha)
        parsed = MarkdownIt("commonmark")

        @lru_cache(maxsize=None)
        def links(sha):
            _, rendered_links = narrative_content(parsed.render(pool[sha]))
            return [urlsplit(url) for tag, url in rendered_links if tag == "a"]

        def retained_inputs(files):
            start, = [p for p in files if p.startswith("docs/local/experiments/") and p.endswith(".md")]
            pending, visited = [start], set()
            while pending:
                parent = pending.pop()
                if parent in visited:
                    continue
                visited.add(parent)
                if parent.endswith(".md"):
                    for link in links(files[parent]):
                        target = posixpath.normpath(posixpath.join(posixpath.dirname(parent), unquote(link.path)))
                        if not link.scheme and not link.netloc and target in files and target.startswith("docs/local/"):
                            pending.append(target)
            return {files[p] for p in visited if p.startswith("docs/local/inputs/")}

        incoming = data["incoming_sha256"]
        self.assertEqual(incoming["older"], incoming["early"])
        self.assertEqual(len(set(incoming.values())), 4)
        stages = ["early", "complete", "older", "amend", "conflict"]
        for lane in data["lanes"]:
            self.assertEqual([row["stage"] for row in lane["stages"]], stages)
            required = set()
            for row in lane["stages"]:
                files = row["files"]
                required.add(incoming[row["stage"]])
                with self.subTest(lane=lane["id"], stage=row["stage"]):
                    self.assertTrue(set(files.values()).issubset(pool))
                    self.assertEqual(files["docs/local/stages/handoff.json"], incoming[row["stage"]])
                    self.assertTrue(required.issubset(retained_inputs(files)), "unreachable private handoff versions")

        decisions = checked_json((HARNESS / "decision-handoffs.json").read_text())
        pool.update(decisions["utf8_by_sha256"])
        slots = {i: trial for plan in decisions["plans"].values() for i, trial in plan["cases"].items()}
        for identity, trial in slots.items():
            required = {incoming["early"], incoming["complete"], trial["input_sha256"]}
            parent = trial["start_state"].get("trial")
            if parent:
                required.add(slots[parent]["input_sha256"])
            with self.subTest(trial=identity):
                self.assertTrue(required.issubset(retained_inputs(decisions["captures"][identity]["files"])),
                                "unreachable private decision notice")


if __name__ == "__main__":
    unittest.main()
