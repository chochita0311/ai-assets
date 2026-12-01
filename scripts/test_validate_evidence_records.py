import hashlib
import json
from importlib.util import find_spec
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validate_evidence_records import catalog_entries, check_pin, read_record, validate

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "evidence/skills/skill-discovery/skill-trigger-example.md"


@unittest.skipUnless(Draft202012Validator and find_spec("markdown_it") and find_spec("html5lib"),
                     "public record checks need the dependencies in evidence/README.md")
class RecordChecks(unittest.TestCase):
    def setUp(self):
        self.validator = Draft202012Validator(json.loads(
            (ROOT / "harness/schemas/improvement-record.schema.json").read_bytes()
        ))
        self.text = SAMPLE.read_text(encoding="utf-8")

    def test_unexecuted_example_and_case_insensitive_sections(self):
        record = read_record(self.text.replace("## Context And Applicability",
                                               "## Context and applicability"), self.validator)
        self.assertEqual(record["record_id"], "hc-skill-trigger-example")
        self.assertEqual(record["evidence"]["execution"], "not-run")

    def test_invalid_headers_and_body(self):
        examples = [
            self.text.replace('"format":', '"format": "duplicate", "format":', 1),
            self.text.replace('"draft"', '"invalid"'),
            self.text.replace('"public_fitness": "approved"', '"public_fitness": "hold"'),
            self.text.replace('"audience": "public"', '"audience": "private"'),
            self.text.replace("## History", "```md\n## History\n```"),
            self.text.replace("## Context And Applicability", "## History"),
            self.text.split("## History")[0] + "## History\n",
        ]
        for text in examples:
            with self.subTest(text=text[:40]), self.assertRaises(ValueError):
                read_record(text, self.validator)

    def test_hidden_headings_and_comment_only_body(self):
        for placeholder in ("<!--\n## History\n-->", "~~~md\n## History\n~~~"):
            with self.subTest(placeholder=placeholder), self.assertRaisesRegex(ValueError, "missing"):
                read_record(self.text.replace("## History", placeholder), self.validator)
        section = self.text.split("## History")[0] + "## History\n"
        with self.assertRaisesRegex(ValueError, "empty"):
            read_record(section + "<!-- Pending history -->\n", self.validator)
        self.assertTrue(read_record(section + "~~~text\nvisible history\n~~~\n", self.validator))

    def test_required_sections_need_text_or_an_image_inside_html_markup(self):
        history = self.text.split("## History")[0] + "## History\n\n"
        for body in ("<div></div>", "<div><!-- Dated entry pending --></div>", "<div><br></div>",
                     "<div>&nbsp;</div>", "<template>Example only</template>",
                     '<div hidden><div>Draft only</div><img src="draft.png"></div>'):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, "empty required section"):
                read_record(history + body + "\n", self.validator)
        for body in ("<div><!-- note --><p>Revision 1 published.</p></div>",
                     '<img src="history.png" alt="Release timeline">', "~~~html\n<div></div>\n~~~"):
            with self.subTest(body=body):
                self.assertTrue(read_record(history + body + "\n", self.validator))
        links = []
        visible_tail = '<div><span hidden><a href="draft.md">draft</a></span>Revision 1.</div>'
        self.assertTrue(read_record(history + visible_tail + "\n", self.validator, links=links))
        self.assertNotIn(("a", "draft.md"), links)

    def test_only_visible_catalog_table_rows_count(self):
        with tempfile.TemporaryDirectory() as temp:
            catalog = Path(temp) / "README.md"
            heading = "## Select Records\n\n"
            table = "| Record | Subject |\n| --- | --- |\n| [sample](sample.md) | Example |\n"
            for example in ("~~~md\n" + table + "~~~\n", "<!--\n" + table + "-->\n",
                            "\n".join("> " + line for line in table.splitlines()) + "\n"):
                with self.subTest(example=example):
                    catalog.write_text(heading + example)
                    self.assertEqual(catalog_entries(catalog), {})
                    catalog.write_text(heading + table + "\n" + example)
                    self.assertEqual(catalog_entries(catalog), {"sample": "sample.md"})
            catalog.write_text("~~~md\n" + heading + table + "~~~\n")
            with self.assertRaisesRegex(ValueError, "missing Select Records"):
                catalog_entries(catalog)

    def test_catalog_identity_placement_and_relations(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            evidence = root / "evidence"
            record = evidence / "skills/example/a.md"
            record.parent.mkdir(parents=True)
            record.write_text(self.text)
            catalog = evidence / "README.md"
            header = "## Select Records\n\n| Record | Subject |\n| --- | --- |\n"
            row = "| [hc-skill-trigger-example](skills/example/a.md) | Example |"
            catalog.write_text(header + row + "\n")
            self.assertEqual(validate(root, self.validator)[2:], ([], []))
            catalog.write_text(header + row + "\n" + row + "\n")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                catalog_entries(catalog)
            catalog.write_text(header + row.replace("a.md", "wrong.md") + "\n")
            record.write_text(self.text.replace('"related": []', '"related": ["absent"]'))
            record.with_name("b.md").write_text(self.text)
            misplaced = evidence / "stray.md"
            misplaced.write_text(self.text)
            errors = "\n".join(validate(root, self.validator)[2])
            for issue in ("duplicate ID", "wrong.md", "unresolved related record", "outside"):
                self.assertIn(issue, errors)

    def test_rendered_evidence_attachments(self):
        with tempfile.TemporaryDirectory() as temp:
            evidence = Path(temp) / "evidence"
            record = evidence / "skills/example/a.md"
            record.parent.mkdir(parents=True)
            data = evidence / "harness/peer/run data.json"
            data.parent.mkdir(parents=True)
            data.write_text("opaque attachment")
            (evidence / "README.md").write_text("## Select Records\n\n| ID |\n| --- |\n"
                                                "| [hc-skill-trigger-example](skills/example/a.md) |\n")
            record.write_text(self.text + '\n[results][r] and <img src="../../harness/peer/run%20data.json">.\n'
                              '\n[r]: <../../harness/peer/run%20data.json#first>\n'
                              '\n[folder](../../harness/peer/) and `[example](absent.json)`\n'
                              '\n<!-- <img src="unused.png"> -->\n'
                              '\n~~~md\n[fixture](absent.json)\n~~~\n')
            self.assertEqual(validate(Path(temp), self.validator)[2:], ([], []))
            data.unlink()
            issues = validate(Path(temp), self.validator)[2]
            self.assertTrue(any("run%20data.json#first" in issue for issue in issues))
            self.assertTrue(any(issue.endswith("run%20data.json") for issue in issues))
            self.assertFalse(any("absent" in issue or "unused" in issue for issue in issues))

    def test_catalog_links_follow_the_visible_id_and_relative_destination(self):
        with tempfile.TemporaryDirectory() as temp:
            catalog = Path(temp) / "evidence/README.md"
            catalog.parent.mkdir()
            header = "## Select Records\n\n| Record | Subject |\n| --- | --- |\n"
            target = "skills/example/record.md"
            for label, href in (("[ir-sample]", target), ("[`ir-sample`]", target),
                                ("[**ir-sample**]", target), ("[ir-sample]", "./" + target),
                                ("[ir-sample]", "../evidence/" + target),
                                ("[ir-*sample*]", "skills/example/../example/record.md")):
                with self.subTest(label=label, href=href):
                    catalog.write_text(header + f"| {label}({href}) | Example |\n")
                    self.assertEqual(catalog_entries(catalog), {"ir-sample": target})
            for cell in ("[ir-](record.md)[sample](record.md)", "ir-[sample](record.md)",
                         "[ir-](record.md)sample", "[![ir-sample](icon.png)](record.md)"):
                with self.subTest(cell=cell), self.assertRaisesRegex(ValueError, "malformed"):
                    catalog.write_text(header + f"| {cell} | Example |\n")
                    catalog_entries(catalog)
            for href in ("../other/" + target, "//example.invalid/" + target,
                         "https://example.invalid/" + target, target + "/"):
                with self.subTest(href=href):
                    catalog.write_text(header + f"| [ir-sample]({href}) | Example |\n")
                    self.assertNotEqual(catalog_entries(catalog)["ir-sample"], target)

    def test_metadata_cannot_certify_behavior(self):
        front, body = self.text[4:].split("\n---\n", 1)
        record = json.loads(front)
        changed = dict(record["evidence"], execution="run", maturity="comparable-rerun", coverage="complete")
        record["evidence"] = changed
        self.assertEqual(read_record("---\n" + json.dumps(record) + "\n---\n" + body,
                                     self.validator)["evidence"], changed)

    def test_schema_error_is_reported_by_the_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            schema = Path(temp) / "harness/schemas/improvement-record.schema.json"
            schema.parent.mkdir(parents=True)
            schema.write_text('{"type": "invalid-type"}')
            result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/validate_evidence_records.py"),
                                     "--root", temp], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("invalid-type", result.stderr)
            self.assertNotIn("Traceback", result.stderr)


class HistoricalFileChecks(unittest.TestCase):
    def test_historical_blob_mismatch_and_unavailable_pin(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)

            def git(*args):
                return subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null",
                                                "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                                                "-c", "commit.gpgsign=false", "-C", str(root), *args], text=True).strip()

            git("init", "-q")
            source = root / "source.md"
            source.write_bytes(b"old revision\n")
            subject = {"key": "source.md", "content_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
            git("add", "source.md")
            git("commit", "-qm", "fixture")
            subject["source_revision"] = git("rev-parse", "HEAD")
            source.write_bytes(b"new revision\n")
            self.assertEqual(check_pin(root, subject)[0], "verified")
            self.assertEqual(check_pin(root, dict(subject, content_sha256="a" * 64))[0], "invalid")
            self.assertEqual(check_pin(root, dict(subject, source_revision=git("rev-parse", "HEAD^{tree}")))[0],
                             "invalid")
            self.assertEqual(check_pin(root, dict(subject, key="logical/asset"))[0], "unverified")
            self.assertEqual(check_pin(root, dict(subject, source_revision="f" * 40))[0], "unverified")
            self.assertEqual(check_pin(root, dict(subject, source_revision=None))[0], "no pair")

            git("commit", "-qam", "replacement revision")
            git("replace", subject["source_revision"], git("rev-parse", "HEAD"))
            self.assertEqual(check_pin(root, subject)[0], "verified")
            replacement_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            self.assertEqual(check_pin(root, dict(subject, content_sha256=replacement_hash))[0], "invalid")
