import { test } from "node:test";
import assert from "node:assert/strict";
import { indexGraph } from "../assets/model.mjs";
import { measureLayout } from "../assets/measures.mjs";
import { paletteFor } from "../assets/themes.mjs";
import { sizeOf } from "../assets/svg.mjs";

function figure(layout, rows, { theme = "paper", narrow = false, focus = 1, ...labels } = {}) {
  const graph = indexGraph({ view: "records", lang: "en", ...labels, edges: [],
    nodes: rows.map(({ label, ...data }, i) => ({
      id: "r" + (i + 1), label: label ?? "Item " + (i + 1), data, kind: "record", source: "example"
    })) }, {}, layout);
  const before = JSON.stringify(graph.nodes);
  const art = measureLayout(graph, { layout, nodes: graph.nodes, narrow, focus: "r" + focus, paint: paletteFor(theme) });
  assert.equal(JSON.stringify(graph.nodes), before);
  assert.deepEqual(art.annotations, []);
  assert.ok(art.width > 0 && art.height > 0 && Number.isFinite(art.width + art.height));
  assert.doesNotMatch(art.content, /NaN|Infinity|undefined|(?:height|width)="-|<script/i);
  const ids = Array.from(art.content.matchAll(/<g data-node="(\d+)"><title>/g), m => +m[1]);
  assert.deepEqual(ids.sort((a,b) => a - b), graph.nodes.map(n => n.number));
  assert.ok(group(art, focus).includes(`stroke="${paletteFor(theme).clay}"`));
  return art;
}

const group = (art, number) => art.content.split(`<g data-node="${number}">`)[1].split("</g>")[0];
const approx = (a, b) => assert.ok(Math.abs(a - b) < 1e-6, `${a} ≠ ${b}`);
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]+)"/g)].map(m => [m[1], m[2]]));
const rectangles = html => [...html.matchAll(/<rect [^>]+>/g)].map(m => {
  const { x, y, width, height, fill } = attrs(m[0]);
  return { x: +x, y: +y, w: +width, h: +height, fill };
});
const point = (art, number) => {
  const { cx, cy } = attrs(group(art, number).match(/<circle [^>]+>/)[0]);
  return [+cx, +cy];
};
const values = (...numbers) => numbers.map(value => ({ value }));
const examples = {
  bar: values(0, -3, 1.5, 6),
  line: values(10, 9, 13, 6),
  scatter: [{ x: 3, value: -2, group: "East" }, { x: 0, value: 6, group: "West" }, { x: 9, value: 5 }],
  heatmap: [{ group: "East", label: "Mar", value: 0 }, { group: "West", label: "Mar", value: 12 },
    { group: "West", label: "Apr", value: -4 }],
  treemap: [{ value: 9, group: "A" }, { value: 2, group: "A" }, { value: 1, group: "B" }],
  waterfall: values(7, -12, 9),
  radar: values(0, 25, 50, 100),
  boxplot: [{ samples: [80, -4, 2, 10] }, { samples: [9] }]
};

test("all measurement layouts preserve geometry and labels across reader and print palettes", () => {
  const structure = svg => svg.replace(/="#[a-f0-9]{6}"/g, '="color"');
  for (const [layout, rows] of Object.entries(examples)) {
    for (const narrow of [false, true]) {
      const options = { narrow, unit: "ms" }, paper = figure(layout, rows, options);
      assert.match(paper.content, /ms/);
      assert.ok(narrow ? paper.width < 510 : paper.width >= 740);
      for (const theme of ["night", "mono", "charcoal", "blueprint"]) {
        const art = figure(layout, rows, { ...options, theme });
        assert.notEqual(art.content, paper.content);
        assert.deepEqual([art.width, art.height], [paper.width, paper.height]);
        assert.equal(structure(art.content), structure(paper.content), layout + " / " + theme);
      }
    }
  }
});

test("positive and negative bars meet at zero and a zero value has no invented length", () => {
  const art = figure("bar", values(-5, 0, 10));
  const negative = rectangles(group(art, 1))[1], positive = rectangles(group(art, 3))[1];
  approx(negative.x + negative.w, positive.x);
  approx(2 * negative.w, positive.w);
  assert.equal(rectangles(group(art, 2)).length, 1);
  assert.match(group(art, 2), />0<\/text>/);
  const onlyNegative = figure("bar", values(-2, -8));
  const [a, b] = [1, 2].map(i => rectangles(group(onlyNegative, i))[1]);
  approx(a.x + a.w, b.x + b.w);
  approx(a.w * 4, b.w);
});

test("waterfall changes float from the previous ending, with a separate signed total", () => {
  const art = figure("waterfall", examples.waterfall);
  const [a, b, c] = [1, 2, 3].map(i => rectangles(group(art, i))[1]);
  approx(a.x + a.w, b.x + b.w);
  approx(b.x, c.x);
  const total = rectangles(art.content).at(-1);
  approx(total.x, a.x);
  approx(total.x + total.w, c.x + c.w);
  assert.match(art.content, />Total<\/text>.*>4<\/text>/);
  assert.match(group(art, 3), />\+9<\/text>/);
  const exact = figure("waterfall", values(.1, .2, -.3));
  assert.match(exact.content, />Total<\/text>.*>0<\/text>/);
  assert.match(group(exact, 3), /0\.3 → 0/);
  assert.match(figure("waterfall", values(0, -1.1, -.2)).content, />Total<\/text>.*>-1\.3<\/text>/);
});

test("line coordinates distinguish scaled numeric x from equal input steps", () => {
  const numeric = figure("line", [{ x: 8, value: -3 }, { x: 0, value: 0 }, { x: 2, value: 2 }]);
  const [a,b,c] = [2,3,1].map(i => point(numeric, i));
  assert.ok(a[0] < b[0] && b[0] < c[0] && b[1] < a[1] && a[1] < c[1]);
  approx(c[0] - b[0], 3 * (b[0] - a[0]));
  assert.ok(numeric.content.includes(`M${a.join(" ")}L${b.join(" ")}L${c.join(" ")}`));
  const ordinal = figure("line", values(20, 8, 3));
  const x = [1, 2, 3].map(i => point(ordinal, i)[0]);
  approx(x[1] - x[0], x[2] - x[1]);
  assert.match(group(ordinal, 1), />Item 1<\/text>.*>20<\/text>/);
});

test("coincident scatter data keep their coordinates, distinct symbols and numbered key in grayscale", () => {
  const rows = Array.from({ length: 400 }, (_, i) => ({ x: 2, value: 7, group: "Region " + i }));
  const art = figure("scatter", rows, { theme: "mono", xLabel: "Traffic", yLabel: "Delay" });
  const marks = [...art.content.matchAll(/<g data-node="\d+">(.*?)<\/g>/g)].map(m => m[1]);
  const markers = marks.map((mark, i) => {
    assert.ok(mark.includes(rows[i].group + "  ·  x 2  ·  y 7"));
    return [...mark.matchAll(/<path d="([^"]+)"/g)].map(m => m[1]).join(" ");
  });
  assert.equal(new Set(markers).size, rows.length);
  assert.equal((art.content.match(/data-jump=/g) || []).length, rows.length);
  assert.match(art.content, />Traffic<\/text>/);
  assert.match(art.content, />Delay<\/text>/);
  const targets = marks.map(mark => rectangles(mark)[0]);
  assert.ok(targets.every(t => t.x === targets[0].x && t.y === targets[0].y));
});

test("sparse heatmaps preserve axis membership, signed scale and missing cells apart from zero", () => {
  const art = figure("heatmap", examples.heatmap, { xLabel: "Month", yLabel: "Area" });
  const cells = [1,2,3].map(i => rectangles(group(art, i))[0]);
  assert.equal(cells[0].x, cells[1].x);
  assert.equal(cells[1].y, cells[2].y);
  assert.match(group(art, 1), />0<\/text>/);
  assert.equal(cells[1].fill, paletteFor().heat[3]);
  assert.equal(cells[2].fill, paletteFor().heat[0]);
  assert.match(art.content, /class="missing" d="M[^"]+h14"/);
  assert.match(art.content, /No data/);
  assert.match(art.content, />Month<\/text>/);
  assert.match(art.content, />Area<\/text>/);
  assert.doesNotMatch(figure("heatmap", [{ value: 0, group: "A" }]).content, /No data/);
});

test("a sparse 64 × 64 heatmap draws each absent value without thousands of text objects", () => {
  const rows = Array.from({ length: 64 }, (_, i) => ({ value: i, group: "Group " + i }));
  const art = figure("heatmap", rows);
  const blanks = [...art.content.matchAll(/class="missing" d="([^"]+)"/g)].map(m => m[1]);
  assert.equal(blanks.length, rows.length);
  for (const d of blanks) assert.equal(d.split("M").length - 1, rows.length - 1);
});

test("treemap area is proportional at both levels and tiny leaves have a text key", () => {
  const art = figure("treemap", examples.treemap);
  const [a,b,c] = [1,2,3].map(i => rectangles(group(art, i))[0]);
  const area = box => box.w * box.h;
  approx(area(a), 9 * area(c));
  approx(area(b), 2 * area(c));
  approx((Math.max(a.x+a.w,b.x+b.w) - Math.min(a.x,b.x)) *
    (Math.max(a.y+a.h,b.y+b.h) - Math.min(a.y,b.y)), area(a) + area(b));
  const small = figure("treemap", values(50, .000001));
  assert.match(small.content, /data-jump="2".*Item 2.*0\.000001/);
});

test("radar positions use the complete shared domain even without an observed maximum", () => {
  const art = figure("radar", values(0, 25, 50, 75));
  const center = point(art, 1);
  const radius = +attrs(art.content.match(/<circle [^>]+fill="none"[^>]+>/g).at(-1)).r;
  for (const i of [2, 3, 4]) {
    const [x,y] = point(art, i);
    approx(Math.hypot(x - center[0], y - center[1]), radius * (i - 1) / 4);
  }
  assert.match(art.content, /Rings from center.*100/);
});

test("categorical views preserve repeated group names without relabeling a coordinate", () => {
  const rows = [{ group: "East", label: "Jan", value: 10 }, { group: "West", label: "Jan", value: 20 },
    { group: "East", label: "Feb", value: 30 }];
  for (const layout of ["bar", "waterfall", "radar"]) {
    const art = figure(layout, rows, { groupLabel: "Region", xLabel: "Month" });
    assert.match(art.content, /Region · Month/);
    assert.match(group(art, 1), />East · Jan/);
    assert.match(group(art, 2), />West · Jan/);
    assert.match(group(art, 2), /<title>[^<]+West/);
  }
  for (const layout of ["bar", "heatmap", "radar", "treemap"]) {
    const art = figure(layout, rows.map((row, x) => ({ ...row, x })), { xLabel: "Minutes" });
    assert.doesNotMatch(art.content, /Minutes/);
  }
});

test("matching radar spokes align while their precise value labels survive", () => {
  const art = figure("radar", values(0, 100, 100, 1.0000000000000002, 100, 100));
  assert.equal(point(art, 2)[0], point(art, 3)[0]);
  assert.equal(point(art, 5)[0], point(art, 6)[0]);
  assert.equal(point(art, 2)[1], point(art, 6)[1]);
  assert.equal(point(art, 3)[1], point(art, 5)[1]);
  assert.match(group(art, 4), /1\.0000000000000002/);
});

test("boxplots interpolate ordered observations, label both whiskers and retain singleton data", () => {
  const art = figure("boxplot", examples.boxplot);
  assert.match(group(art, 1), /Minimum -4.*Q1 0\.5.*Median 6.*Q3 27\.5.*Maximum 80.*n 4/);
  assert.match(group(art, 2), /Minimum 9.*Q1 9.*Median 9.*Q3 9.*Maximum 9.*n 1/);
  const decimal = figure("boxplot", [{ samples: [.3, .1] }]);
  assert.match(decimal.content, /Q1 0\.15.*Median 0\.2.*Q3 0\.25/);
  assert.equal(rectangles(group(art, 2))[1].w, 0);
});

test("small and constant series retain finite positions, including subnormal values", () => {
  for (const layout of ["bar", "waterfall", "line", "scatter", "heatmap", "treemap", "radar", "boxplot"]) {
    for (const v of [0, -4, Number.MIN_VALUE, 1.0000000000000002]) {
      if ((layout === "treemap" && v <= 0) || (layout === "radar" && v < 0)) continue;
      figure(layout, [{ value: v, x: v, group: "A", samples: [v] }]);
    }
  }
  figure("line", [{ x: 1, value: 1 }, { x: 1.0000000000000002, value: 1.0000000000000002 }]);
  figure("bar", values(-Number.MIN_VALUE, 0, Number.MIN_VALUE));
});

test("long labels and XML characters remain inside the drawing and out of the markup", () => {
  for (const [layout, rows] of Object.entries(examples)) {
    const long = "항목 ".repeat(9) + "North <script> & Co";
    const changed = rows.map((row, i) => ({ ...row, label: long + i }));
    const art = figure(layout, changed, { narrow: true, unit: "days & nights", xLabel: long, yLabel: long });
    assert.match(art.content, /&lt;script&gt; &amp; Co/);
    for (const [, tag, line] of art.content.matchAll(/(<text [^>]+>)([^<]+)<\/text>/g)) {
      const a = attrs(tag), s = +a["font-size"], x = +a.x, y = +a.y;
      const str = line.replaceAll("&lt;", "<").replaceAll("&gt;", ">").replaceAll("&amp;", "&");
      const span = sizeOf(str, a["font-family"].startsWith("ui-mono")) * s;
      const start = x - span * ({ start: 0, middle: .5, end: 1 }[a["text-anchor"]]);
      assert.ok(start >= 0 && start + span <= art.width && y >= s && y + 4 <= art.height, layout + " / " + str);
    }
  }
});
