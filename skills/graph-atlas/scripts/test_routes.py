"""End-to-end checks for explicit requests, conservative discovery and offline output."""

import json
import re
import subprocess
from xml.etree import ElementTree

from atlas import validate
from test_atlas import EXAMPLES, Sandbox


class Routes(Sandbox):
    def test_network_recipe_can_be_replayed_and_overridden_without_changing_sources(self):
        source = EXAMPLES / "learning.json"
        args = ("--layout", "constellation")
        default = self.build("model", source, *args, folder="default")
        view = json.loads(default["view.json"])
        self.assertEqual(view["settings"]["theme"], "auto")
        self.assertEqual(view["figureTheme"], "paper")
        styled = self.build("model", source, *args, "--preset", "islands", "--theme", "blueprint",
                            "--resolution", "1.3", folder="styled")
        selected = json.loads(styled["view.json"])
        self.assertEqual(selected["nodes"], view["nodes"])
        self.assertEqual(selected["edges"], view["edges"])
        self.assertEqual(styled["graph.json"], default["graph.json"])
        self.assertEqual(selected["settings"]["tuning"]["resolution"], 1.3)
        self.assertEqual(selected["settings"]["tuning"]["arrows"], "focus")
        self.assertEqual(ElementTree.fromstring(styled["figure.svg"]).attrib["data-theme"], "blueprint")
        recipe = self.write("visual.json", json.dumps(selected["settings"]))
        self.assertEqual(set(selected["settings"]), {"theme", "tuning"})
        replay = self.build("model", source, *args, "--settings", recipe, folder="replay")
        self.assertEqual(styled, replay)
        changed = self.build("model", source, *args, "--settings", recipe, "--theme", "mono",
                             "--resolution", "0.1", folder="overrides")
        self.assertEqual(json.loads(changed["view.json"])["settings"]["tuning"]["resolution"], .1)
        self.assertEqual(ElementTree.fromstring(changed["figure.svg"]).attrib["data-theme"], "mono")

    def test_rejects_unsafe_or_ineffective_visual_settings_before_writing(self):
        source = EXAMPLES / "learning.json"
        for raw in ["{}", "[]", '{"theme":"paper","focus":"x"}', '{"theme":"<style>"}',
                    '{"tuning":{"size":89}}', '{"tuning":{"axis":"free","axis":"left"}}',
                    '{"tuning":{"labelSize":30}}', " " * 65537]:
            error = self.build(None, source, "--settings", self.write("style.json", raw), ok=False)
            self.assertTrue(error)
            self.assertFalse((self.root / "out").exists())
        for flags in [("--preset", "trace"), ("--resolution", "1.1"), ("--theme", "unknown"),
                      ("--layout", "clusters", "--resolution", "1.05"),
                      ("--layout", "radial", "--resolution", "nan")]:
            self.build(None, source, *flags, ok=False)
            self.assertFalse((self.root / "out").exists())

    def test_every_projection_has_genuine_grayscale_in_both_polarities(self):
        events = json.loads((EXAMPLES / "learning.json").read_text(encoding="utf-8"))
        events["nodes"][0]["at"] = "2026-01-01T00:00:00Z"
        timed = self.write("events.json", json.dumps(events))
        cases = {"erd": EXAMPLES / "orders.sql", "flowchart": EXAMPLES / "decision.json",
                 "sequence": EXAMPLES / "retry.json", "timeline": timed}
        for layout in ("links", "matrix", "constellation", "radial", "clusters"):
            cases[layout] = EXAMPLES / "learning.json"
        for layout, source in cases.items():
            for theme in ("mono", "charcoal"):
                with self.subTest(layout=layout, theme=theme):
                    result = self.build(None, source, "--layout", layout, "--theme", theme, folder=theme + layout)
                    root = ElementTree.fromstring(result["figure.svg"])
                    self.assertEqual(root.attrib["data-theme"], theme)
                    for item in root.iter():
                        for attr in ("fill", "stroke", "stop-color"):
                            color = item.attrib.get(attr, "")
                            if not color.startswith("#"):
                                continue
                            self.assertRegex(color, r"^#([0-9a-f]{2})\1\1$")
                    self.assertNotRegex(result["figure.svg"], re.compile(r"\b(?:NaN|undefined|Infinity)\b"))

    def test_inline_code_cannot_create_a_heading(self):
        source = self.write("sample.md", "`# Wrong`\n# Real `term`\n`## Wrong again`\n## Second")
        files = self.build(None, source)
        graph = json.loads(files["graph.json"])
        self.assertEqual([n["label"] for n in graph["nodes"]], ["sample.md", "Real term", "Second"])
        self.assertEqual([e["source"] for e in graph["edges"]], ["sample.md:2", "sample.md:4"])

    def test_script_import_root_is_explicit_and_cannot_escape_the_tree(self):
        self.write("README.md", "[start](scripts/run.py)")
        self.write("scripts/run.py", "from worker import execute")
        self.write("scripts/worker.py", "from . import helper")
        self.write("other/worker.py", "raise RuntimeError()")
        normal = self.build(None, self.root, folder=".normal")
        scoped = self.build(None, self.root, "--python-root", "scripts", folder=".scoped")
        self.assertEqual(len(json.loads(normal["graph.json"])["edges"]), 1)
        graph = json.loads(scoped["graph.json"])
        self.assertEqual([(e["from"], e["to"]) for e in graph["edges"]], [
            ("README.md", "scripts/run.py"), ("scripts/run.py", "scripts/worker.py")])
        self.assertTrue(any("outside root" in n for n in graph["warnings"]))
        for root in ["../outside", "/outside", "missing"]:
            self.assertIn("--python-root", self.build(None, self.root, "--python-root", root, ok=False))

    def test_file_means_heading_containment_only(self):
        source = self.write("root.md", "# Draft\n## Install\n```\n# Fake\n```\n### Check\n## Ship\n[link](x.md)")
        self.write("x.md", "# External")
        bundle = self.build(None, source)
        graph = json.loads(bundle["graph.json"])
        self.assertEqual([n["label"] for n in graph["nodes"]], ["root.md", "Draft", "Install", "Check", "Ship"])
        self.assertEqual([(e["from"], e["to"]) for e in graph["edges"]], [
            ("root.md", "root.md:1"), ("root.md:1", "root.md:2"), ("root.md:2", "root.md:6"),
            ("root.md:1", "root.md:7")])
        self.assertEqual(set(graph["inputs"]), {"root.md"})
        self.assertTrue(all(edge["label"] == "contains" for edge in graph["edges"]))
        self.assertEqual(json.loads(bundle["view.json"])["layout"], "constellation")

    def test_auto_mixed_uses_only_real_links_to_code(self):
        self.write("src/start.md", "# Start\n[same](#here)\n[main](../main.py#L1)\n[missing](ghost.py)")
        self.write("src/other.md", "# main.py")
        self.write("main.py", "import service\n")
        self.write("service.py", "raise RuntimeError('do not run')")
        self.write("generated/fake.py", "raise SyntaxError('excluded')")
        self.write("tables/orders.sql", "CREATE TABLE orders(id INTEGER PRIMARY KEY);")
        survey = self.build("auto", self.root, "--exclude", "generated", "--hide-self", folder="mixed")
        graph = json.loads(survey["graph.json"])
        view = json.loads(survey["view.json"])
        self.assertEqual({n["id"] for n in graph["nodes"]}, {"main.py", "service.py", "src/start.md", "src/other.md"})
        self.assertEqual(len(graph["edges"]), 3)
        self.assertEqual([(graph["edges"][i]["from"], graph["edges"][i]["to"]) for i in view["edges"]],
                         [("src/start.md", "main.py"), ("main.py", "service.py")])
        self.assertTrue(any("SQL files omitted" in note for note in graph["warnings"]))
        self.assertTrue(any("missing" in note for note in graph["warnings"]))
        erd = self.build(None, self.root, "--layout", "erd", folder="schema")
        self.assertEqual(json.loads(erd["graph.json"])["nodes"][0]["source"], "tables/orders.sql:1")
        self.assertEqual(json.loads(erd["view.json"])["layout"], "erd")

    def test_unique_sql_and_ambiguity(self):
        self.write("db/A.SQL", "CREATE TABLE one (id INTEGER);")
        bundle = self.build(None, self.root, folder=".first")
        self.assertEqual(json.loads(bundle["view.json"])["layout"], "erd")
        self.write("db/migration.sql", "CREATE TABLE two (id INTEGER);")
        self.assertIn("Multiple SQL", self.build(None, self.root, ok=False))
        scoped = self.build("erd", self.root, "--exclude", "db/A.SQL", folder=".third")
        self.assertEqual(set(json.loads(scoped["graph.json"])["inputs"]), {"db/migration.sql"})

    def test_auto_explicit_and_incompatible(self):
        for name, layout in [("orders.sql", "erd"), ("decision.json", "flowchart"),
                             ("retry.json", "sequence"), ("learning.json", "links")]:
            with self.subTest(name=name):
                source = EXAMPLES / name
                auto = self.build(None, source, folder=name + ".auto")
                forced = self.build("auto", source, "--layout", layout, folder=name + ".forced")
                view = json.loads(auto["view.json"])
                self.assertEqual(view["layout"], layout)
                self.assertNotEqual(view["reason"], json.loads(forced["view.json"])["reason"])
                self.assertEqual(auto["figure.svg"], forced["figure.svg"])
                self.assertEqual(auto["graph.json"], forced["graph.json"])
                ElementTree.fromstring(auto["figure.svg"])
                script = auto["index.html"].split('<script type="module">', 1)[1].split("</script>", 1)[0]
                subprocess.run(["node", "--check", "--input-type=module"], input=script, text=True, check=True)
        self.assertIn("Cannot draw erd", self.build(None, EXAMPLES / "learning.json", "--layout", "erd", ok=False))
        self.assertIn("Flowchart steps", self.build(None, EXAMPLES / "learning.json", "--layout", "flowchart", ok=False))
        self.assertIn("Timeline needs", self.build(None, EXAMPLES / "learning.json", "--layout", "timeline", ok=False))
        self.assertIn("intact", self.build(None, EXAMPLES / "decision.json", "--limit", "5", ok=False))
        self.assertFalse((self.root / "out").exists())

    def test_no_silent_graphify_arc_assumption(self):
        raw = {"nodes": [{"id": "a"}, {"id": "b"}],
               "links": [{"source": "b", "target": "a", "confidence": "EXTRACTED", "relation": "reads"}]}
        source = self.write("generic.json", json.dumps(raw))
        self.assertIn("Unrecognized JSON", self.build(None, source, ok=False))
        raw["links"][0].update(_src="a", _tgt="b")
        bundle = self.build(None, self.write("typed.json", json.dumps(raw)))
        edge = json.loads(bundle["graph.json"])["edges"][0]
        self.assertEqual((edge["from"], edge["to"]), ("a", "b"))

    def test_declared_branches_and_terminal_guards(self):
        raw = json.loads((EXAMPLES / "decision.json").read_text(encoding="utf-8"))
        saved = raw["edges"].pop()
        with self.assertRaisesRegex(ValueError, "distinct branch"):
            validate(raw)
        raw["edges"].append({**saved, "label": raw["edges"][-1]["label"]})
        with self.assertRaisesRegex(ValueError, "distinct branch"):
            validate(raw)
        raw["edges"][-1] = saved
        raw["edges"].append({**saved, "from": "new"})
        with self.assertRaisesRegex(ValueError, "cannot have outgoing"):
            validate(raw)

    def test_timestamp_contract_and_case_selection(self):
        episode = {"episode_key": "s", "session_id": 1, "observed_start_at": "2026-01-02T10:15:00.360005+09:00"}
        data = {"projection_version": "localbrain.workflow-focus.v1", "status": "ready",
                "episodes": [{"episode": episode, "evidence_groups": []}], "relations": []}
        fixture = {"cases": [{"name": "demo", "expected": data, "setup_sql": "INVALID"}], "source": "example"}
        source = self.write("focus.json", json.dumps(fixture))
        self.assertIn("--case", self.build(None, source, ok=False))
        timeline = self.build(None, source, "--case", "demo", "--layout", "timeline")
        graph = json.loads(timeline["graph.json"])
        stamp = episode["observed_start_at"]
        self.assertEqual(graph["nodes"][0]["at"], stamp)
        for file in ["wiki.txt", "figure.md", "mermaid.md"]:
            self.assertIn(stamp, timeline[file])
        for bad in ["2026-04-31T01:00:00Z", "2026-01-01", "2026-03-01T00:00:00", "2026-03-01T00:00:00+10:60"]:
            graph["nodes"][0]["at"] = bad
            with self.subTest(value=bad), self.assertRaises(ValueError):
                validate(graph)
