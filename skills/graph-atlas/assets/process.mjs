import { arrow, escape, groupsFor, kindName, relationName, stateName, words } from "./model.mjs";
import { mono, numberStamp, rect, sizeOf, stampWidth, stroke, text, wrap, elbows } from "./svg.mjs";
import { roleInk } from "./themes.mjs";

export function stepShape(graph, b, { paint, focus }) {
  const { ink, teal } = paint;
  const { node, x, y, w, h, rows } = b;
  const decision = node.kind === "decision", terminal = node.kind === "start" || node.kind === "end";
  const chosen = focus === node.id;
  const action = roleInk(paint, "process");
  const fill = node.kind === "start" ? teal : terminal ? paint.mint : action.fill;
  let body = `<g data-node="${node.number}"><title>${escape(node.display)}</title>`;
  if (decision) {
    body += `<polygon points="${x},${y} ${x + w / 2},${y + h / 2} ${x},${y + h} ${x - w / 2},${y + h / 2}" fill="${paint.sand}" stroke="${chosen ? paint.clay : paint.brown}" stroke-width="${chosen ? 2.8 : 1.85}"/>`;
  } else {
    const outline = chosen && node.kind !== "start";
    body += rect(x - w / 2, y, w, h, fill, outline ? paint.clay : terminal ? teal : action.ink,
      terminal ? h / 2 : 4, outline ? 2.8 : 1.65);
    if (node.kind === "start") {
      body += `<rect class="start-outline" visibility="${chosen ? "visible" : "hidden"}" pointer-events="none" x="${x - w / 2 - 4}" y="${y - 4}" width="${w + 8}" height="${h + 8}" rx="${h / 2 + 4}" fill="none" stroke="${paint.clay}" stroke-width="1.65"/>`;
    }
  }
  const cy = y + h / 2 - rows.length * 10;
  const tone = decision ? paint.brown : terminal ? teal : action.ink;
  const inverse = node.kind === "start";
  const name = kindName(graph, node);
  const stamp = stampWidth(node.number);
  const label = x - (stamp + 7 + sizeOf(name) * 11.5) / 2;
  body += numberStamp(label, cy - 15, node.number, inverse ? paint.mint : tone, inverse ? teal : paint.reverse)
    + text(label + stamp + 7, cy - 2, name, 11.5, inverse ? paint.reverse : tone, 700);
  rows.forEach((line,i) => {
    body += text(x, cy + 21 + i * 20, line, 16, inverse ? paint.reverse : ink, 720, "middle");
  });
  return body + "</g>";
}

// Keep branch labels in the gutter between rows. Long jumps and returns use
// outer lanes so a line cannot run through an intervening decision or step.
export function flowchartLayout(graph, selection, rows) {
  const { edges, paint } = selection, { colors, muted } = paint;
  const positions = new Map(), notes = [];
  const compact = selection.narrow;
  const pitch = compact ? 160 : 312;
  const span = Math.max(1, ...rows.map(row => row.length)) * pitch;
  const width = compact ? Math.max(420, span + 24) : Math.max(450, span + 48);
  const tiers = rows.map((row, i) => {
    const boxes = row.map((node, j) => {
      const decision = node.kind === "decision";
      const wrapAt = compact ? (decision ? 84 : 119) : (decision ? 144 : 202);
      const lines = wrap(node.label, wrapAt, 16);
      const h = decision ? 84 + 40 * lines.length : 46 + 20 * lines.length;
      const x = width / 2 + (j - (row.length - 1) / 2) * pitch;
      const b = { node, x, w: compact ? 148 : decision ? 286 : 246, h, rows: lines, rank: i };
      positions.set(node.id, b);
      return b;
    });
    return { boxes, height: Math.max(...boxes.map(b => b.h)), bands: [] };
  });
  let outside = 0;
  const routes = edges.map(e => {
    const a = positions.get(e.from), b = positions.get(e.to);
    const side = b.rank !== a.rank + 1 ? ++outside : 0;
    const cx = side ? a.x + 72 : (a.x + b.x) / 2;
    const full = e.label;
    const long = sizeOf(full) * 13 > (compact ? 86 : side ? 100 : 214);
    const ref = String(notes.length + 1);
    if (long || side) notes.push({ ref, group: { edge: e, members: [e] } });
    const caption = long ? `[${ref}]` : full;
    const w = Math.ceil(sizeOf(caption) * 13 + 18);
    const { bands } = tiers[a.rank];
    let band = bands.findIndex(occupied => occupied.every(p => Math.abs(p.cx - cx) > (w + p.w) / 2 + 12));
    if (band < 0) { band = bands.length; bands.push([]); }
    bands[band].push({ cx, w });
    return { e, a, b, side, cx, w, caption, band };
  });
  let y = outside ? 58 : 24;
  for (const tier of tiers) {
    tier.top = y;
    for (const b of tier.boxes) b.y = y + (tier.height - b.h) / 2;
    y += tier.height;
    tier.bottom = y;
    y += tier.bands.length ? 46 + 34 * tier.bands.length : 24;
  }
  let paths = "", captions = "";
  for (const { e, a, b, side, cx, w, caption, band } of routes) {
    const cy = tiers[a.rank].bottom + 36 + 34 * band;
    const tip = `${a.node.display} → ${b.node.display} · ${e.label} · ${stateName(graph, e.status)}`;
    const hops = side ? [[width + 24 * side, cy], [width + 24 * side, tiers[b.rank].top - 17], [b.x, tiers[b.rank].top - 17]]
      : [[b.x, cy]];
    const route = elbows([[a.x, a.y+a.h], [a.x,cy], ...hops, [b.x,b.y-2]]);
    paths += `<g>${stroke(route, e, paint)}</g>`;
    captions += `<g data-edge="${e.index}"><title>${escape(tip)}</title>`
      + `<path d="${route}" class="target-path" fill="none" stroke="transparent" stroke-width="8"/>`
      + rect(cx - w / 2, cy - 12, w, 24, paint.canvas, "none", 4)
      + text(cx, cy + 4, caption, 13, e.status === "observed" ? muted : colors[e.status], 700, "middle") + "</g>";
  }
  const symbols = [...positions.values()].map(b => stepShape(graph, b, selection)).join("");
  return { width: width + (outside ? 24 * (outside + 1) : 0), height: y,
    content: paths + captions + symbols, annotations: notes };
}

// The timeline is an ordinal list. A shared axis never creates an edge.
export function timelineLayout(graph, selection) {
  const { paint } = selection, { colors, ink, muted, clay, teal } = paint;
  const t = words(graph);
  const order = selection.nodes;
  const groups = groupsFor(selection.edges), positions = new Map();
  const ports = new Map(order.map(n => [n.id, []]));
  for (const { edge } of groups) {
    ports.get(edge.from).push(edge);
    ports.get(edge.to).push(edge);
  }
  let y = 28, nodes = "", unknown = false;
  let firstMark, lastMark;
  const x = 206, end = 650;
  for (const n of order) {
    if (!n.at && !unknown) {
      y += 12;
      nodes += text(32, y + 12, t("Without a recorded time"), 14, muted, 650);
      y += 32;
      unknown = true;
    }
    const rows = wrap(n.display, end - x - 44, 15);
    const count = ports.get(n.id).length;
    const height = Math.max(52 + rows.length * 20, count * 16 + 16);
    const cy = y + height / 2;
    const role = roleInk(paint, n.kind);
    const tone = n.id === selection.focus ? clay : role?.ink ?? (n.at ? teal : muted);
    positions.set(n.id, { cy, node: n, start: cy - 8 * (count - 1) });
    nodes += `<g data-node="${n.number}"><title>${escape(n.display)}</title>`
      + rect(x, y, end - x, height, role?.fill ?? (n.at ? paint.raised : paint.canvas), n.id === selection.focus || role ? tone : paint.rule, 4)
      + text(x + 18, y + 23, kindName(graph, n), 12, tone, 700)
      + text(end - 16, y + 23, "#" + n.number, 12, tone, 640, "end", mono);
    rows.forEach((row, i) => { nodes += text(x + 18, y + 46 + i * 20, row, 15, ink, 660); });
    if (n.at) {
      if (firstMark == null) firstMark = cy;
      lastMark = cy;
      const [date, time] = n.at.split("T");
      const tick = x - 17;
      const stamp = time || "";
      const timeSize = Math.min(13, 151 / Math.max(1, sizeOf(stamp,true)));
      nodes += text(tick - 24, cy - 4, date, 15, ink, 650, "end", mono)
        + text(tick - 24, cy + 16, stamp, timeSize, muted, 520, "end", mono)
        + `<circle class="pick-outline" cx="${tick}" cy="${cy}" r="5.5" fill="${tone}" stroke="${paint.canvas}" stroke-width="2"/>`;
    }
    nodes += "</g>";
    y += height + 16;
  }
  let links = "";
  if (firstMark < lastMark) {
    nodes = `<path d="M${x-17} ${firstMark}V${lastMark}" stroke="${paint.rule}" stroke-width="1.4"/>` + nodes;
  }
  const annotations = [], laneEnds = [];
  const arcs = groups.map(group => {
    const a = positions.get(group.edge.from), b = positions.get(group.edge.to);
    const from = a.start + 16 * ports.get(a.node.id).indexOf(group.edge);
    const to = b.start + 16 * ports.get(b.node.id).lastIndexOf(group.edge);
    return { group, a, b, from, to, start: Math.min(from, to), stop: Math.max(from, to) };
  }).sort((a, b) => a.start - b.start || a.stop - b.stop);
  const allPorts = arcs.flatMap(a => [a.from, a.to]);
  for (const { group, a, b, from, to, start, stop } of arcs) {
    const { edge, members, number } = group;
    let lane = laneEnds.findIndex(end => end < start - 36);
    if (lane < 0) lane = laneEnds.length;
    laneEnds[lane] = stop;
    const turn = end + 36 + lane * 44;
    const middle = (start + stop) / 2;
    const mid = [0, 16, -16, 32, -32, 48, -48].map(d => middle + d).find(value =>
      value > start + 13 && value < stop - 13 && allPorts.every(port => Math.abs(port - value) > 13)) ?? middle;
    const d = elbows([[end,from],[turn,from],[turn,to],[end+2,to]], 8);
    const title = `${a.node.display} ${arrow(edge)} ${b.node.display} · ${relationName(graph, edge)} · ${stateName(graph, edge.status)}`;
    links += `<g data-edge="${members.map(m => m.index)}"><title>${escape(title)}</title>`
      + stroke(d, edge, paint) + rect(turn - 14, mid - 10, 28, 20, colors[edge.status], "none", 3)
      + text(turn, mid + 4, number, 12, paint.reverse, 700, "middle", mono) + "</g>";
    annotations.push({ ref: String(number), group });
  }
  annotations.sort((a, b) => a.group.number - b.group.number);
  return { width: Math.max(740, end + 44 * laneEnds.length + 36), height: y + 12, content: links + nodes, annotations };
}
