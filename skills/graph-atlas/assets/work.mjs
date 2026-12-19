import { escape, relationName, stateName, words } from "./model.mjs";
import { elbows, mono, numberStamp, rect, stampWidth, stroke, text, wrap } from "./svg.mjs";
import { categoryInk, roleInk } from "./themes.mjs";

// Keep the same roster stable across boards and schedules, independent of
// grouping, chronology and filtering. The text is authoritative across rosters.
function ownerColors(graph, paint) {
  const owners = new Set(graph.nodes.map(n => n.data.group).filter(Boolean));
  return new Map([...owners].sort().map((name,i) => [name,paint.groups[i % paint.groups.length]]));
}

function workNode(n, content) {
  return `<g data-node="${n.number}"><title>${escape(n.display)}</title>${content}</g>`;
}

function workLines(rows, x, y, size, color, weight = 500) {
  return rows.map((line, i) => text(x, y + i * 20, line, size, color, weight)).join("");
}

// A printed dependency needs both identities even when two plotted positions
// coincide. The arrow and its entry share one keyboard stop and evidence ID.
function workDependencies(graph, view, routes, width, top) {
  const { edges, paint } = view;
  const { ink, muted, rule, colors } = paint;
  let content = "", y = top;
  if (edges.length) {
    const t = words(graph);
    content += `<path d="M20 ${y}H${width-20}" stroke="${rule}"/>`
      + text(24, y + 25, t("Dependencies"), 15, paint.teal, 700);
    y += 37;
  }
  for (const edge of edges) {
    const a = graph.byId.get(edge.from), b = graph.byId.get(edge.to);
    const label = relationName(graph, edge) + " · " + stateName(graph, edge.status);
    const lines = wrap(label, width - 156, 14);
    const title = `${a.display} → ${b.display} · ${label}`;
    const path = routes.get(edge);
    content += `<g data-edge="${edge.index}"><title>${escape(title)}</title>`
      + `<path class="target-path" d="${path}" fill="none" stroke="none" pointer-events="stroke" stroke-width="10"/>`
      + stroke(path, edge, paint)
      + rect(24, y, 92, 22, paint.raised, "none", 3)
      + text(70, y + 15, `#${a.number} → #${b.number}`, 13, colors[edge.status], 700, "middle", mono)
      + workLines(lines, 128, y + 16, 14, muted) + "</g>";
    y += 20 * lines.length + 10;
  }
  return { content, height: y + 16 };
}

function ganttLayout(graph, view) {
  const { nodes, edges, paint, narrow, focus } = view;
  const { ink, muted, rule, teal, clay } = paint, t = words(graph);
  // UTC day numbers keep a leap day and a daylight-saving transition the
  // same width. The right bar boundary is the day after the inclusive end.
  const day = stamp => Date.parse(stamp + "T00:00:00Z") / 86400000;
  const first = Math.min(...nodes.map(n => day(n.data.start)));
  const span = Math.max(...nodes.map(n => day(n.data.end))) - first + 1;
  const owners = ownerColors(graph,paint);
  const labelWidth = narrow ? 206 : 252;
  const plot = Math.max(narrow ? 240 : 544, span * 3);
  const rows = nodes.map((n, i) => ({ n, i, before: [], after: [] }));
  const byId = new Map(rows.map(row => [row.n.id, row]));
  const gaps = Array.from({ length: rows.length + 1 }, () => []);
  const links = edges.map(edge => {
    const a = byId.get(edge.from), b = byId.get(edge.to);
    const outGap = gaps[a.i + Number(a.i <= b.i)], inGap = gaps[b.i + Number(a.i >= b.i)];
    const exit = {}, entry = inGap === outGap ? exit : {};
    outGap.push(exit);
    if (inGap !== outGap) inGap.push(entry);
    a.after.push(edge);
    b.before.push(edge);
    return { edge, a, b, exit, entry };
  });
  const left = labelWidth + 38 + 10 * Math.max(0, ...rows.map(r => r.before.length - 1));
  const right = left + plot;
  const dateX = stamp => left + (day(stamp) - first) * plot / span;
  let y = 64, body = "", width = right + 24;
  function placeGap(gap) {
    const start = y + 10;
    gap.forEach((slot, i) => { slot.y = start + 12 * i; });
    y += gap.length ? 8 + 12 * gap.length : 4;
  }
  for (const row of rows) {
    const { n, i, before, after } = row;
    placeGap(gaps[i]);
    const start = 34 + stampWidth(n.number);
    const label = wrap(n.label, labelWidth - start, 15);
    const owner = n.data.group ? wrap(t("Owner") + " · " + n.data.group, labelWidth - 22, 14) : [];
    const dates = n.data.start === n.data.end ? n.data.start : n.data.start + " – " + n.data.end;
    const bar = Math.max(20, 12 * Math.max(before.length, after.length) + 4);
    const height = Math.max(40 + 20 * (label.length + owner.length), bar + 24);
    const selected = n.id === focus, tone = owners.get(n.data.group) ?? teal;
    row.x = dateX(n.data.start);
    row.end = dateX(n.data.end) + plot / span;
    row.cy = y + height / 2;
    body += workNode(n,
      rect(16, y, labelWidth, height, paint.face, selected ? clay : "none", 4, 2.8)
      + rect(row.x, row.cy - bar / 2, row.end - row.x, bar, tone, "none", Math.min(3,(row.end-row.x)/4))
      + numberStamp(26,y + 9,n.number,tone,paint.reverse)
      + workLines(label, start, y + 23, 15, ink, 680)
      + workLines(owner, 26, y + 23 + 20 * label.length, 14, tone, 620)
      + text(26, y + height - 12, dates, 12, muted, 550, "start", mono)
      + `<path d="M24 ${y+height}h${labelWidth-14}" stroke="${rule}"/>`);
    y += height;
  }
  placeGap(gaps.at(-1));
  let grid = text(24, 28, t("Task"), 15, teal, 700)
    + text(left, 28, t("Calendar days"), 15, teal, 700)
    + `<path d="M24 56H${right}" stroke="${teal}" stroke-width="1.6"/>`;
  const step = Math.ceil(88 * span / plot);
  for (let i = 0; i < span; i += step) {
    const x = left + i * plot / span;
    const date = new Date((first + i) * 86400000).toISOString().slice(0, 10);
    grid += `<path d="M${x} 55V${y}" stroke="${rule}"/>`;
    if (right - x >= 80) grid += text(x, 48, date, 12, muted, 550, "start", mono);
  }
  grid += `<path d="M${right} 55V${y}" stroke="${rule}"/>`;
  const routes = new Map(), lanes = [];
  const port = (row, list, edge) => row.cy + (list.indexOf(edge) - (list.length - 1) / 2) * 12;
  for (const { edge, a, b, exit, entry } of links) {
    const from = port(a, a.after, edge), to = port(b, b.before, edge);
    const out = a.end + 14 + 10 * a.after.indexOf(edge);
    const into = b.x - 14 - 10 * b.before.indexOf(edge);
    const path = [[a.end, from], [out, from], [out, exit.y]];
    width = Math.max(width, out + 14);
    if (exit !== entry) {
      // Cross intervening rows in a free time column. If all columns are
      // occupied, continue past the calendar in an outside lane.
      const lo = Math.min(a.i, b.i), hi = Math.max(a.i, b.i);
      const between = rows.slice(lo + 1, hi);
      const blocked = x => x < left - 12
        || between.some(r => r.x - 12 - 10 * r.before.length < x && x < r.end + 12 + 10 * r.after.length)
        || lanes.some(l => l.lo < hi && l.hi > lo && Math.abs(l.x - x) < 10);
      const middle = (out + into) / 2;
      let x = middle;
      for (let d = 12; blocked(x); d += 12) {
        x = blocked(middle - d) ? middle + d : middle - d;
      }
      lanes.push({ x, lo, hi });
      width = Math.max(width, x + 16);
      path.push([x, exit.y], [x, entry.y]);
    }
    path.push([into, entry.y], [into, to], [b.x - 1, to]);
    routes.set(edge, elbows(path, 6));
  }
  width = Math.ceil(width);
  const key = workDependencies(graph, view, routes, width, y + 16);
  return { width, height: key.height, content: grid + key.content + body, annotations: [] };
}

function kanbanLayout(graph, view) {
  const { nodes, focus, narrow, paint } = view;
  const { ink, muted, rule, teal, clay } = paint, t = words(graph);
  const owners = ownerColors(graph,paint);
  const states = new Map();
  for (const n of nodes) {
    if (!states.has(n.data.state)) states.set(n.data.state, []);
    states.get(n.data.state).push(n);
  }
  const columns = [...states], count = Math.min(narrow ? 2 : 4, columns.length);
  const w = count === 1 ? 388 : narrow ? 214 : 256;
  const width = 32 + count * w + 12 * (count - 1);
  let top = 20, content = "";
  for (let i = 0; i < columns.length; i += count) {
    const band = columns.slice(i, i + count);
    const titles = band.map(([state]) => wrap(state, w - 68, 15));
    const heading = 24 + 20 * Math.max(...titles.map(lines => lines.length));
    let bottom = top;
    band.forEach(([, cards], col) => {
      const x = 16 + (w + 12) * col;
      let y = top + heading + 10;
      content += rect(x, top, w, heading, teal, "none", 4)
        + workLines(titles[col], x + 14, top + 27, 15, paint.reverse, 720)
        + rect(x + w - 44, top + 10, 32, 24, paint.mint, "none", 4)
        + text(x + w - 28, top + 27, cards.length, 14, teal, 700, "middle", mono);
      for (const n of cards) {
        const label = wrap(n.label, w - 44 - stampWidth(n.number), 16);
        const owner = n.data.group ? wrap(t("Owner") + " · " + n.data.group, w - 30, 14) : [];
        const { start, end } = n.data;
        const dates = start && end ? (start === end ? start : start + " – " + end)
          : start ? t("Start") + " " + start : end ? t("End") + " " + end : "";
        const detail = [n.note ?? n.detail, dates].filter(Boolean).flatMap(s => wrap(s, w - 30, 14));
        const selected = n.id === focus;
        const noteTop = y + 31 + 20 * label.length;
        const ownerTop = noteTop + 20 * detail.length + (detail.length ? 6 : 0);
        const height = ownerTop - y + 20 * owner.length;
        content += workNode(n,
          rect(x, y, w, height, paint.face, selected ? clay : rule, 4, selected ? 2.8 : 1)
          + text(x + w - 14, y + 26, "#" + n.number, 12.5, muted, 600, "end", mono)
          + workLines(label, x + 14, y + 27, 16, ink, 690)
          + workLines(detail, x + 14, noteTop, 14, muted)
          + workLines(owner, x + 14, ownerTop, 14, owners.get(n.data.group) ?? teal, 620));
        y += height + 10;
      }
      bottom = Math.max(bottom, y);
    });
    top = bottom + 16;
  }
  return { width, height: top, content, annotations: [] };
}

// A stage always occupies one column. Repeat the row headings on every band
// so that a narrow reader can compare adjacent stages without shrinking text.
function workStages(graph, view) {
  const { nodes, paint, focus, narrow } = view;
  const { ink, muted, rule, teal, clay } = paint, t = words(graph);
  const journey = view.layout === "journey";
  const roles = { action: roleInk(paint, "process"), front: roleInk(paint, "service"),
    back: roleInk(paint, "concept"), touchpoint: roleInk(paint, "service") };
  const rows = [
    ["label", t("Stage")], ["action", t("Customer action")],
    ...(journey ? [["touchpoint", t("Touchpoint")], ["value", t("Sentiment")]]
      : [["front", t("Frontstage")], ["line", t("Line of visibility")],
        ["back", t("Backstage")], ["support", t("Support processes")]])
  ];
  if (journey && nodes.some(n => n.data.pain)) rows.push(["pain", t("Pain point")]);
  const count = Math.min(nodes.length, narrow ? 2 : 4);
  const left = narrow ? 134 : 172;
  const column = count === 1 ? 312 : narrow ? 174 : count === 2 ? 276 : 218;
  const width = left + count * column + 16;
  let top = 20, content = "";
  for (let i = 0; i < nodes.length; i += count) {
    const band = nodes.slice(i, i + count);
    let y = top;
    const tracks = rows.map(([field, name]) => {
      const heading = wrap(name, left - (field === "value" ? 66 : 36), 14);
      const cells = band.map(n => field === "label" ? wrap(n.label, column - 38 - stampWidth(n.number), 16)
        : field === "value" || field === "line" ? [] : wrap(n.data[field] || "", column - 32, 14));
      const lines = Math.max(heading.length, ...cells.map(v => v.length));
      const height = field === "value" ? 148 : lines * 20 + (field === "label" ? 28 : field === "line" ? 8 : 32);
      const color = roles[field]?.ink || (field === "pain" ? clay : field === "support" ? muted : teal);
      const keyY = y + (height - 20 * heading.length) / 2 + 15;
      content += workLines(heading, 20, keyY, 14, color, 680);
      if (field === "value") {
        for (let score = -2; score <= 2; score++) {
          const label = score > 0 ? "+" + score : score;
          content += text(left - 12, y + 78 - score * 25, label, 12, muted, 600, "end", mono);
        }
      }
      y += height;
      return { field, cells, height, start: y - height };
    });
    band.forEach((n, j) => {
      const x = left + column * j, selected = focus === n.id;
      let body = rect(x, top, column - 4, y - top, paint.face,selected ? clay : rule, 4, selected ? 2.8 : 1);
      for (const { field, cells, height, start } of tracks) {
        const mid = start + height / 2;
        if (field === "line") {
          body += `<path d="M${x} ${mid}h${column-4}" stroke="${teal}" stroke-width="1.8" stroke-dasharray="9 4"/>`;
        } else if (field === "label") {
          body += rect(x + 1, start + 1, column - 6, height - 1, teal, "none", 3)
            + numberStamp(x + 12, start + 15, n.number, paint.mint, teal)
            + workLines(cells[j], x + 21 + stampWidth(n.number), start + 29, 16, paint.reverse, 690);
        } else if (field === "value") {
          // The five positions are ordered responses, never graph edges or
          // interpolated readings between the documented stages.
          for (let score = -2; score <= 2; score++) {
            body += `<path d="M${x+2} ${mid-score*25}h${column-8}" stroke="${score === 0 ? muted : rule}"/>`;
          }
          const value = n.data.value, px = x + column / 2 - 12, py = mid - value * 25;
          const tone = value < 0 ? clay : value > 0 ? roleInk(paint,"service").ink : muted;
          body += `<path d="M${px} ${mid}V${py}" stroke="${tone}" stroke-width="4"/>`
            + `<circle class="pick-outline" cx="${px}" cy="${py}" r="7" fill="${tone}" stroke="${paint.canvas}" stroke-width="2"/>`
            + rect(px + 10, py - 10, 32, 20, paint.canvas, "none", 2)
            + text(px + 26, py + 5, value > 0 ? "+" + value : value, 14, tone, 700, "middle", mono);
        } else {
          const role = roles[field], pain = field === "pain" && cells[j].length;
          if (role || pain) body += rect(x+1,start+1,column-6,height-2,pain ? paint.peach : role.fill,"none",0);
          body += workLines(cells[j], x + 14, start + 30, 14, pain ? clay : role?.ink ?? ink, field === "action" ? 650 : 550);
        }
        if (field !== "line" && field !== "front" && start + height < y) {
          body += `<path d="M${x+2} ${start+height}h${column-8}" stroke="${rule}"/>`;
        }
      }
      content += workNode(n, body);
    });
    top = y + 24;
  }
  return { width, height: top, content, annotations: [] };
}

// Each distinct coordinate gets a letter. If two marks would touch, only
// displace their letters, keeping every capability at its supplied value.
function wardleyPoints(nodes, left, column, top, scale, focus) {
  const positions = new Map(), byId = new Map();
  for (const n of nodes) {
    const { stage, visibility } = n.data, key = stage + "/" + visibility;
    if (!positions.has(key)) positions.set(key, {
      ref: String.fromCharCode(65 + positions.size), stage,
      x: left + column * (stage - .5), y: top + (100 - visibility) * scale
    });
    const p = positions.get(key);
    if (n.id === focus) p.chosen = true;
    byId.set(n.id, p);
  }
  const points = [...positions.values()];
  for (let stage = 1; stage <= 4; stage++) {
    const lane = points.filter(p => p.stage === stage).sort((a, b) => a.y - b.y);
    let start = top;
    for (const [i, p] of lane.entries()) {
      const space = Math.min(p.y - (lane[i-1]?.y ?? -Infinity), (lane[i+1]?.y ?? Infinity) - p.y);
      p.r = space >= 30 ? 12 : Math.min(4, (space - 1) / 2);
      p.labelX = p.r === 12 ? p.x : p.x - 32;
      p.labelY = p.r === 12 ? p.y : Math.max(p.y, start);
      if (p.r !== 12) start = p.labelY + 26;
    }
    let end = top + scale * 100;
    for (const p of lane.reverse()) {
      if (p.r === 12) continue;
      p.labelY = Math.min(p.labelY, end);
      end = p.labelY - 26;
    }
  }
  return { points, byId };
}

function wardleyRoutes(edges, points, byId, top, bottom, column) {
  const pairs = new Map(), routes = new Map();
  for (const edge of edges) {
    const a = byId.get(edge.from), b = byId.get(edge.to);
    const key = [a.ref, b.ref].sort().join("");
    if (!pairs.has(key)) pairs.set(key, []);
    pairs.get(key).push({ edge, a, b });
  }
  for (const links of pairs.values()) {
    const used = new Set();
    for (const [i, { edge, a, b }] of links.entries()) {
      if (a === b) {
        // A loop above or below a shared position stays separate from the
        // lateral arcs that connect different positions in this stage.
        const side = (i % 2 ? 1 : -1) * (a.y - top < bottom - a.y ? -1 : 1);
        const space = side > 0 ? bottom - a.y : a.y - top;
        const reach = 38 + 14 * (i + 1) / (links.length + 1);
        const y = a.y + side * Math.min(54 + 4 * i, space + 26);
        const tip = a.y + side * .8 * a.r;
        routes.set(edge, `M${a.x-.6*a.r} ${tip}C${a.x-reach} ${y} ${a.x+reach} ${y} ${a.x+.6*a.r} ${tip}`);
        continue;
      }
      if (a.x === b.x) {
        const reach = a.x + column * (.38 + .24 * (i + 1) / (links.length + 1));
        const lift = Math.sign(b.y - a.y) * Math.max(0, 28 - Math.abs(b.y - a.y));
        routes.set(edge, `M${a.x+a.r} ${a.y}C${reach} ${a.y-lift} ${reach} ${b.y+lift} ${b.x+b.r+1} ${b.y}`);
        continue;
      }
      // Try a straight path first, then bend around intervening points. Use
      // distinct curves for repeated and opposing links between two marks.
      const cx = (a.x + b.x) / 2, middle = (a.y + b.y) / 2;
      const step = Math.min(40, (bottom - top) / (links.length + 1));
      let chosen = 0, best = Infinity;
      for (let j = 0; j <= 2 * Math.ceil((bottom - top) / step); j++) {
        const bend = (j % 2 ? 1 : -1) * Math.ceil(j / 2) * step;
        if (used.has(bend) || middle + bend < top || middle + bend > bottom) continue;
        let cost = 0;
        for (const p of points) {
          if (p === a || p === b) continue;
          const u = (p.x - a.x) / (b.x - a.x);
          if (u <= 0 || u >= 1) continue;
          const y = a.y + (b.y - a.y) * u + 2 * bend * u * (1 - u);
          if (Math.abs(p.y - y) < p.r + 8) cost++;
        }
        if (cost < best) { best = cost; chosen = bend; }
        if (!cost) break;
      }
      used.add(chosen);
      const cy = middle + chosen;
      const trim = p => {
        const k = (p.r + 1) / Math.hypot(cx - p.x, cy - p.y);
        return `${p.x + k * (cx - p.x)} ${p.y + k * (cy - p.y)}`;
      };
      routes.set(edge, `M${trim(a)}Q${cx} ${cy} ${trim(b)}`);
    }
  }
  return routes;
}

function wardleyLayout(graph, view) {
  const { nodes, edges, narrow, focus, paint } = view;
  const { muted, rule, ink, teal, clay, reverse } = paint, t = words(graph);
  const stages = [t("Genesis"), t("Custom-built"), t("Product"), t("Commodity")];
  const left = 56, column = narrow ? 104 : 188, width = left + 4 * column + 20;
  const top = 66, scale = Math.max(narrow ? 4 : 5, Math.ceil(nodes.length * 26 / 100));
  const bottom = top + 100 * scale;
  const { points, byId } = wardleyPoints(nodes, left, column, top, scale, focus);
  const routes = wardleyRoutes(edges, points, byId, top, bottom, column);
  let grid = text(20, 28, t("Visibility") + " ↑", 14, ink, 700)
    + text(width - 20, 28, t("Evolution") + " →", 14, ink, 700, "end");
  for (const [i, stage] of stages.entries()) {
    const x = left + column * i;
    const role = categoryInk(paint,i);
    grid += rect(x, top - 24, column, bottom - top + 48, i % 2 ? paint.raised : paint.canvas, rule, 0)
      + rect(x, bottom + 24, column, 36, role.fill, "none", 0)
      + `<path d="M${x} ${bottom+24}h${column}" stroke="${role.ink}" stroke-width="2"/>`
      + text(x + column / 2, bottom + 47, stage, 14, role.ink, 680, "middle");
  }
  for (let v = 0; v <= 100; v += 25) {
    const y = top + (100 - v) * scale;
    grid += text(left - 12, y + 4, v, 13, muted, 550, "end", mono)
      + `<path d="M${left} ${y}H${width-20}" stroke="${rule}"/>`;
  }
  let y = bottom + 92;
  let key = text(24, y, t("Capability"), 15, ink, 700)
    + text(width - 202, y, t("Evolution"), 14, muted, 600)
    + text(width - 28, y, t("Visibility"), 14, muted, 600, "end");
  y += 12;
  for (const n of nodes) {
    const p = byId.get(n.id), selected = n.id === focus;
    const lines = wrap(n.label, width - 324, 14), h = 20 * lines.length + 16;
    const tone = categoryInk(paint,p.stage-1).ink;
    const leader = p.r === 12 ? "" :
      `<path d="M${p.labelX+10} ${p.labelY}L${p.x} ${p.y}" stroke="${muted}"/>`
      + `<circle cx="${p.labelX}" cy="${p.labelY}" r="11" fill="${tone}"/>`;
    key += workNode(n, rect(20, y, width - 40, h, selected ? paint.peach : paint.canvas,
      selected ? clay : rule, 3, selected ? 2 : 1)
      + leader + `<circle data-position="true" class="pick-outline" cx="${p.x}" cy="${p.y}" r="${p.r}" fill="${tone}" stroke="${p.chosen ? clay : "none"}" stroke-width="2"/>`
      + text(p.labelX, p.labelY + 4.5, p.ref, 13, reverse, 700, "middle", mono)
      + rect(28, y + 6, 24, 24, tone, "none", 12)
      + text(40, y + 23, p.ref, 13, reverse, 700, "middle", mono)
      + text(62, y + 23, "#" + n.number, 13, muted, 600, "start", mono)
      + workLines(lines, 102, y + 23, 14, ink, 650)
      + text(width - 202, y + 23, stages[n.data.stage-1], 14, tone, 610)
      + text(width - 28, y + 23, n.data.visibility, 14, muted, 600, "end", mono));
    y += h + 4;
  }
  const deps = workDependencies(graph, view, routes, width, y + 16);
  return { width, height: deps.height, content: grid + deps.content + key, annotations: [] };
}

export function workLayout(graph, view) {
  switch (view.layout) {
    case "gantt": return ganttLayout(graph, view);
    case "kanban": return kanbanLayout(graph, view);
    case "journey":
    case "blueprint-service": return workStages(graph, view);
    case "wardley": return wardleyLayout(graph, view);
    default: throw new Error("Unknown work layout");
  }
}
