import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {indexGraph, project} from "../assets/model.mjs";
import {present} from "../assets/geometry.mjs";
import {elbows} from "../assets/svg.mjs";
import {draw} from "../assets/diagram.mjs";
import {paletteFor} from "../assets/themes.mjs";

function example(name) {
  const raw = JSON.parse(readFileSync(new URL("../assets/examples/" + name + ".json", import.meta.url)));
  const graph = indexGraph({...raw,warnings:[]});
  const view = present(project(graph,{ layout:graph.view, limit:null, direction:"both", depth:1 }),"paper");
  return { graph, view };
}
const ids = (s, attr) => Array.from(s.matchAll(new RegExp("data-" + attr + '="([0-9,]+)"','g')),m => m[1]);
const width = svg => Number(svg.match(/<svg[^>]+width="([0-9]+)"/)[1]);

test("compact flow and message routes change only the interactive reader", () => {
  for (const name of ["decision", "retry"]) {
    const {graph, view} = example(name);
    const compact = {...view,scaleType:2};
    const large = draw(graph, view, false), small = draw(graph, compact, false);
    assert.ok(width(small) <= 510 && width(large) > 730);
    assert.deepEqual(ids(small,"node"), ids(large,"node"));
    assert.deepEqual(ids(small,"edge"), ids(large,"edge"));
    assert.equal(draw(graph, view), draw(graph, compact));
    assert.doesNotMatch(small, /NaN|undefined|Infinity/);
    for (const theme of ["night","mono","charcoal"]) {
      assert.equal(width(draw(graph, {...view,theme},false)), width(large));
      assert.equal(width(draw(graph, {...compact,theme},false)), width(small));
      assert.equal(draw(graph, {...view,theme}), draw(graph, {...compact,theme}));
    }
  }
});
test("sequence stamps are occurrence numbers, including the loop", () => {
  const {graph,view} = example("retry");
  const graphic = draw(graph,view,false);
  const stamps = [...graphic.matchAll(/>(\d\d)<\/text>/g)].map(m => Number(m[1]));
  assert.deepEqual(stamps,graph.edges.map(e => e.index + 1));
  assert.equal((graphic.match(/marker-end/g) || []).length, graph.edges.length);
});
test("rounding an elbow honors short segments, straight links and the endpoint", () => {
  assert.equal(elbows([[1,1],[1,1],[1,16],[1,16]]),"M1 1L1 16");
  assert.match(elbows([[20,20],[22,20],[22,21],[27,21]]),/^M20 20H21\.58Q.*L27 21$/);
});
test("stacked schemas keep cardinalities and parent-side ports", () => {
  const table = id => ({ id,kind:"table",label:id,source:"items.sql",fields:[
    {name:"key",type:"INT",keys:id==="orders"?["PK"]:["FK"]}] });
  const graph = indexGraph({view:"erd",lang:"en",title:"Order keys",summary:"Example",warnings:[],
    nodes:["orders","lines","payments"].map(table), edges:["lines","payments"].map(from=>({
      from,to:"orders",label:"key",source:"items.sql",status:"observed",detail:"children",
      fk:{from:["key"],to:["key"],children:"0..*",parents:"1"}
    }))});
  const view = present(project(graph, {layout:"erd", limit:null, direction:"both", depth:1}),"paper");
  const small = draw(graph,{...view,scaleType:2},false);
  assert.ok(width(small) < 510);
  assert.equal((small.match(/0\.\.\* → 1/g)||[]).length,2);
  assert.equal((small.match(/marker-end/g)||[]).length,2);
  assert.equal((small.match(/class="role-ink"/g)||[]).length,3);
  assert.equal(draw(graph,view), draw(graph,{...view,scaleType:2}));
});

// Keep the view and its labels intact when comparing paint. Only decorative
// light, color values and the resolved skin identifier may differ.
function structure(svg) {
  return svg.replace(/<defs><radialGradient\b.*?<\/defs>/gs, "")
    .replace(/<g class="starlight"[^>]*>.*?<\/g>/gs, "")
    .replace(/ data-theme="[^"]+"/g, "")
    .replace(/ (fill|stroke|data-ink)="(?:#[0-9a-f]{6}|url\(#(?:lead|light)-[0-9a-f]{6}\))"/g,
      (_, attribute) => ` ${attribute}="color"`)
    .replace(/(class="node-dot" [^>]*?)stroke="none"/g, (_, start) => start + 'stroke="color"')
    .replace(/ opacity="[0-9.]+"/g, "");
}

function sameLayout(graph, view) {
  for (const [framed, scaleType] of [[false, 1], [false, 2], [true, 1]]) {
    const render = theme => draw(graph, { ...view, theme, scaleType }, framed);
    const paper = render("paper");
    assert.match(paper, /data-node=/);
    assert.match(paper, /data-edge=/);
    const expected = structure(paper);
    for (const theme of ["night", "mono", "charcoal"]) {
      const svg = render(theme);
      assert.notEqual(svg, paper);
      assert.doesNotMatch(svg, /NaN|undefined|Infinity/);
      assert.equal(structure(svg), expected, `${view.layout} · ${theme} · ${framed ? "export" : "reader " + scaleType}`);
    }
  }
}

test("flowchart, sequence and ERD share one format per view in the reader and export", () => {
  for (const name of ["decision", "retry"]) {
    const { graph, view } = example(name);
    sameLayout(graph, view);
  }
  const nodes = ["lines", "orders"].map((id, i) => ({
    id, label: id, kind: "table", source: "example.sql",
    fields: ["store", "order_id"].map(name => ({ name, type: "INTEGER", keys: i ? ["PK"] : ["PK", "FK"] }))
  }));
  const keys = ["store", "order_id"];
  const graph = indexGraph({ view: "erd", lang: "en", title: "Order keys", summary: "Example", warnings: [], nodes,
    edges: [{ from: "lines", to: "orders", source: "example.sql", label: "order", status: "observed",
      fk: { from: keys, to: keys, parents: "1", children: "0..*", delete: "CASCADE", update: "RESTRICT" } }] });
  sameLayout(graph, project(graph, { layout: "erd", direction: "both", depth: 1 }));
});

test("a selected participant or step keeps its emphasis across exported palettes", () => {
  for (const name of ["retry", "decision"]) {
    const { graph, view } = example(name);
    for (const n of graph.nodes) {
      for (const theme of ["paper", "night", "mono", "charcoal"]) {
        const svg = draw(graph, { ...view, initial: n.id, theme });
        const group = svg.split(`data-node="${n.number}"`)[1].split("</g>")[0];
        assert.ok(group.includes(`stroke="${paletteFor(theme).clay}"`));
        if (n.kind === "start") assert.match(group, /class="start-outline" visibility="visible"/);
      }
    }
  }
});

test("switching skins preserves paths, IDs, captions and text in all six map views", () => {
  const { graph } = example("learning");
  graph.nodes.forEach((n, i) => { n.at = `2026-01-0${i + 1}T10:00:00Z`; });
  for (const layout of ["links", "timeline", "matrix", "radial", "clusters", "constellation"]) {
    const base = project(graph, { layout, direction: "both", depth: 2, focus: layout === "radial" ? "log" : null });
    assert.equal(base.layout, layout);
    sameLayout(graph, present(base, "paper"));
  }
});

test("a dense network keeps identical landmark radii, arrow endpoints and group captions", () => {
  const nodes = Array.from({ length: 36 }, (_, i) => ({ id: "n" + i, label: "File " + i, kind: "code", source: "sample" }));
  const edges = nodes.slice(3).flatMap(({ id }) => nodes.slice(0, 3).map((hub, j) => ({
    from: hub.id, to: id, source: "sample", label: "calls",
    status: ["observed", "inferred", "confirmed"][j]
  })));
  const graph = indexGraph({ view: "map", lang: "en", title: "Calls", summary: "Example", warnings: [], nodes, edges });
  const view = present(project(graph, { layout: "constellation", direction: "both", depth: 1 }), "night");
  assert.match(draw(graph, view, false), /pathLength="100"/);
  sameLayout(graph, view);
});
