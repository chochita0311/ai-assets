import { distinctNames, escape, readingGuide, relationName, stateName, words } from "./model.mjs";
import { mono, rect, text, wrap } from "./svg.mjs";

const matrixType = edge => JSON.stringify([edge.label, edge.status]);

// Shortest unique path suffix for documents. Preserve full identities in
// accessible titles and evidence even if a header needs to wrap.
export function axisNames(nodes) {
  const docs = nodes.filter(n => n.kind === "document" && /\.(md|mdx|markdown)$/i.test(n.id));
  const names = new Map(nodes.map(n => [n.id, n.display]));
  for (const n of docs) {
    const parts = n.id.split("/");
    let suffix = parts.pop();
    while (parts.length && docs.some(d => d !== n && (d.id === suffix || d.id.endsWith("/" + suffix)))) {
      suffix = parts.pop() + "/" + suffix;
    }
    names.set(n.id, suffix);
  }
  return distinctNames(nodes, n => names.get(n.id));
}

// Share the axis numbers with the reader, captions and printed figure.
function matrixAxes(nodes, simple) {
  const header = 189, rowInset = 55;
  const cell = simple ? (nodes.length <= 8 ? 122 : 100) : 142;
  const names = axisNames(nodes), titles = new Map();
  for (const node of nodes) {
    const title = names.get(node.id);
    const clipped = wrap(title, cell - 12, 12, 5).length > 4 || wrap(title, header - rowInset, 13, 4).length > 3;
    const prefix = `#${node.number} `;
    titles.set(node.id, clipped ? prefix + "…" + Array.from(title).slice(-14).join("") : title);
    if (clipped && !title.startsWith(prefix)) names.set(node.id, prefix + title);
  }
  return { cell, header, rowInset, names, titles };
}

export function matrixData(graph, selection) {
  const cells = new Map(), types = new Set();
  const active = selection.highlight ?? selection.initial;
  let maximum = 1, example = null, rank = -1, picked = null;
  for (const edge of selection.edges) {
    const key = JSON.stringify([edge.from, edge.to]), type = matrixType(edge);
    const internal = edge.from === edge.to;
    const caption = `${relationName(graph, edge)} · ${stateName(graph, edge.status)}`;
    types.add(caption);
    if (!cells.has(key)) cells.set(key, new Map());
    const entries = cells.get(key);
    if (!entries.has(type)) entries.set(type, { edge, members: [], caption, internal });
    const item = entries.get(type);
    item.members.push(edge);
    if (!internal) maximum = Math.max(maximum, item.members.length);
    // A picked cell wins. Otherwise prefer outgoing, incoming, then self.
    // Keep unrelated links in the grid without using them to explain this object.
    if (edge.index === selection.matrixEdge?.index) picked = item;
    if (active && edge.from !== active && edge.to !== active) continue;
    const priority = internal ? 0 : edge.from === active ? 2 : 1;
    if (priority > rank || priority === rank && item.members.length > example.members.length) {
      rank = priority;
      example = item;
    }
  }
  const simple = new Set(selection.edges.filter(e => e.from !== e.to).map(matrixType)).size <= 1
    && selection.edges.every(e => e.from !== e.to || (e.label === "within-page" && e.status === "observed"));
  return { cells, types, maximum, picked, example: picked || example, active, simple, ...matrixAxes(selection.nodes, simple) };
}

export function matrixExample(graph, selection, data = matrixData(graph, selection)) {
  const t = words(graph);
  if (!data.example) {
    const name = data.names.get(data.active);
    return name ? name + " · " + t("No visible link") : t("No links in this selection.");
  }
  const { edge, members } = data.example;
  const label = data.picked ? t("Selected cell") : t("Reading example");
  return label + " · " + t("Row {0} → column {1} · {2} × {3} · {4}",
    data.names.get(edge.from), data.names.get(edge.to), members.length, relationName(graph, edge), stateName(graph, edge.status));
}

export function matrixNotes(graph, selection, data = matrixData(graph, selection)) {
  const t = words(graph);
  // The reader updates the example beside the live selection without replacing
  // the focused cell. Standalone figures and their text carry it inline.
  const notes = selection.framed === false ? [] : [matrixExample(graph, selection, data)];
  if (selection.edges.some(e => e.from === e.to)) {
    notes.push(t("Counts on the diagonal are self-links.") + t(" Look for the two slashes."));
  }
  notes.push([...data.types].join("   /   "));
  return notes.filter(Boolean);
}

export function matrixLayout(graph, selection) {
  const t = words(graph);
  const { nodes, focus, paint } = selection, { ink, muted, colors, clay } = paint;
  const data = matrixData(graph, selection);
  const { cells, names, maximum, simple, titles, cell, header, rowInset } = data;
  const pad = 24, start = pad + header;
  const width = Math.max(740, start + cell * nodes.length + pad);
  const headings = nodes.map(n => wrap(titles.get(n.id), cell - 12, 12, 4));
  const headerHeight = Math.max(60, ...headings.map(rows => rows.length * 16 + 15)) + 20;
  let body = text(pad, 33, t("From row   →   to column"), 15, ink, 700);
  let y = 55;
  for (const line of wrap(readingGuide(graph, selection), width - 2 * pad, 13)) {
    body += text(pad, y, line, 13, muted);
    y += 21;
  }
  function head(node, x, y, w, h, rows, col) {
    const active = data.picked ? data.picked.edge[col ? "to" : "from"] : focus;
    const chosen = active === node.id;
    let html = `<g data-node="${node.number}" data-axis="${col ? "col" : "row"}"><title>${escape(node.display + " · " + node.source)}</title>`
      + rect(x, y, w - 3, h - 3, chosen ? paint.peach : paint.canvas, chosen ? clay : "none", 0);
    const id = "#" + node.number;
    const numbered = rows[0] === id || rows[0].startsWith(id + " ");
    if (!numbered) html += text(col ? x + (w-3)/2 : x+10,
      col ? y+18 : y + h/2+3, id, 11, paint.teal, 650, col ? "middle" : "start", mono);
    html += col ? `<path d="M${x} ${y+h-4}h${w-3}" stroke="${paint.teal}" stroke-width="2"/>`
      : `<path d="M${x+w-4} ${y}v${h-3}" stroke="${paint.teal}" stroke-width="2"/>`;
    rows.forEach((line, i) => {
      const left = numbered ? 10 : 42;
      html += text(x + (col ? (w - 3) / 2 : left), y + (h - rows.length * 16) / 2 + i * 16 + (col ? 18 : 11),
        line, col ? 12 : 13, ink, 650, col ? "middle" : "start");
    });
    return html + "</g>";
  }
  body += text(pad + 9, y + headerHeight / 2 - 6, t("Target  →"), 13, muted, 650);
  body += text(pad + 9, y + headerHeight / 2 + 15, t("Source  ↓"), 13, muted, 650);
  nodes.forEach((n, i) => { body += head(n, start + i * cell, y, cell, headerHeight, headings[i], true); });
  y += headerHeight;
  for (const node of nodes) {
    const entries = nodes.map(n => [...(cells.get(JSON.stringify([node.id, n.id]))?.values() || [])]);
    const title = wrap(titles.get(node.id), header - rowInset, 13, 3);
    let h = Math.max(48, title.length * 16 + 16);
    for (const column of entries) {
      let needed = 0;
      for (const item of column) {
        item.rows = simple ? [] : wrap(item.caption, cell - 14, 11);
        item.height = 34 + item.rows.length * 15;
        needed += item.height;
      }
      h = Math.max(h, needed + 6);
    }
    body += head(node, pad, y, header, h, title, false);
    entries.forEach((items, i) => {
      const x = start + i * cell;
      if (!items.length) {
        body += rect(x, y, cell - 3, h - 3, nodes[i] === node ? paint.raised : paint.page, "none", 1);
      }
      let cy = y;
      for (const { edge, members, internal, caption, height, rows } of items) {
        const n = members.length, unit = items.length === 1 ? h : height;
        const heat = Math.round(Math.log(n) / (Math.log(maximum) || 1) * 3);
        const fill = internal ? paint.sand : paint.heat[heat];
        const color = internal ? paint.brown : heat === 3 ? paint.reverse : ink;
        const tip = `${names.get(node.id)} → ${names.get(nodes[i].id)} · ${n} · ${caption}`;
        const cx = x + (cell - 3) / 2, ty = cy + (unit - rows.length * 15) / 2 + 4;
        body += `<g data-edge="${members.map(e => e.index)}" data-from="${node.number}" data-to="${nodes[i].number}"><title>${escape(tip)}</title>`
          + rect(x, cy, cell - 3, unit - 3, fill, data.picked?.edge === edge ? paint.focus : "none", 1, 2.5)
          + (internal ? `<path d="M${x + 4} ${cy + 13}l9 -9m-4 10l5 -5" stroke="${paint.brown}" stroke-width="1.35"/>` : "")
          + text(cx, ty, n, simple ? 19 : 17, color, 720, "middle");
        rows.forEach((row, j) => {
          body += text(cx, ty + 16 + j * 15, row, 11, heat === 0 && !internal && edge.status !== "observed"
            ? colors[edge.status] : color, 550, "middle");
        });
        body += "</g>";
        cy += unit;
      }
    });
    y += h;
  }
  y += 20;
  for (const [i, note] of matrixNotes(graph, selection, data).entries()) {
    for (const row of wrap(note, width - 2 * pad, 13)) {
      body += text(pad, y, row, 13, i === 0 ? ink : muted, i === 0 ? 650 : 500);
      y += 21;
    }
  }
  return { width, height: y + 5, content: body, annotations: [] };
}
