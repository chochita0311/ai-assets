import { test } from "node:test";
import assert from "node:assert/strict";
import { indexGraph } from "../assets/model.mjs";
import { paletteFor } from "../assets/themes.mjs";
import { workLayout } from "../assets/work.mjs";

const node = (label, data, detail) => ({ label, data, detail });
const edge = (a, b, status = "observed") => ({
  from: "n" + a, to: "n" + b, label: "requires <review> & approval", status
});
const task = (name, start, end = start, group) => node(name, { start, end, group });
const capability = (name, stage, visibility) => node(name, { stage, visibility });
const scenario = (layout, data, edges = []) => indexGraph({
  view: layout, lang: "en", edges,
  nodes: data.map((n, i) => ({ ...n, id: "n" + (i + 1), kind: "process", source: "sample" }))
});
const render = (graph, narrow = false, theme = "paper") => workLayout(graph, {
  layout: graph.view, nodes: graph.nodes, edges: graph.edges, paint: paletteFor(theme), narrow, focus: "n2"
});
const group = (svg, n) => svg.split(`<g data-node="${n}">`)[1].split("</g>")[0];
const ids = (svg, kind) => [...svg.matchAll(new RegExp(`data-${kind}="(\\d+)"`, "g"))].map(m => Number(m[1]));
const attrs = tag => Object.fromEntries([...tag.matchAll(/([a-z-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
const shapes = (svg, tag) => [...svg.matchAll(new RegExp(`<${tag} [^>]*>`, "g"))].map(m => attrs(m[0]));
const arrows = svg => shapes(svg, "path").filter(p => p["marker-end"]);
const structure = svg => svg.replace(/="#[0-9a-f]{6}"/g, '="color"');
const close = (actual, expected) => assert.ok(Math.abs(actual - expected) < .00001, `${actual} ≈ ${expected}`);
const long = "공급<대상>&'작업' \"review\" " + "WWWW_긴이름".repeat(12);

const schedule = scenario("gantt", [
  task("First", "2024-02-28", "2024-03-01", "Design"),
  task(long, "2024-02-29"), task("Approval", "2024-03-09", "2024-03-11"),
  task("Release", "2024-03-15")
], [edge(1, 3), edge(2, 3, "confirmed"), edge(3, 4, "inferred"), edge(1, 4, "proposed")]);
const board = scenario("kanban", [
  node("First", { state: "Review", group: "Quality" }, "Check the receipt"),
  node(long, { state: "Queued" }), node("Second", { state: "Review" }),
  node("Third", { state: "__proto__", group: long }, long)
]);
const journey = scenario("journey", [-2, 0, 2, -1, 1].map((value, i) => node(i === 1 ? long : "Step " + i,
  { action: "Action " + i, touchpoint: "Screen " + i, value, pain: i === 2 ? "Wait" : undefined })));
const service = scenario("blueprint-service", ["Visit", long, "Leave"].map(label => node(label, {
  action: "Ask", front: "Reply", back: "Review", support: "Archive"
})));
const map = scenario("wardley", [
  capability("Search", 1, 100), capability(long, 2, 55), capability("Search", 2, 55),
  capability("Metrics", 2, 54), capability("Billing", 3, 23), capability("Power", 4, 0)
], [edge(1, 2), edge(2, 3, "confirmed"), edge(3, 2), edge(2, 4, "inferred"),
  edge(5, 6), edge(5, 6, "proposed"), edge(6, 5), edge(1, 6)]);

for (const graph of [schedule, board, journey, service, map]) {
  test(graph.view + " preserves identity, labels, paths and selection in every palette", () => {
    for (const narrow of [false, true]) {
      const art = render(graph, narrow);
      const { content, width, height } = art;
      assert.deepEqual(render(graph, narrow), art);
      assert.ok(Number.isInteger(width) && Number.isInteger(height));
      assert.deepEqual(art.annotations, []);
      assert.deepEqual(ids(content, "node").sort((a, b) => a - b), graph.nodes.map(n => n.number));
      assert.deepEqual(ids(content, "edge"), graph.edges.map(e => e.index));
      assert.deepEqual(arrows(content).map(p => p["marker-end"]), graph.edges.map(e => `url(#tip-${e.status})`));
      assert.match(content, /공급&lt;대상&gt;&amp;&#39;작업&#39; &quot;review&quot;/);
      assert.doesNotMatch(content, /NaN|undefined|Infinity|<대상>|<review>|…/);
      for (const r of shapes(content, "rect")) {
        assert.ok(+r.x >= 0 && +r.width > 0 && +r.x + +r.width <= width);
        assert.ok(+r.y >= 0 && +r.height > 0 && +r.y + +r.height <= height);
      }
      for (const line of shapes(content, "text")) {
        assert.ok(+line.x >= 0 && +line.x <= width);
        assert.ok(+line.y >= +line["font-size"] && +line.y < height);
      }
      for (const name of ["paper", "night", "blueprint", "mono", "charcoal"]) {
        const painted = render(graph, narrow, name);
        assert.equal(painted.width, width);
        assert.equal(painted.height, height);
        assert.equal(structure(painted.content), structure(content));
        assert.ok(group(painted.content, 2).includes(`stroke="${paletteFor(name).clay}"`));
      }
    }
    assert.ok(render(graph, true).width < render(graph).width);
  });
}

test("the inclusive UTC axis preserves one-day tasks, leap days and dates crossing a clock change", () => {
  for (const narrow of [false, true]) {
    const { content } = render(schedule, narrow);
    const bar = n => shapes(group(content, n), "rect")[1];
    const day = +bar(2).width;
    close(+bar(2).x - +bar(1).x, day);
    close(+bar(1).width, 3 * day);
    close(+bar(3).width, 3 * day);
    close(+bar(4).x - +bar(1).x, 16 * day);
    assert.match(content, /2024-02-28 – 2024-03-01/);
    assert.match(content, /Owner · Design/);
    assert.doesNotMatch(group(content, 2), /Owner/);
    assert.match(content, /requires &lt;review&gt; &amp; approval · Confirmed/);
    const links = arrows(content);
    assert.deepEqual(links.map(p => p["stroke-dasharray"]), ["none", "11 3 2 3", "7 5", "2 5"]);
    for (const [i, e] of schedule.edges.entries()) {
      const src = bar(schedule.byId.get(e.from).number), dst = bar(schedule.byId.get(e.to).number);
      close(+links[i].d.match(/^M([\d.]+)/)[1], +src.x + +src.width);
      close(+links[i].d.match(/L([\d.]+) [\d.]+$/)[1], +dst.x - 1);
    }
  }
  const one = render(scenario("gantt", [task("Leap", "2024-02-29")]));
  assert.ok(+shapes(group(one.content, 1), "rect")[1].width > 0);
  assert.deepEqual(arrows(one.content), []);
  const year = render(scenario("gantt", [
    task("Year", "2024-01-01", "2024-12-31"), task("Day", "2024-12-31")
  ]));
  const duration = n => +shapes(group(year.content, n), "rect")[1].width;
  close(duration(1), 366 * duration(2));
  assert.ok(duration(2) >= 3);
});

test("Gantt allows input rows out of date order and routes long links outside a blocking task", () => {
  const graph = scenario("gantt", [task("End", "2026-03-04"), task("Full", "2026-03-01", "2026-03-04"),
    task("Start", "2026-03-01")], [edge(3, 1), edge(3, 1, "proposed")]);
  const { content, width } = render(graph);
  const middle = shapes(group(content, 2), "rect")[1];
  const paths = arrows(content).map(p => p.d);
  assert.equal(new Set(paths).size, 2);
  for (const d of paths) {
    const horizontal = [...d.matchAll(/H([\d.]+)/g)].map(m => +m[1]);
    assert.ok(Math.max(...horizontal) > +middle.x + +middle.width);
    assert.ok(Math.max(...horizontal) < width);
  }
});

test("Kanban groups by first state appearance, then by input order, including notes and owner", () => {
  const { content } = render(board);
  assert.deepEqual(ids(content, "node"), [1, 3, 2, 4]);
  const card = n => shapes(group(content, n), "rect")[0];
  assert.equal(card(1).x, card(3).x);
  assert.ok(+card(1).y + +card(1).height < +card(3).y);
  assert.ok(+card(1).x < +card(2).x && +card(2).x < +card(4).x);
  assert.match(content, />__proto__<\/text>/);
  assert.match(group(content, 1), /Check the receipt/);
  assert.match(group(content, 1), /Owner · Quality/);
  assert.doesNotMatch(group(content, 3), /Owner/);
});

test("journey preserves all five ordered responses and never invents links or pain points", () => {
  const { content } = render(journey);
  assert.deepEqual(ids(content, "node"), [1, 2, 3, 4, 5]);
  const cy = n => +shapes(group(content, n), "circle")[0].cy;
  assert.ok(cy(1) > cy(4) && cy(4) > cy(2) && cy(2) > cy(3));
  assert.match(group(content, 3), />\+2<\/text>/);
  assert.match(group(content, 3), /Wait/);
  assert.match(content, /Pain point/);
  const single = render(scenario("journey", [journey.nodes[0]]));
  assert.doesNotMatch(single.content, /Pain point|marker-end|data-edge/);
  assert.match(single.content, /Action 0/);
  assert.match(single.content, /Screen 0/);
});

test("service stages keep the visibility boundary between frontstage and backstage", () => {
  for (const narrow of [false, true]) {
    const { content } = render(service, narrow);
    for (const n of [1, 2, 3]) {
      const body = group(content, n);
      assert.match(body, /Ask.*Reply.*stroke-dasharray="9 4".*Review.*Archive/);
    }
    assert.doesNotMatch(content, /marker-end|data-edge|Touchpoint|Sentiment/);
  }
});

test("Wardley coordinates can coincide, while labels and directed dependency records remain distinct", () => {
  for (const narrow of [false, true]) {
    const { content } = render(map, narrow);
    const point = n => shapes(group(content, n), "circle").find(c => c["data-position"] === "true");
    assert.match(content, /Genesis.*Custom-built.*Product.*Commodity/);
    assert.deepEqual(point(2), point(3));
    assert.equal(point(3).cx, point(4).cx);
    assert.ok(+point(3).cy < +point(4).cy);
    assert.ok(+point(1).cx < +point(2).cx && +point(2).cx < +point(5).cx && +point(5).cx < +point(6).cx);
    close(+point(3).cy, +point(1).cy + .45 * (+point(6).cy - +point(1).cy));
    assert.match(content, /#2 → #3/);
    assert.match(content, /#3 → #2/);
    assert.match(group(content, 3), /#3 Search/);
    assert.equal(new Set(arrows(content).map(p => p.d)).size, map.edges.length);
    assert.match(arrows(content)[1].d, /C/);
    const crowded = render(scenario("wardley", Array.from({ length: 24 }, (_, i) =>
      capability("Resource " + i, 1, i))), narrow);
    const labels = [...crowded.content.matchAll(/<text [^>]*y="([\d.]+)"[^>]*>([A-X])<\/text>/g)]
      .filter((_, i) => i % 2 === 0).map(m => +m[1]);
    assert.equal(labels.length, 24);
    assert.ok(labels.every((y, i) => !i || labels[i - 1] - y >= 24));
  }
});
