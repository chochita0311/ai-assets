import { test } from "node:test";
import assert from "node:assert/strict";
import { scheduleTimes } from "../assets/structures.mjs";
import { indexGraph, project } from "../assets/model.mjs";
import { present } from "../assets/geometry.mjs";
import { draw } from "../assets/diagram.mjs";

function figure(layout, items, relations, theme = "paper", narrow = false) {
  const nodes = items.map(([id,kind,data]) => ({ id, kind, data, label: id, source: id }));
  const edges = relations.map(([from,to,label,extra]) => ({ from, to, label, status:"observed", source:"test", ...extra }));
  const family = layout === "sankey" ? "sankey" : "structures";
  const g = indexGraph({ view:"records", lang:"en", nodes, edges, warnings:[], title:"Test", summary:"Test" },
    { [layout]:{ family, name:layout, guide:"Reader guide" } });
  const view = present(project(g, { layout }),theme);
  const source = draw(g,{...view,scaleType:narrow ? 2 : 1,initial:items[0][0]},!narrow);
  assert.doesNotMatch(source,/undefined|NaN|Infinity|(?:width|height)="-/);
  return source;
}

test("total float includes waiting on every successor and on the longest disconnected chain", () => {
  const input = [2,3,5,1,1,0].map((duration,id)=>({ id,data:{ duration } }));
  const chains = [[0,1],[0,2],[1,3],[2,3],[3,5]].map(([from,to])=>({from,to}));
  const {jobs,finish} = scheduleTimes(input,chains);
  assert.equal(finish,8);
  assert.deepEqual([...jobs.values()].map(j=>j.float),[0,2,0,0,7,0]);
  assert.deepEqual([...jobs.values()].map(j=>j.start),[0,2,2,7,0,8]);
  assert.throws(()=>scheduleTimes(input,[...chains,{from:3,to:0}]), /Circular/);
});

test("class relationships use hollow targets or whole-side markers and state the evidence separately", () => {
  const svg = figure("uml",[["A","class",{attributes:["+ id: int"],methods:["+ run()"]}],
    ["B","interface"],["C","class"]],[["A","B","implements"],["A","C","composes",{status:"inferred"}]]);
  assert.match(svg,/marker-end="url\(#uml-0\)"/);
  assert.match(svg,/marker-start="url\(#uml-1\)"/);
  assert.ok(svg.indexOf(">+ id: int<") < svg.indexOf(">+ run()<"));
  assert.match(svg,/implements · Observed/);
  assert.match(svg,/composes · Inferred/);
});

test("architecture comparisons retain position while keeping removed and added endpoints on separate plates", () => {
  const changes = ["removed","unchanged","added"];
  const svg = figure("delta",changes.map(change=>[change,"service",{change}]),[
    ["removed","unchanged","earlier",{change:"removed"}],["unchanged","added","later",{change:"added"}]]);
  const [before,after] = svg.split(">After</text>");
  assert.match(before,/data-node="1"/);
  assert.doesNotMatch(before,/data-node="3"/);
  assert.match(after,/data-node="3"/);
  assert.doesNotMatch(after,/data-node="1"/);
  const anchor = s => s.match(/data-node="2" transform="([^"]+)"/)[1];
  assert.equal(anchor(before),anchor(after));
});

test("traceability follows forward links only and leaves orphan requirements visible",()=>{
  const svg = figure("traceability",[["R1","requirement"],["R2","requirement"],["D","design"],["T","test"]],
    [["R1","D","design"],["D","T","checks"]]);
  assert.equal((svg.match(/>Test linked</g)||[]).length,2);
  assert.equal((svg.match(/>No test link</g)||[]).length,1);
});

test("Sankey preserves the ratio of ribbon thickness and the same unit across long routes", () => {
  const svg = figure("sankey",[["A","endpoint"],["B","endpoint"],["C","endpoint"]],
    [["A","B","used",{value:2}],["A","C","bypass",{value:1}],["B","C","used",{value:2}]]);
  const heights = Array.from(svg.matchAll(/<rect[^>]+width="13" height="([\d.]+)"/g),m=>Number(m[1]));
  assert.equal(heights.length,3);
  assert.equal(heights[0],heights[2]);
  assert.ok(Math.abs(heights[1] / heights[0] - 2/3) < 1e-9);
  assert.match(svg,/A → C  ·  1/);
});

for (const [layout,items,links] of [
  ["state",[["Begin","initial"],["Await","state"],["End","final"]],[["Begin","Await","ready"],["Await","Await","retry"],["Await","End","finish"]]],
  ["org",[["Lead","role"],["Team","team"],["Other","team"]],[["Lead","Team","manages"]]],
  ["dataflow",[["Browser","external"],["Send","process"],["Store","store"]],[["Browser","Send","input"],["Send","Store","payload"]]],
  ["deployment",[["Port","component",{zone:"Edge",host:"Proxy"}],["Web","service",{zone:"Zone",host:"Shared"}],
    ["API","service",{zone:"Zone",host:"Shared"}]],[["Port","Web","TLS"],["Web","API","JSON"]]],
  ["schedule",[["A","task",{duration:2}],["B","task",{duration:1}]],[["A","B","precedes"]]]
]) test(layout+" retains the same geometry and evidence under all inks",()=>{
  for(const narrow of [false,true]){
    const strip = svg => svg.replace(/#[a-f0-9]{6}"/g,'#ink"').replace(/data-theme="[^"]+"/,"");
    const expected = strip(figure(layout,items,links,"paper",narrow));
    for(const theme of ["night","mono","charcoal"]){
      const svg = figure(layout,items,links,theme,narrow);
      assert.equal(strip(svg),expected);
      for(const [i] of items.entries()) assert.ok(svg.includes('data-node="'+(i+1)+'"'));
      for(const [i] of links.entries()) assert.ok(svg.includes('data-edge="'+i+'"'));
    }
  }
});

test("small slack survives long project durations and exact decimal joins", () => {
  const jobs = [4000000000000000,3999999999999999].map((duration,id)=>({id,data:{duration}}));
  assert.equal(scheduleTimes(jobs,[]).jobs.get(1).float,1);
  const nodes = [.1,.2,.3].map((duration,id)=>({id,data:{duration}}));
  const result = scheduleTimes(nodes,[{from:0,to:1}]);
  assert.equal(result.finish,.3);
  assert.equal(result.jobs.get(2).float,0);
  const svg = figure("sankey",["A","B","M","C"].map(id=>[id,"endpoint"]), [
    ["A","M","pays",{value:.1}],["B","M","pays",{value:.2}],["M","C","pays",{value:.3}]]);
  assert.match(svg,/<title>M · 0\.3<\/title>/);
});

test("long deployment hosts keep distinct endings on a narrow screen", () => {
  const nodes = ["001","002"].map(id=>["Component "+id,"service",{zone:"Edge",host:"region-worker-pool-abcdef-"+id}]);
  const svg = figure("deployment",nodes,[],"paper",true);
  assert.doesNotMatch(svg,/…/);
  assert.equal((svg.match(/001<\/text>/g)||[]).length,2);
  assert.equal((svg.match(/002<\/text>/g)||[]).length,2);
});
