import { test } from "node:test";
import assert from "node:assert/strict";
import { indexGraph, project } from "../assets/model.mjs";
import { axisNames } from "../assets/matrix.mjs";
import { paletteFor } from "../assets/themes.mjs";
import { present } from "../assets/geometry.mjs";
import { draw } from "../assets/diagram.mjs";

const paints = ["paper", "night", "mono", "charcoal"];
const node = (label, data = {}, kind = "record") => ({ id: label, label, data, kind, source: "fixture" });
const edge = (from, to, label, value) => ({ from, to, label, value, source: "fixture", status: "observed" });

function render(family, layout, nodes, edges = [], options = {}) {
  const graph = indexGraph({ view: "records", title: layout, summary: "Example", warnings: [], lang: "en",
    nodes, edges, unit: options.unit }, { [layout]: { family, name: layout, guide: "Example" } });
  const view = present(project(graph, { layout }), options.theme || "paper");
  return draw(graph, { ...view, initial: options.selected, scaleType: options.narrow ? 2 : 1 }, !options.narrow);
}

function contrast(a, b) {
  const y = color => color.slice(1).match(/../g).map(s => parseInt(s, 16) / 255)
    .map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4)
    .reduce((sum, c, i) => sum + c * [.2126, .7152, .0722][i], .05);
  return Math.max(y(a) / y(b), y(b) / y(a));
}

for (const theme of paints) {
  const p = paletteFor(theme);
  test(theme + " gives classes, interfaces and deployment zones a readable schema heading", () => {
    const classes = [node("Card", { attributes: ["balance"], methods: ["pay()"] }, "class"),
      node("Payment", { methods: ["pay()"] }, "interface")];
    const svg = render("structures", "uml", classes, [edge("Card", "Payment", "implements")], { theme });
    for (const color of [p.teal, p.focus]) {
      assert.ok(svg.includes('class="role-ink" fill="' + color + '"'));
      assert.ok(contrast(p.reverse, color) >= 4.5);
    }
    assert.match(svg, />«interface»<\/text>/);
    assert.ok(svg.indexOf(">balance<") < svg.indexOf(">pay()<"));
    const hosts = ["North", "South"].map(host => node(host, { zone: "Center", host }, "service"));
    const plate = render("structures", "deployment", hosts, [edge("North", "South", "send")], { theme });
    assert.ok(plate.includes('class="role-ink" fill="' + p.teal + '"'));
    assert.equal(plate.split('fill="' + p.raised + '" stroke="' + p.steel + '"').length - 1, 2);
    assert.ok(contrast(p.raised, p.steel) >= 3);
  });

  test(theme + " keeps selected lane metadata readable and distinguishes actual points from headings", () => {
    const nodes = ["A", "B", "C", "D"].map(group => node(group, { group }, "commit"));
    const git = render("flows", "git", nodes, [], { theme, selected: "D" });
    const selected = git.split('data-node="4"')[1].split("</g>")[0];
    const fill = selected.match(/<rect [^>]+fill="([^"]+)"/)[1];
    const ink = selected.match(/<text [^>]+fill="([^"]+)"[^>]*>#4/)[1];
    assert.ok(contrast(fill, ink) >= 4.5);
    const radar = render("measures", "radar", [15, 60, 80].map(v => node("Item " + v, { value: v })), [], { theme });
    const journey = render("work", "journey", [node("Buy", { action: "Pay", value: 1, touchpoint: "Cart" })], [], { theme });
    for (const svg of [git, radar, journey]) assert.match(svg, /<circle [^>]*class="pick-outline"/);
    for (const svg of [git, radar]) {
      const stops = svg.match(/<radialGradient id="point-0">(.+?)<\/radialGradient>/)[1];
      const colors = new Set([...stops.matchAll(/stop-color="([^"]+)"/g)].map(m => m[1]));
      assert.equal(colors.size, theme === "night" ? 2 : 1);
    }
  });

  test(theme + " preserves the evidence label on a selected cause in a printed fishbone", () => {
    for (const status of ["observed", "confirmed", "proposed", "inferred"]) {
      const rows = [node("Queue", { group: "Capacity" }, "cause"), node("Delay", {}, "effect")];
      const flow = [{ ...edge("Queue", "Delay", "contributes"), status }];
      const svg = render("flows", "fishbone", rows, flow, { theme, selected: "Queue" });
      const cause = svg.split('data-node="1"')[1].split("</g>")[0];
      const host = cause.match(/<rect [^>]+fill="([^"]+)"/)[1];
      const ink = cause.match(new RegExp('<text [^>]+fill="([^"]+)"[^>]*>' + status + '</text>', "i"))[1];
      assert.equal(host, p.peach);
      assert.ok(contrast(host, ink) >= 4.5, theme + " " + status);
    }
  });

  test(theme + " keeps flow endpoints and whole quantities aligned across print and narrow keys", () => {
    for (const narrow of [false, true]) {
      const value = 123456789012345;
      const svg = render("sankey", "sankey", [node("A"), node("B")], [edge("A", "B", "sent", value)],
        { theme, narrow, unit: "orders" });
      const stops = svg.match(/<linearGradient id="flow-0">(.+?)<\/linearGradient>/)[1];
      const colors = [...stops.matchAll(/stop-color="([^"]+)"/g)].map(m => m[1]);
      const bars = [...svg.matchAll(/<rect [^>]*width="13" [^>]*fill="([^"]+)"/g)].map(m => m[1]);
      assert.deepEqual(colors, [p.groups[0], p.groups[1]]);
      assert.deepEqual(bars, colors);
      assert.equal((svg.match(/>123456789012345(?: orders)?<\/text>/g) || []).length, 3);
    }
  });
}

test("literal ordinal labels cannot impersonate another item, even through a chain", () => {
  const labels = ["Ingress", "Ingress", "Web  job", "Web job", "#1 Ingress", "#5 #1 Ingress", "Exit"];
  const nodes = labels.map((label, i) => ({ ...node(label), id: "n" + i }));
  const indexed = indexGraph({ view: "map", nodes, edges: [] });
  assert.deepEqual(indexed.nodes.map(n => n.display), [
    "#1 Ingress", "#2 Ingress", "#3 Web  job", "#4 Web job", "#5 #1 Ingress", "#6 #5 #1 Ingress", "Exit"
  ]);
  assert.deepEqual(indexed.nodes.map(n => n.label), labels);
  const axes = axisNames([{ ...indexed.nodes[0], kind: "document", id: "a/manual.md" },
    { ...indexed.nodes[1], display: "manual.md" }, { ...indexed.nodes[4], display: "#1 manual.md" }]);
  assert.deepEqual([...axes.values()], ["#1 manual.md", "#2 manual.md", "#5 #1 manual.md"]);
  for (const theme of paints) {
    const svg = render("sankey", "sankey", nodes,
      nodes.slice(0, -1).map(n => edge(n.id, "n6", "sent", 1)), { theme });
    assert.ok(svg.includes("#5 #1 Ingress → Exit"));
    assert.ok(svg.includes("#6 #5 #1 Ingress → Exit"));
  }
});

test("distinguish a missing group from a literal Ungrouped in the visible key and tile labels", () => {
  const rows = [node("A", { x: 1, value: 1 }), node("B", { x: 2, value: 1, group: "Ungrouped" })];
  for (const layout of ["treemap", "scatter"]) for (const theme of paints) for (const narrow of [false, true]) {
    const svg = render("measures", layout, rows, [], { theme, narrow });
    const visible = [...svg.matchAll(/<text [^>]*>([^<]*)<\/text>/g)].map(m => m[1]).join(" ");
    assert.match(visible, /“Ungrouped”/);
    assert.match(visible.replaceAll("“Ungrouped”", ""), /Ungrouped/);
    const named = render("measures", layout, [rows[1]], [], { theme, narrow });
    assert.doesNotMatch(named, /“Ungrouped”/);
  }
});

test("a schedule never splits a scalar or a time interval across baselines", () => {
  for (const theme of paints) for (const narrow of [true, false]) {
    for (const duration of [1 / 3, 1.2345678901234567e-103, 12345678901234567000]) {
      const rows = [node("Start", { duration }, "task"), node("Finish", { duration: 0 }, "task")];
      const svg = render("structures", "schedule", rows, [edge("Start", "Finish", "precedes")],
        { theme, narrow, unit: "working days per team" });
      const visible = [...svg.matchAll(/<text [^>]*>([^<]*)<\/text>/g)].map(m => m[1]);
      for (const label of [String(duration), "0 → " + duration, duration + " → " + duration]) {
        assert.ok(visible.includes(label), label);
      }
      assert.ok(visible.filter(row => row.includes(String(duration))).length >= 4);
    }
  }
});

test("small tiles with matching ink remain identifiable in the drawing and its key", () => {
  const rows = [1, 100, 100, 100, 1].map((value, i) => node("Tile " + i, { value, group: "G" + i }));
  for (const narrow of [false, true]) {
    const svg = render("measures", "treemap", rows, [], { narrow });
    for (const n of [1, 5]) {
      const tile = svg.split('data-node="' + n + '"')[1].split("</g>")[0];
      assert.ok(tile.includes(">#" + n + "</text>"));
      assert.ok(svg.includes('data-jump="' + n + '"'));
    }
  }
});

test("a nested sliver is located relative to the entire treemap at both widths", () => {
  const rows = [600, 99, 1, 100].map((value, i) => node("Item " + i, { value, group: "ABBC"[i] }));
  for (const theme of paints) {
    for (const narrow of [false, true]) {
      const svg = render("measures", "treemap", rows, [], { theme, narrow });
      const key = svg.match(/<g data-jump="3">.*?<\/g>/)[0];
      const [, x, y, w, h] = key.match(/<rect x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)"/).map(Number);
      const [, cx, cy, r] = key.match(/data-locator="3" cx="([^"]+)" cy="([^"]+)" r="([^"]+)"/).map(Number);
      assert.ok(cx - r >= x && cx + r <= x + w && cy - r >= y && cy + r <= y + h);
      assert.ok(cx > x + w / 2 && cy < y + h / 2, "top right of the whole frame");
    }
  }
});

test("the board keeps dates and notes once, with the same roster ink as its schedule", () => {
  const task = node("Pack", { state: "Ready", group: "Shipping", start: "2026-09-20", end: "2026-09-24" });
  task.detail = "Wait for stock";
  for (const theme of paints) {
    const board = render("work", "kanban", [task], [], { theme });
    const gantt = render("work", "gantt", [task], [], { theme });
    const visible = [...board.matchAll(/<text [^>]*>(.*?)<\/text>/g)].map(m => m[1]).join(" ");
    for (const word of ["Wait for stock", "2026-09-20", "2026-09-24", "Shipping", "Ready"]) {
      assert.equal(visible.split(word).length - 1, 1, word);
    }
    for (const svg of [board, gantt]) {
      const color = svg.match(/<text [^>]*fill="([^"]+)"[^>]*>Owner · Shipping<\/text>/)[1];
      assert.equal(color, paletteFor(theme).groups[0]);
    }
  }
});
