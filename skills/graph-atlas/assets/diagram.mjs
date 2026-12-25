import { arrow, counts, escape, groupsFor, isNetwork, kindName, readingGuide, relationName, scopeLabel, sourceSummary, stateName, words } from "./model.mjs";
import { flowchartLayout, timelineLayout } from "./process.mjs";
import { structureLayout } from "./structures.mjs";
import { measureLayout } from "./measures.mjs";
import { flowLayout } from "./flows.mjs";
import { workLayout } from "./work.mjs";
import { sankeyLayout } from "./sankey.mjs";
import { matrixLayout } from "./matrix.mjs";
import { networkLayout } from "./network.mjs";
import { paletteFor, roleInk } from "./themes.mjs";
import { elbows, headingBand, markers, mono, rect, sizeOf, stroke, symbol, text, wrap } from "./svg.mjs";

// Rank directed acyclic portions first. Break a cycle deterministically for placement only.
function layers(nodes, groups, balance = true) {
  // Put sessions between shared sources so a shared URL cannot look like a continuation.
  const sessions = nodes.filter(n => n.kind === "session");
  const resources = nodes.filter(n => n.kind !== "session");
  const ids = new Set(sessions.map(n => n.id));
  if (sessions.length >= 2 && resources.length && groups.every(g => ids.has(g.edge.from))) {
    const mid = Math.floor(resources.length / 2);
    return [resources.slice(0, mid), sessions, resources.slice(mid)].filter(col => col.length);
  }
  const remaining = new Set(nodes.map(n => n.id));
  const rank = new Map();
  const edges = groups.map(g => g.edge).filter(e => e.from !== e.to);
  while (remaining.size) {
    const free = [...remaining].filter(id => !edges.some(e => e.to === id && remaining.has(e.from)));
    if (!free.length) free.push(remaining.values().next().value);
    for (const id of free) {
      const prior = edges.filter(e => e.to === id && rank.has(e.from)).map(e => rank.get(e.from) + 1);
      rank.set(id, Math.max(0, ...prior));
      remaining.delete(id);
    }
  }
  const columns = [];
  const count = Math.max(...rank.values()) + 1;
  for (const n of nodes) {
    const i = balance && count === 1 && nodes.length > 3 ? columns.flat().length % 3 : rank.get(n.id);
    (columns[i] ||= []).push(n);
  }
  return columns;
}

function box(node, degree, compact = false) {
  const width = compact ? 142 : 212;
  const title = wrap(node.label, width - 32, 16, 3);
  const height = Math.max(57 + title.length * 21, 24 + 25 * degree);
  return { node, width, height, title, left: [], right: [] };
}

function schemaBox(node, edges) {
  const required = new Set();
  for (const edge of edges) {
    if (edge.from === node.id) for (const name of edge.fk.from) required.add(name);
    if (edge.to === node.id) for (const name of edge.fk.to) required.add(name);
  }
  const essential = field => field.keys.length || required.has(field.name);
  const keys = node.fields.filter(essential);
  const shown = [...keys, ...node.fields.filter(field => !essential(field))].slice(0, Math.max(6, keys.length));
  return { node, shown, more: node.fields.length - shown.length, left: [], right: [] };
}

// Use the same column stops in every visible table. A composite identifier
// can carry several roles; it still starts on the same grid as a plain field.
function schemaGrid(boxes, stacked) {
  const columns = boxes.flatMap(b => b.shown);
  const roles = ["PK", "FK", "UK"].filter(key => columns.some(c => c.keys.includes(key)));
  const typeWidth = columns.reduce((w, c) => Math.max(w, Math.min(98, Math.ceil(sizeOf(c.type, true) * 12.5))), 56);
  const roleWidth = roles.length * 27;
  const desired = columns.reduce((w, c) => Math.max(w, 40 + typeWidth + roleWidth + sizeOf(c.name, true) * 14.5), 312);
  const width = stacked ? 300 : Math.min(376, Math.ceil(desired / 8) * 8);
  const nameWidth = width - 40 - typeWidth - roleWidth;
  return { width, roles, typeWidth, nameWidth,
    nameX: 14, roleX: 14 + nameWidth + 8 };
}

function tableBox(b, grid) {
  b.width = grid.width;
  b.title = wrap(b.node.label, b.width - 65 - sizeOf("#" + b.node.number, true) * 13, 17.5);
  b.head = 20 + b.title.length * 22;
  let y = b.head + 2;
  b.rows = b.shown.map(field => {
    const name = wrap(field.name, grid.nameWidth, 14.5, Infinity, true);
    const type = wrap(field.type, grid.typeWidth, 12.5, Infinity, true);
    const height = 12 + 18 * Math.max(name.length, type.length);
    const row = { field, name, type, y, center: y + height / 2, height };
    y += height;
    return row;
  });
  b.grid = grid;
  b.height = y + (b.more ? 30 : 0) + 3;
}

function moreColumns(graph, count) {
  return words(graph)(count === 1 ? "+ {0} more column" : "+ {0} more columns", count);
}

function tableBody(graph, b, paint) {
  const { node, title, width, height, rows, grid, head } = b;
  const { teal, rule, reverse, ink, muted, focus, brown } = paint;
  let html = headingBand(width, head, teal);
  html += `<path transform="translate(14 13)" d="${symbol(node.kind)}" stroke="${reverse}" fill="none" stroke-width="1.6" stroke-linejoin="round"><title>${escape(kindName(graph, node))}</title></path>`;
  title.forEach((line, i) => { html += text(40, 27 + i * 22, line, 17.5, reverse, 690); });
  html += text(width - 14, 26, "#" + node.number, 12.5, paint.heading, 550, "end", mono);
  for (const [i, row] of rows.entries()) {
    const field = row.field;
    const baseline = row.center + 5;
    html += `<g class="column" data-field="${escape(field.name)}">`;
    if (i) html += `<path d="M12 ${row.y}H${width - 12}" stroke="${rule}" stroke-width=".8"/>`;
    row.name.forEach((line, j) => { html += text(grid.nameX, baseline + (j - (row.name.length - 1) / 2) * 18,
      line, 14.5, ink, field.keys.includes("PK") ? 610 : 500, "start", mono); });
    for (const [index, key] of grid.roles.entries()) {
      if (!field.keys.includes(key)) continue;
      const x = grid.roleX + 27 * index;
      const color = key === "FK" ? focus : key === "UK" ? brown : teal;
      const fill = key === "FK" ? paint.focusFill : key === "UK" ? paint.sand : paint.heading;
      html += rect(x, row.center - 9, 23, 18, fill, "none", 3)
        + text(x + 11.5, row.center + 4, key, 12, color, 700, "middle", mono);
    }
    row.type.forEach((line, j) => { html += text(width - 14, baseline - .6 + (j - (row.type.length - 1) / 2) * 18,
      line, 12.5, muted, 480, "end", mono); });
    html += "</g>";
  }
  if (b.more) {
    html += `<path d="M12 ${height - 33}H${width - 12}" stroke="${rule}"/>`;
    html += text(14, height - 13, moreColumns(graph, b.more), 12.5, muted);
  }
  return html;
}

// A self-reference need not reserve a separate lane down the whole page.
// Reuse its horizontal space only beyond the previous route and label.
function stackRoutes(groups) {
  const lanes = [];
  for (const route of groups) {
    if (!route.sideLane) continue;
    const top = Math.min(route.start.y, route.end.y);
    const bottom = Math.max(route.start.y, route.end.y);
    let lane = 0;
    while (lanes[lane]?.some(([a, b]) => top <= b + 22 && bottom >= a - 22)) lane++;
    (lanes[lane] ??= []).push([top, bottom]);
    route.sideLane = lane + 1;
  }
  return lanes.length;
}

// Fan incoming references around one port per column tuple. The short
// horizontal ticks mark only participating rows, even for non-adjacent keys.
function keyPorts(box, ports) {
  const sets = new Map();
  for (const port of ports) {
    const indices = port.keys.map(name => box.shown.findIndex(field => field.name === name));
    const key = [...new Set(indices)].sort((a, b) => a - b).join(",");
    if (!sets.has(key)) sets.set(key, []);
    sets.get(key).push(port);
  }
  let line = "";
  const rails = [];
  for (const [tuple, peers] of sets) {
    const ys = tuple.split(",").map(Number).map(index =>
      box.y + box.rows[index].center);
    const side = peers[0].side === "left" ? -1 : 1;
    const edge = box.x + (side < 0 ? 0 : box.width);
    // Disjoint keys share a rail. A second overlapping tuple needs more room.
    let rail = 0;
    if (ys.length > 1) {
      while (rails[rail]?.some(([a, b]) => ys[0] <= b && ys.at(-1) >= a)) rail++;
      (rails[rail] ??= []).push([ys[0], ys.at(-1)]);
    }
    const x = ys.length === 1 ? edge : edge + side * (9 + rail * 6);
    const mid = (ys[0] + ys.at(-1)) / 2;
    if (ys.length > 1) {
      line += `M${x} ${ys[0]}V${ys.at(-1)}`;
      for (const y of ys) line += `M${edge} ${y}H${x}`;
    }
    const span = ys.length === 1 ? 16 : ys.at(-1) - ys[0] - 8;
    const step = Math.min(14, span / Math.max(1, peers.length - 1));
    peers.forEach((p, i) => Object.assign(p, { x, y: mid + (i - (peers.length - 1) / 2) * step }));
  }
  return line;
}

// Keep the reference direction separate from the actions triggered by
// deleting or updating a parent. A narrow column gets a stacked record.
function schemaNotes(graph, selection, annotations, left, width, y, paint) {
  const t = words(graph);
  const { teal, ink, muted, rule } = paint;
  const span = width - 2 * left;
  const stacked = span < 690;
  let html = '<g class="schema-notes">';
  const border = () => { html += `<path d="M${left} ${y}h${span}" stroke="${rule}" stroke-width=".85"/>`; };
  function line(x, label, w, heading = false, strong = false) {
    const size = heading ? 12.5 : 13;
    const rows = wrap(label, w, size, Infinity, !heading);
    rows.forEach((part, i) => {
      html += text(left+x, y + 15 + i * 18, part, size, heading ? teal : strong ? ink : muted,
        heading || strong ? 640 : 500, "start", heading ? undefined : mono);
    });
    return rows.length * 18;
  }
  function record(cells, heading = false) {
    const heights = cells.map(([x, label, strong], i) =>
      line(x, label, (cells[i+1]?.[0] ?? span+6) - x - 8, heading, strong));
    y += Math.max(...heights);
  }
  const detail = selection.nodes.filter(node => node.detail);
  if (annotations.length) {
    const names = [t("Reference"), t("Child columns → parent columns"),
      t("Cardinality"), "ON DELETE", "ON UPDATE"];
    // Keep the SQL columns close to the mapping even on a wide multi-rank graph.
    const last = Math.min(span, 960);
    const start = [0, annotations.some(a => a.ref) ? 121 : 93, last - 324, last - 210, last - 102];
    border();
    y += 9;
    if (!stacked) {
      record(names.map((label, i) => [start[i],label]), true);
      y += 7;
      border();
    }
    for (const { ref, group } of annotations) {
      const edge = group.edge, { fk } = edge;
      const a = graph.byId.get(edge.from).number, b = graph.byId.get(edge.to).number;
      const fromTo = (ref ? ref + "  " : "") + `#${a} → #${b}`;
      const counts = `${fk.children} → ${fk.parents}`;
      const columns = [fromTo, edge.label, counts, fk.delete, fk.update];
      y += 6;
      if (stacked) {
        record([[0, fromTo, true], [span-101, counts, true]]);
        y += 4;
        record([[0, edge.label]]);
        y += 3;
        record([[0, "ON DELETE " + fk.delete], [span/2, "ON UPDATE " + fk.update]]);
      } else {
        record(columns.map((value, i) => [start[i],value, i === 0 || i === 3]));
      }
      y += 7;
      border();
    }
    y += 8;
  }
  if (detail.length) {
    const nameWidth = Math.min(250, Math.max(142, ...detail.map(node =>
      sizeOf("#" + node.number + "  " + node.label, true) * 13 + 18)));
    y += 4;
    const heading = t("Keys & constraints");
    record(stacked ? [[0, heading]] : [[0, t("Table")], [nameWidth, heading]], true);
    y += 6;
    border();
    for (const node of detail) {
      y += 6;
      const label = `#${node.number}  ${node.label}`;
      if (stacked) {
        record([[0, label, true]]);
        y += 3;
        // Keep separate constraints on their own lines when only a phone width is available.
        for (const item of node.detail.split(" · ")) record([[0, item]]);
      } else record([[0, label, true], [nameWidth, node.detail]]);
      y += 6;
    }
    y += 5;
  }
  return { html: html + "</g>", y };
}

function drawNode(graph, b, focus, paint) {
  const { ink, muted, teal, clay, steel } = paint;
  const { node, x, y, width: w, height: h, title } = b;
  const chosen = node.id === focus;
  const role = roleInk(paint, node.kind);
  const tone = role?.ink ?? teal;
  let svg = `<g data-node="${node.number}" transform="translate(${x} ${y})"><title>${escape(node.label)}</title>`;
  svg += rect(0, 0, w, h, role?.fill ?? paint.face, chosen ? clay : role?.ink ?? steel,
    b.grid ? 5 : 4, chosen ? 2.3 : 1.15);
  if (b.grid) return svg + tableBody(graph, b, paint) + "</g>";
  const typeSize = w < 160 ? 10.5 : 12;
  const typeWidth = w < 160 ? w - 61 - sizeOf("#" + node.number, true) * 11 : w - 102;
  const type = wrap(kindName(graph, node).toUpperCase(), typeWidth, typeSize, 1)[0];
  if (role) svg += rect(12, 9, 24, 23, tone, "none", 4);
  svg += `<path transform="translate(${role ? 16 : 15} 13)" d="${symbol(node.kind)}" fill="none" stroke="${role ? paint.reverse : tone}" stroke-width="1.6" stroke-linejoin="round"/>`;
  svg += text(role ? 44 : 39, 25, type, typeSize, tone, 700);
  svg += text(w - 14, 25, `#${node.number}`, 12, muted, 590, "end", mono);
  title.forEach((line, i) => { svg += text(15, (role ? 55 : 51) + i * 21, line, 16, ink, 720); });
  return svg + "</g>";
}

// A narrow, forward-only flow fits a document column better from top to bottom.
// Keep the general router for skips, competing edges, cycles and wide layers.
function verticalFlow(graph, selection, columns, groups) {
  const { paint } = selection, { muted, colors } = paint;
  if (graph.view !== "map" || columns.length < 4 || columns.some(col => col.length > 2)) return null;
  const width = columns.some(col => col.length === 2) ? 504 : 320;
  const positions = new Map();
  let y = 28;
  columns.forEach((col, rank) => {
    const boxes = col.map(n => box(n, 0));
    const h = Math.max(...boxes.map(b => b.height));
    boxes.forEach((b, i) => {
      const center = width / 2 + (i - (boxes.length - 1) / 2) * 248;
      Object.assign(b, { x: center - b.width / 2, y, center, rank, height: h });
      positions.set(b.node.id, b);
    });
    y += h + 68;
  });
  const labels = [];
  let paths = "";
  for (const group of groups) {
    const { edge: e, members } = group;
    const a = positions.get(e.from), b = positions.get(e.to);
    if (e.directed === false || b.rank !== a.rank + 1 || members.some(m => m.label !== e.label)) return null;
    const sign = Math.sign(b.center - a.center);
    const ax = a.center + sign * 25, bx = b.center - sign * 25;
    const cx = (ax + bx) / 2, cy = b.y - 34;
    const caption = (e.status === "confirmed" ? "✓ " : "") + relationName(graph, e)
      + (members.length > 1 ? ` ×${members.length}` : "");
    const w = Math.ceil(sizeOf(caption) * 13 + 14);
    if (w > 160 || labels.some(l => l.y === cy && Math.abs(l.x - cx) < (l.w + w) / 2 + 10)) return null;
    const indices = members.map(m => m.index);
    labels.push({ x: cx, y: cy, w });
    const d = `M${ax} ${a.y + a.height}C${ax} ${cy} ${bx} ${cy} ${bx} ${b.y}`;
    paths += `<g data-edge="${indices}">` + stroke(d, e, paint) + rect(cx - w / 2, cy - 11, w, 22, paint.canvas)
      + text(cx, cy + 4, caption, 13, e.status === "observed" ? muted : colors[e.status], 650, "middle") + "</g>";
  }
  const nodes = [...positions.values()].map(b => drawNode(graph, b, selection.focus, paint)).join("");
  return { width, height: y - 40, content: paths + nodes, annotations: [] };
}

function layout(graph, selection, profile = null) {
  const { paint } = selection, { muted, colors } = paint;
  const { nodes, edges, focus } = selection;
  const groups = profile ? edges.map((edge, i) => ({ number: i+1, edge, members: [edge] })) : groupsFor(edges);
  // Small schemas can share one column and keep the original FK ports.
  const schema = graph.view === "erd";
  const stacked = schema && selection.narrow && groups.length <= 3;
  const columns = profile?.columns || (stacked ? [nodes] : layers(nodes, groups));
  const vertical = verticalFlow(graph, selection, columns, groups);
  if (vertical) return vertical;
  const positions = new Map();
  const gap = 124, pad = stacked ? 14 : schema ? 24 : 36;
  const rowGap = profile?.rowGap ?? (columns.some(col => col.length > 1 && col[0].kind === "session") ? 60 : 30);
  const stacks = columns.map((col, i) =>
    col.map((n, row) => {
      const b = schema ? schemaBox(n, edges)
        : (profile?.measure || box)(n, groups.filter(g => g.edge.from === n.id || g.edge.to === n.id).length);
      b.col = i;
      b.row = row;
      positions.set(n.id, b);
      return b;
    }));
  if (schema) {
    const grid = schemaGrid([...positions.values()], stacked);
    for (const b of positions.values()) tableBox(b, grid);
  }
  const colWidths = stacks.map(col => Math.max(...col.map(b => b.width)));
  const colHeights = stacks.map(col => col.reduce((sum, b) => sum + b.height, 0) + rowGap * (col.length - 1));
  let topRoutes = 0, sideRoutes = 0;
  for (const group of groups) {
    const a = positions.get(group.edge.from), b = positions.get(group.edge.to);
    const delta = b.col - a.col;
    if (!delta && a.node.kind === "session" && b.node.kind === "session"
      && Math.abs(b.row - a.row) === 1 && !groups.some(g => g.vertical?.includes(a) && g.vertical.includes(b))) {
      group.vertical = [a, b];
      continue;
    }
    const start = { side: delta < 0 ? "left" : "right", other: b, keys: group.edge.fk?.from };
    const end = { side: delta <= 0 ? "right" : "left", other: a, keys: group.edge.fk?.to };
    a[start.side].push(start);
    b[end.side].push(end);
    Object.assign(group, { start, end, delta });
    if (Math.abs(delta) > 1) group.topLane = ++topRoutes;
    if (!delta) group.sideLane = ++sideRoutes;
  }
  const headroom = topRoutes * 32 + (profile?.heading || 0);
  const body = Math.max(...colHeights);
  let x = pad;
  stacks.forEach((col, i) => {
    let y = pad + headroom + (body - colHeights[i]) / 2;
    for (const b of col) {
      Object.assign(b, { x, y, center: y + b.height / 2 });
      y += b.height + rowGap;
    }
    x += colWidths[i] + gap;
  });

  const height = body + headroom + 2 * pad;
  let joins = "";
  for (const b of positions.values()) {
    for (const ports of [b.left, b.right]) {
      ports.sort((a, b) => a.other.center - b.other.center);
      if (schema) {
        joins += keyPorts(b, ports);
        continue;
      }
      ports.forEach((p, i) => {
        p.x = b.x + (p.side === "left" ? 0 : b.width);
        p.y = b.center + (i - (ports.length - 1) / 2) * Math.min(38, (b.height - 28) / Math.max(1, ports.length - 1));
      });
    }
  }
  if (stacked) sideRoutes = stackRoutes(groups);
  const width = x - gap + pad + (stacked ? 34 + sideRoutes * 54 : sideRoutes ? 70 + sideRoutes * 12 : 0);
  const labels = [], annotations = [];
  let paths = "";
  for (const g of groups) {
    const { start: a, end: b, edge: e, delta, topLane, sideLane } = g;
    if (profile?.include && !profile.include(e)) continue;
    const sign = Math.sign(delta);
    let d, cx, cy;
    if (g.vertical) {
      const [from, to] = g.vertical;
      const down = from.row < to.row;
      const y1 = from.y + (down ? from.height : 0), y2 = to.y + (down ? 0 : to.height);
      cx = from.x + from.width / 2;
      cy = (y1 + y2) / 2;
      d = `M${cx} ${y1}V${y2}`;
    } else if (topLane) {
      const inset = 18 + (topLane * 9) % 68;
      const ax = a.x + sign * inset, bx = b.x - sign * inset;
      cy = pad + headroom - topLane * 32;
      cx = (ax + bx) / 2;
      d = e.fk ? elbows([[a.x,a.y],[ax,a.y],[ax,cy],[bx,cy],[bx,b.y],[b.x,b.y]], 9)
        : `M${a.x} ${a.y}H${ax}V${cy}H${bx}V${b.y}H${b.x}`;
    } else if (!delta) {
      cx = a.x + (stacked ? 43 + (sideLane - 1) * 54 : 45 + (sideLane * 13) % 45);
      cy = (a.y + b.y) / 2;
      d = e.fk ? elbows([[a.x,a.y],[cx,a.y],[cx,b.y],[b.x,b.y]],9)
        : `M${a.x} ${a.y}H${cx}V${b.y}H${b.x}`;
    } else {
      cx = (a.x + b.x) / 2;
      cy = (a.y + b.y) / 2;
      d = `M${a.x} ${a.y}C${a.x + sign * 65} ${a.y} ${b.x - sign * 65} ${b.y} ${b.x} ${b.y}`;
    }
    const ref = `E${profile ? e.index + 1 : g.number}`;
    const full = e.fk ? `${e.fk.children} → ${e.fk.parents}` : relationName(graph, e);
    const same = g.members.every(m => m.label === e.label);
    const mark = e.status === "confirmed" ? "✓ " : "";
    const phrase = mark + full + (g.members.length > 1 ? ` ×${g.members.length}` : "");
    const busy = (x, y, w) => labels.some(l => Math.abs(l.x - x) < (l.w + w) / 2 + 4 && Math.abs(l.y - y) < 24);
    const length = Math.ceil(sizeOf(phrase) * 12.5 + 14);
    const numbered = (!stacked && !delta && !g.vertical) || !same || length > (stacked ? 78 : gap - 16) || busy(cx, cy, length);
    const caption = numbered ? mark + ref : phrase;
    const w = numbered ? Math.max(38, Math.ceil(sizeOf(caption) * 12.5 + 10)) : length;
    if (numbered || e.fk || selection.layout === "uml") annotations.push({ ref: numbered ? ref : "", group: g });
    if (busy(cx, cy, w) && delta) {
      // Use an open port on the source side if two lines have the same midpoint.
      cx = a.x + sign * 24;
      cy = a.y;
    }
    labels.push({ x: cx, y: cy, w, caption, edge: e, members: g.members });
    const segment = profile?.connect ? profile.connect(d, e) : stroke(d, e, paint);
    paths += `<g data-edge="${g.members.map(m => m.index)}"><title>${escape(g.members.map(m => m.label).join(" · "))}</title>${segment}</g>`;
  }
  const tags = labels.map(({ x, y, w, caption, edge, members }) =>
    `<g data-edge="${members.map(m => m.index)}">` + rect(x - w / 2, y - 10, w, 20, paint.canvas, "none", 3)
    + text(x, y + 4.5, caption, 12.5, edge.fk ? paint.ink : edge.status === "observed" ? muted : colors[edge.status], 650, "middle")
    + "</g>").join("");
  if (joins) paths += `<path class="key-bracket" d="${joins}" stroke="${paint.steel}" stroke-width="1.5" fill="none"/>`;
  const boxes = [...positions.values()].map(b => profile ? profile.body(b) : drawNode(graph, b, focus, paint)).join("");
  const backdrop = profile?.backdrop?.(stacks, height) || "";
  return { width, height, content: backdrop + paths + tags + boxes, annotations };
}
function sequence(graph, selection) {
  const { paint } = selection, { ink, steel } = paint;
  const { nodes, edges } = selection;
  const compact = selection.narrow;
  const lane = compact ? 156 : 244;
  const centers = new Map(nodes.map((n, i) => [n.id, (compact ? 90 : 138) + i * lane]));
  const width = lane * nodes.length + (compact ? 24 : 56);
  const actors = nodes.map(node => box(node, 0, compact));
  let cursor = Math.max(...actors.map(b => b.height)) + 40;
  let calls = "";
  for (const e of edges) {
    const a = centers.get(e.from), b = centers.get(e.to);
    const self = a === b;
    const name = (e.status === "confirmed" ? "✓ " : "") + e.label;
    const ordinal = String(e.index + 1).padStart(2,"0");
    const numberWidth = Math.max(24, 10 + ordinal.length * 7.5);
    const rule = numberWidth + 9;
    const width = (self ? lane - 26 : Math.abs(a-b) - 20) - rule;
    const title = `${e.index + 1}. ${name}`;
    const rows = wrap(name, width, 14);
    const hue = roleInk(paint, graph.byId.get(e.from).kind)?.ink ?? paint.colors[e.status];
    calls += `<g data-edge="${e.index}"><title>${escape(title)}</title>`;
    for (const [i,row] of rows.entries()) {
      cursor += 20;
      const w = sizeOf(row) * 14 + 6 + rule;
      const cx = (a+b) / 2;
      calls += rect(cx - w/2, cursor - 15, w, 19, paint.canvas)
        + text(cx + rule / 2, cursor, row, 14, ink, 635, "middle");
      if (i === 0) calls += rect(cx - w/2 + 2, cursor - 14, numberWidth, 18, hue, "none", 3)
        + text(cx - w/2 + 2 + numberWidth/2, cursor - 1, ordinal, 11.5, paint.reverse, 700, "middle", mono);
    }
    cursor += 11;
    const loop = elbows([[a,cursor],[a+62,cursor],[a+62,cursor+24],[a,cursor+24]], 7);
    calls += stroke(self ? loop : `M${a} ${cursor}H${b}`, e, paint);
    calls += `<circle cx="${a}" cy="${cursor}" r="3.1" fill="${hue}" stroke="${paint.canvas}" stroke-width="1.25"/>`;
    calls += "</g>";
    cursor += self ? 51 : 28;
  }
  const content = actors.map(b => {
    b.x = centers.get(b.node.id) - b.width / 2;
    b.y = 15;
    const role = roleInk(paint, b.node.kind);
    return `<path stroke="${role?.ink ?? steel}" stroke-opacity=".6" stroke-dasharray="4 5" d="M${centers.get(b.node.id)} ${b.height + b.y}V${cursor}"/>`
      + drawNode(graph, b, selection.focus, paint);
  }).join("") + calls;
  return { width, height: cursor + 18, content, annotations: [] };
}

function coverage(graph) {
  const notes = graph.warnings;
  if (!notes.length) return "";
  if (notes.length === 1 && sizeOf(notes[0]) < 96) return notes[0];
  return words(graph)("See the accompanying text for {0} coverage notes.", notes.length);
}

export function describe(graph, selection) {
  const t = words(graph);
  const name = id => `#${graph.byId.get(id).number} ${graph.byId.get(id).label}`;
  const list = selection.edges.map(e =>
    `${name(e.from)} ${arrow(e)} ${name(e.to)} · ${relationName(graph, e)} · ${stateName(graph, e.status)}`
    + (e.detail ? ` · ${e.detail}` : ""));
  if (graph.view === "records") list.push(...selection.nodes.map(n => [n.display, n.detail].filter(Boolean).join(" · ")));
  else if (!list.length) list.push(t("No links in view"), ...selection.nodes.map(n => n.label));
  for (const n of selection.nodes) {
    if (n.gitBranch) list.push(`${name(n.id)} · ${t("Git branch · {0}", n.gitBranch)}`);
  }
  return [sourceSummary(graph, selection), counts(graph, selection), scopeLabel(graph, selection), readingGuide(graph, selection), ...list,
    coverage(graph)].filter(Boolean).join("\n");
}

function drawRecords(graph, view) {
  // Offline HTML carries only the families needed for this model.
  switch (graph.formats[view.layout].family) {
    case "measures": return measureLayout(graph, view);
    case "sankey": return sankeyLayout(graph, view);
    case "flows": return flowLayout(graph, view);
    case "work": return workLayout(graph, view);
    case "structures": return structureLayout(graph, view, layout);
    default: throw new Error("Unknown drawing family");
  }
}

export function draw(graph, selection, framed = true) {
  if (!selection.nodes.length) throw new Error("Empty selection");
  const t = words(graph);
  const paint = paletteFor(selection.theme);
  const { ink, muted, teal, clay } = paint;
  const narrow = !framed && selection.scaleType === 2;
  const render = graph.view === "sequence" ? sequence : selection.matrix ? matrixLayout
    : selection.layout === "timeline" ? timelineLayout : layout;
  const view = { ...selection, paint, narrow, framed, focus: framed ? selection.initial : null };
  const art = graph.view === "records" ? drawRecords(graph, view)
    : isNetwork(selection.layout) ? networkLayout(graph, selection, framed, paint)
    : graph.view === "flowchart" ? flowchartLayout(graph, view, layers(selection.nodes, groupsFor(selection.edges), false))
    : render(graph, view);
  const width = Math.max(art.width, framed ? 740 : 420);
  const left = 28;
  let y = 0;
  let body = "";
  if (framed) {
    y = 40;
    for (const line of wrap(graph.title, width - 2 * left, 24)) {
      body += text(left, y, line, 24, ink, 700);
      y += 30;
    }
    for (const line of wrap(sourceSummary(graph, selection), width - 2 * left, 15)) {
      body += text(left, y, line, 15, muted);
      y += 21;
    }
    for (const line of wrap(scopeLabel(graph, selection), width - 2 * left, 13)) {
      body += text(left, y, line, 13, teal, 600);
      y += 20;
    }
    body += `<path stroke="${paint.rule}" d="M${left} ${y}H${width - left}"/>`;
  }
  body += `<g transform="translate(${(width - art.width) / 2} ${y})">${art.content}</g>`;
  y += art.height;
  if (graph.view === "erd" && art.annotations.every(a => a.group.edge.fk?.delete && a.group.edge.fk?.update)) {
    const notes = schemaNotes(graph, selection, art.annotations, left, width, y, paint);
    body += notes.html;
    y = notes.y;
  } else {
    if (art.annotations.length) {
      body += `<path d="M${left} ${y}H${width-left}" stroke="${paint.rule}"/>`;
      y += 14;
    }
    for (const { ref, group } of art.annotations) {
      const a = graph.byId.get(group.edge.from).number, b = graph.byId.get(group.edge.to).number;
      const numbered = selection.layout === "timeline" && ref;
      const prefix = `${ref && !numbered ? ref + "   " : ""}#${a} ${arrow(group.edge)} #${b}`;
      const inset = numbered ? 39 : 0;
      if (numbered) {
        body += rect(left, y, 28, 19, paint.colors[group.edge.status], "none", 3)
          + text(left + 14, y + 13.5, ref, 12, paint.reverse, 700, "middle", mono);
      }
      const rows = new Map();
      for (const e of group.members) {
        const row = e.fk ? `${e.label}  ·  ${e.detail}` : relationName(graph, e);
        rows.set(row, (rows.get(row) || 0) + 1);
      }
      for (const [row, count] of rows) {
        const amount = count > 1 ? ` ×${count}` : "";
        const status = group.edge.fk ? "" : ` · ${stateName(graph, group.edge.status)}`;
        const full = `${prefix}   ${row}${amount}${status}`;
        const parts = group.edge.fk && sizeOf(full,true)*13 > width - left*2
          ? full.replace("  ·  ", "\n").split("\n") : [full];
        for (const [i,part] of parts.entries()) {
          const x = left + inset + i * 22;
          for (const line of wrap(part, width - left - x, 13, Infinity, true)) {
            body += text(x, y + 14, line, 13, !i ? ink : muted, 500, "start", mono);
            y += 20;
          }
        }
        y += 5;
      }
    }
    if (graph.view === "erd") {
      for (const node of selection.nodes.filter(n => n.detail)) {
        for (const row of wrap(`#${node.number}   ${node.detail}`, width - 2 * left, 13, Infinity, true)) {
          body += text(left, y + 14, row, 13, muted, 500, "start", mono);
          y += 20;
        }
      }
    }
    if (art.annotations.length) y += 15;
  }
  if (framed) {
    body += `<path stroke="${paint.rule}" d="M${left} ${y}H${width - left}"/>`;
    y += 26;
    let x = left;
    for (const state of new Set(selection.matrix || selection.layout === "uml" ? [] : selection.edges.map(e => e.status))) {
      const caption = (state === "confirmed" ? "✓ " : "") + stateName(graph, state);
      if (x + sizeOf(caption) * 13 + 56 > width - left) { x = left; y += 24; }
      body += stroke(`M${x} ${y - 4}h28`, { status: state, directed: false }, paint);
      body += text(x + 36, y, caption, 13, muted, 600);
      x += sizeOf(caption) * 13 + 56;
    }
    const stats = counts(graph, selection);
    if (x + sizeOf(stats) * 13 + left > width) y += 24;
    body += text(width - left, y, stats, 13, muted, 500, "end", mono);
    if (!selection.matrix) {
      for (const line of wrap(readingGuide(graph, selection), width - 2 * left, 13)) {
        y += 23;
        body += text(left, y, line, 13, muted);
      }
    }
    if (graph.view === "erd") {
      y += 24;
      body += text(left, y, t("PK primary · FK foreign · UK unique    |    Children → parents per reference"), 13, muted);
      if (selection.edges.some(e => e.fk.children === "?")) {
        y += 24;
        body += text(left, y, t("? · Child count unverified. Check type conversion and comparison rules."), 13, clay);
      }
    }
    for (const line of wrap(coverage(graph), width - 2 * left, 13)) {
      y += 24;
      body += text(left, y, line, 13, clay);
    }
    y += 22;
  }
  const network = isNetwork(selection.layout);
  const tips = art.compactTips ? markers(paint, 5.6) + markers(paint, 8, "active") : markers(paint, network ? 8 : 11);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${y}" viewBox="0 0 ${width} ${y}" data-theme="${paint.name}" role="img" aria-labelledby="diagram-title diagram-desc" lang="${graph.lang}"><title id="diagram-title">${escape(graph.title)}</title><desc id="diagram-desc">${escape(describe(graph, selection))}</desc><defs>${tips}</defs>${rect(0, 0, width, y, paint.canvas, "none", 0)}${body}</svg>`;
}
