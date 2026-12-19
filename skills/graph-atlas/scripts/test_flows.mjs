import { test } from "node:test";
import assert from "node:assert/strict";
import { flowLayout } from "../assets/flows.mjs";
import { indexGraph } from "../assets/model.mjs";
import { paletteFor } from "../assets/themes.mjs";

const node = (id, label, kind, group) => ({ id, label, kind, data: group ? { group } : {} });
const edge = (from, to, label, status = "observed") => ({ from, to, label, status });
const history = indexGraph({
  view: "git", lang: "en",
  nodes: [
    node("root", "Start", "commit"),
    node("candidate", "Explore retry", "commit"),
    node("baseline", "Prepare merge", "commit"),
    { ...node("merged", "Accept retry", "commit"), data: { hash: "a918ef3", ref: "release<&>" } }
  ],
  edges: [edge("root", "candidate", "ancestor"), edge("root", "baseline", "ancestor"),
    edge("baseline", "merged", "first parent"), edge("candidate", "merged", "merged", "confirmed")]
});
const handoff = indexGraph({
  view: "swimlane", lang: "en",
  nodes: [node("request", "Send", "start", "Client"), node("check", "Valid?", "decision", "Review & QA"),
    node("save", "Record", "process", "Storage"), node("finish", "Return", "end", "Client")],
  edges: [edge("request", "check", "Submit"), edge("check", "save", "Yes", "confirmed"),
    edge("save", "finish", "Reply"), edge("check", "request", "No", "inferred"),
    edge("save", "save", "Recheck", "proposed"), edge("check", "finish", "Skip"),
    edge("request", "check", "Submit again")]
});
const causes = indexGraph({
  view: "fishbone", lang: "en",
  nodes: [node("effect", "Late response", "effect"), node("a", "Pool waits", "cause", "Resources"),
    node("b", "Read pressure", "cause", "Resources"), node("c", "Long backoff", "cause", "Retries"),
    node("d", "Payload > limit", "cause", "Sizes")],
  edges: [edge("c", "effect", "might affect", "inferred"), edge("a", "effect", "coincides with"),
    edge("d", "effect", "could increase", "proposed"), edge("b", "effect", "increases", "confirmed")]
});

function render(graph, { theme = "paper", narrow = false, focus } = {}) {
  return flowLayout(graph, { layout: graph.view, nodes: graph.nodes, edges: graph.edges,
    paint: paletteFor(theme), narrow, focus });
}

const group = (svg, type, id) => svg.split(`<g data-${type}="${id}">`)[1].split("</g>")[0];
const path = (svg, index) => group(svg, "edge", index).match(/<path d="([^"]+)"/)[1];
const lane = (svg, number) => Number(group(svg, "node", number).match(/<circle cx="([\d.]+)"/)[1]);
const labels = svg => Array.from(svg.matchAll(/<text [^>]*>([^<]*)<\/text>/g), m => m[1]);

test("Git honors first-parent order across a fork and a merge, without inventing ref names", () => {
  const { content } = render(history);
  assert.equal(lane(content, 1), lane(content, 3));
  assert.equal(lane(content, 3), lane(content, 4));
  assert.notEqual(lane(content, 2), lane(content, 4));
  assert.match(path(content, 0), /C/);
  assert.match(path(content, 3), /C/);
  assert.match(path(content, 2), /^M[\d.]+ [\d.]+V[\d.]+$/);
  const merge = group(content, "node", 4);
  assert.match(merge, /Parents\s+#3\s+·\s+#2/);
  assert.match(merge, /a918ef3.+Ref release&lt;&amp;&gt;/);
  assert.doesNotMatch(content, /master|main|HEAD|Lane /);
  const reversed = indexGraph({ ...history, edges: [history.edges[0], history.edges[1], history.edges[3], history.edges[2]] });
  const other = render(reversed).content;
  assert.equal(lane(other, 1), lane(other, 2));
  assert.notEqual(lane(other, 3), lane(other, 4));
  assert.match(group(other, "node", 4), /Parents\s+#2\s+·\s+#3/);
});

test("authored session lanes keep unrelated entries clear of an ancestry edge", () => {
  const graph = indexGraph({ view: "git", lang: "en", nodes: [
    node("a", "Session", "revision", "Plan"), node("b", "Session", "revision", "Plan"),
    node("c", "Review", "revision", "Reviewers"), node("d", "Resume", "revision", "Plan")],
    edges: [edge("a", "c", "delegated"), edge("a", "d", "resumed"), edge("c", "d", "returned")] });
  const { content } = render(graph);
  assert.equal(lane(content, 1), lane(content, 4));
  assert.notEqual(lane(content, 3), lane(content, 4));
  assert.equal((path(content, 1).match(/C/g) || []).length, 2);
  assert.match(group(content, "node", 3), /Lane Reviewers/);
  assert.match(group(content, "edge", 0), /#1 Session → Review/);
  assert.doesNotMatch(content, /Ref |commit|HEAD/);
});

test("a multi-parent merge keeps simultaneous branches and destination tips separate", () => {
  const parents = ["a", "b", "c", "d"];
  const graph = indexGraph({ view: "git", nodes: ["root", ...parents, "merge"].map(id => node(id, id, "commit")),
    edges: [...parents.map(id => edge("root", id, "parent of")), ...parents.map(id => edge(id, "merge", "parent of"))] });
  for (const narrow of [false, true]) {
    const { content } = render(graph, { narrow });
    assert.equal(new Set(parents.map((_, i) => lane(content, i + 2))).size, parents.length);
    const tips = parents.slice(1).map((_, i) => path(content, i + 5).split(" ").slice(-2).join(" "));
    assert.equal(new Set(tips).size, tips.length);
    assert.match(group(content, "node", 6), /Parents\s+#2\s+·\s+#3\s+·\s+#4\s+·\s+#5/);
  }
});

test("swimlanes have stable actor columns, directed handoffs, labeled returns and distinct self-calls", () => {
  const { content } = render(handoff);
  const x = number => Number(group(content, "node", number).match(/<rect x="([\d.]+)"/)[1]);
  assert.equal(x(1), x(4));
  assert.ok(x(3) > x(1));
  assert.match(group(content, "node", 2), /<polygon points=/);
  assert.equal(labels(content).filter(name => name === "Client").length, 1);
  assert.ok(labels(content).includes("Review &amp; QA"));
  for (const e of handoff.edges) assert.ok(labels(group(content, "edge", e.index)).includes(e.label));
  const coordinates = index => path(content, index).match(/^M([\d.]+) ([\d.]+).*L([\d.]+) ([\d.]+)$/).slice(1).map(Number);
  const [x1, y1, x2, y2] = coordinates(0);
  assert.ok(x1 < x2 && y1 < y2);
  const [, from, , to] = coordinates(3);
  assert.ok(from > to);
  const [sx, sy, tx, ty] = coordinates(4);
  assert.ok(Math.abs(sx - tx) <= 2 && sy !== ty);
  assert.match(path(content, 4), /H.*V.*L/);
  assert.notEqual(path(content, 0), path(content, 6));
  assert.match(group(render(handoff, { focus: "request" }).content, "node", 1), /start-outline" visibility="visible"/);
});

test("long return captions clear the full decision and wrapped text fits a rounded terminal", () => {
  const graph = indexGraph({ ...handoff,
    nodes: handoff.nodes.map(n => n.kind === "start" ? { ...n, label: "W".repeat(120) } : n),
    edges: [...handoff.edges, edge("check", "request", "Return for review ".repeat(9).trim())] });
  const { content } = render(graph, { narrow: true });
  const diamond = group(content, "node", 2).match(/points="([^"]+)"/)[1];
  const minX = Math.min(...diamond.split(" ").map(pair => Number(pair.split(",")[0])));
  for (const index of [3, graph.edges.length - 1]) {
    const [, x, width] = group(content, "edge", index).match(/<rect x="([\d.]+)"[^>]+ width="([\d.]+)"/);
    assert.ok(Number(x) + Number(width) < minX);
  }
  const start = group(content, "node", 1);
  const [, top, w, h] = start.match(/<rect x="[\d.]+" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"/).map(Number);
  for (const [, y, line] of start.matchAll(/<text [^>]*y="([\d.]+)"[^>]*>(W+)<\/text>/g)) {
    const yRatio = (Number(y) + 4 - top - h / 2) / (h / 2);
    assert.ok(line.length * 16 * .95 <= w * Math.sqrt(1 - yRatio ** 2));
  }
});

test("fishbone groups causes and keeps each claim attached to its own evidence, even after reordering", () => {
  const { content } = render(causes);
  assert.equal(labels(content).filter(t => t === "Resources").length, 1);
  assert.match(group(content, "node", 1), /Effect\s+#1/);
  for (const [n, status, relation] of [[2, "Observed", "coincides with"], [3, "Confirmed", "increases"],
    [4, "Inferred", "might affect"], [5, "Proposed", "could increase"]]) {
    assert.deepEqual(labels(group(content, "node", n)).slice(0, 2), ["#" + n, status]);
    assert.equal(labels(group(content, "node", n)).at(-1), relation);
  }
  assert.match(group(content, "edge", 2), /Payload &gt; limit → Late response · could increase · Proposed/);
  const narrow = render(causes, { narrow: true });
  assert.match(content, /^<path d="M[\d.]+ [\d.]+H/);
  assert.match(narrow.content, /^<path d="M[\d.]+ [\d.]+V/);
  assert.ok(narrow.width <= 480);
  const hypotheses = indexGraph({ ...causes, edges: causes.edges.map(e => ({ ...e, status: "proposed" })) });
  assert.doesNotMatch(render(hypotheses).content, /Confirmed|tip-confirmed/);
});

for (const graph of [history, handoff, causes]) {
  test(`${graph.view} preserves geometry, semantics and selection in each palette`, () => {
    const clean = svg => svg.replace(/="#[0-9a-f]{6}"/g, '="paint"');
    const before = JSON.stringify(graph);
    assert.ok(render(graph, { narrow: true }).width < render(graph).width);
    for (const narrow of [false, true]) {
      const expected = render(graph, { narrow });
      assert.deepEqual(render(graph, { narrow }), expected);
      assert.deepEqual(expected.annotations, []);
      for (const theme of ["paper", "night", "mono", "charcoal", "blueprint"]) {
        const { content, width, height } = render(graph, { theme, narrow });
        assert.doesNotMatch(content, /NaN|Infinity|undefined|<script/);
        assert.equal(width, expected.width);
        assert.equal(height, expected.height);
        assert.equal(clean(content), clean(expected.content));
        assert.equal((content.match(/<g data-node=/g) || []).length, graph.nodes.length);
        assert.equal((content.match(/<g data-edge=/g) || []).length, graph.edges.length);
        assert.equal((content.match(/marker-end=/g) || []).length, graph.edges.length);
        const paint = paletteFor(theme);
        for (const e of graph.edges) {
          const mark = group(content, "edge", e.index);
          assert.ok(mark.includes(`marker-end="url(#tip-${e.status})"`));
          assert.ok(mark.includes(`stroke-dasharray="${paint.patterns[e.status] || "none"}"`));
        }
        for (const n of graph.nodes) {
          const focused = render(graph, { theme, narrow, focus: n.id });
          assert.equal(focused.height, height);
          assert.equal(focused.width, width);
          assert.ok(group(focused.content, "node", n.number).includes(`stroke="${paint.clay}"`));
        }
      }
    }
    assert.equal(JSON.stringify(graph), before);
  });

  test(`${graph.view} wraps long source text without losing identifiers or accepting SVG markup`, () => {
    const long = "처리_대기-" + "WideWWWline".repeat(9) + "-끝";
    const altered = indexGraph({ ...graph, lang: "ko",
      nodes: graph.nodes.map(n => ({ ...n, label: long + "<script>",
        data: { ...n.data, group: n.data.group ? n.data.group + long + "&" : undefined } })),
      edges: graph.edges.map(e => ({ ...e, label: long + '"<tag>' })) });
    for (const narrow of [false, true]) {
      const art = render(altered, { narrow });
      assert.ok(art.height > render(graph, { narrow }).height);
      assert.doesNotMatch(art.content, /<script>|<tag>|NaN|Infinity|undefined|…/);
      assert.match(art.content, /&quot;&lt;tag&gt;/);
      assert.match(art.content, /관측/);
      for (const n of altered.nodes) {
        assert.ok(labels(group(art.content, "node", n.number)).join("").includes(long + "&lt;script&gt;"));
      }
    }
  });
}
