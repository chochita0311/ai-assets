import { escape, relationName, stateName, words } from "./model.mjs";
import { mono, rect, sizeOf, text, wrap } from "./svg.mjs";
import { decimalScale } from "./quantities.mjs";

// Each long ribbon reserves its own strip at every intermediate column. The
// common scale is never recalculated per column, including at splits and joins.
export function sankeyLayout(graph, view) {
  const { nodes, edges, paint, narrow, focus } = view;
  const t = words(graph);
  const bar = 13;
  const amount = value => String(value) + (graph.unit ? " " + graph.unit : "");
  const digitsWidth = value => Math.ceil(sizeOf(String(value), true) * 13) + 2;
  // A unit may continue on the next line. A number broken across baselines
  // can be mistaken for two measurements, especially in a right-aligned key.
  const amountRows = (value, space) => {
    if (!graph.unit || sizeOf(amount(value), true) * 13 <= space) return [amount(value)];
    return [String(value), ...wrap(graph.unit, space, 13, Infinity, true)];
  };
  const boxes = new Map(nodes.map(node => [node.id,
    { node, ins: [], outs: [], rank: 0, order: node.number }]));
  const scale = decimalScale(edges.map(e => e.value));
  const ribbons = edges.map((edge,i) => {
    const a = boxes.get(edge.from), b = boxes.get(edge.to);
    const r = { edge, a, b, weight: scale.digits[i] };
    a.outs.push(r);
    b.ins.push(r);
    return r;
  });
  const queue = [...boxes.values()].filter(b => !b.ins.length);
  const degrees = new Map([...boxes.values()].map(b => [b, b.ins.length]));
  for (const b of queue) {
    for (const { b: to } of b.outs) {
      to.rank = Math.max(to.rank, b.rank + 1);
      degrees.set(to, degrees.get(to) - 1);
      if (!degrees.get(to)) queue.push(to);
    }
  }
  if (queue.length !== nodes.length) throw new Error("Sankey needs a directed acyclic graph");
  const last = Math.max(...queue.map(b => b.rank));
  const cols = Array.from({ length: last + 1 }, () => []);
  for (const box of boxes.values()) {
    // Keep all sinks together so the same total can be read at both ends.
    if (!box.outs.length) box.rank = last;
    const flows = box.ins.length ? box.ins : box.outs;
    box.value = scale.number(flows.reduce((sum, r) => sum + r.weight, 0n));
    cols[box.rank].push(box);
  }
  const step = Math.max(narrow ? 214 : 294, ...queue.map(b => digitsWidth(b.value) + 28));
  for (const box of boxes.values()) {
    box.lines = wrap(box.node.display, step - 28, 15);
    box.values = amountRows(box.value, step - 28);
    box.pad = 18 * (box.lines.length + box.values.length) + 23;
  }
  for (const r of ribbons) {
    r.stops = [];
    for (let col = r.a.rank + 1; col < r.b.rank; col++) {
      const mid = { order: r.a.order, pad: 5, value: r.edge.value };
      cols[col].push(mid);
      r.stops.push(mid);
    }
  }
  const maxVolume = Math.max(...cols.map(col => col.reduce((v, b) => v + b.value, 0)));
  const pixels = Math.max(230, 44 * Math.max(...cols.map(c => c.length)));
  const height = 48 + pixels + Math.max(...cols.map(col => col.reduce((sum, b) => sum + b.pad, 0)));
  const width = step * cols.length;
  for (const [i, col] of cols.entries()) {
    for (const b of col) b.h = b.value / maxVolume * pixels;
    let y = (height - col.reduce((sum, b) => sum + b.pad + b.h, 0)) / 2;
    for (const b of col.sort((a,b) => a.order - b.order)) {
      b.x = Math.round(step * (i + .5) - bar / 2);
      b.y = y + b.pad - 3;
      y += b.h + b.pad;
    }
  }
  for (const box of boxes.values()) {
    let left = box.y, right = box.y;
    for (const r of box.ins.sort((a,b) => a.a.y - b.a.y)) {
      r.end = left;
      left += r.edge.value / maxVolume * pixels;
    }
    for (const r of box.outs.sort((a,b) => a.b.y - b.b.y)) {
      r.start = right;
      right += r.edge.value / maxVolume * pixels;
    }
  }
  const curve = ([x,y], [u,v]) => `C${(x+u)/2} ${y} ${(x+u)/2} ${v} ${u} ${v}`;
  const hue = box => paint.groups[(box.node.number - 1) % paint.groups.length];
  let content = "";
  for (const { edge, a, b, start, end, stops } of ribbons) {
    const top = [[a.x + bar, start], ...stops.map(s => [s.x + bar / 2, s.y]), [b.x, end]];
    const h = edge.value / maxVolume * pixels;
    const bottom = top.map(([x,y]) => [x, y + h]).reverse();
    const trace = side => side.slice(1).map((p, i) => curve(side[i], p)).join("");
    const d = "M" + top[0].join(" ") + trace(top) + "L" + bottom[0].join(" ") + trace(bottom) + "Z";
    const active = focus === a.node.id || focus === b.node.id;
    const fade = "flow-" + edge.index;
    const title = [a.node.display + " → " + b.node.display, amount(edge.value),
      relationName(graph, edge), stateName(graph, edge.status)].join(" · ");
    content += `<defs><linearGradient id="${fade}"><stop stop-color="${hue(a)}"/><stop offset="1" stop-color="${hue(b)}"/></linearGradient></defs>`
      + `<g data-edge="${edge.index}"><title>${escape(title)}</title><path class="ribbon" d="${d}" fill="url(#${fade})" fill-opacity="${active ? .68 : .44}"/>` +
      `<path d="M${top[0].join(" ")}${trace(top)}" fill="none" stroke="${paint.colors[edge.status]}" stroke-dasharray="${paint.patterns[edge.status] || "none"}" stroke-width="1.25"/></g>`;
  }
  for (const b of boxes.values()) {
    const { x, y, node, lines, values } = b;
    const active = node.id === focus;
    const cx = x + bar / 2;
    const baseline = y - b.pad + 23;
    content += `<g data-node="${node.number}"><title>${escape(node.display + " · " + amount(b.value))}</title>` +
      rect(x, y, bar, b.h, hue(b), active ? paint.clay : "none", 0, 2.8) +
      `<g paint-order="stroke" stroke="${paint.canvas}" stroke-width="4" stroke-linejoin="round">`;
    lines.forEach((line, i) => { content += text(cx, baseline + i*18, line, 15, paint.ink, 700, "middle"); });
    values.forEach((line, i) => { content += text(cx, baseline + (lines.length+i)*18, line, 13, hue(b), 700, "middle", mono); });
    content += "</g></g>";
  }
  // Bind each amount to the same two endpoints on paper, even when flows
  // cross. Column stops survive narrowing and do not depend on the unit.
  const room = width - 48, quantity = width - 24;
  const key = edge => relationName(graph,edge) + "  ·  " + stateName(graph,edge.status);
  const same = edges.every(edge => edge.label === edges[0].label && edge.status === edges[0].status);
  const middle = Math.floor(width * .46);
  const amountLeft = quantity - Math.max(130, ...edges.map(edge => digitsWidth(edge.value)));
  const split = amountLeft - middle < 180;
  const rule = y => `<path d="M24 ${y}H${width-24}" stroke="${paint.rule}"/>`;
  let y = height + 10;
  content += rule(y)
    + text(24, y + 24, t("From") + " → " + t("To"), 14, paint.teal, 700)
    + text(quantity, y + 24, t("Flow quantities"), 14, paint.teal, 700, "end");
  if (same) {
    const rows = wrap(key(edges[0]), split ? room : amountLeft-middle-20, 13);
    if (split) y += 20;
    for (const [i,row] of rows.entries()) {
      content += text(split ? 24 : middle, y+24+i*19, row, 13, paint.colors[edges[0].status],620);
    }
    y += 19 * (rows.length-1);
  } else if (!split) {
    content += text(middle, y + 24, t("Relation") + " · " + t("Evidence"), 13, paint.teal, 700);
  }
  y += 37;
  for (const {edge,a,b} of ribbons) {
    const ends = a.node.display + " → " + b.node.display, value = amount(edge.value);
    const name = wrap(ends, (split ? amountLeft : middle) - 50, 14);
    const figures = amountRows(edge.value, quantity-amountLeft);
    const facts = same ? [] : wrap(key(edge), split ? room-12 : amountLeft-middle-18, 13);
    const n = Math.max(name.length, figures.length), offset = split ? n * 19 : 0;
    const h = Math.max(n * 19, offset + facts.length * 19) + 15;
    content += `<g data-edge="${edge.index}"><title>${escape(ends + "  ·  " + value + "  ·  " + key(edge))}</title>`
      + rect(24,y,room,h,"transparent","none",0) + rule(y)
      + `<path d="M24 ${y+10}v14" stroke="${hue(a)}" stroke-width="4"/>`;
    for (const [i,line] of name.entries()) content += text(36,y+22+i*19,line,14,paint.ink,610);
    for (const [i,line] of figures.entries()) content += text(quantity,y+22+i*19,line,13,paint.ink,700,"end",mono);
    for (const [i,line] of facts.entries()) content += text(split ? 36 : middle,y+22+offset+i*19,line,13,paint.colors[edge.status],570);
    content += "</g>";
    y += h;
  }
  return { width, height: y + 22, content: content + rule(y), annotations: [] };
}
