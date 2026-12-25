"""Portable regression checks. Use synthetic sources and a fresh output root for every case."""

import copy
import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as element_tree
from contextlib import closing
from pathlib import Path

from atlas import validate
from collect import Corpus, code, documents, focus, graphify
from schema import schema

SCRIPT = Path(__file__).resolve().with_name("atlas.py")
EXAMPLES = SCRIPT.parents[1] / "assets" / "examples"


class Sandbox(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def write(self, key, text):
        path = self.root / key
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text, encoding="utf-8")
        return path

    def build(self, mode, source, *flags, folder="out", ok=True):
        target = self.root / folder
        result = subprocess.run([sys.executable, "-B", SCRIPT, *([mode] if mode else []),
                                 source, "--out", target, *flags],
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        if not ok:
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        return {file.name: file.read_text(encoding="utf-8") for file in target.iterdir()}


class Documents(Sandbox):
    def test_indented_comment_end_does_not_hide_heading_and_link(self):
        self.write("a.md", "<!--\n  [hidden](b.md)\n    -->\n# Main\nRead [Other](b.md).")
        self.write("b.md", "# Other")
        graph = documents(Corpus(self.root), False)
        self.assertEqual(graph["nodes"][0]["label"], "Main")
        self.assertEqual([edge["source"] for edge in graph["edges"]], ["a.md:5"])

    def test_visible_links_and_definition_line(self):
        self.write("start.md", """# Using `API`
[go](sub/File%20A.md#part)
[[sub/File A|alias]]
[earlier][Example]
[collapsed][]
[local](#back)
`[ignored](bad.md)`
![image](bad.md)
<!-- [comment](bad.md) -->
```md
[example](bad.md)
```
[example]: <sub/File A.md> "note"
[collapsed]: sub/File%20A.md
""")
        self.write("sub/File A.md", "# C#")
        graph = documents(Corpus(self.root), False)
        self.assertEqual([n["label"] for n in graph["nodes"]], ["Using API", "C#"])
        self.assertEqual([e["label"] for e in graph["edges"]], ["links", "wiki", "links", "links", "within-page"])
        self.assertEqual(graph["edges"][0]["detail"], "#part")
        self.assertEqual(graph["edges"][2]["source"], "start.md:4 · start.md:13")
        self.assertEqual(graph["warnings"], [])

    def test_quoted_fences_cannot_manufacture_references_or_swallow_later_links(self):
        self.write("a.md", "> ```md\n> [demo](b.md)\n> > ```\n> [[b]]\n> ```\n"
                   "> [real](b.md)\n> > ~~~\n> > [[b]]\n> [real](b.md)\n"
                   "> ~~~\n> [example](b.md)\n[real](b.md)")
        self.write("b.md", "# Reference")
        graph = documents(Corpus(self.root), False)
        self.assertEqual([e["source"] for e in graph["edges"]], ["a.md:6", "a.md:9", "a.md:12"])

    def test_indexed_code_in_link_labels_preserves_the_declared_target(self):
        self.write("guide.md", "[items[1].read()](parse.md)\n[items[0]][def]\n[def]: parse.md\n"
                   "![items[0]](parse.md)\n[read `items[0]`](parse.md)")
        self.write("parse.md", "# Parsing\n")
        graph = documents(Corpus(self.root), False)
        self.assertEqual([(e["from"], e["to"]) for e in graph["edges"]], [("guide.md", "parse.md")] * 3)
        self.assertEqual(graph["edges"][1]["source"], "guide.md:2 · guide.md:3")

    def test_ambiguity_and_skipped_files(self):
        self.write("a/topic.md", "# Same")
        self.write("b/topic.md", "# Same")
        self.write("start.md", "[[topic]] [bad](missing.md) [link](a/topic.md) [bad][ref]")
        self.write(".private/no.md", "# Private")
        self.write("target/hidden.md", "# Output")
        self.write("omit/skipped.md", "# Skipped")
        (self.root / "other.md").symlink_to(self.root / "a/topic.md")
        graph = documents(Corpus(self.root, exclude=["omit"]), False)
        self.assertEqual(len(graph["nodes"]), 3)
        self.assertEqual(len({n["label"] for n in graph["nodes"]}), 3)
        self.assertEqual([e["to"] for e in graph["edges"]], ["a/topic.md"])
        self.assertEqual(len(graph["warnings"]), 4)
        with self.assertRaises(ValueError):
            Corpus(self.root, exclude=["../other"])
        with self.assertRaises(ValueError):
            Corpus(self.root / "other.md")

    def test_host_only_when_enabled_and_distinct_targets(self):
        self.write("start.md", "[a](https://example.org/a?tag=alpha) [b](https://example.org/b)")
        self.assertFalse(documents(Corpus(self.root), False)["edges"])
        graph = documents(Corpus(self.root), True)
        self.assertEqual([n["label"] for n in graph["nodes"][1:]], ["example.org", "example.org"])
        self.assertEqual(len(set(e["to"] for e in graph["edges"])), 2)
        self.assertNotIn("tag=alpha", json.dumps(graph))


class Code(Sandbox):
    def test_a_dotted_filename_is_not_a_package_path(self):
        self.write("main.py", "import service.worker")
        self.write("service.worker.py", "")
        self.assertEqual(code(Corpus(self.root), "python")["edges"], [])
        self.write("service/worker.py", "")
        graph = code(Corpus(self.root), "python")
        self.assertEqual([e["to"] for e in graph["edges"]], ["service/worker.py"])
        self.assertEqual(len({n["label"] for n in graph["nodes"]}), 3)

    def test_static_imports_and_parse_failure(self):
        self.write("pkg/__init__.py", "")
        self.write("pkg/mod.py", "raise RuntimeError('must not execute')")
        self.write("pkg/entry.py", "from . import mod\nfrom .mod import name\nimport os")
        self.write("other.py", "import pkg.entry as run")
        self.write("broken.py", "def broken(:")
        graph = code(Corpus(self.root), "python")
        self.assertEqual(sorted(e["to"] for e in graph["edges"]), ["pkg/entry.py", "pkg/mod.py", "pkg/mod.py"])
        self.assertIn("broken.py:1", graph["warnings"][0])

    def test_dependency_declarations(self):
        self.write("app/package.json", '{"name":"app","dependencies":{"lib":"1","duplicate":"1"}}')
        self.write("lib/package.json", '{"name":"lib"}')
        self.write("x/package.json", '{"name":"duplicate"}')
        self.write("y/package.json", '{"name":"duplicate"}')
        graph = code(Corpus(self.root), "npm")
        self.assertEqual(len(graph["edges"]), 1)
        self.assertEqual(graph["edges"][0]["status"], "inferred")
        self.assertIn("ambiguous package", graph["warnings"][0])

    @unittest.skipUnless(sys.version_info >= (3, 11), "tomllib requires Python 3.11")
    def test_cargo_path_and_missing_target(self):
        self.write("Cargo.toml", '[workspace]\nmembers=["app","base"]')
        self.write("base/Cargo.toml", '[package]\nname="base"')
        self.write("app/Cargo.toml", '[package]\nname="app"\n[dependencies]\n'
                                     'alias={package="base",path="../base"}\nother={path="../../outside"}')
        graph = code(Corpus(self.root), "cargo")
        self.assertEqual(len(graph["nodes"]), 2)
        self.assertEqual([e["to"] for e in graph["edges"]], ["base/Cargo.toml"])
        self.assertEqual(len(graph["warnings"]), 1)


class Schema(Sandbox):
    def parse(self, text):
        return schema(Corpus(self.write("ddl.sql", text)))

    def test_composite_group_action_and_unique_tuple(self):
        g = schema(Corpus(EXAMPLES / "orders.sql"))
        self.assertEqual(len(g["edges"]), 2)
        a, b = [edge["fk"] for edge in g["edges"]]
        self.assertEqual(a["to"], ["shop_id", "order_id"])
        self.assertEqual((a["children"], a["parents"], a["identifying"], a["delete"]),
                         ("0..*", "1", True, "CASCADE"))
        self.assertEqual((b["children"], b["parents"], b["identifying"], b["delete"]),
                         ("0..1", "1", False, "RESTRICT"))
        self.assertIn("UNIQUE(shop_id, request_key)", g["nodes"][0]["detail"])
        self.assertEqual(g["nodes"][0]["source"], "orders.sql:2")

    def test_self_reference_nullability_case_and_partial_index(self):
        g = self.parse("""-- Ignore ;
CREATE TABLE Node(Id INTEGER PRIMARY KEY, parent INTEGER, memo TEXT DEFAULT ';',
  FOREIGN KEY(PARENT) REFERENCES NODE(id) ON DELETE SET NULL);
CREATE UNIQUE INDEX part ON Node(parent) WHERE memo IS NULL;
CREATE TABLE Optional(code TEXT PRIMARY KEY);
CREATE VIEW v AS SELECT * FROM Node;
CREATE VIRTUAL TABLE example USING fts5(body);
CREATE TRIGGER t AFTER DELETE ON Node BEGIN SELECT 1; SELECT 2; END;
""")
        self.assertEqual(len(g["nodes"]), 2)
        self.assertEqual([note.split(" · ")[-1] for note in g["warnings"]],
                         ["Excluded VIEW", "Excluded VIRTUAL TABLE", "Excluded TRIGGER"])
        edge = g["edges"][0]
        self.assertEqual((edge["from"], edge["to"]), ("Node", "Node"))
        self.assertEqual(edge["fk"], {"from": ["parent"], "to": ["Id"], "parents": "0..1",
                                      "children": "0..*", "identifying": False,
                                      "update": "NO ACTION", "delete": "SET NULL"})
        self.assertFalse(g["nodes"][0]["fields"][0]["nullable"])
        self.assertTrue(g["nodes"][1]["fields"][0]["nullable"])

    def test_implicit_parent_keys_and_explicit_unique_index(self):
        graph = self.parse("""CREATE TABLE a(x TEXT, y TEXT, PRIMARY KEY(y,x)) WITHOUT ROWID;
CREATE TABLE b(k TEXT, n TEXT NOT NULL, FOREIGN KEY(k,n) REFERENCES a);
CREATE UNIQUE INDEX pair ON b(n,k)""")
        fk = graph["edges"][0]["fk"]
        self.assertEqual((fk["to"], fk["parents"], fk["children"]), (["y", "x"], "0..1", "0..1"))

    def test_non_schema_input_and_broken_relationships(self):
        blocked = ["INSERT INTO a VALUES(1)", "CREATE TABLE b AS SELECT * FROM a", "ATTACH 'data' AS x",
                   "ALTER TABLE a ADD b INTEGER", "DROP TABLE a", "CREATE TABLE b(x REFERENCES nope)",
                   "CREATE TABLE b(x REFERENCES a(y))", "CREATE TABLE x('unterminated"]
        for sql in blocked:
            with self.subTest(sql=sql), self.assertRaises((ValueError, sqlite3.Error)):
                self.parse("CREATE TABLE a(y); " + sql)

    def test_internal_table_and_mermaid_aliases(self):
        sql = 'CREATE TABLE t(id INTEGER PRIMARY KEY AUTOINCREMENT, "detail-id" TEXT, field_1 TEXT)'
        self.assertEqual([n["id"] for n in self.parse(sql)["nodes"]], ["t"])
        mmd = self.build("erd", self.root / "ddl.sql")["figure.mmd"]
        self.assertIn("TEXT field_1_", mmd)
        self.assertIn('TEXT field_1 "', mmd)

    def test_child_uniqueness_under_parent_conversion(self):
        for i, (declared, values) in enumerate([("TEXT COLLATE NOCASE", ["a", "A"]), ("INTEGER", ["1", "01"])]):
            with self.subTest(declaration=declared):
                sql = (f"CREATE TABLE parent(id {declared} PRIMARY KEY);"
                       "CREATE TABLE child(k TEXT NOT NULL UNIQUE REFERENCES parent(id));")
                with closing(sqlite3.connect(":memory:")) as db:
                    db.executescript("PRAGMA foreign_keys=ON;" + sql)
                    db.execute("INSERT INTO parent VALUES (?)", (values[0],))
                    db.executemany("INSERT INTO child VALUES (?)", [(v,) for v in values])
                    self.assertEqual(db.execute("SELECT count(*) FROM child").fetchone()[0], 2)
                    self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
                self.assertEqual(self.parse(sql)["edges"][0]["fk"]["children"], "?")
                out = self.build("erd", self.root / "ddl.sql", folder=f"case-{i}")
                self.assertTrue(out["figure.mmd"].startswith("flowchart LR"))
                self.assertIn("? → 1", out["wiki.txt"])
                self.assertIn("? → 1", out["figure.svg"])
        control = self.parse("CREATE TABLE p(id TEXT COLLATE NOCASE PRIMARY KEY);"
                             "CREATE TABLE c(k TEXT COLLATE NOCASE UNIQUE REFERENCES p);")
        self.assertEqual(control["edges"][0]["fk"]["children"], "0..1")
class Snapshots(Sandbox):
    def test_graphify_legacy_reversal_and_modern_order(self):
        corpus = Corpus(self.write("snapshot.json", "{}"))
        data = {"nodes": [{"id": "X"}, {"id": "Y"}], "directed": False,
                "links": [{"source": "X", "target": "Y", "_src": "Y", "_tgt": "X",
                           "relation": "calls", "confidence": "INFERRED"}]}
        edge = graphify(corpus, data)["edges"][0]
        self.assertEqual((edge["from"], edge["to"], edge["status"]), ("Y", "X", "inferred"))
        data["links"][0]["_src"] = "Z"
        with self.assertRaises(ValueError):
            graphify(corpus, data)
        data["edges"] = [{"source": "X", "target": "Y", "relation": "contains", "confidence": "EXTRACTED"}]
        with self.assertRaises(ValueError):
            graphify(corpus, data)
        del data["links"]
        edge = graphify(corpus, data)["edges"][0]
        self.assertEqual((edge["from"], edge["to"], edge["status"]), ("X", "Y", "observed"))

    def test_session_branches_are_observations_on_individual_sessions(self):
        episodes = [dict(episode_key=str(i), session_id=i, display_title="Review", workspace_name=workspace,
                         git_branch=branch)
                    for i, (workspace, branch) in enumerate([
                        ("First", "main"), ("First", "feature/one"), ("Second", "main"),
                        ("Second", "HEAD"), ("Second", None), ("Second", " ")])]
        data = {"projection_version": "localbrain.workflow-focus.v1", "status": "ready",
                "episodes": [{"episode": e, "evidence_groups": []} for e in episodes],
                "relations": [{"kind": "continues", "source_episode_key": "1", "target_episode_key": "0",
                               "authority": "observed", "reasons": []}]}
        corpus = Corpus(self.write("sessions.json", json.dumps(data)))
        graph = focus(corpus, data, None)
        validate(graph)
        nodes = graph["nodes"]
        self.assertEqual([n.get("gitBranch") for n in nodes], ["main", "feature/one", "main", None, None, None])
        self.assertEqual({n["label"] for n in nodes}, {"Review"})
        self.assertIn("First", nodes[0]["detail"])
        self.assertIn("Second", nodes[2]["detail"])
        self.assertIn("HEAD", nodes[3]["detail"])
        self.assertEqual([(e["from"], e["to"], e["label"]) for e in graph["edges"]],
                         [("session:1", "session:0", "continues")])
        for bad in ({"gitBranch": "HEAD"}, {"gitBranch": 4}, {"kind": "event"}, {"group": "G1"}):
            with self.assertRaises(ValueError):
                validate({**graph, "nodes": [{**nodes[0], **bad}, *nodes[1:]]})
        episodes[0]["git_branch"] = ["main"]
        with self.assertRaisesRegex(ValueError, "git_branch"):
            focus(corpus, data, None)

    def test_episode_authority_stale_source_and_shared_identity(self):
        corpus = Corpus(self.write("snapshot.json", "{}"))

        def episode(key):
            return {"episode": {"episode_key": key, "session_id": key, "display_title": "Same"},
                    "evidence_groups": [{"source_family": "external", "stale": key == "b",
                                         "items": [{"source_id": "one", "evidence_key": "ref",
                                                    "evidence_kind": "user_mention", "authority": "observed"}]}]}

        data = {"projection_version": "localbrain.workflow-focus.v1", "status": "ready",
                "episodes": [episode("a"), episode("b")], "episode_observed_total": 3, "episode_retained_total": 2,
                "relations": [{"kind": "continues", "source_episode_key": "b", "target_episode_key": "a",
                               "authority": "deterministic-candidate", "reasons": [{"kind": "shared-reference"}]}]}
        fixture = {"cases": [{"name": "case", "expected": data, "setup_sql": "FAIL IF EXECUTED"}]}
        graph = focus(corpus, fixture, "case")
        self.assertEqual((len(graph["nodes"]), len(graph["edges"])), (3, 3))
        a, b, c = graph["edges"]
        self.assertEqual((a["from"], a["to"], a["status"]), ("session:b", "session:a", "inferred"))
        self.assertEqual(b["to"], c["to"])
        self.assertIn("stale", c["detail"])
        self.assertIn("2/3", graph["warnings"][0])
        self.assertNotIn("setup_sql", json.dumps(graph))
        data["relations"][0]["authority"] = "user-confirmed"
        data["selected_episode_key"] = "b"
        data["assertions"] = [{"source_episode_key": "b", "target_episode_key": "a",
                               "assertion_kind": "same-flow", "before_meaning": "relation:branches-from",
                               "after_meaning": "relation:continues", "resolution": "applied"}]
        current = focus(corpus, data, None)
        self.assertEqual(current["edges"][0]["status"], "confirmed")
        self.assertEqual(current["anchor"], "session:b")
        self.assertIn("relation:branches-from → relation:continues", current["edges"][0]["detail"])
        data["status"] = "missing"
        with self.assertRaises(ValueError):
            focus(corpus, data, None)


class Delivery(Sandbox):
    def test_reader_language_is_separate_from_authored_content(self):
        example = EXAMPLES / "learning.json"
        default = self.build("model", example)
        self.assertNotRegex(default["index.html"], r"[\uac00-\ud7a3]")
        original = json.loads(default["graph.json"])
        self.assertEqual(original["lang"], "en")
        localized = self.build("model", example, "--lang", "ko", folder="localized")
        self.assertEqual(json.loads(localized["graph.json"]), {**original, "lang": "ko"})
        for bundle in [default, localized]:
            self.assertIn(original["title"], bundle["figure.svg"])
            self.assertIn(original["nodes"][0]["source"], bundle["wiki.txt"])
        self.assertRegex(localized["figure.svg"], r"[\uac00-\ud7a3]")
        self.assertIn('<html lang="ko"', localized["index.html"])
        replay = self.build("model", self.root / "localized/graph.json", folder="replay")
        self.assertEqual(localized, replay)
        restored = self.build("model", self.root / "localized/graph.json", "--lang", "en", folder="restored")
        self.assertEqual(default, restored)

    def test_schema_locale_preserves_identifiers_and_foreign_key_actions(self):
        schema_file = EXAMPLES / "orders.sql"
        default = self.build("erd", schema_file)
        localized = self.build("erd", schema_file, "--lang", "ko", folder="localized")
        original = json.loads(default["graph.json"])
        translated = json.loads(localized["graph.json"])
        for field in ["nodes", "edges", "inputs"]:
            self.assertEqual(original[field], translated[field])
        self.assertNotEqual(original["title"], translated["title"])
        self.assertIn(translated["title"], localized["figure.svg"])
        for figure in (default["figure.svg"], localized["figure.svg"]):
            self.assertIn('class="key-bracket"', figure)
            self.assertIn('class="schema-notes"', figure)
            self.assertIn("CASCADE", figure)
            self.assertIn("RESTRICT", figure)
            self.assertIn("NO ACTION", figure)

    def test_bundle_is_repeatable_and_opening_selection_is_a_subset(self):
        source = EXAMPLES / "learning.json"
        view = ("--focus", "s2", "--to", "reuse")
        first = self.build("model", source, *view)
        self.assertEqual(set(first), {"index.html", "graph.json", "view.json", "figure.svg",
                                      "figure.mmd", "figure.md", "mermaid.md", "wiki.txt"})
        self.assertEqual(first, self.build("model", self.root / "out/graph.json", *view, folder="repeat"))
        self.assertEqual(json.loads(first["view.json"])["nodes"], ["s2", "log", "reuse"])
        self.assertEqual(len(json.loads(first["graph.json"])["nodes"]), 6)
        for name in ["figure.svg", "figure.mmd", "figure.md", "mermaid.md", "wiki.txt"]:
            self.assertNotIn("Are concurrent requests safe?", first[name])
        self.assertIn("Are concurrent requests safe?", first["index.html"])
        self.assertIn("Synthetic session B · message 08", first["wiki.txt"])
        self.assertIn(first["figure.mmd"], first["mermaid.md"])
        self.assertEqual(len(element_tree.fromstring(first["figure.svg"]).findall(".//*[@data-node]")), 3)
        self.assertIn("preserved", self.build("model", source, *view, ok=False))
        self.assertEqual((self.root / "out/figure.svg").read_text(), first["figure.svg"])

    def test_failed_route_is_not_written(self):
        source = EXAMPLES / "learning.json"
        flags = ("--focus", "s1", "--to", "check")
        self.assertIn("No directed path", self.build("model", source, *flags, ok=False))
        self.assertFalse((self.root / "out").exists())
        self.assertFalse(list(self.root.glob(".atlas-*")))
        bundle = self.build("model", source, *flags, "--all-evidence")
        self.assertIn("Inferred", bundle["figure.svg"])
        self.assertEqual(json.loads(bundle["view.json"])["nodes"], ["s1", "log", "reuse", "check"])

    def test_shared_target_and_practice_prompt(self):
        source = EXAMPLES / "learning.json"
        pair = ("--focus", "s1", "--shared-with", "s2")
        self.assertIn("three", self.build("model", source, *pair, "--limit", "2", ok=False))
        selected = self.build("model", source, *pair)
        self.assertEqual(json.loads(selected["view.json"])["nodes"], ["s1", "s2", "log"])
        self.assertNotIn("arrive at the same time", selected["wiki.txt"])
        whole = self.build("model", source, folder="whole")
        self.assertIn("arrive at the same time", whole["wiki.txt"])
        self.assertIn("arrive at the same time", whole["mermaid.md"])
        for name in ("figure.svg", "figure.mmd", "figure.md", "wiki.txt"):
            self.assertIn("Reuse requires the same key and body", whole[name])
        self.assertIn("A different body rules out reuse.", whole["wiki.txt"])

    def test_sequence_is_intact_and_erd_has_machine_readable_keys(self):
        source = EXAMPLES / "retry.json"
        self.assertIn("ordered", self.build("model", source, "--focus", "app", ok=False))
        seq = self.build("model", source)
        self.assertIn("N2->>N2", seq["figure.mmd"])
        self.assertEqual(len(json.loads(seq["view.json"])["edges"]), 8)
        schema_file = EXAMPLES / "orders.sql"
        er = self.build("erd", schema_file, folder="schema")
        self.assertIn("}o--||", er["figure.mmd"])
        self.assertIn("|o..||", er["figure.mmd"])
        self.assertIn("PK, FK", er["figure.mmd"])
        self.assertIn("ON DELETE RESTRICT", er["wiki.txt"])
        self.assertEqual(json.loads(er["graph.json"])["inputs"]["orders.sql"],
                         hashlib.sha256(schema_file.read_bytes()).hexdigest())

    def test_raw_strings_do_not_become_executable_markup(self):
        text = '</script><img src="x"> [click](https://example.org/) | ` #'
        model = {"version": 1, "view": "map", "lang": "en", "title": text, "summary": text,
                 "nodes": [{"id": "__proto__", "label": text, "kind": "toString", "source": text}], "edges": []}
        bundle = self.build("model", self.write("input.json", json.dumps(model)))
        self.assertNotIn("</script><img", bundle["index.html"])
        self.assertNotIn("<img", bundle["figure.svg"])
        self.assertNotIn("[click](", bundle["figure.md"])
        self.assertNotIn("</script>", bundle["figure.mmd"])
        self.assertEqual(element_tree.fromstring(bundle["figure.svg"])[0].text, text)

    def test_missing_endpoints_duplicate_ids_and_corrupt_contract(self):
        good = json.loads((EXAMPLES / "learning.json").read_text())
        for prop, val in (("from", "missing"), ("status", "true"), ("directed", "false"), ("source", "\n")):
            bad = copy.deepcopy(good)
            bad["edges"][0][prop] = val
            with self.subTest(prop=prop), self.assertRaises(ValueError):
                validate(bad)
        er = schema(Corpus(EXAMPLES / "orders.sql"))
        er["edges"][0]["fk"]["to"].pop()
        with self.assertRaises(ValueError):
            validate(er)
        good["nodes"].append(good["nodes"][0])
        with self.assertRaises(ValueError):
            validate(good)
        error = self.build("model", self.write("dup.json", '{"v":1, "v":2}'), ok=False)
        self.assertIn("Duplicate JSON property", error)

    def test_unmodeled_payload_and_inconsistent_fk_text_are_rejected(self):
        er = schema(Corpus(EXAMPLES / "orders.sql"))
        er["edges"][0]["detail"] = "0..1 → 1 · ON DELETE RESTRICT · ON UPDATE NO ACTION"
        with self.assertRaisesRegex(ValueError, "FK detail"):
            validate(er)
        model = json.loads((EXAMPLES / "learning.json").read_text())
        model["nodes"][0]["extra_data"] = "irrelevant"
        with self.assertRaisesRegex(ValueError, "Unknown properties"):
            validate(model)


if __name__ == "__main__":
    unittest.main()
