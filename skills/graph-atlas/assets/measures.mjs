import { decimalScale } from "./quantities.mjs";
import { distinctNames, escape, words } from "./model.mjs";
import { categoryInk, roleInk } from "./themes.mjs";
import { mono, pointFills, rect, sizeOf, text, wrap } from "./svg.mjs";

// Keep the displayed measurements exact. Scientific notation saves space on
// very long axis labels without rounding nearby values to the same string.
function measureNumber(value) {
  const full = String(value), short = value.toExponential();
  return full.length > 9 && short.length < full.length ? short : full;
}

const measureWidth = value => Math.ceil(sizeOf(String(value), true) * 13);
const measurePath = (d, ink, weight = 1, fill = "none") =>
  `<path d="${d}" stroke="${ink}" stroke-width="${weight}" stroke-linejoin="round" fill="${fill}"/>`;
const measureLines = (lines, x, y, color, anchor = "start", size = 14, weight = 600) =>
  lines.map((line, i) => text(x, y + i * 19, line, size, color, weight, anchor)).join("");

function measureNode(n, tip, body) {
  return `<g data-node="${n.number}"><title>${escape(n.display + " · " + tip)}</title>${body}</g>`;
}

function measureTarget(view, n, x, y, w, h) {
  return rect(x, y, w, h, "transparent", n.id === view.focus ? view.paint.clay : "none", 4, 2.8);
}

// A numeric x coordinate is not the categorical label on a bar or spoke.
function categoryAxis(graph, nodes) {
  return nodes.some(n => n.data.x !== undefined) ? "" : graph.xLabel || "";
}

function categoryHeading(graph, nodes) {
  const group = nodes.some(n => n.data.group !== undefined) && (graph.groupLabel || words(graph)("Group"));
  return [group, categoryAxis(graph, nodes)].filter(Boolean).join(" · ");
}

function measureHeading(graph, view, width) {
  const category = ["radar", "treemap"].includes(view.layout) && categoryHeading(graph, view.nodes);
  const name = [category, graph.valueLabel || words(graph)("Value"), graph.unit].filter(Boolean).join(" · ");
  const lines = wrap(name, width - 48, 16);
  const y = 23 + 20 * lines.length;
  return { top: y + 22, body: measureLines(lines, 24, 30, view.paint.teal, "start", 16, 720)
    + measurePath(`M24 ${y}H${width-24}`, view.paint.teal, 1.6) };
}

// A constant series occupies the center and has just one tick. Fall back to
// the two source bounds for spans narrower than a representable tick step.
function measureScale(values, intervals = 5) {
  const low = Math.min(...values), high = Math.max(...values);
  if (low === high) return { ticks: [low], fraction: () => .5 };
  const target = Number.isFinite(high - low) ? (high - low) / intervals : high / intervals - low / intervals;
  const unit = 10 ** Math.floor(Math.log10(target));
  const step = [1, 2, 2.5, 5, 10].find(d => d * unit >= target) * unit;
  const first = Math.floor(low / step), last = Math.ceil(high / step);
  let ticks = [low, high];
  if (Number.isSafeInteger(first) && Number.isSafeInteger(last) && last > first) {
    const nice = Array.from({ length: last - first + 1 }, (_, i) => Number(((first + i) * step).toPrecision(14)));
    if (nice.every((v, i) => Number.isFinite(v) && (!i || nice[i - 1] < v))
        && nice[0] <= low && nice.at(-1) >= high) ticks = nice;
  }
  if (low < 0 && high > 0 && !ticks.includes(0)) ticks.splice(1, 0, 0);
  const a = ticks[0], b = ticks.at(-1);
  const fraction = Number.isFinite(b - a) ? v => (v - a) / (b - a)
    : v => (v / 2 - a / 2) / (b / 2 - a / 2);
  return { ticks, fraction };
}

function measureGrid(scale, x, top, bottom, baseline, paint) {
  let body = "";
  const occupied = [];
  // Reserve the zero reference and outer ticks before filling the gaps.
  const ticks = scale.ticks;
  for (const v of new Set([...(ticks.includes(0) ? [0] : []), ticks[0], ticks.at(-1), ...ticks])) {
    const cx = x(v), label = measureNumber(v), half = measureWidth(label) / 2;
    if (occupied.some(slot => Math.abs(cx - slot.x) < half + slot.half + 12)) continue;
    occupied.push({ x: cx, half });
    body += measurePath(`M${cx} ${top}V${bottom}`, v === 0 ? paint.steel : paint.rule, v === 0 ? 1.5 : 1)
      + text(cx, baseline, label, 13, paint.muted, 550, "middle", mono);
  }
  return body;
}

function measureQuartiles(samples) {
  const sorted = [...samples].sort((a, b) => a - b);
  return [0, 1, 2, 3, 4].map(q => {
    const index = (sorted.length - 1) * q / 4, a = Math.floor(index);
    if (index === a) return sorted[a];
    const { digits, number } = decimalScale([sorted[a], sorted[a + 1]]);
    const weight = BigInt((index - a) * 4);
    return number((digits[0] * (4n - weight) + digits[1] * weight) * 25n, -2);
  });
}

// Retain the heatmap row when the cell becomes a bar or radar spoke.
function categoryNames(graph, nodes) {
  const grouped = nodes.some(n => n.data.group !== undefined);
  const groupLabel = groupLabels(graph, nodes);
  const group = node => grouped ? groupLabel(node.data.group) : "";
  const names = grouped && distinctNames(nodes, n => group(n) + " · " + n.label);
  return { group, label: node => grouped ? names.get(node.id) : node.display };
}

function measureRows(graph, view) {
  const { nodes, layout, paint, narrow } = view, t = words(graph);
  const box = layout === "boxplot", steps = layout === "waterfall";
  const decimals = steps && decimalScale(nodes.map(n => n.data.value));
  const stats = [t("Minimum"), t("Q1"), t("Median"), t("Q3"), t("Maximum")];
  const categories = categoryNames(graph, nodes);
  let running = 0n;
  const rows = nodes.map((node, i) => {
    const name = categories.label(node);
    if (box) {
      const samples = node.data.samples, five = measureQuartiles(samples);
      const summary = five.map((v, j) => stats[j] + " " + measureNumber(v)).join("   ·   ") + "   ·   n " + samples.length;
      const detail = five.flatMap((v,j) => j === 2 ? [] : [stats[j] + " " + measureNumber(v)]);
      detail.push("n " + samples.length);
      return { node, name, five, summary, detail: detail.join("   ·   "), amount: measureNumber(five[2]),
        from: five[0], to: five[4] };
    }
    const value = node.data.value;
    const amount = (steps && value > 0 ? "+" : "") + measureNumber(value);
    if (!steps) return { node, name, amount, from: 0, to: value };
    const from = decimals.number(running);
    running += decimals.digits[i];
    return { node, name, amount, from, to: decimals.number(running) };
  });
  if (steps) {
    const total = decimals.number(running);
    rows.push({ name: t("Total"), from: 0, to: total, amount: measureNumber(total) });
  }
  const scale = measureScale(rows.flatMap(row => [row.from, row.to]), narrow ? 4 : 6);
  const axisPad = Math.max(14, ...scale.ticks.map(v => Math.ceil(measureWidth(measureNumber(v)) / 2) + 4));
  const labelWidth = narrow ? 108 : 175;
  const valueWidth = Math.max(68, ...rows.map(r => Math.ceil(measureWidth(r.amount) * 15 / 13) + 8));
  const left = 24 + labelWidth + axisPad;
  const width = Math.max(narrow ? 450 : 790, left + 145 + axisPad + valueWidth + 24);
  const right = width - 24 - valueWidth - axisPad;
  const x = v => left + scale.fraction(v) * (right - left);
  const header = measureHeading(graph, view, width);
  const category = wrap(categoryHeading(graph, nodes), labelWidth, 13);
  const top = header.top + Math.max(1, category.length) * 19 + 12;
  let body = header.body + measureLines(category, 24, top - 13 - (category.length - 1) * 19, paint.muted, "start", 13);
  body += text(width - 24, top - 13, t(box ? "Median" : steps ? "Change" : "Value"), 13, paint.teal, 660, "end");
  let cursor = top;
  for (const row of rows) {
    row.title = wrap(row.name, labelWidth, 14);
    row.note = box ? wrap(row.detail, width - 60, 13) : [];
    row.y = cursor;
    const h = Math.max(48, row.title.length * 19 + 16);
    row.cy = cursor + h / 2;
    cursor += h + (box ? row.note.length * 19 + 10 : 0);
    row.end = cursor;
  }
  body += measureGrid(scale, x, top, cursor, top - 13, paint);
  const gain = roleInk(paint, "service"), interval = roleInk(paint, "process");
  for (const [i, row] of rows.entries()) {
    const { node, title, cy, from, to } = row;
    const a = x(from), b = x(to);
    const color = !node ? paint.ink : to < from ? paint.violet : gain.ink;
    if (steps && i) body += `<path d="M${x(rows[i-1].to)} ${rows[i-1].cy + 10}V${cy - 10}" stroke="${paint.steel}" stroke-dasharray="3 3"/>`;
    if (!node || (box && i)) body += measurePath(`M24 ${row.y}H${width - 24}`, paint.rule);
    let mark = node ? measureTarget(view, node, 16, row.y + 2, width - 32, row.end - row.y - 4) : "";
    mark += measureLines(title, 24, cy + 5 - (title.length - 1) * 9.5, paint.ink, "start", 14, node ? 630 : 750);
    if (box) {
      const [, q1, median, q3] = row.five.map(x);
      mark += measurePath(`M${a} ${cy}H${b}M${a} ${cy - 8}v16M${b} ${cy - 8}v16`, paint.steel, 1.6)
        + rect(q1, cy - 12, q3 - q1, 24, interval.fill, interval.ink, 2, 1.8)
        + measurePath(`M${median} ${cy - 14}v28`, paint.teal, 3.4)
        + text(width - 24, cy + 5, row.amount, 15, paint.teal, 710, "end", mono)
        + rect(20, row.end - 12 - row.note.length * 19, width - 40, row.note.length * 19 + 3, paint.canvas, "none", 0)
        + measureLines(row.note, 24, row.end + 2 - row.note.length * 19, paint.muted, "start", 13, 520);
    } else {
      mark += (a === b ? measurePath(`M${a} ${cy - 10}v20`, color, 3)
        : rect(Math.min(a, b), cy - 10, Math.abs(b - a), 20, color, "none", Math.min(2,Math.abs(b-a)/4)))
        + text(width - 24, cy + 5, row.amount, 15, color, 720, "end", mono);
    }
    const tip = box ? row.summary : row.amount + (steps ? `  (${from} → ${to})` : "");
    body += node ? measureNode(node, [categories.group(node), tip, graph.unit].filter(Boolean).join(" · "), mark) : mark;
  }
  return { width, height: cursor + 22, content: body };
}

// The key remains useful on paper, including for coincident points and
// treemap leaves too small to hold a name. It never moves a data mark.
function measureKey(view, width, y, entries) {
  const { paint, narrow } = view;
  const cols = narrow || entries.length === 1 ? 1 : 2, span = (width - 48) / cols;
  let body = "";
  for (let i = 0; i < entries.length; i += cols) {
    body += measurePath(`M24 ${y}H${width - 24}`, paint.rule);
    let height = 0;
    for (const [column, { node, detail, symbol }] of entries.slice(i, i + cols).entries()) {
      const left = 24 + span * column, start = left + (symbol ? 32 : 0);
      const ref = "#" + node.number, label = start + measureWidth(ref) + 10;
      const lines = wrap(node.label + "  ·  " + detail, left + span - label - 12, 14);
      body += `<g data-jump="${node.number}">` + (symbol ? symbol(left + 12, y + 19) : "")
        + text(start, y + 24, ref, 13, paint.teal, 700, "start", mono)
        + measureLines(lines, label, y + 24, paint.ink, "start", 14, 530) + "</g>";
      height = Math.max(height, lines.length * 19 + 18);
    }
    y += height;
  }
  return { body, y };
}

// Browser and Node trig implementations can differ in their last bits.
// Normalize drawing directions only. Keep the measured values exact.
function measureDirection(angle) {
  return { dx: Number(Math.sin(angle).toFixed(12)), dy: Number((-Math.cos(angle)).toFixed(12)) };
}

function measureSymbol(paint, index, x, y) {
  const color = index < 0 ? paint.focus : paint.groups[index % paint.groups.length];
  const swatch = `url(#point-${Math.max(0,index)})`;
  if (index < 0) return `<circle class="pick-outline" cx="${x}" cy="${y}" r="6.6" fill="${swatch}" stroke="${paint.canvas}" stroke-width="1.7"/>`;
  const signs = [
    "m-7 0a7 7 0 1 0 14 0a7 7 0 1 0 -14 0",
    "m0 -9 9 9 -9 9 -9 -9Z", "m-7 -7h14v14h-14Z", "m0 -9 9 16h-18Z",
    "m-3 -9h6v6h6v6h-6v6h-6v-6h-6v-6h6Z", "m0 9 9 -16h-18Z",
    "m-8 0 4 -7h8l4 7 -4 7h-8Z"
  ];
  // Short outer ticks distinguish reused silhouettes even in monochrome.
  // Seven shapes × six binary positions cover all 400 possible groups.
  let extra = "";
  for (let i = 0, bits = Math.floor(index / signs.length); bits; i++, bits >>= 1) {
    if (!(bits & 1)) continue;
    const { dx, dy } = measureDirection(i * Math.PI / 3);
    extra += `M${x + 9 * dx} ${y + 9 * dy}l${3 * dx} ${3 * dy}`;
  }
  return measurePath(`M${x} ${y}` + signs[index % signs.length], paint.canvas, 1.5, swatch)
    + (extra ? measurePath(extra, color, 2.4) : "");
}

function groupLabels(graph, nodes) {
  const empty = words(graph)("Ungrouped");
  const collides = nodes.some(n => n.data.group === undefined)
    && nodes.some(n => n.data.group?.trim().replace(/\s+/g, " ") === empty);
  // When a named group looks like the missing-value marker, quote the
  // authored vocabulary, including any source quotes. Never regroup data.
  return group => group === undefined ? empty : collides ? `“${group}”` : group;
}

function measureCartesian(graph, view) {
  const { paint, nodes, narrow } = view;
  const line = view.layout === "line", ordinal = line && nodes[0].data.x === undefined;
  const order = line && !ordinal ? [...nodes].sort((a, b) => a.data.x - b.data.x) : nodes;
  const grouped = !line && nodes.some(n => n.data.group !== undefined);
  const groups = grouped ? [...new Set(nodes.map(n => n.data.group))] : [];
  const groupLabel = groupLabels(graph, nodes);
  const sx = !ordinal && measureScale(order.map(n => n.data.x), narrow ? 4 : 7);
  const sy = measureScale(order.map(n => n.data.value), 5);
  const yInset = Math.max(...sy.ticks.map(v => measureWidth(measureNumber(v))));
  const xInset = ordinal ? 0 : Math.max(...sx.ticks.map(v => Math.ceil(measureWidth(measureNumber(v)) / 2)));
  const left = Math.max(24 + yInset + 18, 20 + xInset), margin = Math.max(32, 20 + xInset);
  const width = Math.max(narrow ? 450 : 790, left + margin + 220);
  const right = width - margin, pitch = (right - left) / nodes.length;
  const direct = ordinal && pitch >= 62 && nodes.every(n => measureWidth(measureNumber(n.data.value)) <= pitch - 10);
  const header = measureHeading(graph, view, width);
  const top = header.top + 18, bottom = top + (narrow ? 255 : 318);
  const x = v => left + sx.fraction(v) * (right - left);
  const y = v => bottom - sy.fraction(v) * (bottom - top);
  const points = order.map((node, i) => {
    const { value, group } = node.data, index = groups.indexOf(group);
    const detail = [grouped && groupLabel(group),
      ordinal ? measureNumber(value) : `x ${measureNumber(node.data.x)}  ·  y ${measureNumber(value)}`].filter(Boolean).join("  ·  ");
    return { node, detail, symbol: (u, v) => measureSymbol(paint, index, u, v),
      cx: ordinal ? left + (i + .5) * pitch : x(node.data.x), cy: y(value) };
  });
  const inks = grouped ? groups.map((_, i) => paint.groups[i % paint.groups.length]) : [paint.focus];
  let body = header.body + pointFills(paint,inks), cursor = bottom + 20;
  if (!ordinal) {
    body += measureGrid(sx, x, top, bottom, bottom + 30, paint);
    cursor += 28;
  }
  for (const tick of sy.ticks) {
    body += measurePath(`M${left} ${y(tick)}H${right}`, tick === 0 ? paint.steel : paint.rule, tick === 0 ? 1.5 : 1)
      + text(left - 18, y(tick) + 4, measureNumber(tick), 13, paint.muted, 550, "end", mono);
  }
  if (line && points.length > 1) {
    body += measurePath("M" + points.map(p => `${p.cx} ${p.cy}`).join("L"), paint.teal, 2.8);
  }
  const occupied = points.map(p => ({ x: p.cx, y: p.cy, half: 12 }));
  for (const { node, cx, cy, symbol, detail } of points) {
    const ref = "#" + node.number, half = measureWidth(ref) / 2 + 3;
    let mark = measureTarget(view, node, cx - 13, cy - 13, 26, 26) + symbol(cx, cy);
    if (direct) {
      const label = wrap(node.display, pitch - 12, 14);
      mark += measureLines(label, cx, bottom + 31, paint.ink, "middle")
        + text(cx, bottom + 33 + 19 * label.length, measureNumber(node.data.value), 13, paint.teal, 700, "middle", mono);
      cursor = Math.max(cursor, bottom + 53 + 19 * label.length);
    } else {
      const trial = [[half + 14, 0], [-half - 14, 0], [0, -24], [0, 24]];
      for (const [dx, dy] of trial) {
        const a = cx + dx, b = cy + dy;
        if (a - half < left - 6 || a + half > width - 12 || b < top - 10 || b > bottom + 7) continue;
        if (occupied.some(p => Math.abs(a - p.x) < half + p.half && Math.abs(b - p.y) < 22)) continue;
        occupied.push({ x: a, y: b, half });
        mark += rect(a - half, b - 9, half * 2, 18, paint.canvas, "none", 1)
          + text(a, b + 4, ref, 13, paint.ink, 650, "middle", mono);
        break;
      }
    }
    body += measureNode(node, [detail, graph.unit].filter(Boolean).join(" · "), mark);
  }
  if (graph.xLabel) {
    const lines = wrap(graph.xLabel, width - 48, 14);
    body += measureLines(lines, width / 2, cursor + 6, paint.ink, "middle");
    cursor += lines.length * 19 + 10;
  }
  if (!direct) {
    const key = measureKey(view, width, cursor + 4, points);
    body += key.body;
    cursor = key.y;
  }
  return { width, height: cursor + 14, content: body };
}

function measureHeatmap(graph, view) {
  const { paint, nodes, narrow } = view, t = words(graph);
  const columns = [...new Set(nodes.map(n => n.label))], rows = new Map();
  for (const node of nodes) {
    if (!rows.has(node.data.group)) rows.set(node.data.group, new Map());
    rows.get(node.data.group).set(node.label, node);
  }
  const values = nodes.map(n => n.data.value);
  const low = Math.min(...values), high = Math.max(...values);
  const span = high - low;
  const fraction = v => Number.isFinite(span) ? (v - low) / span : (v / 2 - low / 2) / (high / 2 - low / 2);
  const start = narrow ? 132 : 202, pitch = Math.max(narrow ? 78 : 102,
    ...values.map(v => measureWidth(measureNumber(v)) + 28));
  const width = Math.max(narrow ? 450 : 790, start + columns.length * pitch + 24);
  const cell = (width - 24 - start) / columns.length;
  const header = measureHeading(graph, view, width);
  const colTitle = wrap(categoryAxis(graph, nodes), width - start - 36, 14);
  const rowTitle = wrap(graph.groupLabel || t("Group"), start - 42, 14);
  const titles = columns.map(label => wrap(label, cell - 18, 14));
  const headRows = Math.max(rowTitle.length, colTitle.length + Math.max(...titles.map(lines => lines.length)));
  let y = header.top + headRows * 19 + 12;
  let body = header.body + measureLines(rowTitle, 24, y - rowTitle.length * 19 + 5, paint.muted)
    + measureLines(colTitle, (start + width - 24) / 2, header.top + 10, paint.muted, "middle");
  titles.forEach((title, i) => {
    const h = title.length * 19 + 9;
    body += `<g data-axis="col" data-value="${escape(columns[i])}">`
      + rect(start+i*cell,y-h-5,cell-4,h,"transparent","none",0)
      + measureLines(title, start + (i + .5) * cell - 2, y - title.length * 19 + 2, paint.ink, "middle") + "</g>";
  });
  body += measurePath(`M${start} ${y-3}H${width - 28}`,paint.teal,1.8);
  for (const [name, row] of rows) {
    const title = wrap(name, start - 42, 14), h = Math.max(57, title.length * 19 + 20);
    body += `<g data-axis="row" data-value="${escape(name)}">`
      + rect(17,y,start-25,h-4,"transparent","none",0)
      + measureLines(title, 24, y + h / 2 - (title.length - 1) * 9.5 + 3, paint.ink) + "</g>";
    body += measurePath(`M${start-4} ${y}v${h-4}`,paint.teal,1.8);
    let missing = "";
    for (const [i, label] of columns.entries()) {
      const node = row.get(label), left = start + i * cell;
      const cx = left + (cell - 4) / 2, cy = y + (h - 4) / 2;
      if (!node) {
        missing += `M${cx - 7} ${cy}h14`;
        continue;
      }
      const value = node.data.value;
      const level = low === high ? 0 : Math.min(3, Math.floor(fraction(value) * 4));
      const mark = rect(left, y, cell - 4, h - 4, paint.heat[level],
        view.focus === node.id ? paint.clay : "none", 3, 2.8)
        + text(cx, cy + 5, measureNumber(value), 14, level === 3 ? paint.reverse : paint.ink, 700, "middle", mono);
      body += measureNode(node, [name, value, graph.unit].filter(v => v !== undefined).join(" · "), mark);
    }
    if (missing) body += `<path class="missing" d="${missing}" stroke="${paint.muted}" stroke-width="1.6"/>`;
    y += h;
  }
  y += 28;
  const a = measureNumber(low), b = measureNumber(high);
  const legend = low === high ? [paint.heat[0]] : paint.heat;
  const x = 24 + measureWidth(a) + 12;
  body += text(24, y, a, 13, paint.muted, 600, "start", mono);
  legend.forEach((color, i) => { body += rect(x + i * 25, y - 12, 23, 14, color, "none", 1); });
  if (low !== high) body += text(x + 108, y, b, 13, paint.muted, 600, "start", mono);
  if (nodes.length < columns.length * rows.size) {
    if (x + 108 + measureWidth(b) + 138 > width) y += 25;
    body += text(width - 24, y, "—  " + t("No data"), 13, paint.muted, 600, "end");
  }
  return { width, height: y + 22, content: `<g class="heat-cells">${body}</g>` };
}

// Split a contiguous weight partition along its longer dimension. Lay out
// the groups first and then partition each group's exact rectangle. Labels
// and outlines take no space away from the quantities that determine area.
function measureTiles(items, box, visit) {
  if (items.length === 1) { visit(items[0], box); return; }
  const sum = items.reduce((total, item) => total + item.weight, 0);
  let cut = 1, part = items[0].weight;
  while (cut < items.length - 1 && Math.abs(part + items[cut].weight - sum / 2) < Math.abs(part - sum / 2)) {
    part += items[cut++].weight;
  }
  const ratio = sum ? part / sum : cut / items.length;
  const [axis, size] = box.w >= box.h ? ["x", "w"] : ["y", "h"];
  const span = box[size] * ratio;
  measureTiles(items.slice(0, cut), { ...box, [size]: span }, visit);
  measureTiles(items.slice(cut), { ...box, [axis]: box[axis] + span, [size]: box[size] - span }, visit);
}

function measureTreemap(graph, view) {
  const { paint, nodes, narrow } = view;
  const width = narrow ? 450 : 790, h = narrow ? 340 : 407;
  const header = measureHeading(graph, view, width);
  const groups = new Map(), byWeight = (a, b) => b.weight - a.weight;
  const groupLabel = groupLabels(graph, nodes);
  const largest = Math.max(...nodes.map(n => n.data.value));
  const grouped = nodes.some(n => n.data.group !== undefined);
  for (const node of nodes) {
    const { group, value } = node.data;
    if (!groups.has(group)) groups.set(group, { items: [], weight: 0, index: groups.size });
    const parent = groups.get(group), weight = value / largest;
    parent.items.push({ node, weight });
    parent.weight += weight;
  }
  const key = [], frame = { x: 24, y: header.top, w: width - 48, h };
  const bottom = frame.y + h, end = frame.x + frame.w;
  let body = header.body, outlines = "", below = 0, beside = 0;
  measureTiles([...groups.values()].sort(byWeight), frame, (group, area) => {
    const { fill, ink: tone } = categoryInk(paint,group.index);
    if (grouped) outlines += rect(area.x, area.y, area.w, area.h, "none", tone, 0, 2);
    measureTiles(group.items.sort(byWeight), area, ({ node }, { x, y, w, h }) => {
      const value = measureNumber(node.data.value);
      const name = grouped ? groupLabel(node.data.group) : "";
      const detail = [name, value].filter(Boolean).join("  ·  ");
      const selected = node.id === view.focus;
      let mark = rect(x, y, w, h, fill, selected ? paint.clay : paint.canvas, 0, selected ? 4 : 2.4);
      const lines = w > 48 ? wrap(node.display, w - 26, 15) : [];
      const groupRows = name && w > 48 ? wrap(name, w - 26, 13) : [];
      const rows = lines.length + groupRows.length;
      if (lines.length && rows * 19 + 48 <= h && measureWidth(value) * 14 / 13 + 29 <= w) {
        mark += measureLines(groupRows, x + 13, y + 25, tone, "start", 13, 640)
          + measureLines(lines, x + 13, y + 25 + groupRows.length * 19, paint.ink, "start", 15, 680)
          + text(x + 13, y + 31 + rows * 19, value, 14, tone, 710, "start", mono);
      } else {
        const ref = "#" + node.number;
        const cx = x + w / 2, cy = y + h / 2, labelWidth = measureWidth(ref) + 10;
        let symbol = (a, b) => rect(a - 8, b - 8, 16, 16, fill, tone, 1);
        if (w >= labelWidth && h >= 24) {
          mark += text(cx, cy + 4, ref, 13, paint.ink, 700, "middle", mono);
        } else if (w >= labelWidth && y + h >= bottom - .01) {
          below = 30;
          mark += measurePath(`M${cx} ${bottom}v9`, tone, 1.5)
            + text(cx, bottom + 24, ref, 13, paint.ink, 700, "middle", mono);
        } else if (h >= 24 && x + w >= end - .01) {
          beside = Math.max(beside, labelWidth + 12);
          mark += measurePath(`M${end} ${cy}h9`, tone, 1.5)
            + text(end + 14, cy + 4, ref, 13, paint.ink, 700, "start", mono);
        } else {
          // Nested slivers cannot hold a number. Locate them in the key
          // without inflating their area or relying on a unique group hue.
          const u = (cx - frame.x) / frame.w, v = (cy - frame.y) / frame.h;
          symbol = (a,b) => rect(a-12,b-8,24,16,paint.face,paint.steel,1)
            + `<circle data-locator="${node.number}" cx="${a-9+18*u}" cy="${b-5+10*v}" r="2.6" fill="${tone}"/>`;
        }
        key.push({ node, detail, symbol });
      }
      body += measureNode(node, [detail, graph.unit].filter(Boolean).join(" · "), mark);
    });
  });
  if (outlines) body += `<g pointer-events="none">${outlines}</g>`;
  const notes = measureKey(view, width + beside, bottom + below + 18, key);
  return { width: width + beside, height: notes.y + 10, content: body + notes.body };
}

function measureRadar(graph, view) {
  const { paint, nodes, narrow } = view;
  const width = narrow ? 450 : 790, column = narrow ? 100 : 167;
  const header = measureHeading(graph, view, width), cx = width / 2;
  const radius = cx - column - 48;
  const categories = categoryNames(graph, nodes);
  const axes = nodes.map((node, i) => {
    const angle = Math.PI * 2 * i / nodes.length;
    const { dx, dy } = measureDirection(angle);
    const side = Math.abs(dx) < 1e-9 ? 0 : Math.sign(dx);
    const w = side ? column : width - 60;
    const label = wrap(categories.label(node) + "  ·  " + measureNumber(node.data.value), w, 14);
    return { node, dx, dy, side, label, w, h: label.length * 19 + 15 };
  });
  const sides = [-1, 1].map(s => axes.filter(a => a.side === s).sort((a, b) => a.dy - b.dy));
  const height = Math.max(2 * radius + 18, ...sides.map(list => list.reduce((sum, a) => sum + a.h, 0)));
  const top = header.top + axes[0].h + 10, cy = top + height / 2;
  const bottom = axes.find(a => !a.side && a.dy > 0);
  axes[0].y = header.top + axes[0].h / 2;
  if (bottom) bottom.y = top + height + 10 + bottom.h / 2;
  // Keep leaders in angular order on either side, moving labels only.
  for (const list of sides) {
    let start = top, end = top + height;
    for (const axis of list) {
      axis.y = Math.max(start + axis.h / 2, cy + axis.dy * (radius + 8));
      start = axis.y + axis.h / 2;
    }
    for (const axis of [...list].reverse()) {
      axis.y = Math.min(end - axis.h / 2, axis.y);
      end = axis.y - axis.h / 2;
    }
  }
  let body = header.body + pointFills(paint,[paint.focus]);
  const points = axes.map(({ node, dx, dy }) => {
    const r = radius * node.data.value / 100;
    return [cx + dx * r, cy + dy * r];
  });
  if (points.length >= 3) body += measurePath("M" + points.map(p => p.join(" ")).join("L") + "Z", "none", 0, paint.mint);
  for (const tick of [25, 50, 75, 100]) {
    body += `<circle cx="${cx}" cy="${cy}" r="${radius * tick / 100}" fill="none" stroke="${paint.steel}" stroke-opacity="${tick === 100 ? 1 : .55}" stroke-width="1.2"/>`;
  }
  for (const { dx, dy, side, y, h } of axes) {
    const x = cx + radius * dx, end = cy + radius * dy;
    const u = side ? cx + side * (radius + 16) : cx, v = side ? y : y - dy * h / 2;
    body += measurePath(`M${cx} ${cy}L${x} ${end}`, paint.steel, .85)
      + measurePath(`M${x} ${end}L${u} ${v}`, paint.steel);
  }
  if (points.length >= 3) body += measurePath("M" + points.map(p => p.join(" ")).join("L") + "Z", paint.teal, 2.5);
  for (const [i, { node, side, y, w, h, label }] of axes.entries()) {
    const left = side < 0 ? 24 : side > 0 ? width - w - 24 : cx - w / 2;
    const [x, v] = points[i];
    const mark = measureTarget(view, node, left - 4, y - h / 2 + 2, w + 8, h - 4)
      + measureLines(label, left + w / 2, y - (label.length - 1) * 9.5 + 5, paint.ink, "middle")
      + measureSymbol(paint, -1, x, v);
    body += measureNode(node, [categories.group(node), String(node.data.value), graph.unit].filter(Boolean).join(" · "), mark);
  }
  const baseline = top + height + (bottom?.h || 0) + 39;
  const scale = words(graph)("Rings from center") + "    0  ·  25  ·  50  ·  75  ·  100";
  body += text(cx, baseline, scale, 13, paint.muted, 600, "middle");
  return { width, height: baseline + 23, content: body };
}

export function measureLayout(graph, view) {
  const render = {
    bar: measureRows, waterfall: measureRows, boxplot: measureRows,
    line: measureCartesian, scatter: measureCartesian, heatmap: measureHeatmap,
    treemap: measureTreemap, radar: measureRadar
  }[view.layout];
  return { ...render(graph, view), annotations: [] };
}
