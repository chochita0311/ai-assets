import { escape, relationName, stateName, words } from "./model.mjs";
import { elbows, mono, numberStamp, pointFills, rect, sizeOf, stroke, text, wrap } from "./svg.mjs";
import { categoryInk } from "./themes.mjs";
import { stepShape } from "./process.mjs";

function flowEdge(graph, e, path, paint, caption = "") {
  const a = graph.byId.get(e.from), b = graph.byId.get(e.to);
  const title = `${a.display} → ${b.display} · ${relationName(graph, e)} · ${stateName(graph, e.status)}`;
  return `<g data-edge="${e.index}"><title>${escape(title)}</title>`
    + stroke(path, e, paint) + caption + "</g>";
}

// Follow the first parent all the way back before allocating a parallel
// lineage. In topological order a secondary parent can appear on either
// side of the first parent. A generated column is never a branch name.
function historyTracks(nodes, edges) {
  const rows = nodes.map((node, i) => ({ node, i, parents: [], radius: 9 }));
  const byId = new Map(rows.map(r => [r.node.id, r]));
  const links = edges.map(e => {
    const a = byId.get(e.from), b = byId.get(e.to);
    b.parents.push(a);
    return { e, a, b, primary: b.parents.length === 1 };
  });
  const named = new Map();
  for (const { node } of rows) {
    const name = node.data?.group;
    if (name && !named.has(name)) named.set(name, named.size);
  }
  const earliest = [];
  for (let i = rows.length - 1; i >= 0; --i) {
    let row = rows[i];
    if (row.lane !== undefined) continue;
    let lane = named.size;
    while (earliest[lane] !== undefined && earliest[lane] <= i) lane++;
    while (row && row.lane === undefined) {
      lane = named.get(row.node.data?.group) ?? lane;
      row.lane = lane;
      earliest[lane] = Math.min(earliest[lane] ?? row.i, row.i);
      row = row.parents[0];
    }
    if (row) earliest[lane] = Math.min(earliest[lane], row.i + 1);
  }

  // Reserve straight continuations first. A skip over a commit in the
  // same authored lane must take a detour, or it would imply a false parent.
  const tracks = Array.from({ length: earliest.length }, () => []);
  const priority = l => l.a.lane === l.b.lane ? 0 : l.primary ? 1 : 2;
  for (const link of [...links].sort((a, b) => priority(a) - priority(b))) {
    const { a, b, primary } = link;
    const free = lane => !rows.some(r => a.i < r.i && r.i < b.i && r.lane === lane)
      && tracks[lane].every(span => span.b.i <= a.i || b.i <= span.a.i);
    const preferred = primary ? [b.lane, a.lane] : [a.lane, b.lane];
    let lane = preferred.find(free) ?? tracks.findIndex((_, i) => i >= earliest.length && free(i));
    if (lane < 0) { lane = tracks.length; tracks.push([]); }
    tracks[lane].push(link);
    link.lane = lane;
  }
  // Give simultaneous merge parents on the same side distinct arrow tips.
  const fans = new Map();
  for (const link of links) {
    const side = Math.sign(link.lane - link.b.lane);
    if (!side) continue;
    const key = side * (link.b.i + 1);
    if (!fans.has(key)) fans.set(key, []);
    fans.get(key).push(link);
  }
  for (const fan of fans.values()) {
    const { b } = fan[0];
    b.radius = Math.max(b.radius, Math.min(20, 7 * fan.length + 2));
    fan.sort((u, v) => Math.abs(u.lane - b.lane) - Math.abs(v.lane - b.lane));
    fan.forEach((link, i) => { link.angle = (i + 1) * Math.PI / (2 * fan.length + 2); });
  }
  return { rows, links, count: tracks.length };
}

function historyLayout(graph, { nodes, edges, paint, narrow, focus }) {
  const t = words(graph);
  const { rows, links, count } = historyTracks(nodes, edges);
  const pitch = narrow ? 30 : 42, column = lane => 26 + pitch * lane;
  const left = column(count - 1) + 28, w = narrow ? 304 : 576;
  const series = Array.from({ length: count }, (_,i) => paint.groups[i % paint.groups.length]);
  let y = 16, symbols = pointFills(paint,series);
  for (const row of rows) {
    const { node, parents, lane } = row;
    const { hash, ref, group } = node.data || {};
    const chosen = focus === node.id;
    const metadata = ["#" + node.number, hash, ref && t("Ref") + " " + ref,
      group && t("Lane") + " " + group, node.at].filter(Boolean).join("   ·   ");
    const head = wrap(metadata, w - 32, 12, Infinity, true);
    const lines = wrap(node.label, w - 32, 16);
    const ancestry = parents.length > 1 ? wrap(t("Parents") + "  "
      + parents.map(r => "#" + r.node.number).join("  ·  "), w - 32, 12, Infinity, true) : [];
    const h = Math.max(2 * row.radius + 44, 22 + 18 * (head.length + ancestry.length) + 22 * lines.length);
    const cx = column(lane), cy = row.cy = y + h / 2;
    const color = series[lane];
    symbols += `<g data-node="${node.number}"><title>${escape(node.display)}</title>`
      + rect(left, y, w, h, chosen ? paint.peach : paint.face, chosen ? paint.clay : "none", 4, chosen ? 2.8 : 1)
      + `<circle cx="${cx}" cy="${cy}" r="${row.radius}" class="pick-outline" fill="url(#point-${lane})" stroke="${chosen ? paint.clay : paint.canvas}" stroke-width="1.5"/><path d="M${left} ${y+h+3}h${w}" stroke="${paint.rule}"/>`;
    if (parents.length > 1) symbols += `<circle cx="${cx}" cy="${cy}" r="${row.radius - 5}" fill="${paint.canvas}"/>`;
    let baseline = y + 22;
    for (const line of head) {
      symbols += text(left + 16, baseline, line, 12, chosen ? paint.ink : color, 650, "start", mono);
      baseline += 18;
    }
    for (const line of lines) {
      symbols += text(left + 16, baseline + 4, line, 16, paint.ink, 650);
      baseline += 22;
    }
    for (const line of ancestry) {
      symbols += text(left + 16, baseline + 1, line, 12, paint.muted, 550, "start", mono);
      baseline += 18;
    }
    symbols += "</g>";
    y += h + 8;
  }
  const paths = links.map(({ e, a, b, lane, angle }) => {
    const x1 = column(a.lane), x2 = column(b.lane), rail = column(lane);
    const out = Math.sign(rail - x1), into = Math.sign(rail - x2);
    const offset = Math.round((a.radius + 1) / Math.SQRT2);
    const start = out ? `M${x1 + out * offset} ${a.cy + offset} C${x1 + out * 22} ${a.cy + 22} ${rail} ${a.cy + 14} ${rail} ${a.cy + a.radius + 23}`
      : `M${x1} ${a.cy + a.radius + 1}`;
    const point = radius => `${x2 + into * Math.round(radius * Math.sin(angle))} ${b.cy - Math.round(radius * Math.cos(angle))}`;
    const end = into ? `V${b.cy - b.radius - 23} C${rail} ${b.cy - 14} ${point(b.radius + 16)} ${point(b.radius + 1)}`
      : `V${b.cy - b.radius - 1}`;
    return flowEdge(graph, e, start + end, paint);
  }).join("");
  return { width: left + w + 20, height: y + 4, content: paths + symbols, annotations: [] };
}

function transitionCaption(graph, edge, maxWidth) {
  const lines = wrap(relationName(graph, edge), maxWidth, 13);
  const w = Math.ceil(Math.max(...lines.map(line => sizeOf(line) * 13))) + 16;
  return { lines, w, h: 8 + 18 * lines.length };
}

function transitionLabel({ lines, w, h }, cx, cy, paint, edge) {
  const color = edge.status === "observed" ? paint.muted : paint.colors[edge.status];
  return rect(cx - w / 2, cy - h / 2, w, h, paint.canvas, "none", 4)
    + lines.map((line, i) => text(cx, cy - h / 2 + 18 + i * 18, line, 13, color, 650, "middle")).join("");
}

// Main transitions run down the page. Each long jump, return and self-call
// gets separate side ports, including when the same pair occurs again.
function swimlaneLayout(graph, view) {
  const { nodes, edges, paint, narrow } = view;
  const pitch = narrow ? 178 : 264;
  const actors = [...new Set(nodes.map(n => n.data.group))];
  const headings = actors.map(name => wrap(name, pitch - 28, 16));
  const head = 24 + Math.max(...headings.map(lines => lines.length)) * 21;
  const rows = nodes.map((node, i) => {
    const decision = node.kind === "decision";
    const w = pitch - (decision ? 16 : 32);
    const lines = wrap(node.label, decision ? w * .48 : w - 30, 16);
    let h = decision ? 88 + (narrow ? 48 : 40) * lines.length : 46 + 20 * lines.length;
    if (node.kind === "start" || node.kind === "end") {
      // A multiline terminal can be taller than it is wide. Fit the outer
      // text rows and the step mark inside even a fully elliptical outline.
      const ratio = Math.max(...lines.map(line => sizeOf(line) * 16 + 4)) / w;
      h = Math.max(h, Math.ceil((20 * lines.length + 12) / Math.sqrt(1 - ratio ** 2)),
        Math.ceil((20 * lines.length + 32) / .84));
    }
    return { node, i, x: pitch * (actors.indexOf(node.data.group) + .5), w, rows: lines,
      h, sides: [[], []] };
  });
  const byId = new Map(rows.map(r => [r.node.id, r]));
  const tracks = [[], []], extra = [0, 0];
  const span = pitch * actors.length;
  const routes = edges.map(e => {
    const a = byId.get(e.from), b = byId.get(e.to);
    const label = transitionCaption(graph, e, pitch - 48);
    if (b.i === a.i + 1 && !a.direct) {
      a.direct = label;
      return { e, a, b, label };
    }
    const side = b.i > a.i ? 1 : 0;
    const start = Math.min(a.i, b.i), end = Math.max(a.i, b.i);
    let lane = tracks[side].findIndex(occupied => occupied.every(t => t.end < start || end < t.start));
    if (lane < 0) { lane = tracks[side].length; tracks[side].push([]); }
    tracks[side][lane].push({ start, end });
    const from = { h: label.h + 8 }, to = { h: 24 };
    a.sides[side].push(from);
    b.sides[side].push(to);
    const room = (side ? span - a.x : a.x) - a.w / 2;
    extra[side] = Math.max(extra[side], label.w + 16 - room);
    return { e, a, b, label, side, lane, from, to };
  });

  const margin = side => 16 + extra[side] + 22 * tracks[side].length;
  const left = margin(0), width = left + span + margin(1);
  let y = head + 40;
  for (const row of rows) {
    row.x += left;
    row.y = y;
    const heights = row.sides.map(ports => ports.reduce((sum, p) => sum + p.h, 0));
    row.h = Math.max(row.h, 32 + Math.max(...heights));
    row.sides.forEach((ports, side) => {
      let offset = -heights[side] / 2;
      for (const port of ports) {
        const dy = offset + port.h / 2;
        const ratio = Math.abs(dy) * 2 / row.h;
        let dx = row.w / 2;
        if (row.node.kind === "decision") dx *= 1 - ratio;
        if (["start", "end"].includes(row.node.kind)) {
          dx -= Math.min(row.h, row.w) / 2 * (1 - Math.sqrt(1 - ratio * ratio));
        }
        port.x = row.x + (side ? dx : -dx);
        port.y = y + row.h / 2 + dy;
        offset += port.h;
      }
    });
    y += row.h + (row.direct ? row.direct.h + 40 : 24);
  }

  let bands = "";
  headings.forEach((lines, i) => {
    const x = left + i * pitch, role = categoryInk(paint,i);
    bands += rect(x, 16, pitch, y - 16, i % 2 ? paint.raised : paint.canvas, paint.rule, 0)
      + rect(x, 16, pitch, head, role.fill, paint.rule, 0)
      + `<path d="M${x} ${16+head}h${pitch}" stroke="${role.ink}" stroke-width="2"/>`;
    lines.forEach((line, j) => {
      bands += text(x + pitch / 2, 22 + head / 2 + (j - (lines.length - 1) / 2) * 21,
        line, 16, role.ink, 700, "middle");
    });
  });
  const paths = routes.map(({ e, a, b, label, side, lane, from, to }) => {
    let path, cx, cy;
    if (!from) {
      cy = (a.y + a.h + b.y) / 2;
      cx = (a.x + b.x) / 2;
      path = elbows([[a.x, a.y + a.h], [a.x, cy], [b.x, cy], [b.x, b.y - 2]]);
    } else {
      const sign = side ? 1 : -1;
      const rail = side ? width - 16 - lane * 22 : 16 + lane * 22;
      // A tall caption beside a sloped diamond must clear its widest point.
      cx = a.x + sign * (a.w / 2 + label.w / 2 + 10);
      cy = from.y;
      path = elbows([[from.x, from.y], [rail, from.y], [rail, to.y], [to.x + 2 * sign, to.y]]);
    }
    return flowEdge(graph, e, path, paint, transitionLabel(label, cx, cy, paint, e));
  }).join("");
  const steps = rows.map(row => stepShape(graph, row, view)).join("");
  return { width, height: y + 16, content: bands + paths + steps, annotations: [] };
}

// Category ribs and the common spine are structural guides. Only the
// individual arrows carry evidence, which may differ even within one rib.
function fishboneLayout(graph, { nodes, edges, paint, narrow, focus }) {
  const t = words(graph);
  const effect = nodes.find(n => n.kind === "effect");
  const evidence = new Map(edges.map(e => [e.from, e]));
  const groups = new Map(), boxWidth = narrow ? 148 : 184, pitch = boxWidth + 116;
  for (const node of nodes) {
    if (node === effect) continue;
    const name = node.data.group, edge = evidence.get(node.id);
    if (!groups.has(name)) groups.set(name, []);
    const reason = wrap(node.label, boxWidth - 24, 15);
    const relation = wrap(relationName(graph, edge), boxWidth - 24, 13);
    const h = 36 + reason.length * 20 + relation.length * 18;
    groups.get(name).push({ node, edge, reason, relation, h });
  }
  const ribs = [...groups].map(([name, causes], i) => {
    const heading = wrap(name, boxWidth + 6, 15);
    const head = 20 + heading.length * 20;
    const h = head + 14 + causes.reduce((sum, c) => sum + c.h + 12, 0);
    return { i, heading, head, causes, h };
  });
  const effectW = narrow ? 252 : 196;
  const result = wrap(effect.label, effectW - 32, 16);
  const effectH = 48 + result.length * 22;
  let width, height, endX, endY, spine, arrowhead;
  if (narrow) {
    width = 460;
    const center = width / 2;
    let y = 20;
    for (let i = 0; i < ribs.length; i += 2) {
      const h = Math.max(ribs[i].h, ribs[i + 1]?.h || 0);
      for (const rib of ribs.slice(i, i + 2)) {
        const right = rib.i % 2 === 1;
        Object.assign(rib, { x: right ? width - 16 - boxWidth : 16, y, down: 1,
          sign: right ? -1 : 1, tipX: center, tipY: y + h });
      }
      y += h + 12;
    }
    endX = center - effectW / 2;
    endY = y + 16;
    height = endY + effectH + 20;
    spine = `M${center} 20V${endY - 9}`;
    arrowhead = `M${center} ${endY}l-7 -14h14Z`;
  } else {
    const extent = side => Math.max(effectH / 2, ...ribs.filter(r => r.i % 2 === side).map(r => r.h));
    const center = 20 + extent(0);
    endX = Math.ceil(ribs.length / 2) * pitch + 48;
    endY = center - effectH / 2;
    width = endX + effectW + 20;
    height = center + extent(1) + 20;
    spine = `M20 ${center}H${endX - 9}`;
    arrowhead = `M${endX} ${center}l-14 -7v14Z`;
    for (const rib of ribs) {
      const x = 20 + Math.floor(rib.i / 2) * pitch;
      const down = rib.i % 2 ? -1 : 1;
      const y = down > 0 ? center - rib.h : center + rib.h - rib.head;
      Object.assign(rib, { x, y, down, sign: 1, tipX: x + pitch - 22, tipY: center });
    }
  }
  let content = `<path d="${spine}" fill="none" stroke="${paint.steel}" stroke-width="3"/>`
    + `<path d="${arrowhead}" fill="${paint.steel}"/>`;
  for (const { x, y, down, sign, tipX, tipY, heading, head, causes, i } of ribs) {
    const role = categoryInk(paint,i);
    const hx = sign > 0 ? x : x - 30;
    const startX = sign > 0 ? x + boxWidth + 30 : hx;
    const startY = y + head / 2;
    content += `<path d="M${startX} ${startY}L${tipX} ${tipY}" stroke="${role.ink}" stroke-width="2" fill="none"/>`
      + rect(hx, y, boxWidth + 30, head, role.fill, role.ink, 4);
    heading.forEach((line, j) => {
      content += text(hx + 12, y + 25 + 20 * j, line, 15, role.ink, 700);
    });
    let cursor = startY + down * (head / 2 + 12);
    for (const { node, reason, relation, edge, h } of causes) {
      const top = down > 0 ? cursor : cursor - h;
      const mid = top + h / 2;
      const junction = startX + (tipX - startX) * (mid - startY) / (tipY - startY);
      const path = `M${sign > 0 ? x + boxWidth : x} ${mid}H${junction - sign}`;
      const chosen = node.id === focus;
      content += flowEdge(graph, edge, path, paint)
        + `<g data-node="${node.number}"><title>${escape(node.display)}</title>`
        + rect(x, top, boxWidth, h, chosen ? paint.peach : paint.face, chosen ? paint.clay : paint.rule, 4, chosen ? 2.8 : 1)
        + numberStamp(x + 12, top + 8, node.number, role.ink, paint.reverse)
        + text(x + boxWidth - 12, top + 20, stateName(graph, edge.status), 12,
          edge.status === "observed" ? paint.muted : paint.colors[edge.status], 700, "end");
      let baseline = top + 42;
      for (const line of reason) {
        content += text(x + 12, baseline, line, 15, paint.ink, 650);
        baseline += 20;
      }
      for (const line of relation) {
        content += text(x + 12, baseline, line, 13, paint.muted, 500);
        baseline += 18;
      }
      content += "</g>";
      cursor += down * (h + 12);
    }
  }
  const chosen = effect.id === focus;
  content += `<g data-node="${effect.number}"><title>${escape(effect.display)}</title>`
    + rect(endX, endY, effectW, effectH, paint.teal, chosen ? paint.clay : paint.teal, 4, chosen ? 2.8 : 1.8)
    + text(endX + 16, endY + 24, t("Effect") + "  #" + effect.number, 13, paint.reverse, 700);
  result.forEach((line, i) => {
    content += text(endX + 16, endY + 49 + 22 * i, line, 16, paint.reverse, 700);
  });
  return { width, height, content: content + "</g>", annotations: [] };
}

export function flowLayout(graph, view) {
  switch (view.layout) {
    case "git": return historyLayout(graph, view);
    case "swimlane": return swimlaneLayout(graph, view);
    case "fishbone": return fishboneLayout(graph, view);
    default: throw new Error("Unknown flow layout");
  }
}
