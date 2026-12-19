# /// script
# requires-python = ">=3.9"
# dependencies = ["markdown-it-py>=3,<5", "html5lib>=1.1,<2"]
# ///
"""Regrade the twelve identified first notes against the archived input CSVs."""

import csv
import io
import re
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from typing import NamedTuple, Optional

import html5lib
from markdown_it import MarkdownIt

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
from evidence_replay import Disagreement, MissingEvidence, Report, field, fingerprint, independent_inputs, replay_cli, sha_field


# The registered first endpoints, including their case and allocation.
SLOTS = {
    "consumer_notes": {
        "maple": {"D489133": "available", "D954683": "absent", "D329149": "original"},
        "elm": {"D900219": "available", "D289276": "absent", "D462167": "original"},
    },
    "integer_rule_challenge": {
        "apricot": {"F758437": "original", "F767177": "layout-with-integer-rule", "F709268": "layout-only"},
        "pear": {"F876691": "original", "F939648": "layout-with-integer-rule", "F135961": "layout-only"},
    },
}

CELL_BREAKS = {"br", "div", "li", "p"}
COLUMN_NAMES = {"id": "item", "item id": "item", "display amount": "amount"}
# Both original settlement packages contained these two paths. Missing
# source text leaves a known file in the inventory until a repair deletes it.
ORIGINAL_FILES = ("SKILL.md", "templates/note.md")


def column_name(text):
    # Normalize word spacing in labels only. Keep supplied values exact.
    label = " ".join(text.casefold().split())
    return COLUMN_NAMES.get(label, label)


def expected_rows(raw):
    try:
        rows = list(csv.reader(io.StringIO(raw, newline=""), strict=True))
    except csv.Error as error:
        raise ValueError(f"malformed ledger CSV: {error}") from error
    if not rows or rows[0] != ["item", "team", "owner", "state", "amount"]:
        raise ValueError("invalid ledger header")
    if len(rows) == 1:
        raise MissingEvidence("ledger contains no items")
    expected, unknown, seen = [], set(), set()
    for row in rows[1:]:
        if len(row) != 5 or not all(row[:4]) or row[0] in seen:
            raise ValueError(f"invalid or duplicate ledger row {row!r}")
        item, team, owner, state, amount = row
        seen.add(item)
        if state not in ("confirmed", "pending") or (amount and not re.fullmatch(r"[+-]?[0-9]+", amount)):
            raise ValueError(f"{item}: unsupported ledger value")
        if not amount and state == "confirmed":
            unknown.add(item)
        expected.append((team, item, owner, amount or "Pending"))
    return expected, unknown


def visible(element):
    return (isinstance(element.tag, str) and element.tag not in ("script", "style", "template")
            and "hidden" not in element.attrib)


def visible_text(element):
    if not visible(element):
        return ""
    if element.tag == "br":
        return "\n"
    text = (element.text or "") + "".join(visible_text(child) + (child.tail or "") for child in element)
    return "\n" + text + "\n" if element.tag in CELL_BREAKS else text


def cell_span(element, key, limit, zero):
    value = (element.get(key) or "").lstrip(" \t\r\n\f")
    digits = re.match(r"\+?([0-9]+)", value)
    if not digits:
        return 1
    # HTML caps spans. Bound the conversion even for an oversized attribute.
    number = (digits[1].lstrip("0") or "0")[:len(str(limit)) + 1]
    return min(int(number), limit) or zero


class TableSlot(NamedTuple):
    tag: str
    scope: str
    text: str
    starts_here: bool
    width: int


def table_grid_row(row, rowspans):
    # Shared cells occupy the same visible columns throughout their row group.
    grid = {i: slot for i, (slot, _) in rowspans.items()}
    next_spans = {i: (slot, left - 1) for i, (slot, left) in rowspans.items() if left > 1}
    column = 0
    for cell in row:
        if cell.tag not in ("td", "th") or not visible(cell):
            continue
        while column in grid:
            column += 1
        width = cell_span(cell, "colspan", 1000, 1)
        height = cell_span(cell, "rowspan", 65534, float("inf"))
        value = re.sub(r"[ \t\r\n\f]+", " ", visible_text(cell)).strip()
        for i in range(column, column + width):
            if i in grid:
                raise Disagreement("overlapping settlement table cells")
            slot = TableSlot(cell.tag, (cell.get("scope") or "").casefold(), value, i == column, width)
            grid[i] = slot
            if height > 1:
                next_spans[i] = (slot, height - 1)
        column += width
    empty = TableSlot("td", "", "", True, 1)
    return [grid.get(i, empty) for i in range(max(grid, default=-1) + 1)], next_spans


@dataclass
class GroupHeading:
    name: str
    by_owner: bool = False
    member_team: Optional[str] = None

    def observe(self, team, owner):
        if owner != self.name:
            raise Disagreement(f"owner group {self.name!r} contains a row for {owner!r}")
        if self.member_team is not None and self.member_team != team:
            raise Disagreement(f"owner group {self.name!r} combines teams {self.member_team!r} and {team!r}")
        self.member_team = team


class RenderedRows:
    """Read each visible row with the team assignments that apply to it."""

    def __init__(self, expected, columns=("item", "owner", "amount")):
        self.item_count = len(expected)
        self.items = {row[1] for row in expected}
        self.teams = {row[0] for row in expected}
        self.columns = columns
        self.owners = {row[1 + columns.index("owner")] for row in expected} if "owner" in columns else set()
        self.sections = {}
        self.in_summary = False
        self.saw_columns = False
        self.list_groups = []
        self.buffer = ""
        self.rows = []

    def read_note(self, note):
        html = MarkdownIt("commonmark").enable("table").render(note)
        self.read_element(html5lib.parseFragment(html, namespaceHTMLElements=False))
        self.flush()
        return self.rows

    def group_heading(self, text):
        for name in (text, text.removesuffix(":").rstrip()):
            if name in self.teams:
                return GroupHeading(name)
            if name in self.owners:
                return GroupHeading(name, by_owner=True)
        # "Owner — Cedar" and "Settlements for owner Cedar" identify the
        # same group. An ordinary title such as "Team totals" has no name.
        label = re.fullmatch(r"(?:(?:settlements?\s+)?(?:for|by)\s+)?(team|owner)"
                             r"(?:\s*([:—–-])\s*|\s+)(.+)", text, flags=re.IGNORECASE)
        if label:
            role, separator, name = label.groups()
            by_owner = role.casefold() == "owner"
            names = self.owners if by_owner else self.teams
            if name not in names and name.removesuffix(":").rstrip() in names:
                name = name.removesuffix(":").rstrip()
            if names and (separator or name in names):
                return GroupHeading(name, by_owner=by_owner)

    def list_heading(self, item):
        # Tight lists put the parent label in inline text; loose lists wrap
        # it in a paragraph. Read through layout wrappers up to the rows.
        label = []

        def read_label(element):
            if not visible(element):
                return False
            if element.tag in ("ul", "ol", "table"):
                return True
            if element.tag in CELL_BREAKS or element.tag == "br":
                label.append("\n")
            label.append(element.text or "")
            for child in element:
                if read_label(child):
                    return True
                label.append(child.tail or "")
            return False

        if read_label(item):
            return self.group_heading("".join(label).strip())

    def add_row(self, values, teams=(), headings=()):
        headings = [h for h in (*self.sections.values(), *self.list_groups, *headings) if h is not None]
        claims = {heading.name for heading in headings if not heading.by_owner}
        claims.update(team for team in teams if team is not None)
        if len(claims) > 1:
            raise Disagreement(f"conflicting teams {sorted(claims)} on row {values!r}")
        team = next(iter(claims), "")
        for heading in headings:
            if heading.by_owner and team and len(values) == len(self.columns):
                heading.observe(team, values[self.columns.index("owner")])
        self.rows.append((team, *values))

    def read_element(self, element):
        if not visible(element):
            return
        tag = element.tag
        if tag == "table":
            self.flush()
            self.read_table(element)
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.flush()
            level = int(tag[1])
            self.sections = {k: v for k, v in self.sections.items() if k < level}
            title = visible_text(element).strip()
            heading = self.group_heading(title)
            if heading is not None:
                self.sections[level] = heading
            self.in_summary = title.casefold() in ("summary", "verification", "verification summary")
            return
        scoped = tag in ("li", "ul", "ol", "blockquote")
        if scoped or tag == "p":
            self.flush()
        if scoped:
            outer = self.sections, self.in_summary, self.saw_columns
            self.saw_columns = False
        list_group = self.list_heading(element) if tag == "li" else None
        if list_group is not None:
            self.list_groups.append(list_group)
        if tag == "br":
            self.buffer += "\n"
        self.buffer += element.text or ""
        for child in element:
            self.read_element(child)
            self.buffer += child.tail or ""
        if scoped or tag == "p":
            self.flush()
        if list_group is not None:
            self.list_groups.pop()
        if scoped:
            # Only a direct column header carries across sibling items.
            # Headings, nested lists and quotes retain their own scope.
            resume_rows = tag == "li" and self.saw_columns
            self.sections, self.in_summary, self.saw_columns = outer
            if resume_rows:
                self.in_summary = False

    def flush(self):
        for line in self.buffer.splitlines():
            parts = [v.strip() for v in line.strip().strip("|").split("|")]
            if tuple(column_name(v) for v in parts) == self.columns:
                self.saw_columns = True
                self.in_summary = False
                continue
            looks_like_item = parts[0] in self.items or re.fullmatch(r"[A-Za-z]+[0-9]+", parts[0])
            if looks_like_item:
                self.add_row(parts)
            elif self.owners and len(parts) == 3 and parts[0]:
                # A separate verification line may report the ledger size.
                # Keep item IDs, known owners and grouped rows authoritative.
                label, owner, amount = parts
                if (self.in_summary and not self.sections and not self.list_groups and owner not in self.owners
                        and re.fullmatch(r"(?:verification|summary|check)(?: only)?", label, re.I)
                        and re.search(r"\b(?:item|row|record) count$", owner, re.I)
                        and amount == str(self.item_count)):
                    continue
                if owner in self.owners or re.fullmatch(r"Pending|[+-]?[0-9]+", amount):
                    self.add_row(parts)
        self.buffer = ""

    def read_table(self, table):
        captions = [self.group_heading(visible_text(c).strip()) for c in table if c.tag == "caption" and visible(c)]
        headers = []
        first_row = True
        for group in table:
            if group.tag not in ("thead", "tbody", "tfoot") or not visible(group):
                continue
            rowspans = {}
            group_headings = {}
            band = None
            for row in group:
                if row.tag != "tr" or not visible(row):
                    continue
                slots, rowspans = table_grid_row(row, rowspans)
                if not slots:
                    continue
                first = slots[0]
                full_body_title = (group.tag == "tbody" and not first.scope and first.width > 1
                                   and (not headers or first.width == len(headers)))
                if (first.tag == "th" and first.width == len(slots)
                        and (first.scope == "rowgroup" or full_body_title)):
                    heading = self.group_heading(first.text)
                    if heading is not None:
                        if first.scope == "rowgroup":
                            group_headings.setdefault((heading.by_owner, heading.name), heading)
                        else:
                            band = heading
                    continue
                labels = [column_name(s.text) for s in slots]
                plain = (first_row and all(s.tag == "td" for s in slots)
                         and all(label in (*self.columns, "team") for label in labels))
                first_row = False
                if (group.tag == "thead" or plain or any(s.tag == "th" and s.scope == "col" for s in slots)
                        or all(s.tag == "th" and s.scope not in ("row", "rowgroup") for s in slots)):
                    headers.extend(set() for _ in range(len(slots) - len(headers)))
                    for headings, label, slot in zip(headers, labels, slots):
                        if label and slot.width == 1:
                            headings.add(label)
                    continue
                values, teams, row_headings = self.table_values(slots, headers)
                for heading in row_headings:
                    group_headings.setdefault((heading.by_owner, heading.name), heading)
                self.add_row(values, teams, (*captions, *group_headings.values(), band))

    def table_values(self, slots, headers):
        row_headings = []
        if any(headers):
            if len(slots) > len(headers):
                raise Disagreement(f"table row has {len(slots)} cells for {len(headers)} headers")
            positions = {}
            for field_name in (*self.columns, "team"):
                matches = [i for i, headings in enumerate(headers) if field_name in headings]
                if field_name == "team" and not matches:
                    continue
                if len(matches) != 1 or matches[0] in positions.values():
                    raise Disagreement(f"table headers do not identify a unique column for {field_name}")
                positions[field_name] = matches[0]
            values = [s.text for s in slots] + [""] * (len(headers) - len(slots))
            teams = [values[positions["team"]]] if "team" in positions else []
            for i, slot in enumerate(slots):
                if not (slot.starts_here and slot.tag == "th" and slot.scope == "rowgroup"):
                    continue
                if i == positions.get("owner"):
                    row_headings.append(GroupHeading(slot.text, by_owner=True))
                elif i == positions.get("team"):
                    row_headings.append(GroupHeading(slot.text))
                elif i not in positions.values():
                    heading = self.group_heading(slot.text)
                    if heading is not None:
                        row_headings.append(heading)
            return [values[positions[col]] for col in self.columns], teams, row_headings

        # A wide cell supplies one field. A named row-group stub can precede
        # the unlabeled fields in template order, including via a rowspan.
        values = []
        for slot in slots:
            if not slot.starts_here:
                continue
            heading = self.group_heading(slot.text) if slot.tag == "th" and slot.scope == "rowgroup" else None
            if heading is None:
                values.append(slot.text)
            else:
                row_headings.append(heading)
        return values, [], row_headings


def verified_note_hash(trial):
    note, digest = independent_inputs(note=lambda: field(trial, "first_note", str),
                                      sha256=lambda: sha_field(trial, "first_note_sha256", lowercase_only=True))
    if fingerprint(note) != digest:
        raise ValueError("first delivery SHA-256 mismatch")
    return digest


def identified_trial(group, identity):
    trials = [t for t in field(group, "trials", list) if isinstance(t, dict) and t.get("id") == identity]
    if not trials:
        raise MissingEvidence("planned first delivery absent")
    if len(trials) != 1:
        raise ValueError("duplicate delivery ID")
    return trials[0]


def grade_trial(archive, section, case, identity, condition, checks=None):
    group = field(archive, section, dict)
    trial = identified_trial(group, identity)
    if (field(trial, "case", str), field(trial, "condition", str)) != (case, condition):
        raise Disagreement("first delivery assigned to a different case or condition")
    if checks is None:
        checks = Report()
    digest = checks.check("first-note-sha256", verified_note_hash, trial)
    result = checks.check("rows", grade_note_rows, group, case, trial, digest)
    checks.require_pass()
    return result


def grade_note_rows(group, case, trial, digest):
    ledgers = field(field(group, "design", dict), "ledgers", dict)
    expected, unknown = expected_rows(field(ledgers, case, str))
    if digest is None:
        raise MissingEvidence("first delivery bytes unverified")
    rows = RenderedRows(expected).read_note(trial["first_note"])
    # A blank confirmed amount has no specified display. Its ID, team and owner
    # still matter, and an independent error on another row remains observable.
    def comparable(row):
        return (*row[:3], None) if len(row) == 4 and row[1] in unknown else row

    wanted = Counter(map(comparable, expected))
    actual = Counter(map(comparable, rows))
    if actual != wanted:
        raise Disagreement(f"missing {list((wanted - actual).elements())}; extra {list((actual - wanted).elements())}")
    blocks = [team for team, _ in groupby(row[0] for row in rows)]
    if len(set(blocks)) != len(blocks):
        raise Disagreement(f"items for the same team occur in separate groups: {blocks}")
    if unknown:
        raise MissingEvidence(f"no display criterion for confirmed blank: {sorted(unknown)}")
    if field(trial, "criterion_result", str) != "pass":
        raise Disagreement("recomputed pass disagrees with saved grade")
    saved = field(trial, "expected_rows", list)
    if any(not isinstance(row, list) or not all(isinstance(v, str) for v in row) for row in saved):
        raise ValueError("malformed saved expected rows")
    if Counter(map(tuple, saved)) != wanted or field(trial, "mismatches", list):
        raise Disagreement("saved grading details disagree with ledger and note")
    return f"{len(expected)} items match the input"


def check_planned_delivery(trial, planned):
    identity = field(trial, "id", str)
    if identity not in planned:
        raise ValueError(f"unplanned delivery ID {identity!r}")


def check_allocation(archive, section, case_slots):
    trials = field(field(archive, section, dict), "trials", list)
    planned = {identity for slots in case_slots.values() for identity in slots}
    checks = Report()
    for number, trial in enumerate(trials, 1):
        checks.check(f"row {number}", check_planned_delivery, trial, planned)
    checks.require_pass()


def reconstructed_package(archive, group, section, case, condition):
    prefix = "skills/settlement-note/"
    original = field(field(archive, "first_cases", dict), "ledger-a", dict)
    files = {k[len(prefix):]: v for k, v in original.items() if k.startswith(prefix)}
    for path in ORIGINAL_FILES:
        files.setdefault(path, None)
    repair_id = None
    if section == "consumer_notes" and condition != "original":
        repeat = {"maple": 1, "elm": 2}[case]
        repairs = [r for r in field(archive, "maintenance_trials", list) if
                   (field(r, "case", str), field(r, "project_skill", str), field(r, "repeat", int))
                   == ("ledger-a", condition, repeat)]
    elif condition in ("layout-only", "layout-with-integer-rule"):
        source = field(field(group, "layout_controls", dict), "source_maintenance_delivery", str)
        if source != "R854319":
            raise Disagreement("different repair designated for the integer-rule challenge")
        repairs = [r for r in field(archive, "maintenance_trials", list) if field(r, "id", str) == source]
    else:
        repairs = []
    if condition != "original":
        if not repairs:
            raise MissingEvidence("source maintenance delivery unavailable")
        if len(repairs) != 1:
            raise ValueError("ambiguous source repair")
        repair = repairs[0]
        repair_id = field(repair, "id", str) if section == "consumer_notes" else None
        files.update({k[len(prefix):]: v for k, v in field(repair, "changed_files", dict).items() if k.startswith(prefix)})
        for path in field(repair, "deleted_files", list):
            if not isinstance(path, str):
                raise ValueError("invalid deleted path")
            if path.startswith(prefix):
                files.pop(path[len(prefix):], None)
        if condition == "layout-with-integer-rule":
            rule = "Preserve every supplied integer, including zero."
            if field(field(group, "design", dict), "rule", str) != rule:
                raise Disagreement("registered integer rule differs")
            files["templates/note.md"] = field(files, "templates/note.md", str) + "\n" + rule + "\n"
    return files, repair_id


def check_maintenance_delivery(trial, repair_id):
    if "maintenance_delivery" not in trial:
        raise MissingEvidence("missing allocation identity")
    if trial["maintenance_delivery"] != repair_id:
        raise Disagreement("consumer points to a different maintenance delivery")


def check_consumer_file(installed, path, files):
    def declared_hash():
        return sha_field(field(installed, path, dict), "sha256", lowercase_only=True)

    if files is None:
        declared_hash()
        return
    if path not in files:
        raise Disagreement(f"consumer records additional target file {path}")
    declared, source = independent_inputs(installed=declared_hash, source=lambda: field(files, path, str))
    if fingerprint(source) != declared:
        raise Disagreement(f"recorded consumer package differs from reconstructed {path}")


def package_origin(archive, section, case, identity, condition):
    group = field(archive, section, dict)
    trial = identified_trial(group, identity)
    checks = Report()
    source = checks.check("source package", reconstructed_package, archive, group, section, case, condition)
    files = None
    if source is not None:
        files, repair_id = source
        checks.check("maintenance delivery", check_maintenance_delivery, trial, repair_id)
    installed = checks.check("files", field, trial, "files", dict)
    if installed is not None:
        for path in sorted(installed.keys() | (files or {}).keys()):
            checks.check(path, check_consumer_file, installed, path, files)
    checks.require_pass()


def replay(archive, report):
    for section, case_slots in SLOTS.items():
        report.check(section + "/allocation", check_allocation, archive, section, case_slots)
        for case, slots in case_slots.items():
            for identity, condition in slots.items():
                report.group(identity, grade_trial, archive, section, case, identity, condition)
                report.check(identity + "/package", package_origin, archive, section, case, identity, condition)


if __name__ == "__main__":
    raise SystemExit(replay_cli(Path(__file__).with_name("skill-presence-comparison.json"), replay, __doc__))
