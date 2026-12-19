import { test } from "node:test";
import assert from "node:assert/strict";
import { indexGraph, project } from "../assets/model.mjs";
import { present } from "../assets/geometry.mjs";
import { draw } from "../assets/diagram.mjs";

function luminance(hex) {
  return hex.slice(1).match(/../g).map(x => parseInt(x, 16) / 255)
    .map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4)
    .reduce((sum, channel, index) => sum + channel * [.2126, .7152, .0722][index], 0);
}

test("landmarks share the bright center, tinted letter and focus arcs without a second dot", () => {
  const nodes = Array.from({ length: 33 }, (_, i) => ({ id: "n"+i, kind: "code", label: "Object " + i, source: "sample" }));
  const edges = nodes.filter((n,i) => i >= 3).map((n,i) =>
    ({ from: "n" + i % 3, to: n.id, label: "calls", status: "observed", source: n.id }));
  const graph = indexGraph({ view: "map", lang: "en", title: "Branches", summary: "Example", warnings: [], nodes, edges });
  const base = project(graph, { layout: "constellation", limit: null, direction:"both", depth: 1 });
  const svg = draw(graph, present(base, "night"), false);
  const key = draw(graph, present(base, "night"));
  const labels = [...svg.matchAll(/class="node-dot" data-ink="(#[a-f0-9]{6})" fill="url\(#lead-[a-f0-9]+\)"[^>]*><text [^>]*?fill="(#[a-f0-9]{6})"[^>]*>([ABC])<\/text>/g)];
  assert.equal(labels.length, 3);
  assert.deepEqual(labels.map(m => m[3]).sort(), ["A","B","C"]);
  assert.equal((svg.match(/class="node-dot"/g) || []).length, 33);
  assert.equal((svg.match(/stroke-dasharray="19 6"/g) || []).length, 3);
  for (const [, color, ink] of labels) {
    assert.ok((luminance(color) + .05) / (luminance(ink) + .05) >= 4.5);
    assert.equal((key.split(`fill="url(#lead-${color.slice(1)})"`).length - 1), 2);
    assert.ok(key.includes(`fill="${ink}"`));
  }
  for (const name of ["paper", "mono", "charcoal"]) {
    const other = draw(graph, present(base, name), false);
    assert.doesNotMatch(other, /url\(#lead-/);
    assert.equal((other.match(/stroke-dasharray="19 6"/g) || []).length, 3);
  }
});
