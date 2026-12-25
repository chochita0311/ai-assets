import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unicodedata
import unittest


TOOL = Path(__file__).resolve().parents[1] / "review_packet.py"


class PacketTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        for name in list(self.env):
            if name.startswith("GIT_") and name not in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM"):
                del self.env[name]
        self.git("init", "-q")
        self.source = self.repo / "app"
        self.source.write_bytes(b"base\n")
        (self.repo / ".gitignore").write_text("ignored\n")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        self.base = self.git("rev-parse", "HEAD")
        self.expected = self.root / "expected"
        self.expected.write_text("sample.Tests.test_one\n")
        self.out = self.root / "packet"
        self.results = self.root / "results"
        self.log = self.root / "log"
        self.log.write_text("test_one (sample.Tests.test_one) ... ok\n\n------\nRan 1 test in 0.010s\n\nOK\n")

    def git(self, *args):
        command = ["git", "-c", "core.hooksPath=/dev/null", "-c", "user.name=Fixture",
                   "-c", "user.email=test@example.invalid", *args]
        return subprocess.check_output(command, cwd=self.repo, env=self.env, text=True).strip()

    def cli(self, *args, code=0):
        completed = subprocess.run([sys.executable, "-B", TOOL, *args, "--repo", self.repo],
                                   capture_output=True, text=True, env=self.env)
        self.assertEqual(completed.returncode, code, completed.stdout + completed.stderr)
        if code == 2:
            self.assertNotIn("Traceback", completed.stderr)
            return completed.stderr
        return json.loads(completed.stdout)

    def freeze(self, *args, code=0):
        result = self.cli("freeze", "--base", self.base, *(args or ["--worktree"]),
                          "--out", self.out, "--input", "tests=" + str(self.expected), code=code)
        if code == 0:
            self.pin = ["--packet", self.out, "--sha256", result["sha256"]]
            self.assertEqual(hashlib.sha256((self.out / "packet.json").read_bytes()).hexdigest(),
                             result["sha256"])
        return result

    def index(self, code=0, out=None, row_format="id"):
        return self.cli("tests", *self.pin, "--log", self.log, "--command", "unittest -v",
                        "--row-format", row_format,
                        "--environment", "fixture", "--exit-code", "0", "--out", out or self.results,
                        code=code)

    def test_worktree_modes_links_binary_deletion_and_ignored_files(self):
        self.source.chmod(0o755)
        (self.repo / "ignored").write_text("ignored")
        (self.repo / "new file\n.bin").write_bytes(b"\0\xff")
        (self.repo / "link").symlink_to(self.expected)
        self.freeze()
        tree = self.out / "candidate"
        self.assertFalse((tree / "ignored").exists())
        self.assertEqual((tree / "new file\n.bin").read_bytes(), b"\0\xff")
        self.assertFalse((tree / "link").is_symlink())
        self.assertEqual((tree / "link").read_text(), str(self.expected))
        self.assertEqual((tree / "app").stat().st_mode & 0o777, 0o400)
        manifest = json.loads((self.out / "manifest.json").read_bytes())
        self.assertEqual(manifest["candidate"]["app"]["mode"], "100755")
        self.assertEqual(manifest["candidate"]["link"]["mode"], "120000")
        self.cli("verify", *self.pin)
        (self.repo / "new file\n.bin").unlink()
        self.assertIn("manifest_sha256", self.cli("verify", *self.pin, code=2))
        self.source.unlink()
        self.out = self.root / "deleted"
        self.freeze()
        packet = json.loads((self.out / "packet.json").read_bytes())
        self.assertEqual(packet["changes"]["app"], "deleted")

    def test_directory_replaced_by_link_records_only_link_and_deleted_children(self):
        folder = self.repo / "pkg"
        (folder / "sub").mkdir(parents=True)
        (folder / "sub" / "file").write_text("tracked")
        self.git("add", "pkg")
        self.git("commit", "-qm", "nested file")
        self.base = self.git("rev-parse", "HEAD")
        outside = self.root / "outside"
        folder.rename(outside)
        folder.symlink_to(outside)
        self.freeze()
        packet = json.loads((self.out / "packet.json").read_bytes())
        self.assertEqual(packet["changes"], {"pkg": "added", "pkg/sub/file": "deleted"})
        copy = self.out / "candidate" / "pkg"
        self.assertFalse(copy.is_symlink())
        self.assertEqual(copy.read_text(), str(outside))
        (outside / "sub" / "file").write_text("external change")
        self.cli("verify", *self.pin)
        (self.repo / ".git/info/exclude").write_text("/pkg\n")
        self.out = self.root / "hidden"
        self.assertIn("unsafe worktree parent", self.freeze(code=2))

    def test_commit_mode_ignores_dirty_files_but_detects_ref_movement(self):
        self.source.write_text("committed")
        self.git("commit", "-qam", "change")
        head = self.git("rev-parse", "HEAD")
        self.source.write_text("dirty")
        result = self.freeze("--head", "HEAD")
        self.assertEqual(result["candidate"]["commit"], head)
        self.assertFalse((self.out / "candidate").exists())
        self.source.write_text("more")
        self.cli("verify", *self.pin)
        self.git("commit", "-qam", "move")
        self.assertIn("candidate", self.cli("verify", *self.pin, code=2))

    def test_case_only_rename_cannot_verify_as_the_old_path(self):
        self.freeze()
        self.source.rename(self.repo / "App")
        self.cli("verify", *self.pin, code=2)

    def test_git_unicode_composition_preserves_worktree_membership(self):
        self.git("config", "core.precomposeunicode", "true")
        name = unicodedata.normalize("NFD", "한글-Café.py")
        (self.repo / name).write_text("fixture")
        self.git("add", ".")
        self.git("commit", "-qm", "unicode")
        self.base = self.git("rev-parse", "HEAD")
        self.assertEqual(self.freeze()["changes"], 0)
        self.cli("verify", *self.pin)

    def test_missing_baseline_blob_blocks_worktree_and_commit_evidence(self):
        self.freeze()
        oid = self.git("rev-parse", "HEAD:app")
        blob = self.repo / ".git" / "objects" / oid[:2] / oid[2:]
        blob.rename(self.root / "unavailable")
        self.assertIn("missing local blob", self.cli("verify", *self.pin, code=2))
        self.out = self.root / "other"
        self.assertIn("missing local blob", self.freeze("--head", "HEAD", code=2))

    def test_compare_keeps_previous_evidence_historical_and_checks_both_pins(self):
        self.freeze()
        previous = ["--previous", self.out, "--previous-sha256", self.pin[-1]]
        self.source.write_text("after")
        self.expected.write_text("sample.Tests.test_two\n")
        self.out = self.root / "new"
        self.freeze()
        diff = self.cli("compare", *self.pin, *previous)
        self.assertEqual(diff["base_paths"], {})
        self.assertEqual(diff["candidate_paths"], {"app": "modified"})
        self.assertEqual(diff["changed_inputs"], ["tests"])
        self.cli("compare", *self.pin, *previous[:-1], "wrong", code=2)
        self.source.write_text("later")
        self.cli("compare", *self.pin, *previous, code=2)

    def test_compare_rechecks_blobs_used_only_by_historical_commit(self):
        self.source.write_text("historical only")
        self.git("commit", "-qam", "historical")
        oid = self.git("rev-parse", "HEAD:app")
        self.freeze("--head", "HEAD")
        previous = ["--previous", self.out, "--previous-sha256", self.pin[-1]]
        self.source.write_text("current")
        self.git("commit", "-qam", "current")
        self.out = self.root / "new"
        self.freeze("--head", "HEAD")
        self.cli("compare", *self.pin, *previous)
        blob = self.repo / ".git" / "objects" / oid[:2] / oid[2:]
        blob.rename(self.root / "unavailable")
        self.cli("verify", *self.pin)
        self.assertIn("missing local blob", self.cli("compare", *self.pin, *previous, code=2))

    def test_rejects_changed_inputs_and_packet_bytes(self):
        self.freeze()
        self.cli("verify", "--packet", self.out, "--sha256", "wrong", code=2)
        original = self.expected.read_bytes()
        self.expected.write_text("updated")
        self.assertIn("inputs/tests", self.index(code=2))
        self.assertFalse(self.results.exists())
        self.expected.write_bytes(original)
        for name in ("packet.json", "manifest.json", "candidate/app", "inputs/tests"):
            with self.subTest(name=name):
                target = self.out / name
                data = target.read_bytes()
                target.chmod(0o600)
                target.write_bytes(data + b" ")
                self.cli("verify", *self.pin, code=2)
                target.write_bytes(data)
        (self.out / "extra").symlink_to(self.expected)
        self.assertIn("symlink", self.cli("verify", *self.pin, code=2))

    def test_rejects_unsafe_or_incomplete_collection_and_preserves_existing_output(self):
        self.freeze("--worktree", "--input", "tests=" + str(self.expected), code=2)
        self.git("update-index", "--assume-unchanged", "app")
        self.freeze(code=2)
        self.assertFalse(self.out.exists())
        self.git("update-index", "--no-assume-unchanged", "app")
        self.out = self.repo / "output"
        self.freeze(code=2)
        self.out = self.repo / ".git" / "output"
        self.freeze(code=2)
        self.out = self.root / "REPO" / "output"
        self.freeze(code=2)
        self.out = self.root / "private"
        self.freeze()
        self.freeze(code=2)
        self.index(code=2, out=self.out / "nested")
        self.cli("verify", *self.pin)

    def test_results_pin_raw_and_packet_binding(self):
        self.freeze()
        indexed = self.index()
        self.assertEqual(indexed["counts"], {"ok": 1})
        pin = ["--results", self.results, "--results-sha256", indexed["sha256"]]
        self.cli("verify", *self.pin, *pin)
        self.cli("verify", *self.pin, *pin[:2], code=2)
        self.cli("verify", *self.pin, *pin[:-1], "wrong", code=2)
        raw = self.results / "raw.log"
        raw.chmod(0o600)
        raw.write_text("changed")
        self.assertIn("evidence changed", self.cli("verify", *self.pin, *pin, code=2))
        raw.write_bytes(self.log.read_bytes())
        self.out = self.root / "second"
        self.freeze("--head", "HEAD")
        self.assertIn("another packet", self.cli("verify", *self.pin, *pin, code=2))

    def test_same_pass_count_with_wrong_id_is_a_gap_on_index_and_recheck(self):
        self.freeze()
        self.log.write_text(self.log.read_text().replace("test_one", "test_two"))
        result = self.index(code=1)
        self.assertEqual(result["counts"], {"ok": 1})
        self.assertEqual(result["gaps"], ["missing IDs", "unexpected IDs"])
        self.assertEqual(result["result_lines"], {"count": 1, "first": [1]})
        self.assertEqual(result["missing"]["first"], ["sample.Tests.test_one"])
        self.cli("verify", *self.pin, "--results", self.results,
                 "--results-sha256", result["sha256"], code=1)

    def test_nested_class_named_like_method_is_not_a_shorter_test_id(self):
        self.freeze()
        result = self.index(code=1, row_format="class")
        report = json.loads((self.results / "results.json").read_bytes())
        self.assertEqual(report["unexpected"], ["sample.Tests.test_one.test_one"])
        self.assertEqual(report["missing"], ["sample.Tests.test_one"])
        self.cli("verify", *self.pin, "--results", self.results,
                 "--results-sha256", result["sha256"], code=1)
