"""End-to-end checks on supplied records with no project discovery."""
import copy
import json
import re
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET

import records
from atlas import validate
from collect import Corpus, link
from test_atlas import EXAMPLES, Sandbox


SAMPLES = {p.stem: p for p in (EXAMPLES / "records").iterdir() if p.suffix in {".csv", ".json"}}


def sample(key):
    path = SAMPLES[key]
    if path.suffix == ".csv":
        return records.table(Corpus(path), None)
    return json.loads(path.read_text(encoding="utf-8"))


class RecordContracts(Sandbox):
    def test_portable_sources_and_independent_layout_choice(self):
        self.assertEqual(records.FORMATS.keys(), SAMPLES.keys())
        for key in records.FORMATS:
            with self.subTest(key=key):
                graph = sample(key)
                ids = validate(graph)
                before = copy.deepcopy(graph)
                available = records.choices(graph, key)
                self.assertIn(key, available)
                self.assertEqual(graph, before)
                if key not in {"line", "radar", "waterfall", "treemap"}:
                    self.assertEqual(next(iter(available)), key)
                for edge in graph["edges"]:
                    self.assertIn(edge["from"], ids)
                    self.assertIn(edge["to"], ids)
                self.assertNotIn("theme", graph)

    def test_each_layout_rejects_missing_or_conflicting_facts(self):
        remove = {"gantt": "start", "wardley": "visibility", "kanban": "state", "schedule": "duration",
                  "blueprint-service":"front","journey":"action","deployment":"host","delta":"change",
                  "swimlane":"group","boxplot":"samples","scatter":"x","heatmap":"group","fishbone":"group"}
        for key in records.FORMATS:
            with self.subTest(key=key):
                g = sample(key)
                first = g["nodes"][0]
                if key in remove:
                    del first["data"][remove[key]]
                elif key == "git":
                    g["nodes"].reverse()
                elif key == "sankey":
                    g["edges"][0]["value"] += 3
                elif key == "uml":
                    g["edges"][0]["label"] = "untyped"
                elif key == "state":
                    g["edges"].append(link("closed", "open", "back", "test"))
                elif key == "dataflow":
                    g["edges"].append(link("client", "orders", "bypass", "test"))
                elif key == "org":
                    g["edges"].append(link("tech", "service", "second manager", "test"))
                elif key == "traceability":
                    g["edges"].append(link("undo", "retry", "backwards", "test"))
                elif key == "treemap":
                    first["data"]["value"] = 0
                elif key == "radar":
                    first["data"]["value"] = 110
                elif key == "line":
                    first["data"]["x"] = g["nodes"][1]["data"]["x"]
                elif key == "waterfall":
                    first["data"]["value"] = 2**53-1
                elif key == "bar":
                    del first["data"]["value"]
                else:
                    self.fail(key)
                with self.assertRaises(ValueError):
                    validate(g)
                    records.choices(g, key)

    def test_partial_coordinates_allow_an_explicit_bar_but_no_guessed_or_paired_view(self):
        mixed = self.write("mixed.csv", "label,x,value\nA,120,4\nB,,7\n")
        for layout, message in (("auto", "Incomplete x"), ("scatter", "data.x"), ("line", "data.x")):
            with self.subTest(layout=layout):
                self.assertIn(message, self.build("csv", mixed, "--layout", layout, ok=False))
                self.assertFalse((self.root / "out").exists())
        preview = self.build("csv", mixed, "--layout", "bar", "--review-only", folder="preview")
        review = json.loads(preview["review.json"])
        self.assertEqual(review["layout"], "bar")
        self.assertEqual(review["alternatives"], [])
        out = self.build("csv", mixed, "--layout", "bar")
        self.assertEqual(json.loads(out["view.json"])["layout"], "bar")
        rows = json.loads(out["graph.json"])["nodes"]
        self.assertEqual([row["data"] for row in rows], [{"x": 120, "value": 4}, {"value": 7}])

    def test_incompatible_layout_and_malformed_records_never_emit_partial_files(self):
        with self.assertRaisesRegex(ValueError, "two distinct"):
            lane = sample("swimlane")
            lane["edges"] = [e for e in lane["edges"] if e["label"] != "no"]
            records.choices(lane, "swimlane")
        valid = self.write("amounts.csv", "label,value\na,3\nb,-1\n")
        self.assertIn("data.x", self.build("csv", valid, "--layout", "scatter", ok=False))
        for bad in ("nan", "NaN", "1e999", "0x3", "1_0", "+inf", str(2**53), ""):
            path = self.write("bad.csv", "label,value\na,4\nb," + bad)
            self.build("csv", path, "--layout", "bar", ok=False)
        self.assertFalse((self.root / "out").exists())
        for header in ("label,label", "label,unknown", "label,", "label,status", "from,value"):
            with self.assertRaises(ValueError):
                records.table(Corpus(self.write("bad.csv", header + "\nA,3")), None)
        for key, value in [("n",1), ("x",True), ("value",float("inf")), ("methods",[0]),
                           ("duration","1"), ("samples",[]), ("stage",4.2), ("visibility",101),
                           ("start","2026-02-29"), ("change","pending")]:
            graph = sample("bar")
            graph["nodes"][0]["data"][key] = value
            with self.assertRaises(ValueError, msg=key):
                validate(graph)

    def test_csv_ids_are_required_exactly_when_selected(self):
        csv = self.write("ids.csv", "id,label,value\nA,Open,2\n,Closed,0\n")
        fields = ["label=label", "value=value"]
        for mapping in (None, ["id=id", *fields]):
            with self.subTest(mapping=mapping), self.assertRaisesRegex(ValueError, "Missing id at ids.csv:3"):
                records.table(Corpus(csv), mapping)
        graph = records.table(Corpus(csv), fields)
        self.assertEqual([node["id"] for node in graph["nodes"]], ["2", "3"])

    def test_mapped_csv_allows_only_requested_columns_and_uses_physical_lines(self):
        csv = self.write("series.csv",'Phase,Delay,Internal\n"Buy, pay",2.5,"unused\nprivate"\nReview,4,skip\n')
        out = self.build(None, csv, "--column", "label=Phase", "--column", "value=Delay",
                         "--unit","days", "--theme","night", "--layout","bar")
        self.assertNotIn("unused", out["graph.json"])
        self.assertNotIn("private", out["graph.json"])
        graph = json.loads(out["graph.json"])
        self.assertEqual(graph["nodes"][0]["label"], "Buy, pay")
        self.assertEqual([node["id"] for node in graph["nodes"]], ["2", "4"])
        self.assertEqual(graph["nodes"][1]["source"], "series.csv:4")
        self.assertEqual(json.loads(out["view.json"])["figureTheme"], "night")
        self.assertIn("2.5 days", out["figure.md"])
        self.assertIn("2.5 days", out["wiki.txt"])
        self.assertFalse(any(name.endswith(".mmd") for name in out))
        self.assertNotIn("analysis.json", out)
        replay = self.build("model", self.root / "out/graph.json", "--layout","bar", "--theme","night", folder="second")
        self.assertEqual(out, replay)

    def test_heatmap_has_two_dimensions_and_an_independent_quantity(self):
        out = self.build("csv", SAMPLES["heatmap"], "--x-label", "Day", "--y-label", "Step",
                         "--value-label", "Failures", "--unit", "events")
        self.assertEqual(json.loads(out["graph.json"])["valueLabel"], "Failures")
        self.assertIn(">Step</text>", out["figure.svg"])
        self.assertIn(">Failures · events</text>", out["figure.svg"])
        for name in ("figure.md", "wiki.txt"):
            self.assertIn("Step Browse", out[name])
            self.assertIn("Failures 9 events", out[name])
            self.assertNotIn("Step 9 events", out[name])
        replay = self.build("model", self.root / "out/graph.json", folder="second")
        self.assertEqual(out["figure.svg"], replay["figure.svg"])

    def test_review_and_analysis_stop_at_the_requested_boundary(self):
        review = self.build("csv", SAMPLES["scatter"], "--review-only")
        self.assertEqual(review.keys(), {"review.json"})
        report = json.loads(review["review.json"])
        self.assertEqual(report["layout"], "scatter")
        self.assertIn("Two numeric coordinates", report["reason"])
        self.assertNotIn("line", report["alternatives"])
        rows = self.write("large.csv", "label,value\n" + "".join(f"item{i},{i}\n" for i in range(500)))
        out = self.build("csv", rows, "--analysis-only", folder="all")
        self.assertEqual(out.keys(), {"graph.json","analysis.json"})
        facts = json.loads(out["analysis.json"])["summary"]
        self.assertEqual(facts["values"]["mean"], 249.5)
        self.assertIn("Split", self.build("csv", rows, "--layout","bar", folder="large", ok=False))
        self.assertIn("display", self.build("csv", rows, "--analysis-only", "--theme","mono", folder="opts", ok=False))

    def test_named_projection_and_review_of_classic_alternatives(self):
        series = self.build(None, SAMPLES["line"], "--layout", "bar")
        self.assertEqual(json.loads(series["view.json"])["layout"], "bar")
        data = self.build(None, SAMPLES["line"], "--analysis-only", folder="facts")
        self.assertEqual(json.loads(data["analysis.json"])["mode"], "csv")
        self.assertNotIn("analysis.json", series)
        with self.assertRaisesRegex(ValueError, "anchor"):
            validate(dict(sample("bar"), anchor="2"))
        review = self.build(None, EXAMPLES / "learning.json", "--review-only",
                            "--focus", "s1", "--shared-with", "s2", folder="review")
        self.assertEqual(review.keys(), {"review.json"})
        report = json.loads(review["review.json"])
        self.assertEqual(report["layout"], "links")
        self.assertCountEqual(report["alternatives"], ["matrix", "clusters", "constellation"])
        docs = self.write("notes/a.md", "The OrderGate needs a lock.").parent
        self.write("notes/b.md", "Watch OrderGate.")
        preview = self.build("concepts", docs, "--review-only", folder="topics")
        self.assertNotIn("analysis.json", preview["review.json"])
        self.assertIn("--analysis-only", preview["review.json"])

    def test_weight_is_conserved_and_time_slots_are_inclusive(self):
        out = self.build("csv", SAMPLES["sankey"], "--analysis-only")
        data = json.loads(out["analysis.json"])["summary"]["flow"]
        self.assertEqual((data["source_total"], data["sink_total"]), (120, 120))
        flow = self.write("flow.csv", "from,to,value\nA,M,0.1\nB,M,0.2\nM,C,0.3\n")
        measured = self.build("csv", flow, "--analysis-only", folder="decimal")
        self.assertEqual(json.loads(measured["analysis.json"])["summary"]["flow"]["incoming"]["M"], 0.3)
        observations = self.write("box.csv", "label,samples\nA,1|4|6|8")
        out = self.build("csv", observations, "--analysis-only", folder="samples")
        stats = json.loads(out["analysis.json"])["summary"]["samples"]["2"]
        self.assertEqual([stats[k] for k in ("minimum","q1","median","q3","maximum")], [1,3.25,5,6.5,8])
        for name in ("sankey","schedule","org","wardley"):
            graph = sample(name)
            edge = graph["edges"][0]
            graph["edges"].append({**edge, "from":edge["to"], "to":edge["from"]})
            with self.assertRaisesRegex(ValueError,"acyclic"):
                records.choices(graph, name)
        g = sample("gantt")
        g["nodes"][1]["data"]["start"] = g["nodes"][0]["data"]["end"]
        with self.assertRaisesRegex(ValueError,"inclusive"):
            records.choices(g, "gantt")

    def test_all_templates_build_parse_and_preserve_evidence(self):
        for i, (key, source) in enumerate(sorted(SAMPLES.items())):
            with self.subTest(layout=key):
                out = self.build(None, source, "--layout", key, "--lang", "ko" if i % 2 else "en", folder=key)
                self.assertEqual(set(out), {"index.html","graph.json","view.json","figure.svg","figure.md","wiki.txt"})
                graph, view = json.loads(out["graph.json"]), json.loads(out["view.json"])
                self.assertEqual(view["layout"], key)
                self.assertEqual(view["nodes"], [n["id"] for n in graph["nodes"]])
                self.assertEqual(view["edges"], list(range(len(graph["edges"]))))
                svg = ET.fromstring(out["figure.svg"])
                self.assertNotRegex(out["figure.svg"], r"NaN|Infinity|undefined|(?:width|height)=\"-")
                self.assertEqual({int(x.get("data-node")) for x in svg.iter() if "data-node" in x.attrib},
                                 set(range(1,len(graph["nodes"])+1)))
                self.assertEqual({int(i) for x in svg.iter() if "data-edge" in x.attrib for i in x.get("data-edge").split(",")},
                                 set(view["edges"]))
                for n in graph["nodes"]:
                    self.assertIn(n["source"], out["wiki.txt"])
                inline, = re.findall(r'<script type="module">([\s\S]+?)</script>',out["index.html"])
                js = subprocess.run(["node","--input-type=module","--check"],input=inline,capture_output=True,text=True)
                self.assertEqual(js.returncode,0,js.stderr[:240])
                self.assertNotRegex(inline, r"(?m)^import ")
                if graph["lang"] == "en":
                    self.assertNotRegex(out["index.html"], "[\uac00-\ud7a3]")

    @unittest.skipUnless(shutil.which("git"), "Git is optional")
    def test_git_is_read_only_and_window_cuts_are_counted(self):
        repo = self.root / "work"
        repo.mkdir()
        def git(*args):
            return subprocess.run(["git", "-c", "user.name=Tester", "-c", "user.email=test@example.org",
                                   "-c", "commit.gpgSign=false", "-c","core.hooksPath=/dev/null", *args],
                                  cwd=repo, capture_output=True, check=True, text=True).stdout.strip()
        git("init", "-q")
        for i in range(3):
            git("commit", "--allow-empty", "-qm", f"Test {i}")
        ref = git("rev-parse","HEAD")
        bundle = self.build("git", repo, "--commits","2")
        graph = json.loads(bundle["graph.json"])
        self.assertEqual(len(graph["warnings"]), 2)
        self.assertEqual(graph["edges"][0]["to"],ref)
        self.assertEqual(git("rev-parse","HEAD"),ref)
        self.assertEqual(git("status","--porcelain"),"")
        self.assertIn("1 to 100", self.build("git", repo,"--commits","0",ok=False,folder="zero"))


if __name__ == "__main__":
    unittest.main()
