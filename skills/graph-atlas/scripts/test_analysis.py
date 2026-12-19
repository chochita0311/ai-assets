"""Exercise offline analysis paths with synthetic, independently checkable evidence."""

import json
import unittest
from unittest.mock import patch

from analysis import affected, metrics
from changes import line_edits
from concepts import candidates
from test_atlas import Sandbox


class Analysis(Sandbox):
    def analyze(self, mode, source, *flags, folder="out"):
        bundle = self.build(mode, source, "--analysis-only", *flags, folder=folder)
        self.assertLessEqual(bundle.keys(), {"graph.json", "analysis.json"})
        return json.loads(bundle["analysis.json"]), json.loads(bundle.get("graph.json", "null"))

    def test_source_key_collision_preserves_auxiliary_evidence(self):
        from check_pairs import blank

        self.write("docs/a.md", "LatchAlpha")
        self.write("docs/b.md", "ValveBeta")
        sheet = self.write("docs/aliases/terms.md", '{"route":["LatchAlpha","ValveBeta"]}')
        source = self.root / "docs"
        clean, _ = self.analyze("concepts", source)
        self.assertEqual(len(blank(clean)["files"]), 3)
        for i, glossary in enumerate([sheet, self.write("other/terms.md", '{"route":["LatchAlpha"]}')]):
            report, graph = self.analyze("concepts", source, "--aliases", glossary, folder=f"assisted-{i}")
            inputs = report["inputs"]
            self.assertEqual(inputs, graph["inputs"])
            self.assertEqual(len(inputs), 4)
            name = "aliases/terms.md"
            self.assertEqual(inputs[name], clean["inputs"][name])
            self.assertEqual(inputs[name] == inputs[".auxiliary/" + name], i == 0)
            with self.assertRaisesRegex(ValueError, "automatic"):
                blank(report)

    def test_analysis_only_without_a_renderer_creates_a_reusable_model(self):
        self.write("docs/a.md", "Read [the rule](rule.md).")
        self.write("docs/rule.md", "# Rule")
        with patch.dict("os.environ", PATH=str(self.root)):
            report, graph = self.analyze("concepts", self.root / "docs")
        self.assertEqual(report["document_links"]["occurrences"], 1)
        rendered = self.build("model", self.root / "out/graph.json", "--layout", "matrix", folder="view")
        self.assertEqual(json.loads(rendered["graph.json"]), graph)
        self.assertEqual(json.loads(rendered["view.json"])["layout"], "matrix")

    def test_bounded_review_and_no_fabricated_calls(self):
        self.write("code/core.py", "def charge(): pass\n")
        self.write("code/other.py", "def charge(): pass\n")
        self.write("code/http.py", "from core import charge as debit\n"
                   "def submit(): debit()\ndef post(ok):\n    if ok: submit()\n"
                   "def report(x): x.charge()\n")
        self.write("code/ignored.py", "should not be read")
        self.write("code/broken.py", "def oops(\n")
        self.write("code/other.txt", "ignored")
        self.write("code/vendor/pkg.py", "def report(): pass")
        source = self.root / "code"
        report, graph = self.analyze("calls", source, "--exclude", "ignored.py", "--impact", "core.py::charge")
        self.assertEqual([(x["id"], x["hops"]) for x in report["code"]["impact"]], [
            ("core.py::charge", 0), ("http.py::submit", 1), ("http.py::post", 2)])
        self.assertEqual([e["source"] for e in graph["edges"]], ["http.py:2", "http.py:4"])
        self.assertEqual({e["status"] for e in graph["edges"]}, {"inferred"})
        self.assertEqual(len(report["code"]["symbols"]), 5)
        coverage = report["coverage"]
        self.assertEqual([coverage[k] for k in ("read", "pruned_directories", "unsupported_files",
                                                "excluded_files", "failed_files", "unresolved")], [4,1,1,1,1,1])
        self.assertIn("exact definition", self.build("calls", source, "--impact", "charge", ok=False, folder="ambiguous"))

    def test_metrics_hold_occurrences_separate_from_neighbors_and_cycles(self):
        pairs = [("a", "b"), ("b", "a"), ("a", "b"), ("b", "c"), ("x", "x")]
        facts = metrics(pairs)
        self.assertEqual(facts["cycles"], [["a","b"], ["x"]])
        self.assertEqual((facts["occurrences"], facts["distinct"], facts["incoming"]["b"]), (5,4,1))
        edges = [dict(caller=a, callee=b, path="p", line=1) for a,b in pairs]
        self.assertEqual([a["id"] for a in affected(edges, ["c"])], ["c","b","a"])
        self.assertEqual(metrics([(str(i), str(i+1)) for i in range(4000)])["cycles"], [])

    def test_unreadable_file_is_not_a_zero_result(self):
        broken = self.write("bad.py", "x")
        broken.write_bytes(b"\xff")
        report, graph = self.analyze("calls", broken)
        self.assertEqual(report["coverage"]["failed_files"], 1)
        self.assertEqual(report["coverage"]["read"], 0)
        self.assertIsNone(graph)
        self.assertTrue(report["warnings"])

    def test_changed_body_and_deletion_use_distinct_reverse_graphs(self):
        self.write("old/pay.py", "def charge(): return 1\ndef submit(): return charge()\n"
                   "def post(): submit()\ndef report(): pass\n")
        self.write("new/pay.py", "# padding\ndef submit(): return 2\ndef post(): submit()\ndef report(): pass\n")
        old, new = self.root / "old", self.root / "new"
        report, graph = self.analyze("changes", new, "--before", old)
        diff = report["comparison"]
        self.assertEqual(diff["removed"], ["pay.py::charge"])
        self.assertEqual(diff["modified"], ["pay.py::submit"])
        self.assertEqual(diff["lost_calls"], [["pay.py::submit","pay.py::charge"]])
        self.assertEqual({r["id"] for r in diff["impact_before"]}, {"pay.py::charge", "pay.py::submit", "pay.py::post"})
        self.assertEqual({r["id"] for r in diff["impact_after"]}, {"pay.py::submit","pay.py::post"})
        self.assertEqual(set(graph["inputs"]), {"before/pay.py","after/pay.py"})
        self.assertEqual(len(graph["nodes"]), 3)
        drawn = self.build("changes", new, "--before", old, "--layout", "delta", folder="delta")
        self.assertIn("Before", drawn["figure.svg"])
        self.assertIn("After", drawn["figure.svg"])
        self.assertEqual(json.loads(drawn["view.json"])["layout"], "delta")

    def test_insertion_has_no_phantom_modification_or_visual(self):
        before = self.write("old/one.py", "def run(): pass\n")
        after = self.write("new/one.py", "\ndef run(): pass\n")
        report, graph = self.analyze("changes", after, "--before", before)
        self.assertIsNone(graph)
        self.assertEqual(report["comparison"]["modified"], [])
        self.assertEqual(report["comparison"]["files"][0]["ranges"], [{"before": None,"after":[1,1]}])
        self.assertEqual(line_edits({"one":["obsolete"]}, {})[0]["ranges"], [dict(before=[1,1], after=None)])

    def test_adding_a_lookup_keeps_the_unchanged_creation_path_in_context(self):
        from test_atlas import EXAMPLES
        demo = EXAMPLES / "analysis"
        bundle = self.build("changes", demo / "after", "--before", demo / "before")
        comparison = json.loads(bundle["analysis.json"])["comparison"]
        graph = json.loads(bundle["graph.json"])
        by_name = {n["label"]: n["data"]["change"] for n in graph["nodes"]}
        self.assertEqual(by_name, {"lookup":"added", "submit":"modified", "create":"unchanged", "checkout":"unchanged"})
        self.assertIn("Δ Modified", bundle["figure.svg"])
        self.assertIn(("orders.py::submit", "orders.py::create", "unchanged"),
                      [(e["from"], e["to"], e["change"]) for e in graph["edges"]])
        for side in ("impact_before", "impact_after"):
            self.assertNotIn("orders.py::create", [record["id"] for record in comparison[side]])

    def test_retargeting_keeps_both_edges_without_marking_targets_as_callers(self):
        for path, target in (("old", "a"), ("new", "b")):
            self.write(path + "/test.py", f"def a(): pass\ndef b(): pass\ndef caller(): {target}()")
        report, graph = self.analyze("changes", self.root/"new", "--before", self.root/"old")
        self.assertEqual(len(graph["nodes"]), 3)
        self.assertEqual({e["change"] for e in graph["edges"]}, {"removed", "added"})
        self.assertEqual([row["id"] for row in report["comparison"]["impact_before"]], ["test.py::caller"])
        lines = ["# repeat"] * 20000
        edit = line_edits({"f": lines + ["a"]}, {"f": lines + ["b"]})[0]
        self.assertEqual(edit["ranges"], [dict(before=[20001,20001], after=[20001,20001])])
        self.assertTrue(line_edits({"f": ["a"]+lines+["a"]}, {"f": ["b"]+lines+["b"]})[0]["coarse"])

    def test_omitted_file_interrupts_comparison_paths_on_both_sides(self):
        for folder, result in (("old",0),("new",1)):
            self.write(folder + "/target.py", f"def target(): return {result}")
            self.write(folder + "/proxy.py", "from target import target\ndef proxy(): target()" if not result else "def proxy(")
            self.write(folder + "/entry.py", "from proxy import proxy\ndef entry(): proxy()")
        report, graph = self.analyze("changes", self.root/"new", "--before", self.root/"old")
        self.assertEqual([s["id"] for s in report["comparison"]["impact_before"]], ["target.py::target"])
        self.assertEqual(len(graph["nodes"]), 1)

    def test_moved_identity_is_only_a_candidate_and_a_failed_parse_cannot_prove_deletion(self):
        a = self.write("old/a.py", "def run(): pass")
        b = self.write("new/b.py", "def run(): pass")
        self.write("old/broken.py", "def present(): pass")
        self.write("new/broken.py", "def absent(")
        report, graph = self.analyze("changes", b.parent, "--before", a.parent)
        self.assertEqual(report["comparison"]["possible_moves"], [
            dict(before="a.py::run", after="b.py::run",status="inferred")])
        self.assertEqual(report["comparison"]["omitted"], ["broken.py"])
        self.assertEqual(len(graph["nodes"]), 2)
        self.write("new/c.py", "def run(): pass")
        second, _ = self.analyze("changes", b.parent, "--before", a.parent, folder="again")
        self.assertEqual(second["comparison"]["possible_moves"], [])

    def test_show_candidates_keeps_single_acronym_overlaps_out_of_the_graph(self):
        docs = self.write("docs/a.md", "Use the CLI.").parent
        self.write("docs/b.md", "No CLI here.")
        report, graph = self.analyze("concepts", docs, "--show-candidates")
        self.assertEqual(len(report["overlaps"]), 1)
        self.assertFalse(report["candidates"] or graph["edges"])
        aliases = self.write("terms.json", '{"CLI":[]}')
        report, graph = self.analyze("concepts", docs, "--show-candidates", "--aliases", aliases, folder="explicit")
        self.assertEqual(len(report["candidates"]), 1)
        self.assertEqual(graph["edges"][0]["status"], "inferred")

    def test_review_history_replays_and_expires_per_evidence_revision(self):
        a = self.write("docs/a.md", "RetryGate means a lock.")
        b = self.write("docs/b.md", "Do not enable RetryGate.")
        docs = a.parent
        report, graph = self.analyze("concepts", docs)
        self.assertFalse(graph["edges"])
        pair, = report["candidates"]
        key = pair["id"]
        self.assertIn("not enable", pair["matches"][0]["right_text"])
        last = "out"
        for i, (decision, count, shown) in enumerate([("defer",1,1), ("reject",0,0), ("undo",1,1), ("accept",0,1)]):
            name = "review" + str(i)
            report, graph = self.analyze("concepts", docs, "--prior", self.root / last / "analysis.json",
                                         "--decide", key + "=" + decision, "--reason", "Scope checked",
                                         "--show-candidates", folder=name)
            self.assertEqual(len(report["candidates"]), count)
            self.assertEqual(len(graph["edges"]), shown)
            self.assertEqual(len(report["reviews"]), i+1)
            last = name
        edge, = graph["edges"]
        self.assertEqual(edge["status"], "confirmed")
        self.assertFalse(edge["directed"])
        self.assertIn("a.md:1", edge["source"])
        prior = self.root / last / "analysis.json"
        self.write("docs/c.md", "Unrelated.")
        report, _ = self.analyze("concepts", docs, "--prior", prior, folder="unchanged")
        self.assertEqual(len(report["accepted"]), 1)
        self.assertEqual(b.read_text(), "Do not enable RetryGate.")
        b.write_text("RetryGate was retired.")
        stale, graph = self.analyze("concepts", docs, "--prior", prior, folder="stale")
        self.assertEqual(stale["stale_reviews"], 4)
        self.assertFalse(graph["edges"])
        self.assertEqual(stale["candidates"][0]["decision"], "pending")
        self.assertIn("Evidence changed", self.build("concepts", docs, "--prior", prior,
                      "--decide", key + "=accept", folder="fail", ok=False))

    def test_review_depends_on_every_notation_witness_but_not_an_unrelated_note(self):
        from test_concepts import notation_notes

        docs = self.root / "docs"
        for path, body in notation_notes().items():
            self.write("docs/" + path, body)
        report, graph = self.analyze("concepts", docs)
        self.assertEqual(len(report["candidates"]), 6)
        self.assertEqual(graph["edges"], [])
        target = next(p for p in report["candidates"] if (p["left"], p["right"]) == ("b.md", "c.md"))
        self.assertEqual(set(target["notation_revisions"]), set(notation_notes()))
        prior = self.root / "out/analysis.json"
        saved, graph = self.analyze("concepts", docs, "--prior", prior, "--decide", target["id"] + "=accept",
                                    "--reason", "Checked both spellings", folder="accepted")
        self.assertEqual(len(saved["accepted"]), 1)
        self.assertIn("d.md:2", graph["edges"][0]["detail"])
        prior = self.root / "accepted/analysis.json"
        self.write("docs/other.md", "An unrelated item.")
        same, _ = self.analyze("concepts", docs, "--prior", prior, folder="unchanged")
        self.assertEqual(same["accepted"], saved["accepted"])
        self.write("docs/d.md", notation_notes()["d.md"] + "\nA new exception applies.")
        changed, graph = self.analyze("concepts", docs, "--prior", prior, folder="changed")
        self.assertEqual(changed["stale_reviews"], 1)
        self.assertFalse(changed["accepted"] or graph["edges"])
        self.assertEqual(len(changed["candidates"]), 6)

    def test_cross_sources_do_not_manufacture_session_history_or_calls(self):
        code = self.write("sources/main.py", "def charge(): pass\ndef buy(): charge()")
        self.write("sources/a.md", "Read [code](main.py).\nRetryGate is a lock.")
        self.write("sources/b.md", "Use RetryGate.")
        item = dict(evidence_key="k", identity="a.md", evidence_kind="user_mention", authority="observed")
        row = dict(episode=dict(session_id="1", episode_key="k1"),
                   evidence_groups=[dict(source_family="local-context", items=[item])])
        session = self.write("session.json", json.dumps(dict(projection_version="localbrain.workflow-focus.v1",
                             status="ready", episodes=[row], relations=[])))
        extra = self.write("bridge.json", json.dumps([{"from":"a.md","to":"main.py::charge",
                          "label":"documents","source":"a.md:1","status":"confirmed"}]))
        flags = ["--session-export", session, "--bridges", extra]
        first, graph = self.analyze("cross", code.parent, *flags)
        second, _ = self.analyze("cross", code.parent, *flags, "--show-candidates", folder="second")
        self.assertEqual(first["code"], second["code"])
        self.assertEqual(first["code"]["call_metrics"]["distinct"], 1)
        self.assertEqual(first["code"]["declaration_metrics"]["distinct"], 2)
        self.assertEqual({e["label"] for e in graph["edges"]},
                         {"calls","declares","links","user_mention","matching path","documents"})
        self.assertEqual([e["status"] for e in graph["edges"] if e["label"] == "matching path"], ["inferred"])
        self.assertEqual(len(first["relations"])+1, len(second["relations"]))
        self.assertTrue(all(len(r["id"]) > 64 for r in first["relations"]))

    def test_context_may_supply_a_synonym_but_must_point_at_both_originals(self):
        docs = {"a.md": "Refund after a timeout.", "b.md":"Note\nA late reply reverses the payment."}
        idea = {"left":{"path":"b.md","line":2},"right":{"path":"a.md","line":1},
                "term":"Compensation","reason":"Both discuss reversal. Verify different triggers."}
        pair, = candidates(docs, suggestions=[idea])["pairs"]
        self.assertEqual(pair["matches"][0]["left_text"], docs["a.md"])
        self.assertEqual(pair["matches"][0]["right_text"], docs["b.md"].splitlines()[1])
        for line in (0, 3, True):
            with self.assertRaises(ValueError):
                candidates(docs, suggestions=[{**idea,"right":{"path":"a.md","line":line}}])
        for path, content in docs.items():
            self.write("sources/" + path, content)
        notes = self.write("suggestions.json", json.dumps([idea]))
        first, graph = self.analyze("concepts", self.root / "sources", "--suggestions", notes)
        self.assertFalse(graph["edges"])
        self.assertEqual(first["candidates"][0]["matches"][0]["via"], "context")

    def test_method_change_invalidates_review(self):
        import analysis
        from collect import Corpus, documents
        from argparse import Namespace
        from atlas import auxiliary_json
        self.write("notes/a.md", "Use MessageGuard.")
        self.write("notes/b.md", "MessageGuard is a lock.")
        root = self.root / "notes"
        first, _ = self.analyze("concepts", root)
        key, = first["revisions"]
        first["reviews"] = [dict(id=key, revision=first["revisions"][key], action="accept", reason="Checked.")]
        args = Namespace(aliases=None, suggestions=None, prior=self.write("prev.json",json.dumps(first)),
                         decide=[], reason=None, show_candidates=False, review_only=False)
        c = Corpus(root)
        graph = documents(c, False)
        graph["inputs"] = {}
        report = {}
        with patch.object(analysis, "METHOD", "changed-method"):
            analysis.file_candidates(graph, dict(c.files(lambda name: True)), report, c, args, auxiliary_json)
        self.assertFalse(report["accepted"])
        self.assertEqual(report["stale_reviews"], 1)


if __name__ == "__main__":
    unittest.main()
