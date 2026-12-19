"""Exercise read-only record selection on a small, real Git checkout."""

import hashlib
from importlib.util import find_spec
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evidence_subjects import package_hashes
from validate_evidence_records import check_pin


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/review_evidence.py"
PARSERS = all(find_spec(name) for name in ("jsonschema", "html5lib", "markdown_it"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


class EvidenceReview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.git("init", "-q")
        self.write(".gitignore", "*.pyc\n")
        self.entry = self.write("skills/a/SKILL.md", "first\n")
        self.guide = self.write("skills/a/docs/공백 1.md", "guide")
        self.files = {"SKILL.md": digest(b"first\n"), "docs/공백 1.md": digest(b"guide")}
        self.pin = digest(json.dumps(self.files, sort_keys=True, separators=(",", ":")).encode())
        self.attachment = self.write("evidence/agents/other/data 1.json", "{}")
        schema = "harness/schemas/improvement-record.schema.json"
        self.write(schema, (ROOT / schema).read_text())
        sample = (ROOT / "evidence/skills/skill-discovery/skill-trigger-example.md").read_text()
        metadata, body = sample[4:].split("\n---\n", 1)
        self.template = json.loads(metadata)
        self.body = body + "\n[Input](../../agents/other/data%201.json#sample)\n"
        self.catalog = self.write("evidence/README.md", "## Select Records\n\n| ID | Name |\n| --- | --- |\n")
        self.record("closed", "skills/a", "resolved", "ready", self.pin)
        self.record("waiting", "skills/a/SKILL.md", "open", "waiting", digest(b"first\n"), "policies")
        self.record("active", "skills/ab", "active", "ready")
        self.record("broad", "skills", "open", "not-assessed")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.base = self.git("rev-parse", "HEAD")

    def write(self, name, text):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        return file

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.root), "-c", "core.hooksPath=/dev/null", "-c", "user.name=Fixture",
             "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false", *args],
            text=True).strip()

    def record(self, name, key, state, readiness, sha=None, domain="skills"):
        source = dict(kind="skill", key=key, content_sha256=sha, source_revision=None)
        work = dict(state=state, readiness=readiness, basis="planned-work")
        metadata = dict(self.template, record_id=name, subjects=[source], work=work)
        path = f"{domain}/example/{name}.md"
        self.write(f"evidence/{path}", "---\n" + json.dumps(metadata) + "\n---\n" + self.body)
        with self.catalog.open("a") as catalog:
            catalog.write(f"| [{name}]({path}) | test |\n")

    def run_review(self, *args, code=0):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(self.root), *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout.strip()

    def query(self, *args, **kwargs):
        return json.loads(self.run_review("--json", *args, **kwargs))

    def test_package_inventory_and_original_commit_are_independent(self):
        def fingerprint():
            return self.run_review("--fingerprint", "skills/a")
        self.assertEqual(fingerprint(), self.pin)
        self.write("skills/a/ignored.pyc", "ignored")
        self.write("skills/ab/file", "outside")
        self.assertEqual(fingerprint(), self.pin)
        added = self.write("skills/a/new.md", "new")
        self.assertNotEqual(fingerprint(), self.pin)
        added.unlink()
        self.guide.unlink()
        self.assertNotEqual(fingerprint(), self.pin)
        self.git("commit", "-qam", "remove guide")
        self.git("replace", self.base, "HEAD")
        subject = dict(key="skills/a", source_revision=self.base, content_sha256=self.pin)
        self.assertEqual(check_pin(self.root, subject)[0], "verified")
        self.assertEqual(check_pin(self.root, dict(subject, content_sha256=fingerprint()))[0], "invalid")
        self.entry.unlink()
        self.assertFalse(self.run_review("--fingerprint", "skills/a", code=1))

    def test_legacy_encodings_and_nonregular_entries(self):
        qualified = {"a/" + k: v for k, v in self.files.items()}
        encodings = [json.dumps(self.files, sort_keys=True), json.dumps(qualified, sort_keys=True, indent=2) + "\n",
                     "".join(f"{p}\0{d}\n" for p, d in sorted(self.files.items()))]
        self.assertEqual(set(package_hashes("skills/a", self.files).values()),
                         {self.pin, *(digest(e.encode()) for e in encodings)})
        (self.entry.parent / "link").symlink_to(self.attachment)
        self.assertFalse(self.run_review("--fingerprint", "skills/a", code=1))
        self.git("add", ".")
        self.git("commit", "-qm", "link")
        subject = dict(key="skills/a", source_revision=self.git("rev-parse", "HEAD"), content_sha256=self.pin)
        self.assertEqual(check_pin(self.root, subject)[0], "unverified")

    def test_fingerprint_requires_a_package_even_for_a_valid_name(self):
        self.write("skills/file", "not a package")
        self.assertFalse(self.run_review("--fingerprint", "skills/file", code=1))

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_open_is_independent_of_readiness_and_owner(self):
        result = self.query("--open")
        self.assertEqual([r["record_id"] for r in result["records"]], ["active", "broad", "waiting"])
        cross = self.query("--subject", "skills/a")["records"]
        self.assertEqual([r["record_id"] for r in cross], ["closed", "waiting"])
        self.assertEqual([r["subjects"][0]["comparison"] for r in cross], ["match", "match"])
        self.assertEqual(self.query("--subject", "skills/a/SKILL.md")["records"], cross)
        self.assertEqual(self.query("--subject", "skills/a/")["records"], cross)
        self.assertEqual(self.query("--record", "broad")["records"][0]["subjects"][0]["comparison"], "unknown")
        self.assertEqual(self.query("--subject", "skills/a", "--domain", "skills", "--open")["records"], [])
        self.assertIn("## Outcome And Reuse", self.run_review("--record", "closed"))
        row = self.query("--record", "closed")["records"][0]
        self.assertEqual(row["decision"]["work and acceptance"].strip(),
                         self.body.split("## Work And Acceptance")[1].split("## Outcome And Reuse")[0].strip())
        self.assertFalse(self.run_review("--record", "absent", code=1))

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_changed_paths_include_both_sides_and_untracked_and_do_not_hide_gaps(self):
        self.git("mv", "skills/a/SKILL.md", "skills/new.md")
        self.write("skills/ab/new", "test")
        self.write("scripts/other", "other")
        self.write("skills/a/ignored.pyc", "ignored")
        result = self.query("--since", "HEAD")
        self.assertEqual(result["base"], self.base)
        self.assertEqual(result["without_specific_match"], ["scripts/other", "skills/new.md"])
        rows = {r["record_id"]: r for r in result["records"]}
        self.assertEqual(rows["closed"]["changes"]["subjects"], ["skills/a/SKILL.md"])
        self.assertEqual(rows["waiting"]["subjects"][0]["comparison"], "unavailable")
        self.assertIn("skills/new.md", rows["broad"]["changes"]["broad"])
        self.assertFalse(self.run_review("--since", "no-such-ref", code=1))

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_changed_attachment_and_record_are_distinct_from_source_changes(self):
        self.assertEqual(self.query("--since", "HEAD")["records"], [])
        record = self.root / "evidence/skills/example/closed.md"
        record.write_text(record.read_text().replace('"revision": 7', '"revision": 8'))
        row, = self.query("--since", "HEAD")["records"]
        self.assertEqual(row["changes"]["evidence"], ["evidence/skills/example/closed.md"])
        self.assertEqual(row["subjects"][0]["comparison"], "match")
        self.attachment.write_text("[]")
        self.guide.write_text("changed")
        row = self.query("--since", self.base, "--record", "closed")["records"][0]
        self.assertEqual(row["changes"]["evidence"],
                         ["evidence/agents/other/data 1.json", "evidence/skills/example/closed.md"])
        self.assertEqual(row["subjects"][0]["comparison"], "different")
        self.attachment.unlink()
        self.assertFalse(self.run_review("--json", code=1))

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_direct_internal_symlink_selects_the_record_on_destination_change(self):
        target = self.attachment.with_name("original.json")
        self.attachment.rename(target)
        self.attachment.symlink_to(target.name)
        self.git("add", ".")
        self.git("commit", "-qm", "internal link")
        target.write_text("[]")
        rows = self.query("--since", "HEAD", "--record", "closed")["records"]
        self.assertEqual([row["changes"]["evidence"] for row in rows], [["evidence/agents/other/original.json"]])

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_retargeting_an_intermediate_link_selects_the_record(self):
        directory = self.attachment.parent
        self.write("evidence/agents/other/old/report.json", "{}")
        self.write("evidence/agents/other/new/report.json", "[]")
        self.attachment.unlink()
        self.attachment.symlink_to("current/report.json")
        (directory / "current").symlink_to("selected")
        selected = directory / "selected"
        selected.symlink_to("old")
        self.git("add", ".")
        self.git("commit", "-qm", "link through a directory")
        selected.unlink()
        selected.symlink_to("new")
        result = self.query("--since", "HEAD", "--record", "closed")
        self.assertEqual([row["changes"]["evidence"] for row in result["records"]],
                         [["evidence/agents/other/selected"]])
        self.assertEqual(result["without_specific_match"], [])

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_link_traversal_precedes_a_parent_step_in_its_destination(self):
        directory = self.attachment.parent
        for name, data in (("old", "{}"), ("new", "[]")):
            (directory / name / "subdir").mkdir(parents=True)
            (directory / name / "report.json").write_text(data)
        self.attachment.unlink()
        self.attachment.symlink_to("current/../report.json")
        current = directory / "current"
        current.symlink_to("old/subdir")
        self.git("add", ".")
        self.git("commit", "-qm", "parent step after symlink")
        self.assertEqual(self.attachment.read_text(), "{}")
        current.unlink()
        current.symlink_to("new/subdir")
        self.assertEqual(self.attachment.read_text(), "[]")
        row, = self.query("--since", "HEAD", "--record", "closed")["records"]
        self.assertEqual(row["changes"]["evidence"], ["evidence/agents/other/current"])

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_decision_retains_reference_definitions_and_fenced_headings(self):
        path = self.root / "evidence/skills/example/closed.md"
        block = ("See [controls][checks].\n\n~~~md\n## History\n~~~\n\n"
                 "[checks]: ../../agents/other/data%201.json#sample")
        path.write_text(path.read_text().replace("## Outcome And Reuse", block + "\n\n## Outcome And Reuse"))
        decision = self.query("--record", "closed")["records"][0]["decision"]
        self.assertIn(block, decision["work and acceptance"])
        self.assertNotIn("## Outcome And Reuse", decision["work and acceptance"])

    @unittest.skipUnless(PARSERS, "requires the evidence validator dependencies")
    def test_unavailable_historical_pin_remains_visible_despite_filter(self):
        path = self.root / "evidence/skills/example/closed.md"
        path.write_text(path.read_text().replace('"source_revision": null', '"source_revision": "' + "f" * 40 + '"'))
        result = self.query("--open", code=2)
        self.assertEqual(len(result["unverified"]), 1)
        self.assertIn("closed.md", result["unverified"][0])
