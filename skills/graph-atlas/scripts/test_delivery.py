"""Exercise the handoff between review, direct drawing and offline delivery."""
import base64
import csv
import io
import json
import re
import subprocess
import xml.etree.ElementTree as element_tree
import zipfile
from collections import Counter
from unittest import TestCase
from unittest.mock import patch

from atlas import MAP_LAYOUTS, VIEWS
from records import FORMATS
from test_atlas import EXAMPLES, Sandbox


class DiagramCatalog(TestCase):
    def setUp(self):
        self.page = (EXAMPLES.parent / "catalog.html").read_text(encoding="utf-8")
        data = re.search(r'<script id="records"[^>]*>(.*?)</script>', self.page, re.DOTALL)
        self.assertIsNotNone(data)
        self.examples = json.loads(data[1])

    def test_storefront_prompt_counts_imports_and_distinguishes_services_from_modules(self):
        example = next(e for e in self.examples if e["id"] == "constellation")
        graph = json.loads(example["source"])
        kinds = Counter(n["kind"] for n in graph["nodes"])
        imports = sum(e["label"] == "imports" for e in graph["edges"])
        for count, unit in [(imports, "imports"), (kinds["service"], "services"), (kinds["module"], "modules")]:
            self.assertRegex(example["how"], rf"\b{count} {unit}\b")

    def test_source_tables_match_the_downloadable_csv(self):
        for example in self.examples:
            if not example["file"].endswith(".csv"):
                continue
            with self.subTest(layout=example["id"]):
                rows = list(csv.reader(io.StringIO(example["source"])))[1:]
                if example["id"] == "line":
                    # The minute is already a column, so the table omits its repeated label.
                    rows = [row[1:] for row in rows]
                self.assertEqual(example["table"][1:], rows)

    def test_refund_scope_survives_download_and_redraw(self):
        example = next(e for e in self.examples if e["id"] == "flowchart")
        model = json.loads(example["source"])
        start = next(n["label"] for n in model["nodes"] if n["kind"] == "start")
        self.assertIn("standard item", start.lower())
        self.assertIn(example["fact"], model["summary"])
        self.assertIn(example["limit"], model["summary"])
        for theme, uri in example["figures"].items():
            with self.subTest(theme=theme):
                svg = element_tree.fromstring(base64.b64decode(uri.split(",", 1)[1]))
                self.assertIn(start, [el.text for el in svg.findall(".//{*}text")])

    def test_every_layout_has_sample_data_and_four_embedded_figures(self):
        examples = self.examples
        layouts = (set(VIEWS) - {"map"}) | set(MAP_LAYOUTS) | set(FORMATS)
        self.assertCountEqual([example["id"] for example in examples], layouts)
        # The index opens its corresponding detail record by position.
        cards = re.findall(r'<article class="entry" id="([^"]+)" data-category="([^"]+)">', self.page)
        self.assertEqual(cards, [(example["id"], example["cat"]) for example in examples])
        for example in examples:
            with self.subTest(layout=example["id"]):
                self.assertTrue(example["file"] and example["source"].strip())
                self.assertEqual(set(example["figures"]), {"paper", "night", "mono", "charcoal"})
                for theme, uri in example["figures"].items():
                    prefix, payload = uri.split(",", 1)
                    self.assertEqual(prefix, "data:image/svg+xml;base64")
                    svg = element_tree.fromstring(base64.b64decode(payload, validate=True))
                    self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
                    self.assertEqual(svg.get("data-theme"), theme)
                    self.assertEqual(float(svg.get("width")), example["width"])
                    self.assertEqual(float(svg.get("height")), example["height"])
                    self.assertEqual(svg.findtext("{*}title"), example["title"])
                    description = svg.findtext("{*}desc")
                    self.assertIn(example["fact"], description)
                    self.assertIn(example["limit"], description)
                    if example["id"] == "erd":
                        labels = [el.text for el in svg.findall(".//{*}text")]
                        for key in re.findall(r"UNIQUE\([^)]+\)", example["source"]):
                            self.assertIn(key, labels)


class Review(Sandbox):
    def test_missing_runtime_identifies_the_requested_action(self):
        source = EXAMPLES / "learning.json"
        with patch.dict("os.environ", PATH=str(self.root)):
            for flags, action in [(("--review-only",), "preview the layout"), ((), "draw the figure")]:
                with self.subTest(action=action):
                    error = self.build(None, source, *flags, ok=False)
                    self.assertIn("Node.js", error)
                    self.assertIn(action, error)
                    self.assertFalse((self.root / "out").exists())

    def test_unknown_focus_can_be_resolved_before_the_first_draw(self):
        source = EXAMPLES / "learning.json"
        error = self.build(None, source, "--focus", "unknown", "--review-only", ok=False).splitlines()[-1]
        for hint in ("No such node ID", "--analysis-only", "analysis.json", "objects[].id"):
            self.assertIn(hint, error)
        self.assertFalse((self.root / "out").exists())
        files = self.build(None, source, "--analysis-only")
        focus = json.loads(files["analysis.json"])["objects"][1]["id"]
        report = self.review(source, "--focus", focus)
        self.assertEqual(report["coverage"]["objects"], 2)

    def test_recover_table_ids_in_a_mixed_directory(self):
        source = self.write("data/notes.md", "# Orders").parent
        self.write("data/store.sql", "CREATE TABLE orders(id INTEGER PRIMARY KEY);")
        layout = ("--layout", "erd")
        error = self.build(None, source, *layout, "--focus", "order", ok=False).splitlines()[-1]
        self.assertIn("--layout erd", error)
        files = self.build(None, source, *layout, "--analysis-only")
        objects = json.loads(files["analysis.json"])["objects"]
        self.assertEqual([item["id"] for item in objects], ["orders"])
        report = self.review(source, *layout, "--focus", objects[0]["id"])
        self.assertEqual(report["layout"], "erd")

    def test_fixed_scenarios_do_not_suggest_another_focus_id(self):
        for example in ("decision.json", "retry.json", "records/gantt.csv"):
            with self.subTest(example=example):
                error = self.build(None, EXAMPLES / example, "--focus", "typo", ok=False)
                self.assertIn("intact", error)
                self.assertNotIn("objects[].id", error)

    def test_change_neighborhood_uses_a_saved_map(self):
        demo = EXAMPLES / "analysis"
        args = ("changes", demo / "after", "--before", demo / "before")
        error = self.build(*args, "--focus", "lookup", ok=False).splitlines()[-1]
        self.assertIn("--layout links", error)
        default = self.build(*args, "--analysis-only", folder="delta")
        self.assertEqual(json.loads(default["graph.json"])["view"], "records")
        files = self.build(*args, "--analysis-only", "--layout", "links")
        self.assertEqual(json.loads(files["graph.json"])["view"], "map")
        target = "orders.py::lookup"
        self.assertIn(target, {item["id"] for item in json.loads(files["analysis.json"])["objects"]})
        report = self.review(self.root / "out/graph.json", "--focus", target)
        self.assertGreater(report["coverage"]["links"], 0)

    def review(self, source, *flags, folder="review"):
        files = self.build(None, source, *flags, "--review-only", folder=folder)
        self.assertEqual(files.keys(), {"review.json"})
        report = json.loads(files["review.json"])
        self.assertEqual(report["alternatives"], [choice["layout"] for choice in report["choices"]])
        self.assertTrue(report["reading"] and report["question"])
        return report

    def test_large_network_cap_and_actual_alternative_sizes(self):
        source = EXAMPLES / "learning.json"
        first = self.review(source, "--layout", "constellation", "--limit", "120",
                            "--preset", "trace", "--resolution", "1.4")
        self.assertEqual(first["mode"], "explicit")
        self.assertEqual({x["layout"] for x in first["unavailable"]}, {"timeline"})
        self.assertCountEqual(first["alternatives"], ["matrix", "links", "clusters", "radial"])
        for row in first["choices"]:
            key = row["layout"]
            cap = row.get("limit", 120)
            self.assertEqual(cap, 40 if key in ("matrix", "links") else 120)
            self.assertEqual(row.get("omitFlags", []), ["--preset", "--resolution"] if cap == 40 else [])
            actual = self.build(None, source, "--layout", key, "--limit", str(cap), folder=key)
            view = json.loads(actual["view.json"])
            for count in ("objects", "links"):
                shown = len(view["nodes" if count == "objects" else "edges"])
                self.assertEqual(row["coverage"][count], shown)
                self.assertEqual(row["changes"][count],
                                 {"added": 0, "removed": first["coverage"][count] - shown})
        self.assertIn("up to 40", self.build(None, source, "--layout", "links", "--limit", "120", ok=False))

    def test_equal_totals_can_replace_objects_and_repeated_evidence(self):
        source = json.loads((EXAMPLES / "learning.json").read_text())
        for i, node in enumerate(source["nodes"]):
            node["at"] = f"2026-02-0{6-i}T01:00:00Z"
        source["edges"] += [dict(source["edges"][-1]), dict(source["edges"][0])]
        report = self.review(self.write("events.json", json.dumps(source)),
                             "--layout", "constellation", "--limit", "3")
        row = next(r for r in report["choices"] if r["layout"] == "timeline")
        self.assertEqual(row["coverage"]["objects"], 3)
        self.assertTrue(row["coverage"]["clipped"])
        self.assertEqual(row["changes"]["objects"], {"added": 3, "removed": 3})
        self.assertEqual(row["changes"]["links"], {"added": 2, "removed": 3})

    def test_timestamps_and_directed_edges_are_scope_local(self):
        source = json.loads((EXAMPLES / "learning.json").read_text())
        source["nodes"][0]["at"] = "2026-01-30T14:26:19Z"
        source["edges"][0]["directed"] = False
        path = self.write("mixed.json", json.dumps(source))
        report = self.review(path)
        self.assertEqual(report["mode"], "auto")
        self.assertNotIn("matrix", report["alternatives"])
        self.assertIn("directed", next(c["reason"] for c in report["unavailable"] if c["layout"] == "matrix"))
        timeline = next(c for c in report["choices"] if c["layout"] == "timeline")
        self.assertIn("1/6", timeline["check"])
        self.assertIn("cannot establish", timeline["check"])
        drawn = self.build(None, path, "--layout", "timeline", folder="timeline")
        for name in ("figure.md", "figure.svg", "mermaid.md", "wiki.txt"):
            self.assertIn("cannot establish", drawn[name])
        subset = self.review(path, "--focus", "s2", folder="subset")
        self.assertIn("matrix", subset["alternatives"])
        self.assertNotIn("timeline", subset["alternatives"])
        self.assertIn("No recorded times", next(c["reason"] for c in subset["unavailable"] if c["layout"] == "timeline"))

    def test_legacy_axis_meaning_survives_drawing_the_other_layout(self):
        source = self.write("counts.csv", "label,group,value\nJan,East,10\nJan,West,20\nFeb,East,30\n")
        for start, target, group, value in (("auto", "bar", "Region", "Value"),
                                             ("bar", "heatmap", "Group", "Region")):
            report = self.review(source, "--layout", start, "--y-label", "Region", folder="from-" + start)
            choice = next(item for item in report["choices"] if item["layout"] == target)
            flags = choice["labelFlags"]
            self.assertEqual(flags, {"--group-label": group, "--value-label": value})
            options = [part for pair in flags.items() for part in pair]
            drawn = self.build(None, source, "--y-label", "Region", "--layout", target, *options, folder=target)
            model = json.loads(drawn["graph.json"])
            self.assertEqual((model["groupLabel"], model["valueLabel"]), (group, value))
            self.assertIn(f"{group} East", drawn["wiki.txt"])
            self.assertIn(f"{value} 10", drawn["wiki.txt"])
            self.assertIn(f">{group}</text>", drawn["figure.svg"])
            self.assertIn(f">{value}</text>", drawn["figure.svg"])
            if target == "bar":
                for category in ["East · Jan", "West · Jan"]:
                    self.assertIn(">" + category + "</text>", drawn["figure.svg"])
        direct = self.build(None, source, "--group-label", "Region", "--value-label", "Tickets")
        model = self.write("roles.json", direct["graph.json"])
        again = self.build("model", model, "--layout", "bar", folder="from-model")
        self.assertIn("Region West", again["wiki.txt"])
        self.assertIn("Tickets 20", again["wiki.txt"])

    def test_record_assumptions_and_explicit_formats(self):
        source = EXAMPLES / "records/bar.csv"
        report = self.review(source)
        self.assertEqual(report["layout"], "bar")
        checks = {row["layout"]: row["check"] for row in report["choices"]}
        self.assertIn("row order", checks["line"])
        self.assertIn("previous total", checks["waterfall"])
        self.assertIn("overlap", checks["treemap"])
        self.assertIn("scale", checks["radar"])
        for layout, check in checks.items():
            drawn = self.build(None, source, "--layout", layout, folder="chosen-" + layout)
            for name in ("figure.md", "figure.svg", "wiki.txt"):
                self.assertIn(check, drawn[name], (layout, name))
        explicit = self.review(source, "--layout", "waterfall", "--lang", "ko", folder="explicit")
        self.assertEqual(explicit["layout"], "waterfall")
        self.assertNotEqual(explicit["check"], checks["waterfall"])
        self.assertRegex(explicit["check"], r"[\uac00-\ud7a3]")
        for name in ("orders.sql", "decision.json", "retry.json"):
            report = self.review(EXAMPLES / name, folder=name)
            self.assertEqual(report["alternatives"], [])
            self.assertEqual(report["unavailable"], [])


class DocumentArchive(Sandbox):
    def test_saved_depth_setting_reaches_the_opening_constellation(self):
        source = EXAMPLES / "learning.json"
        def figure(depth):
            config = self.write(f"{depth}.json", json.dumps({"tuning": {"atmosphere": depth}}))
            result = self.build(None, source, "--layout", "constellation", "--theme", "night",
                                "--settings", config, folder=f"depth-{depth}")
            return result["figure.svg"]

        flat, deep = figure(0), figure(100)
        self.assertNotEqual(flat, deep)
        self.assertEqual(re.sub(r' opacity="[^"]+"', "", flat), re.sub(r' opacity="[^"]+"', "", deep))

    def test_independent_zip_reader_and_fixed_file_allowlist(self):
        script = """
import { figureArchive } from "./assets/archive.mjs";
const text = { "figure.md": "![sample](./figure.svg)", "wiki.txt": "Caf\u00e9 \u2192 \ud56d\ubaa9",
  "graph.json": "private", "index.html": "private", "../outside": "private" };
if (process.argv[1] === "map") Object.assign(text, { "mermaid.md": "block", "figure.mmd": "source" });
const png = process.argv[2] === "png" ? Uint8Array.of(137, 80, 78, 71, 0, 255) : null;
const bundle = figureArchive("<svg/>", text, png);
process.stdout.write(new Uint8Array(await bundle.arrayBuffer()));
"""
        for kind in ("map", "records"):
            for mode in ("png", "fallback"):
                result = subprocess.run(["node", "--input-type=module", "-e", script, kind, mode],
                                        cwd=EXAMPLES.parents[1], capture_output=True, check=True)
                with zipfile.ZipFile(io.BytesIO(result.stdout)) as archive:
                    expected = ["figure.md", "figure.svg", "wiki.txt"]
                    if kind == "map":
                        expected.extend(["mermaid.md", "figure.mmd"])
                    if mode == "png":
                        expected.append("figure.png")
                        self.assertEqual(archive.read("figure.png"), bytes([137, 80, 78, 71, 0, 255]))
                    self.assertCountEqual(archive.namelist(), expected)
                    self.assertIsNone(archive.testzip())
                    self.assertIn(b"./figure.svg", archive.read("figure.md"))
                    self.assertEqual(archive.read("wiki.txt").decode("utf-8"), "Caf\u00e9 \u2192 \ud56d\ubaa9")
                    self.assertNotIn(b"private", result.stdout)
