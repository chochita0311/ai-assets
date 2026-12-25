import { korean } from "../assets/locales/reader.ko.mjs";
import { test } from "node:test";
import assert from "node:assert/strict";
import { wheelFactor, wheelIntent } from "../assets/navigation.mjs";
import { counts, indexGraph, neighborhoodCounts, project, scopeLabel, words } from "../assets/model.mjs";
import { positionsFor, present } from "../assets/geometry.mjs";
import { defaults as tuning, presets, readSettings } from "../assets/tuning.mjs";
import { paletteFor, resolveTheme, themes } from "../assets/themes.mjs";
import { networkPath } from "../assets/network.mjs";
import { axisNames, matrixExample } from "../assets/matrix.mjs";
import { draw } from "../assets/diagram.mjs";
import { companionFiles } from "../assets/exports.mjs";

const defaults = { direction: "both", depth: 1, limit: 10, layout: "auto", verified: false };
function model(ids, links, view = "map") {
  return indexGraph({
    view, lang: "en", title: "Which way?", summary: "Synthetic example", warnings: [],
    nodes: ids.map(id => ({ id, kind: "code", label: id, source: `node/${id}` })),
    edges: links.map(([from, to, status = "observed", label = "calls", directed = true], index) =>
      ({ from, to, status, label, directed, source: `evidence/${index}` }))
  });
}
const select = (g, args = {}) => project(g, { ...defaults, ...args });
const indices = selection => selection.edges.map(e => e.index);

test("reverse traversal preserves direction and excludes links one hop beyond the requested radius", () => {
  const g = model(["a", "b", "c", "d"], [["a", "b"], ["b", "c"], ["c", "d"], ["a", "d"]]);
  const incoming = select(g, { focus: "c", direction: "in", depth: 2 });
  assert.deepEqual(indices(incoming), [0, 1]);
  assert.deepEqual(incoming.edges.map(e => [e.from, e.to]), [["a", "b"], ["b", "c"]]);
  assert.deepEqual(indices(select(g, { focus: "c", direction: "out" })), [2]);
  assert.match(scopeLabel(g, incoming), /#3 · incoming · 2 hops/);
});

test("a symmetric association is visible both ways and cannot establish a directed route", () => {
  const g = model(["a", "b"], [["b", "a", "observed", "related", false]]);
  assert.deepEqual(indices(select(g, { focus: "a" })), [0]);
  assert.deepEqual(indices(select(g, { focus: "b", direction: "out" })), []);
  assert.match(select(g, { focus: "b", to: "a" }).error, /No directed path/);
  assert.match(select(g, { layout: "matrix" }).error, /directed links/);
  const mmd = companionFiles(g, select(g))["figure.mmd"];
  assert.match(mmd, /N2 ---\|/);
  assert.doesNotMatch(draw(g, select(g)), /marker-end=/);
});

test("routes prefer fewer hops, break ties in original order and respect evidence filters", () => {
  const g = model(["a", "b", "c", "d"], [
    ["a", "b"], ["b", "d", "confirmed"], ["a", "c"], ["c", "d"], ["a", "d", "proposed"], ["c", "a"]
  ]);
  const query = { focus: "a", to: "d" };
  assert.deepEqual(indices(select(g, query)), [4]);
  const verified = select(g, { ...query, verified: true });
  assert.deepEqual(indices(verified), [0, 1]);
  assert.match(select(g, { ...query, verified: true, limit: 2 }).error, /needs 3 objects/);
  assert.match(select(g, { focus: "d", to: "a" }).error, /No directed path/);
  assert.deepEqual(indices(select(g, { focus: "a", to: "a" })), []);
  assert.match(draw(g, verified), /✓ Confirmed/);
  assert.doesNotMatch(companionFiles(g, verified)["wiki.txt"], /evidence\/4/);
});

test("an opening map chooses distinct neighbors, exposes clipping, and allows a missing match", () => {
  const g = model(["a", "b", "c", "d", "e"], [
    ["a", "b"], ["a", "b"], ["a", "b"], ["c", "d"], ["c", "e"], ["b", "c"]
  ]);
  const selected = select(g, { limit: 3 });
  assert.equal(selected.focus, "c");
  assert.equal(selected.clipped, true);
  assert.match(counts(g, selected), /3\/5.*limit reached/);
  assert.match(scopeLabel(g, selected), /Auto focus/);
  assert.deepEqual(select(g, { relation: "missing" }).nodes, []);
  assert.deepEqual(select(g, { relation: "missing", focus: "d" }).nodes.map(n => n.id), ["d"]);
});

test("dense matrix preserves multiplicity, self-links, evidence classes and directed identities", () => {
  const g = model(["a", "b", "c", "d"], [
    ["a", "b"], ["a", "b"], ["a", "b", "inferred"], ["c", "d"], ["b", "c"],
    ["c", "b"], ["b", "b"], ["d", "b"], ["a", "d"], ["b", "a"]
  ]);
  const matrix = select(g);
  assert.equal(matrix.matrix, true);
  const svg = draw(g, matrix);
  assert.match(svg, />2<\/text>/);
  assert.match(svg, /calls · Inferred/);
  const displayed = [...svg.matchAll(/data-edge="([0-9,]+)"/g)].flatMap(m => m[1].split(",").map(Number));
  assert.deepEqual(displayed.sort((a, b) => a - b), indices(matrix));
  const links = select(g, { layout: "links" });
  assert.equal(links.matrix, false);
  const files = companionFiles(g, matrix);
  assert.equal(files["mermaid.md"], companionFiles(g, links)["mermaid.md"]);
  for (const name of ["figure.md", "wiki.txt"]) {
    assert.match(files[name], /Numbers count occurrences/);
    assert.match(files[name], /calls · Inferred/);
  }
  assert.doesNotMatch(files["mermaid.md"], /Read from row/);
});

test("a short coverage note stays visible on a standalone figure without leaking markup", () => {
  const g = model(["a"], []);
  g.warnings = ["schema.sql:42 · Excluded <VIEW>"];
  const svg = draw(g, select(g));
  assert.match(svg, />schema.sql:42 · Excluded &lt;VIEW&gt;<\/text>/);
  assert.doesNotMatch(svg, /<VIEW>/);
  g.warnings.push("Additional caveat");
  assert.match(draw(g, select(g)), /2 coverage notes/);
  assert.match(companionFiles(g, select(g))["wiki.txt"], /Additional caveat/);
});

test("sequences keep repeated calls and self-actions in occurrence order", () => {
  const g = model(["one", "two"], [
    ["one", "two", "observed", "try"], ["two", "two", "inferred", "retry?"],
    ["one", "two", "observed", "try"]
  ], "sequence");
  const selected = select(g);
  const svg = draw(g, selected);
  assert.match(svg, /1\. try.*2\. retry\?.*3\. try/);
  const md = companionFiles(g, selected)["mermaid.md"];
  assert.match(md, /N2-->>N2/);
  assert.equal(md.match(/N1->>N2/g).length, 2);
});

test("session evidence groups remain addressable in a shared-source drawing", () => {
  const g = model(["s1", "s2", "r"], [["s1", "s2", "inferred"], ["s1", "r"], ["s2", "r"]]);
  g.nodes[0].kind = g.nodes[1].kind = "session";
  const svg = draw(g, select(g));
  assert.match(svg, /M[\d.]+ [\d.]+V[\d.]+"/);
  assert.doesNotMatch(svg, /NaN|undefined|Infinity/);
});

test("IDs never become Mermaid syntax and every locator survives in the text companion", () => {
  const g = model(["a/b", "a_b", "end"], [["a/b", "a_b", "proposed", "end|\"<evil>"], ["a_b", "end"]]);
  const files = companionFiles(g, select(g));
  assert.match(files["figure.mmd"], /N1 -\.->\|.*\| N2/);
  assert.doesNotMatch(files["figure.mmd"], /<evil>/);
  for (const item of [...g.nodes, ...g.edges]) assert.ok(files["wiki.txt"].includes(item.source));
});
test("map self-links retain counts where a renderer would otherwise collapse citations", () => {
  const g = model(["m"], [["m", "m"], ["m", "m"], ["m", "m", "inferred", "repeats"]]);
  const selected = select(g);
  const svg = draw(g, selected);
  assert.match(svg, /#1 → #1   calls ×2 · Observed/);
  assert.match(svg, /#1 → #1   repeats · Inferred/);
  const files = companionFiles(g, selected);
  assert.equal(files["figure.mmd"].match(/N1 -/g).length, 1);
  assert.match(files["figure.mmd"], /Observed #215;2.*repeats · Inferred/);
  assert.match(files["wiki.txt"], /evidence\/2/);
});

test("an exported anchor selects without pruning small maps and outranks the automatic hub", () => {
  const g = model(["a", "b", "c", "d"], [["a", "b"], ["a", "c"], ["a", "d"]]);
  g.anchor = "d";
  assert.equal(select(g).initial, "d");
  assert.equal(select(g).nodes.length, 4);
  assert.equal(select(g, { limit: 3 }).focus, "d");
  assert.equal(select(g, { focus: "b" }).initial, "b");
  assert.equal(select(g, { relation: "missing" }).initial, undefined);
});
test("depth, neighbor and record counts use independent singular forms", () => {
  const g = model(["a", "b"], [["a", "b"], ["a", "b"]]);
  assert.match(scopeLabel(g, select(g, { focus: "a", depth: 1 })), /1 hop\b/);
  assert.deepEqual(neighborhoodCounts(words(g), 1, 2), ["1 neighbor", "2 links"]);
  assert.deepEqual(neighborhoodCounts(words(g), 0, 1), ["0 neighbors", "1 link"]);
  const ko = words({ lang: "ko" });
  assert.deepEqual(neighborhoodCounts(ko, 1, 1), [ko("{0} neighbors", 1), ko("{0} links", 1)]);
});

test("reader translations retain every field and interpolate source labels once", () => {
  const placeholders = text => (text.match(/\{\d+\}/g) || []).sort();
  for (const [message, translation] of Object.entries(korean.messages)) {
    assert.deepEqual(placeholders(translation), placeholders(message), message);
  }
  const label = "Sample {1} / $&";
  for (const lang of ["ko", "en"]) {
    const t = words({lang});
    assert.ok(t("Read {0} from the right", label).includes(label));
    assert.equal(t("constructor"), "constructor");
  }
});

test("identically titled sessions and two kinds of membership stay distinct", () => {
  const g = indexGraph({ view: "map", lang: "ko", title: "Sources", summary: "Membership", warnings: [],
    nodes: ["a", "b"].map(id => ({ id, kind: "session", label: "Same", source: id })),
    edges: ["workstream-membership", "thread-membership"].map(label =>
      ({ from: "a", to: "b", label, status: "confirmed", source: "example" })) });
  const selection = select(g);
  const files = companionFiles(g, selection);
  assert.match(files["figure.mmd"], /#35;1 Same/);
  assert.match(files["figure.mmd"], /#35;2 Same/);
  const names = g.edges.map(edge => korean.relations[edge.label]);
  assert.equal(new Set(names).size, 2);
  for (const text of [draw(g, selection), files["figure.mmd"], files["figure.md"], files["wiki.txt"]]) {
    for (const name of names) assert.ok(name && text.includes(name));
  }
});
test("common targets preserve citations without claiming that two sources form a path", () => {
  const g = model(["a", "b", "shared", "group", "similar", "other"], [
    ["a", "shared", "observed", "reads"], ["b", "shared", "observed", "mentions"],
    ["b", "shared", "observed", "mentions"], ["a", "group", "confirmed"], ["b", "group", "confirmed"],
    ["a", "similar", "inferred"], ["b", "similar"], ["a", "other", "observed", "like", false], ["b", "other"],
    ["a", "a"], ["b", "a"]
  ]);
  const args = { focus: "a", shared: "b", verified: true };
  const selection = select(g, args);
  assert.deepEqual(selection.nodes.map(n => n.id), ["a", "b", "shared", "group"]);
  assert.deepEqual(indices(selection), [0, 1, 2, 3, 4]);
  assert.equal(select(g, { ...args, verified: false }).nodes.length, 5);
  assert.equal(select(g, { ...args, limit: 3 }).clipped, true);
  assert.match(select(g, { ...args, relation: "reads" }).error, /No shared/);
  assert.match(scopeLabel(g, selection), /Shared targets/);
  assert.match(select(g, { focus: "a", to: "b" }).error, /No directed path/);
  const files = companionFiles(g, selection);
  assert.doesNotMatch(files["figure.mmd"], /N1 -->.* N2/);
  assert.match(files["wiki.txt"], /Source context/);
});
test("an overview, focus, comparison and manual override answer different questions", () => {
  const g = model(["a", "b", "c", "d", "e"], [["a", "b"], ["c", "b"], ["b", "d"], ["d", "e"]]);
  for (const n of g.nodes) n.kind = "document";
  assert.equal(select(g).layout, "constellation");
  assert.equal(select(g, { focus: "b" }).layout, "radial");
  assert.equal(select(g, { focus: "a", to: "e" }).layout, "links");
  assert.equal(select(g, { focus: "a", shared: "c" }).layout, "links");
  for (const layout of ["links", "matrix", "clusters", "constellation", "radial"]) {
    const chosen = select(g, { layout, focus: "a", depth: 2 });
    assert.equal(chosen.layout, layout);
    assert.match(chosen.reason, /explicitly/);
    assert.deepEqual(indices(chosen), [0, 1, 2]);
  }
  assert.match(select(g, { focus: "a", shared: "c", layout: "radial" }).error, /neighborhood/);
  assert.match(select(g, { layout: "links", limit: 41 }).error, /40/);
});

function drawnEdges(svg) {
  return [...svg.matchAll(/data-edge="([0-9,]+)"/g)].flatMap(m => m[1].split(",").map(Number)).sort((a, b) => a - b);
}

test("stars and groups preserve every citation while counting distinct neighbors", () => {
  const g = model(["a", "b", "c", "d", "e", "f"], [
    ["a", "b"], ["a", "b"], ["a", "b", "inferred"], ["b", "a"],
    ["b", "c"], ["d", "e", "proposed", "near", false], ["f", "f"]
  ]);
  for (const layout of ["constellation", "clusters"]) {
    const s = select(g, { layout });
    const scene = positionsFor(s);
    assert.equal(scene.byId.get("a").degree, 1);
    assert.equal(scene.byId.get("b").degree, 2);
    assert.deepEqual(scene.isolated.map(p => p.node.id), ["f"]);
    assert.notEqual(scene.byId.get("b").group, scene.byId.get("e").group);
    assert.equal(scene.byId.get("d").group, scene.byId.get("e").group);
    const svg = draw(g, s);
    assert.deepEqual(drawnEdges(svg), indices(s));
    assert.equal(svg, draw(g, select(g, { layout })));
    assert.doesNotMatch(svg, /\b(?:NaN|Infinity|undefined)\b/);
    assert.match(svg, /stroke-dasharray="7 5"/);
    assert.match(svg, /stroke-dasharray="2 5"/);
    assert.equal(svg.match(/class="node-dot"/g).length, s.nodes.length);
    assert.doesNotMatch(svg.match(/<g data-edge="5">.*?<\/g>/)[0], /marker-end/);
    assert.deepEqual(indices(select(g, { layout, hide_self: true })), [0, 1, 2, 3, 4, 5]);
  }
});

test("radial rings represent traversal distances including disconnected focus and inbound-only", () => {
  const g = model(["a", "b", "c", "d", "e"], [["a", "b"], ["b", "c"], ["b", "d"], ["a", "a"]]);
  const s = select(g, { layout: "radial", focus: "c", direction: "in", depth: 2 });
  assert.deepEqual([...s.distance], [["c", 0], ["b", 1], ["a", 2]]);
  const { points, width, height, rings } = positionsFor(s);
  for (const p of points) {
    const radius = Math.hypot(p.x - width / 2, p.y - height / 2);
    assert.ok(Math.abs(radius - (p.hop ? rings[p.hop - 1] : 0)) < .001);
  }
  assert.deepEqual(drawnEdges(draw(g, s)), [0, 1]);
  const solo = select(g, { layout: "radial", focus: "e" });
  assert.equal(positionsFor(solo).points[0].degree, 0);
  assert.doesNotMatch(draw(g, solo), /NaN|undefined/);
  assert.equal(select(g, { layout: "radial" }).focus, "b");
});

test("large overview marks input-order clipping, never drops the rest of the model", () => {
  const ids = Array.from({ length: 605 }, (_, i) => String(i));
  const g = model(ids, [["0", "604"], ["603", "601"], ["10", "11"]]);
  const s = select(g, { limit: null });
  assert.equal(s.layout, "constellation");
  assert.equal(s.limit, 600);
  assert.equal(s.clipped, true);
  assert.match(scopeLabel(g, s), /First 600 objects in input order/);
  assert.deepEqual(indices(s), [2]);
  assert.deepEqual(indices(select(g, { focus: "604", limit: null })), [0]);
  assert.equal(select(g, { limit: 2000 }).nodes.length, 605);
  assert.equal(g.nodes.length, 605);
  assert.match(select(g, { layout: "clusters", limit: 2001 }).error, /2000/);
});

test("disconnected, crowded and isolated graphs keep bounded distinct points and groups", () => {
  const ids = Array.from({ length: 104 }, (_, i) => String(i));
  const links = ids.slice(1, 50).map(n => ["0", n]);
  for (let i = 50; i < 100; i += 2) links.push([ids[i], ids[i + 1]]);
  for (const graph of [model(ids, links), model(ids, [])]) {
    for (const layout of ["constellation", "clusters"]) {
      const s = select(graph, { layout, limit: 120 });
      const { points, width, height, disks } = positionsFor(s);
      assert.equal(points.length, ids.length);
      for (const shapes of [points, disks]) {
        for (const [i, p] of shapes.entries()) {
          assert.ok(p.x >= p.r && p.x + p.r <= width && p.y >= p.r && p.y + p.r <= height);
          for (const other of shapes.slice(i + 1)) {
            assert.ok(Math.hypot(p.x - other.x, p.y - other.y) >= p.r + other.r);
          }
        }
      }
    }
  }
});

test("matrix axes use document names, count repeated citations and distinguish self-links", () => {
  const g = model(["SKILL.md", "refs/method.md", "a/sample.md", "b/sample.md"],
    [["SKILL.md", "refs/method.md"], ["SKILL.md", "refs/method.md"],
      ["refs/method.md", "refs/method.md", "observed", "within-page"]]);
  for (const n of g.nodes) n.kind = "document";
  const names = axisNames(g.nodes);
  assert.deepEqual([...names.values()], ["SKILL.md", "method.md", "a/sample.md", "b/sample.md"]);
  const s = select(g, { layout: "matrix" });
  const svg = draw(g, s);
  assert.match(svg, /Row SKILL.md → column method.md · 2 × calls/);
  assert.match(svg, /data-edge="0,1" data-from="1" data-to="2"/);
  assert.match(svg, /Counts on the diagonal are self-links/);
  for (const name of ["night","paper","mono","charcoal","blueprint"]) {
    const view = present(s, name);
    const files = companionFiles(g, view);
    for (const out of [draw(g, view), files["figure.md"], files["wiki.txt"]]) {
      assert.match(out, /Look for the two slashes/);
    }
  }
  assert.deepEqual(drawnEdges(svg), [0, 1, 2]);
});

test("matrix figures and captions follow an object, grouped cell or self-link in every theme", () => {
  const g = model(["Store", "#11 manual", "Receipt"], [
    ["Store", "Receipt"], ["Store", "Receipt"], ["#11 manual", "Receipt"], ["Receipt", "Receipt"]
  ]);
  for (const theme of ["paper", "night", "mono", "charcoal"]) {
    const view = { ...present(select(g, { layout: "matrix" }), theme), initial: "#11 manual" };
    const paint = paletteFor(theme);
    const figure = draw(g, view);
    assert.match(figure, /Reading example · Row #11 manual → column Receipt · 1 × calls/);
    // A user-authored hash prefix needs its own slot, beside object 2.
    const row = figure.split('data-node="2" data-axis="row"')[1].split("</g>")[0];
    const x = [...row.matchAll(/<text x="([\d.]+)"[^>]*>([^<]*)<\/text>/g)];
    assert.deepEqual(x.map(m => m[2]), ["#2", "#11 manual"]);
    assert.ok(Number(x[1][1]) > Number(x[0][1]) + 20);
    for (const [index, label, from, count] of [[1, "Store", 1, 2], [3, "Receipt", 3, 1]]) {
      const cell = { ...view, matrixEdge: g.edges[index] };
      const svg = draw(g, cell);
      const files = companionFiles(g, cell);
      for (const result of [svg, files["figure.md"], files["wiki.txt"]]) {
        assert.ok(result.includes(`Selected cell #${from} → #3`));
        assert.ok(result.includes(`Row ${label} → column Receipt · ${count} × calls`));
      }
      const axes = [...svg.matchAll(/data-node="(\d+)" data-axis="(col|row)"><title>[^<]*<\/title><rect [^>]+/g)];
      assert.deepEqual(axes.filter(m => m[0].includes(`fill="${paint.peach}"`)).map(m => m[2] + m[1]),
        ["col3", "row" + from]);
      const outlines = [...svg.matchAll(/data-edge="([^"]+)"[^>]*><title>[^<]*<\/title><rect [^>]+/g)];
      assert.deepEqual(outlines.filter(m => m[0].includes(`stroke="${paint.focus}"`)).map(m => m[1]),
        [index === 1 ? "0,1" : "3"]);
    }
  }
});

test("matrix examples stay with an inspected self-link or an isolated object", () => {
  const g = model(["Caller", "Callee", "Loop", "Alone"], [
    ["Caller", "Callee"], ["Caller", "Callee"], ["Loop", "Loop"], ["Loop", "Loop"]
  ]);
  const s = select(g, { layout: "matrix" });
  assert.match(matrixExample(g, s), /Row Caller → column Callee/);
  assert.match(matrixExample(g, { ...s, highlight: "Callee" }), /Row Caller → column Callee/);
  for (const [id, note] of [["Loop", "Row Loop → column Loop · 2 × calls"], ["Alone", "Alone · No visible link"]]) {
    const view = { ...s, initial: id };
    const files = companionFiles(g, view);
    for (const text of [matrixExample(g, { ...s, highlight: id }), draw(g, view), files["figure.md"], files["wiki.txt"]]) {
      assert.ok(text.includes(note), note);
      assert.ok(!text.includes("Row Caller → column Callee"));
    }
  }
  const hidden = select(g, { layout: "matrix", hide_self: true });
  assert.equal(matrixExample(g, { ...hidden, highlight: "Loop" }), "Loop · No visible link");
});

test("timeline sorts absolute instants with stable ties and keeps undated items and real arcs", () => {
  const g = model(["late", "early", "equal", "unknown"], [["equal", "early"], ["late", "late"]]);
  const stamps = ["2026-01-01T08:00:00Z", "2026-01-01T10:00:00+09:00", "2026-01-01T01:00:00Z"];
  g.nodes.forEach((n, i) => { n.kind = "event"; n.at = stamps[i]; });
  const timeline = select(g, { layout: "timeline" });
  assert.deepEqual(timeline.nodes.map(n => n.id), ["early", "equal", "late", "unknown"]);
  const svg = draw(g, timeline);
  assert.deepEqual(drawnEdges(svg), [0, 1]);
  assert.match(svg, /Without a recorded time/);
  const clipped = select(g, { layout: "timeline", limit: 2 });
  assert.deepEqual(clipped.nodes.map(n => n.id), ["early", "equal"]);
  assert.match(scopeLabel(g, clipped), /First 2 in time order/);
  assert.match(select(g, { layout: "timeline", focus: "unknown" }).error, /No recorded times/);
  g.nodes.at(-1).at = "2026-01-01T10:00:00Z";
  assert.equal(select(g).layout, "timeline");
  assert.deepEqual(g.nodes.map(n => n.id), ["late", "early", "equal", "unknown"]);
});

test("flowchart retains repeated guards, fallback route and branch shapes", () => {
  const g = model(["receive", "is valid?", "repair", "done"],
    [["receive", "is valid?"], ["is valid?", "repair", "observed", "no"],
      ["repair", "is valid?", "observed", "retry"], ["is valid?", "done", "observed", "yes"]], "flowchart");
  g.nodes.forEach((n, i) => { n.kind = ["start", "decision", "process", "end"][i]; });
  const s = select(g);
  const svg = draw(g, s);
  assert.match(svg, /<polygon/);
  assert.match(svg, />yes</);
  assert.match(svg, /retry/);
  assert.deepEqual(drawnEdges(svg), [0, 1, 2, 3]);
  const mermaid = companionFiles(g, s)["figure.mmd"];
  assert.match(mermaid, /^flowchart TD/);
  assert.match(mermaid, /N2\{"is valid#63;"\}/);
  assert.match(mermaid, /N4\(\["done"\]\)/);
  assert.match(mermaid, /N3 -->\|"retry · Observed"\| N2/);
});
test("bounded Markdown blocks keep a complete map and every repeated citation", () => {
  const ids = Array.from({ length: 270 }, (_, i) => "p" + i);
  const edges = ids.slice(1, 260).flatMap(n => [["p0", n], ["p0", n]]);
  const g = model(ids, edges);
  const files = companionFiles(g, select(g, { limit: 300 }));
  const original = files["figure.mmd"].trim().split("\n").slice(1);
  const nodes = lines => new Set(lines.filter(line => /^    N\d+\[/.test(line)));
  const arcs = lines => lines.filter(line => line.includes(" -->"));
  const blocks = [...files["mermaid.md"].matchAll(/```mermaid\n([\s\S]+?)```/g)].map(m => m[1].trimEnd().split("\n"));
  assert.ok(blocks.length > 1);
  assert.ok(blocks.every(block => nodes(block).size <= 80 && arcs(block).length <= 96));
  assert.deepEqual(nodes(blocks.flat()), nodes(original));
  assert.deepEqual(arcs(blocks.flat()), arcs(original));
  assert.equal(arcs(original).length, 259);
  assert.equal((files["mermaid.md"].match(/evidence\/\d+/g) || []).length, edges.length);
});
test("timeline orders microseconds before applying input order for ties", () => {
  const g = model(["late", "early", "tie", "first"], []);
  const stamps = ["2026-06-01T00:00:00.123456Z", "2026-06-01T09:00:00.123001+09:00",
    "2026-06-01T00:00:00.123001Z", "2026-06-01T00:00:00.123Z"];
  g.nodes.forEach((n, i) => { n.at = stamps[i]; n.kind = "event"; });
  assert.deepEqual(select(g).nodes.map(n => n.id), ["first", "early", "tie", "late"]);
});

test("a retained anchor never silently disappears in an oversized network overview", () => {
  const g = model(["a", "b", "c", "d"], [["a", "d"], ["b", "c"]]);
  g.anchor = "d";
  const s = select(g, { layout: "constellation", limit: 2 });
  assert.equal(s.initial, "d");
  assert.deepEqual(s.nodes.map(n => n.id), ["a", "d"]);
  assert.deepEqual(indices(s), [0]);
  assert.match(scopeLabel(g, s), /First 1 in input order plus selected object/);
  assert.equal(select(g, { layout: "clusters", focus: "b" }).initial, "b");
});

test("long matrix names still have a distinct marker on both printed axes", () => {
  const prefix = "long-prefix-shared-by-two-documents-".repeat(4);
  const g = model([prefix + "A.md", prefix + "B.md"], []);
  for (const n of g.nodes) n.kind = "document";
  const svg = draw(g, select(g, { layout: "matrix" }));
  assert.equal((svg.match(/>#1 …/g) || []).length, 2);
  assert.equal((svg.match(/>#2 …/g) || []).length, 2);
});

test("long matrix headings keep their number in live and exported examples", () => {
  const suffix = "common-folder-".repeat(6) + "shared-name.md";
  const source = "second-" + suffix;
  const g = model(["first-" + suffix, source, "Target"], [["first-" + suffix, "Target"], [source, "Target"]]);
  const s = select(g, { layout: "matrix" });
  const view = { ...s, initial: source };
  const expected = "Row #2 " + source + " → column Target";
  const files = companionFiles(g, view);
  for (const value of [matrixExample(g, { ...s, highlight: source }), files["figure.md"], files["wiki.txt"]]) {
    assert.ok(value.includes(expected));
  }
  const svg = draw(g, view);
  assert.ok(svg.includes(">#2 …") && svg.includes("Row #2 second-"));
});

test("a return to a shorter step stays above its taller neighbor", () => {
  const g = model([..."SDPQRNY"], ["SD", "DP", "DQ", "PR", "RP", "QY", "QN"]
    .map(pair => [pair[0], pair[1], "observed", pair]), "flowchart");
  g.nodes.forEach((n, i) => {
    n.kind = ["start", "decision", "process", "decision", "process", "end", "end"][i];
  });
  const svg = draw(g, select(g));
  const top = Number(svg.match(/data-node="4".*?<polygon points="[\d.]+,([\d.]+)/)[1]);
  const route = svg.match(/data-edge="4".*?<path d="([^"]+)"/)[1];
  const [, height] = [...route.matchAll(/V([\d.]+)/g)].map(m => Number(m[1]));
  assert.ok(height < top, `return line at ${height} intersects decision at ${top}`);
});
test("automatic appearance separates interactive networks, system choice and print", () => {
  assert.equal(resolveTheme("auto", true), "night");
  assert.equal(resolveTheme("auto", false, true), "paper");
  assert.equal(resolveTheme("system", true, false), "paper");
  assert.equal(resolveTheme("system", false, true), "night");
  for (const name of Object.keys(themes)) assert.equal(resolveTheme(name, true, true), name);
  assert.throws(() => resolveTheme("__proto__"));
});

test("portable recipes accept only visual values and valid dial increments", () => {
  for (const { values } of Object.values(presets)) {
    assert.deepEqual(readSettings({ tuning: values }), { theme: "auto", tuning: { ...tuning, ...values } });
  }
  for (const bad of [null, [], {}, { theme: "toString" }, { tuning: [] }, { source: "file" },
    { theme: "night", pins: {} }, { tuning: { resolution: null } }, { tuning: { depthPull: NaN } },
    { tuning: { axis: "__proto__" } }, { tuning: { length: 25.5 } }, { tuning: { repulsion: "20" } },
    { tuning: { labels: 61 } }, { tuning: { groupLabels: 1 } }, { tuning: { arrows: "no" } },
    JSON.parse('{"tuning":{"__proto__":{"theme":"night"}}}')]) assert.throws(() => readSettings(bad));
});

test("opaque text and essential controls stay distinct against each theme's actual hosts", () => {
  const luminance = value => value.slice(1).match(/../g).map(c => parseInt(c, 16) / 255)
    .map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4)
    .reduce((sum, c, i) => sum + [.2126, .7152, .0722][i] * c, .05);
  function check(inks, hosts, threshold = 4.5) {
    for (const foreground of inks) {
      for (const background of hosts) {
        const ratio = luminance(foreground) / luminance(background);
        assert.ok(Math.max(ratio, 1 / ratio) >= threshold, `${foreground} on ${background}`);
      }
    }
  }
  for (const p of Object.values(themes)) {
    const hosts = [p.page, p.panel, p.raised, p.canvas, p.mint, p.peach];
    check([p.ink, p.muted, p.teal, p.clay, p.focus, p.violet], hosts);
    check([p.steel], hosts, 3);
    check([p.reverse], [p.teal, p.ink, p.heat[3], ...p.groups]);
    check(p.groups, [p.panel, p.canvas]);
    check([p.ink], p.heat.slice(0, 3));
    check([p.ink, p.brown], [p.sand]);
    for (const [fill, roleInk] of Object.values(p.roles)) {
      check([p.ink, p.muted, roleInk], [fill]);
      check([p.reverse], [roleInk]);
      check([p.clay, p.focus], [fill], 3);
    }
    check([p.ink, p.muted, p.teal, p.clay], [p.face, p.heading]);
    check([p.violet, p.focus, p.teal], [p.heat[0]]);
    check([p.steel], [p.face, p.heading], 3);
    check([p.heading], [p.teal]);
    check([p.focus], [p.focusFill]);
    check([p.reverse], [p.brown, p.steel, p.focus, p.violet]);
  }
});

test("monochrome distinguishes four evidence states and keeps native direction available", () => {
  const g = model(["a", "b", "c", "d"], [
    ["a", "b"], ["a", "c", "confirmed"], ["c", "d", "inferred"], ["d", "b", "proposed"],
    ["b", "b"], ["b", "c", "observed", "close", false]]);
  const s = select(g, { layout: "constellation" });
  for (const name of ["mono", "charcoal"]) {
    const view = present(s, name);
    const patterns = paletteFor(name).patterns;
    assert.equal(new Set(Object.values(patterns)).size, 4);
    const svg = draw(g, view);
    for (const key of Object.values(patterns)) assert.ok(svg.includes(`stroke-dasharray="${key || "none"}"`));
    assert.equal(svg.match(/marker-end=/g).length, 5);
    assert.deepEqual(drawnEdges(svg), indices(s));
    const off = present(s, name, { ...tuning, arrows: "off" });
    assert.doesNotMatch(draw(g, off), /marker-end/);
    assert.match(companionFiles(g, off)["wiki.txt"], /#1 a → #2 b/);
    assert.match(companionFiles(g, off)["wiki.txt"], /#2 b — #3 c/);
  }
});

test("selected arrows, static highlight and caption agree when leaving a suggested anchor", () => {
  const g = model(["a", "b", "c", "d"], [["a", "b"], ["a", "d"], ["b", "c"], ["c", "b"]]);
  g.anchor = "a";
  const s = present(select(g, { layout: "constellation" }), "night", { ...tuning, arrows: "focus" });
  s.highlight = "b";
  assert.equal(s.initial, "a");
  assert.equal(scopeLabel(g, s), "Selected #2");
  assert.match(companionFiles(g, s)["wiki.txt"], /Selected #2/);
  const svg = draw(g, s);
  assert.equal(svg.match(/marker-end=/g).length, 3);
  assert.match(svg, /markerUnits="userSpaceOnUse" markerWidth="8"/);
  assert.doesNotMatch(svg.match(/<g data-edge="1">.*?<\/g>/)[0], /marker-end/);
});

test("resolution changes membership while ink, forces, repeated records and order preserve the evidence", () => {
  const ids = Array.from({ length: 12 }, (_, i) => String(i));
  const links = ids.flatMap((id, i) => [[id, ids[(i + 1) % 12]], [id, ids[(i + 2) % 12]]]);
  const g = model(ids, links);
  const s = select(g, { layout: "constellation", limit: null });
  const coarse = present(s, "paper", { ...tuning, resolution: .1 });
  const fine = present(s, "night", { ...tuning, resolution: 5 });
  assert.ok(fine.rows.length > coarse.rows.length);
  const again = present(s, "blueprint", { ...coarse.tuning, repulsion: 300, friction: 15 });
  assert.deepEqual(again.memberships, coarse.memberships);
  assert.deepEqual(indices(again), indices(fine));
  const repeated = select(model(ids, [...links, ...links, ["1", "1"], ["1", "0"]]), { layout: "constellation", limit: null });
  assert.deepEqual(present(repeated, "mono", coarse.tuning).memberships, coarse.memberships);
  assert.notDeepEqual(positionsFor(again).points.map(p => p.x), positionsFor(coarse).points.map(p => p.x));
  assert.equal(draw(g, coarse), draw(g, present(s, "paper", coarse.tuning)));
});

test("constellation names follow representatives before masking, not group numbers or visible rank", () => {
  const g = model(["a", "b", "Search", "x", "y", "Cart", "alone"], [
    ["a", "b"], ["b", "Search"], ["Search", "a"], ["Search", "Cart"],
    ["x", "y"], ["y", "Cart"], ["Cart", "x"], ["b", "a"], ["b", "b"]
  ]);
  const s = select(g, { layout: "constellation" });
  const full = present(s, "paper");
  const group = full.memberships.get("a");
  const other = full.memberships.get("Cart");
  assert.notEqual(group, other);
  assert.equal(full.rows[group - 1].representative.id, "Search");
  assert.equal(full.rows.find(row => !row.group).representative, undefined);
  for (const theme of ["night", "paper", "mono", "charcoal"]) {
    const view = present(s, theme, tuning, [other, 0]);
    assert.equal(positionsFor(view).byId.get("Search").degree, 2);
    assert.equal(view.rows[group - 1].representative.id, "Search");
    const svg = draw(g, view);
    assert.doesNotMatch(svg, /\bG\d+\b|Cart/);
    assert.equal(svg.match(/>Search<\/text>/g)?.length, 1);
    assert.match(svg, /data-caption-for="3"/);
    const files = companionFiles(g, view);
    for (const file of ["figure.md", "mermaid.md", "wiki.txt"]) {
      const body = files[file];
      assert.ok(body.includes(`Representative · Search (G${group})`));
      assert.doesNotMatch(body, /Cart|node\/x/);
    }
  }
  const quiet = present(s, "mono", { ...tuning, groupLabels: false });
  assert.doesNotMatch(draw(g, quiet), /class="group-name"|Bold names|\bG\d+\b/);
  const representativesOnly = draw(g, present(s, "paper", { ...tuning, labels: 0 }));
  assert.match(representativesOnly, /class="group-name"/);
  assert.doesNotMatch(representativesOnly, /class="map-label"/);
});

test("a tied representative uses the node ID and retains its disambiguated source label", () => {
  for (const ids of [["c", "a", "b"], ["b", "c", "a"]]) {
    const base = model(ids, [["b", "a"], ["a", "c"], ["c", "b"]]);
    const g = indexGraph({ ...base, nodes: base.nodes.map(n => ({ ...n, label: "<Search> & {1}" })) });
    const node = g.byId.get("a");
    assert.equal(node.display, `#${node.number} <Search> & {1}`);
    const view = present(select(g, { layout: "constellation" }), "paper");
    assert.equal(view.rows[0].representative, node);
    assert.match(draw(g, view), /&lt;Search&gt;/);
    assert.ok(companionFiles(g, view)["wiki.txt"].includes(`Representative · ${node.display} (G1)`));
  }
});

test("masks preserve group IDs, suppress crossing links and survive into every evidence export", () => {
  const g = model(["a", "b", "c", "d", "e"], [["a", "b"], ["c", "d"], ["d", "c"], ["e", "e"]]);
  const s = select(g, { layout: "clusters" });
  const full = present(s, "night");
  const masked = present(s, "night", tuning, [full.memberships.get("a"), 0]);
  assert.equal(masked.rows, full.rows);
  assert.deepEqual(masked.nodes.map(n => n.id), ["c", "d"]);
  assert.deepEqual(drawnEdges(draw(g, masked)), [1, 2]);
  assert.equal(masked.memberships.get("c"), 2);
  assert.equal(masked.eligible.length, 4);
  for (const [file, body] of Object.entries(companionFiles(g, masked))) {
    assert.doesNotMatch(body, /node\/a|evidence\/0|N1\[|node\/e/);
    if (file === "figure.mmd") continue;
    assert.match(body, /2 groups hidden/);
    assert.match(body, /G2 · node\/c/);
  }
  assert.deepEqual(indices(present(s, "paper")), [0, 1, 2, 3]);
  const empty = present(s, "mono", tuning, full.rows.map(row => row.group));
  assert.deepEqual(empty.nodes, []);
  assert.equal(empty.rows.length, 3);
});
test("an empty intermediate ring retains original distances and the focus stays visible", () => {
  const ids = ["a", "b", "c", "d", "e", "f", "g", "h", "i"];
  const g = model(ids, ids.slice(1).map((id, i) => [ids[i], id]));
  const base = select(g, { focus: "a", layout: "radial", depth: 8 });
  const full = present(base, "night", { ...tuning, resolution: 3 });
  const mid = full.memberships.get("e");
  assert.notEqual(mid, full.locked);
  assert.notEqual(mid, full.memberships.get("i"));
  const masked = present(base, "mono", full.tuning, [mid, full.locked]);
  const scene = positionsFor(masked);
  assert.deepEqual([...masked.omitted], [mid]);
  assert.ok(scene.byId.has("a"));
  assert.equal(scene.rings.length, 8);
  assert.equal(scene.byId.get("i").hop, 8);
  assert.doesNotMatch(draw(g, masked), /NaN|undefined|Infinity/);
  assert.ok(scene.rings.every((r, i) => r > (scene.rings[i - 1] || 0)));
  assert.ok(masked.edges.every(e => ![e.from, e.to].includes("e")));
  assert.match(draw(g, full), /G\d+ · [a-i]<\/text>/);
});

test("masking never breaks a directed comparison or shared target", () => {
  const g = model(["a", "b", "c", "d"], [["a", "b"], ["b", "c"], ["d", "b"]]);
  for (const compare of [{ to: "c" }, { shared: "d" }]) {
    const base = select(g, { layout: "constellation", focus: "a", ...compare });
    const result = present(base, "paper", tuning, [1, 2, 3]);
    assert.equal(result.omitted.size, 0);
    assert.deepEqual(indices(result), indices(base));
    assert.deepEqual(drawnEdges(draw(g, result)), indices(base));
  }
});

test("pins retain valid strokes and never mutate the automatic layout", () => {
  const g = model(["a", "b", "c"], [["a", "b"], ["b", "c"], ["a", "a"]]);
  const base = select(g, { layout: "constellation" });
  const first = present(base, "paper");
  const original = draw(g, first);
  const pins = new Map(["a", "b"].map(id => [id, { x: .5, y: .5 }]));
  const view = present(base, "night", tuning, [], pins);
  const [a, b] = positionsFor(view).points;
  assert.ok(a.pinned && b.pinned);
  assert.ok(Math.hypot(a.x - b.x, a.y - b.y) > a.r + b.r + 4);
  assert.notEqual(networkPath(a, a, 0), networkPath(a, b, 0));
  assert.deepEqual(drawnEdges(draw(g, view)), [0, 1, 2]);
  assert.equal(draw(g, first), original);
});

test("identical displayed circles yield identical path endpoints across subpixel variations", () => {
  const a = { x: 120.01, y: 50.01, r: 12.04 };
  const b = { x: 220, y: 105, r: 10 };
  const shifted = { x: 119.96, y: 49.96, r: 11.98 };
  assert.equal(networkPath(a, b, 15), networkPath(shifted, b, 15));
  assert.equal(networkPath(a, a, 0), networkPath(shifted, shifted, 0));
});

test("an evidence match beyond a hub's initial limit retains both endpoints and original order", () => {
  const keys = Array.from({ length: 120 }, (_, i) => "t" + i);
  const g = model(["root", ...keys], keys.map(id => ["root", id]));
  const options = { focus: "root", limit: null, direction: "both", depth: 1 };
  assert.equal(select(g, options).nodes.length, 120);
  assert.equal(indices(select(g, options)).includes(119), false);
  const result = select(g, { ...options, preferred: 119 });
  assert.equal(result.nodes.length, 120);
  assert.equal(result.edges.at(-1).index, 119);
  assert.equal(result.nodes.at(-1).id, "t119");
  assert.match(scopeLabel(g, result), /Search match/);
  assert.equal(select(g, { ...options, preferred: 119, direction: "in" }).edges.length, 0);
});

test("depth and force controls change the arrangement without changing evidence or groups", () => {
  const ids = Array.from({ length: 22 }, (_, i) => "p" + i);
  const g = model(ids, ids.slice(1).flatMap((id, i) => [[ids[i], id], [ids[Math.floor(i / 3)], id]]));
  const base = select(g, { layout: "constellation", limit: null });
  const view = present(base, "night");
  const coords = v => positionsFor(v).points.map(p => [p.x, p.y]);
  for (const changes of [{ length: 90 }, { repulsion: 200 }, { attraction: 70 }, { cohesion: 100 },
    { gravity: 10 }, { friction: 100 }, ...["left", "right", "up", "down", "outward"].map(axis => ({ axis }))]) {
    const changed = present(base, "mono", { ...tuning, ...changes });
    assert.deepEqual(changed.memberships, view.memberships);
    assert.deepEqual(indices(changed), indices(view));
    assert.notDeepEqual(coords(changed), coords(view));
  }
  assert.deepEqual(coords(present(base, "charcoal", { ...tuning, opacity: 50 })), coords(view));
});

test("maximum dot size and attraction do not pile up the dots", () => {
  const ids = Array.from({ length: 400 }, (_, i) => "n" + i);
  const g = model(ids, ids.slice(1).flatMap((id, i) => [[id, "n0"], [ids[i], id], [id, ids[i % 12]]]));
  const config = { ...tuning, size: 170, length: 10, repulsion: 10, attraction: 200, gravity: 220 };
  for (const layout of ["constellation", "clusters", "radial"]) {
    const base = select(g, { limit: 400, layout });
    const { points } = positionsFor(present(base, "night", config));
    assert.equal(points.length, 400);
    for (const [i, a] of points.entries()) {
      for (let j = 0; j < i; j++) {
        const b = points[j];
        assert.ok(Math.hypot(a.x - b.x, a.y - b.y) > a.r + b.r, layout);
      }
    }
  }
});

test("vertical spread changes a community's proportions without changing its evidence", () => {
  const group = Array.from({ length: 12 }, (_, i) => "n" + i);
  const graph = model(group, group.flatMap((id, i) => group.slice(i + 1).map(other => [id, other])));
  const base = select(graph, { layout: "constellation", limit: 20 });
  const stages = [0, 50, 100].map(unfold => present(base, "night", { ...tuning, unfold }));
  const scenes = stages.map(positionsFor);
  const extent = (s, k) => Math.max(...s.points.map(p => p[k])) - Math.min(...s.points.map(p => p[k]));
  for (const [i, s] of scenes.entries()) {
    assert.deepEqual(indices(stages[i]), indices(base));
    assert.deepEqual([...stages[i].memberships], [...stages[0].memberships]);
    assert.deepEqual([s.width, s.height], [scenes[0].width, scenes[0].height]);
    assert.ok(s.points.every(p => Number.isFinite(p.x + p.y) && p.x >= p.r && p.y >= p.r));
  }
  assert.ok(extent(scenes[2], "y") > 1.5 * extent(scenes[2], "x"));
  assert.ok(extent(scenes[1], "x") < extent(scenes[0], "x"));
  assert.ok(extent(scenes[1], "x") > extent(scenes[2], "x"));
  assert.equal(readSettings({ tuning: {} }).tuning.unfold, 0);
  assert.throws(() => readSettings({ tuning: { unfold: 101 } }));
});

test("a pin tugs direct neighbors and stronger tension increases their response", () => {
  const g = model(["a", "b", "c", "d", "lone"], [["a","b"], ["b","c"], ["c","d"], ["a","a"]]);
  const base = select(g, {layout:"constellation"});
  const offset = attraction => {
    const t = { ...tuning, attraction };
    const original = positionsFor(present(base, "night", t));
    const a = original.byId.get("a");
    const pin = new Map([["a", { x: (a.x + 25) / original.width, y: a.y / original.scene }]]);
    const pinned = positionsFor(present(base, "night", t, [], pin));
    const delta = id => pinned.byId.get(id).x - original.byId.get(id).x;
    assert.ok(Math.abs(delta("a") - 25) < .001);
    assert.equal(delta("lone"), 0);
    assert.equal(delta("d"), 0);
    assert.ok(delta("b") > 0);
    return delta("b");
  };
  assert.ok(offset(190) > offset(10));
});

test("light belongs to connected records and never creates new visual records", () => {
  const g = model(["a", "b", "c", "d"], [["a", "b"], ["b", "c"], ["c", "c"]]);
  const base = select(g, {layout: "constellation"});
  for (const name of ["night", "paper", "mono", "charcoal"]) {
    const shaded = paletteFor(name).point === "print";
    const standard = draw(g, present(base, name));
    assert.equal(standard.includes('data-lamp='), !shaded);
    const visible = draw(g, present(base, name, { ...tuning, blur: 12, glow: 60, wash: 60 }));
    assert.equal((visible.match(/class="node-dot"/g) || []).length, 4);
    assert.deepEqual([...new Set([...visible.matchAll(/data-lamp="(\d+)"/g)].map(m => +m[1]))].sort(), [1,2,3]);
    assert.match(visible, /feGaussianBlur/);
    assert.doesNotMatch(visible, /NaN|Infinity/);
    assert.doesNotMatch(draw(g, present(base, name, { ...tuning, glow: 0, wash: 0 })), /data-lamp|feGaussianBlur/);
    if (paletteFor(name).point || name !== "night") assert.doesNotMatch(visible, /class="glint"/);
  }
  assert.equal(readSettings({ theme: "blueprint" }).theme, "blueprint");
  assert.equal(paletteFor("blueprint").point, undefined);
  assert.ok(paletteFor("blueprint").heading);
  assert.throws(() => readSettings({ tuning: { blur: -1 } }));
});
test("changing paper, light or ink keeps all stars and geometry, with a single visible core", () => {
  const ids = Array.from({length:34}, (_, i) => "n" + i);
  const g = model(ids, ids.flatMap((n,i) => [1,2,3].map(delta => [n,ids[(i + delta) % ids.length]])));
  const base = select(g, { layout:"constellation", limit:null });
  const regular = present(base, "night");
  const coords = view => positionsFor(view).points.map(p => [p.node.id,p.x,p.y,p.r]);
  const expected = coords(regular);
  for (const theme of ["night","paper","mono","charcoal"]) {
    const p = paletteFor(theme), view = present(base, theme);
    const s = draw(g, view);
    assert.deepEqual(coords(view), expected);
    assert.equal((s.match(/class="node-dot"/g) || []).length, ids.length);
    assert.deepEqual(drawnEdges(s), indices(base));
    if (p.point) {
      assert.doesNotMatch(s, /class="glint"/);
      assert.equal(s.includes('fill="url(#light-'), p.point === "light");
      assert.equal(s.match(/marker-end=/g).length, g.edges.length);
      assert.match(s, /markerWidth="5.6"/);
      assert.match(s, /id="active-observed"[^>]+markerWidth="8"/);
      for (const [_, target] of s.matchAll(/url\(#([\w-]+)\)/g)) assert.ok(s.includes('id="' + target + '"'));
    }
    if (p.mono) {
      const colors = [...s.matchAll(/(?:fill|stroke|stop-color)="#([a-f0-9]{6})"/gi)];
      assert.ok(colors.length);
      for (const [,c] of colors) assert.equal(c, c.slice(0,2).repeat(3));
    }
  }
});
test("separate print shading preserves the night effect and accepts only valid saved steps", () => {
  assert.equal(readSettings({theme:"paper"}).tuning.wash,0);
  assert.throws(() => readSettings({tuning:{wash:12}}));
  const settings = readSettings({tuning:{glow:40,wash:15}});
  assert.equal(settings.tuning.glow,40);
  assert.deepEqual(readSettings(settings),settings);
});
test("legacy intensity, selected preset and explicit print settings keep their own meanings", () => {
  const legacy = readSettings({theme:"paper", tuning:{glow:100,spread:200}});
  assert.equal(legacy.tuning.wash,100);
  assert.equal(legacy.tuning.spread,200);
  assert.equal(readSettings({theme:"mono",tuning:{glow:80,wash:0}}).tuning.wash,0);
  assert.equal(readSettings({theme:"charcoal",tuning:presets.islands.values}).tuning.wash,80);
  assert.throws(() => readSettings({theme:"mono", tuning:{glow:80,wash:null}}));
});
test("a large count of duplicates cannot shrink a sparse arrow into its stroke", () => {
  const g = model(["a","b","c","d"], [...Array(81).fill(["a","b"]),["c","d"]]);
  const base = select(g,{layout:"constellation"});
  for (const weight of [100,200]) {
    const svg = draw(g,present(base,"night",{ ...tuning, weight }));
    assert.equal(svg.match(/marker-end=/g).length,2);
    assert.match(svg,/markerWidth="8"/);
    assert.doesNotMatch(svg,/markerWidth="5\.6"/);
  }
});

const wheel = { deltaMode: 0, deltaX: 0, deltaY: 100, timeStamp: 200 };

test("a modifier requests anchored zoom without changing speed or direction", () => {
  for (const deltaY of [-120, -1, 0.25, 30, 160]) {
    const plain = { ...wheel, deltaY };
    const factor = wheelFactor(plain, 1, 650);
    assert.equal(factor > 1, deltaY < 0);
    for (const modifier of ["metaKey", "ctrlKey"]) {
      const modified = { ...plain, [modifier]: true };
      assert.equal(wheelFactor(modified, 1, 650), factor);
      for (const device of ["auto", "mouse", "trackpad"]) {
        for (const framed of [false, true]) assert.equal(wheelIntent(modified, device, framed), "zoom");
      }
    }
  }
});

test("embedded drawings yield ordinary scrolling to their document", () => {
  for (const device of ["auto", "mouse", "trackpad"]) {
    for (const deltaMode of [0, 1, 2]) {
      assert.equal(wheelIntent({ ...wheel, deltaMode }, device, true), "scroll");
      assert.equal(wheelIntent({ ...wheel, deltaX: 4, deltaY: 0 }, device, true), "scroll");
    }
  }
  assert.equal(wheelIntent({ ...wheel, deltaY: 0, ctrlKey: true }, "mouse", false), "scroll");
});

test("explicit input wins and automatic gestures do not change intent in their tail", () => {
  const fine = { ...wheel, deltaY: 3 };
  const track = { time: 150, intent: "pan" };
  const detent = { time: 150, intent: "zoom" };
  assert.equal(wheelIntent(wheel, "auto", false), "zoom");
  assert.equal(wheelIntent(fine, "auto", false), "pan");
  assert.equal(wheelIntent(wheel, "auto", false, track), "pan");
  assert.equal(wheelIntent(fine, "auto", false, detent), "zoom");
  assert.equal(wheelIntent(wheel, "auto", false, { ...track, time: 0 }), "zoom");
  assert.equal(wheelIntent({ ...fine, deltaMode: 1 }, "auto", false), "zoom");
  assert.equal(wheelIntent({ ...wheel, deltaX: 6 }, "auto", false), "pan");
  assert.equal(wheelIntent(fine, "mouse", false, track), "zoom");
  assert.equal(wheelIntent(wheel, "trackpad", false, detent), "pan");
});

test("wheel sensitivity respects line and page units and bounds unusually large deltas", () => {
  assert.equal(wheelFactor({ ...wheel, deltaMode: 1, deltaY: 3 }, 1, 700),
    wheelFactor({ ...wheel, deltaY: 48 }, 1, 700));
  assert.equal(wheelFactor({ ...wheel, deltaMode: 2, deltaY: 1 }, 1, 100), wheelFactor(wheel, 1, 700));
  assert.ok(wheelFactor(wheel, 2, 700) < wheelFactor(wheel, 1, 700));
  assert.ok(wheelFactor(wheel, .25, 700) > wheelFactor(wheel, 1, 700));
  assert.ok(Math.abs(1 - wheelFactor(wheel, 1, 700) * wheelFactor({ ...wheel, deltaY:-100 }, 1, 700)) < 1e-12);
  assert.equal(wheelFactor({ ...wheel, deltaY:-50000 }, 1, 700), Math.exp(.5));
});
