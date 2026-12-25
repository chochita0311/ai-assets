/* Shared by the offline reader and the static exporter. All strings are data. */
import { korean } from "./locales/reader.ko.mjs";
import { axesFor } from "./space.mjs";
export const escape = value => String(value).replace(/[&<>"']/g,
  ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

export function words(graph) {
  const messages = graph.lang === "ko" ? korean.messages : null;
  return (message, ...values) => {
    const text = localized(messages, message);
    return values.length ? text.replace(/\{(\d+)\}/g, (_, i) => String(values[i])) : text;
  };
}

export function hopCount(t, depth) {
  return t(depth === 1 ? "{0} hop" : "{0} hops", depth);
}

export function neighborhoodCounts(t, degree, links) {
  return [t(degree === 1 ? "{0} neighbor" : "{0} neighbors", degree),
    t(links === 1 ? "{0} link" : "{0} links", links)];
}

export function groupInfo(t, view, group) {
  if (!group) return "";
  if (view.layout !== "constellation") return t("Group G{0}", group);
  return t("Representative · {0} (G{1})", view.rows[group - 1].representative.display, group);
}

export function stateName(graph, status) {
  const t = words(graph);
  return {
    observed: t("Observed"), confirmed: t("Confirmed"),
    inferred: t("Inferred"), proposed: t("Proposed")
  }[status];
}

export const solid = edge => edge.status === "observed" || edge.status === "confirmed";
export const arrow = edge => edge.directed === false ? "—" : "→";
function localized(dictionary, key) {
  return dictionary && Object.hasOwn(dictionary, key) ? dictionary[key] : key;
}

export const kindName = (graph, node) =>
  graph.lang === "ko" ? localized(korean.kinds, node.kind) : node.kind;
export const relationName = (graph, edge) =>
  graph.lang === "ko" ? localized(korean.relations, edge.label) : edge.label;

export function changeName(graph, value) {
  const labels = { added: "Added", removed: "Removed", modified: "Modified", unchanged: "Retained" };
  return words(graph)(labels[value]);
}

export function recordText(graph, item) {
  const t = words(graph);
  const labels = { x: graph.xLabel || "X", value: graph.valueLabel || t("Value"), samples: t("Samples"),
    start: t("Start"), end: t("End"), group: graph.groupLabel || t("Group"), state: t("State"), duration: t("Duration"),
    ref: t("Ref"), hash: t("Commit"), action: t("Customer action"), pain: t("Pain point"),
    touchpoint: t("Touchpoint"), front: t("Frontstage"), back: t("Backstage"), support: t("Support processes"),
    stage: t("Stage"), visibility: t("Visibility"), change: t("Change"),
    zone: t("Zone"), host: t("Host"), attributes: t("Attributes"), methods: t("Operations") };
  const entries = item.data || { value: item.value, change: item.change };
  return Object.entries(entries).filter(([,v]) => v !== undefined).map(([key,v]) => {
    const unit = graph.unit && ["value", "duration", "samples"].includes(key) ? " " + graph.unit : "";
    const value = key === "change" ? changeName(graph, v) : Array.isArray(v) ? v.join(", ") : v;
    return labels[key] + " " + value + unit;
  }).join(" · ");
}

// SVG collapses whitespace. A source label can also literally equal a
// generated "#1 Name". Extend the prefix only along that collision chain.
export function distinctNames(nodes, label) {
  const names = new Map(), owners = new Map(), numbered = new Set();
  const key = s => s.trim().replace(/\s+/g, " ");
  for (const node of nodes) {
    const name = label(node), visible = key(name);
    names.set(node.id, name);
    if (owners.has(visible)) {
      numbered.add(owners.get(visible));
      numbered.add(node);
    } else owners.set(visible, node);
  }
  // Every generated prefix has a different ordinal. Only a literal label
  // can still clash, and Set iteration visits each added owner once.
  for (const node of numbered) {
    const name = `#${node.number} ${names.get(node.id)}`;
    names.set(node.id, name);
    const literal = owners.get(key(name));
    if (literal) numbered.add(literal);
  }
  return names;
}

export function indexGraph(graph, formats = {}, requested = "auto") {
  // Bind a supplied axis name to its source field once. Switching between
  // compatible charts must never turn a region into a quantity or vice versa.
  if (graph.view === "records") {
    const rows = (requested === "auto" ? Object.keys(formats)[0] : requested) === "heatmap";
    graph = { ...graph, groupLabel: graph.groupLabel ?? (rows ? graph.yLabel : undefined),
      valueLabel: graph.valueLabel ?? (rows ? undefined : graph.yLabel) };
  }
  const nodes = new Map(graph.nodes.map((n, i) => [n.id, { ...n, number: i + 1 }]));
  const labels = distinctNames(nodes.values(), n => n.label);
  for (const n of nodes.values()) {
    n.display = labels.get(n.id);
    if (n.gitBranch) n.detail = [words(graph)("Git branch · {0}", n.gitBranch), n.detail].filter(Boolean).join(" · ");
  }
  const edges = graph.edges.map((e, i) => ({ ...e, index: i }));
  if (graph.view === "records") {
    for (const row of [...nodes.values(), ...edges]) {
      // Cards already encode structured fields. The inspector and accessible
      // description still need those facts alongside the author's own note.
      row.note = row.detail || "";
      row.detail = [row.note, recordText(graph, row)].filter(Boolean).join(" · ");
    }
  }
  return { ...graph, formats, nodes: [...nodes.values()], edges, byId: nodes };
}

function adjacency(edges, direction) {
  const links = new Map();
  function add(a, b, edge) {
    if (!links.has(a)) links.set(a, []);
    links.get(a).push([b, edge]);
  }
  for (const e of edges) {
    if (e.directed === false && direction !== "both") continue;
    if (direction !== "in") add(e.from, e.to, e);
    if (direction !== "out") add(e.to, e.from, e);
  }
  return links;
}

function route(edges, start, target) {
  const links = adjacency(edges, "out");
  const seen = new Map([[start, null]]);
  const queue = [start];
  for (const id of queue) {
    if (id === target) {
      const path = [];
      for (let k = target; k !== start; k = seen.get(k).from) path.push(seen.get(k));
      return path.reverse();
    }
    for (const [next, edge] of links.get(id) || []) {
      if (seen.has(next)) continue;
      queue.push(next);
      seen.set(next, edge);
    }
  }
  return null;
}

export function scopeLabel(graph, selection) {
  const t = words(graph), o = selection.options;
  if (!o) return "";
  const parts = [];
  const number = id => "#" + graph.byId.get(id).number;
  if (o.shared) {
    parts.push(t("Shared targets of") + ` ${number(selection.focus)} · ${number(o.shared)}`);
  } else if (o.to) {
    parts.push(t("Directed path") + ` ${number(selection.focus)} → ${number(o.to)}`);
  } else if (selection.focus) {
    const direction = { both: t("both"), in: t("incoming"),
      out: t("outgoing") }[o.direction];
    const start = o.focus ? t("Focus") : t("Auto focus");
    parts.push(`${start} ${number(selection.focus)} · ${direction} · ` + hopCount(t, o.depth));
  }
  const active = selection.highlight === null ? null : selection.highlight || selection.initial;
  const cell = selection.matrixEdge;
  if (cell) parts.push(t("Selected cell") + " " + number(cell.from) + " → " + number(cell.to));
  else if (active && active !== selection.focus) parts.push(t("Selected") + " " + number(active));
  if (selection.prefix) {
    if (selection.layout === "timeline") {
      parts.push(t("First {0} in time order", selection.limit));
    } else if (selection.retainedAnchor) {
      parts.push(t("First {0} in input order plus selected object", selection.limit - 1));
    } else {
      parts.push(t("First {0} objects in input order", selection.limit));
    }
  }
  if (o.relation) parts.push(relationName(graph, { label: o.relation }));
  if (o.hide_self) parts.push(t("Self-links hidden"));
  if (o.verified) parts.push(t("Observed & confirmed"));
  else if (o.to || o.shared) parts.push(t("All evidence"));
  if (selection.clipped && o.preferred !== undefined) {
    parts.push(t("Search match included first"));
  }
  if (selection.omitted?.size) {
    const hidden = selection.omitted.size;
    parts.push(t(hidden === 1 ? "{0} group hidden after traversal" : "{0} groups hidden after traversal", hidden));
  }
  if (selection.rows && selection.tuning.resolution !== 1) {
    parts.push(t("Resolution") + " " + selection.tuning.resolution.toFixed(1));
  }
  return parts.join(" · ");
}

export function counts(graph, selection) {
  const t = words(graph);
  const a = selection.nodes.length, b = selection.edges.length;
  return t("Objects {0}/{1} · Links {2}/{3}", a, graph.nodes.length, b, graph.edges.length)
    + (selection.clipped ? t(" · limit reached") : "");
}

export function sourceSummary(graph, selection) {
  const scoped = selection.nodes.length !== graph.nodes.length || selection.edges.length !== graph.edges.length;
  return (scoped ? words(graph)("Source context · ") : "") + graph.summary;
}
export const isNetwork = layout => ["constellation", "radial", "clusters"].includes(layout);

export function layoutName(graph, key) {
  const t = words(graph);
  if (graph.formats?.[key]) return t(graph.formats[key].name);
  return {
    auto: t("Auto-select"), links: t("Links"), matrix: t("Matrix"),
    constellation: t("Constellation"), radial: t("Radial"),
    clusters: t("Clusters"), timeline: t("Timeline"),
    flowchart: t("Flowchart"), erd: "ERD", sequence: t("Sequence")
  }[key];
}

// A self-reference and a second citation to the same document are still evidence,
// but neither adds a distinct neighbor or another spring to the network.
export function neighborSets(nodes, edges) {
  const neighbors = new Map(nodes.map(n => [n.id, new Set()]));
  for (const e of edges) {
    if (e.from === e.to) continue;
    neighbors.get(e.from).add(e.to);
    neighbors.get(e.to).add(e.from);
  }
  return neighbors;
}

export function hub(nodes, edges, anchor) {
  if (anchor && nodes.some(n => n.id === anchor)) return anchor;
  const neighbors = neighborSets(nodes, edges);
  let best = null, degree = -1;
  for (const [id, adj] of neighbors) {
    if (adj.size > degree) { best = id; degree = adj.size; }
  }
  return best;
}

function chooseLayout(graph, nodes, edges, o) {
  const t = words(graph);
  if (o.layout && o.layout !== "auto") {
    return [o.layout, t("Chosen explicitly")];
  }
  if (graph.view === "records") {
    const key = Object.keys(graph.formats)[0];
    return [key, t(graph.formats[key].reason)];
  }
  if (graph.view === "erd") return ["erd", t("Tables and declared foreign keys")];
  if (graph.view === "sequence") return ["sequence", t("Ordered messages between participants")];
  if (graph.view === "flowchart") return ["flowchart", t("Steps and branch conditions")];
  if (o.shared) return ["links", t("Two sources with common targets")];
  if (o.to) return ["links", t("One directed route")];
  const docs = nodes.some(n => n.kind === "document" || n.kind === "section");
  if (o.focus) {
    if (docs || nodes.length > 10 || o.depth > 1) {
      return ["radial", t("Hops from a focal object")];
    }
    return ["links", t("Direct links around one object")];
  }
  if (nodes.length > 1 && nodes.every(n => n.at && n.kind === "event")) {
    return ["timeline", t("Events with recorded times")];
  }
  if ((docs && nodes.length >= 5) || nodes.length > 10) {
    const code = nodes.some(n => ["Python", "Cargo", "npm", "code"].includes(n.kind));
    if (docs && code) return ["constellation", t("Survey links across documents and code")];
    return ["constellation", docs
      ? t("Survey the document network")
      : t("Survey many related objects")];
  }
  if (!docs && nodes.length >= 4 && edges.every(e => e.directed !== false)) {
    const pairs = new Set(edges.map(e => JSON.stringify([e.from, e.to])));
    if (pairs.size >= nodes.length * 2) {
      return ["matrix", t("Compare many directed pairs")];
    }
  }
  return ["links", t("A small set of relationships")];
}

export function chronological(nodes) {
  // Compare the millisecond instant and its microsecond remainder separately.
  // This also avoids passing nonstandard six-digit fractions to Date.parse.
  const timed = nodes.map(node => {
    if (!node.at) return { node, instant: Infinity, fine: 0 };
    const fraction = node.at.match(/\.(\d{3})(\d{3})/);
    const stamp = fraction ? node.at.replace(fraction[0], "." + fraction[1]) : node.at;
    return { node, instant: Date.parse(stamp), fine: fraction ? Number(fraction[2]) : 0 };
  });
  timed.sort((a, b) => a.instant - b.instant || a.fine - b.fine || a.node.number - b.node.number);
  return timed.map(entry => entry.node);
}

function neighborhood(nodes, eligible, focus, direction, depth, limit, preferred) {
  const adjacent = adjacency(eligible, direction);
  const distance = new Map([[focus, 0]]);
  // Direct evidence search must not quietly strand the matched target outside
  // a high-degree hub's display limit. Preserve the original evidence order.
  if (preferred !== undefined && direction === "both" && limit >= 2) {
    const hit = eligible.find(e => e.index === preferred && e.from === focus);
    if (hit && hit.to !== focus) distance.set(hit.to, 1);
  }
  let clipped = false;
  for (const [id, hops] of distance) {
    if (hops === depth) continue;
    for (const [next] of adjacent.get(id) || []) {
      if (distance.has(next)) continue;
      if (distance.size >= limit) { clipped = true; break; }
      distance.set(next, hops + 1);
    }
  }
  const edges = eligible.filter(e => distance.has(e.from) && distance.has(e.to)
    && (direction === "both" || (e.directed !== false
      && distance.get(direction === "out" ? e.from : e.to) < depth)));
  return { nodes: nodes.filter(n => distance.has(n.id)), edges, clipped, distance };
}

function sharedTargets(graph, eligible, focus, shared, limit) {
  // A → resource ← B does not establish a directed path between A and B.
  const origins = new Set([focus, shared]);
  const outgoing = eligible.filter(e => e.directed !== false && origins.has(e.from) && !origins.has(e.to));
  const targets = id => new Set(outgoing.filter(e => e.from === id).map(e => e.to));
  const left = targets(focus), right = targets(shared);
  const common = graph.nodes.filter(n => left.has(n.id) && right.has(n.id));
  const shown = common.slice(0, limit - 2);
  const visible = new Set(shown.map(n => n.id));
  return { nodes: [graph.byId.get(focus), graph.byId.get(shared), ...shown],
    edges: outgoing.filter(e => visible.has(e.to)), clipped: common.length > shown.length };
}

// The command line and the reader use this exact decision, filter and projection.
export function project(graph, options) {
  const t = words(graph);
  const { to, shared, relation, verified, depth, direction } = options;
  let focus = options.focus;
  const eligible = graph.edges.filter(e => (!relation || relation === e.label)
    && (!verified || solid(e)) && (!options.hide_self || e.from !== e.to));
  let candidates = graph.nodes;
  if (!focus && (relation || verified)) {
    const endpoints = new Set(eligible.flatMap(e => [e.from, e.to]));
    candidates = candidates.filter(n => endpoints.has(n.id));
  }
  const [layout, reason] = chooseLayout(graph, candidates, eligible, options);
  const maximum = isNetwork(layout) ? 2000 : 40;
  const fallback = isNetwork(layout) ? (focus || layout === "radial" ? 120 : 600)
    : (layout === "matrix" || layout === "timeline" ? 40 : 10);
  const limit = options.limit ?? fallback;
  const base = { layout, reason, eligible, options, limit, maximum };
  const error = message => ({ ...base, nodes: [], edges: [], focus, error: message });
  if (graph.view === "records") {
    if (!Object.hasOwn(graph.formats, layout)) return error(t("Incompatible record format"));
    return { ...base, nodes: graph.nodes, edges: graph.edges, initial: graph.anchor,
      limit: graph.nodes.length, maximum: graph.nodes.length };
  }
  if (graph.view === "sequence" || graph.view === "flowchart") {
    return { ...base, nodes: graph.nodes, edges: graph.edges };
  }
  if (limit > maximum) return error(t("Use a limit up to {0} for this view.", maximum));
  if (layout === "radial" && (to || shared)) {
    return error(t("Select a neighborhood for a radial view."));
  }
  let subset = { nodes: candidates, edges: eligible };
  if (shared) {
    if (limit < 3) return error(t("Allow at least three objects."));
    subset = sharedTargets(graph, eligible, focus, shared, limit);
    if (!subset.edges.length) return error(t("No shared outgoing target under these filters."));
  } else if (to) {
    const path = route(eligible, focus, to);
    if (!path) return error(t("No directed path under these filters. Check direction, evidence and coverage."));
    if (path.length >= limit) return error(t(
      "Path needs {0} objects. Increase the limit (up to {1}) or split at an intermediate object.", path.length + 1, maximum));
    subset = { nodes: [focus, ...path.map(e => e.to)].map(id => graph.byId.get(id)), edges: path };
  } else {
    if (!focus && (layout === "radial" || (candidates.length > limit && !isNetwork(layout) && layout !== "timeline"))) {
      focus = hub(candidates, eligible, graph.anchor);
    }
    if (focus) {
      subset = neighborhood(candidates, eligible, focus, direction, depth, limit, options.preferred);
    } else if (candidates.length > limit) {
      // Keep a reproducible prefix. Never imply this is a representative sample.
      const nodes = (layout === "timeline" ? chronological(candidates) : candidates).slice(0, limit);
      const anchor = graph.byId.get(graph.anchor);
      const retainedAnchor = isNetwork(layout) && anchor && !nodes.includes(anchor) && candidates.includes(anchor);
      if (retainedAnchor) nodes[limit - 1] = anchor;
      const ids = new Set(nodes.map(n => n.id));
      subset = { nodes, edges: eligible.filter(e => ids.has(e.from) && ids.has(e.to)), clipped: true, prefix: true, retainedAnchor };
    }
  }
  const canMatrix = graph.view === "map" && subset.edges.every(e => e.directed !== false);
  if (layout === "matrix" && !canMatrix) {
    return error(t("A matrix needs directed links. Choose the diagram to include symmetric associations."));
  }
  if (layout === "timeline" && !subset.nodes.some(n => n.at)) {
    return error(t("No recorded times in this selection."));
  }
  if (layout === "timeline") subset.nodes = chronological(subset.nodes);
  const initial = focus || subset.nodes.find(n => n.id === graph.anchor)?.id;
  return { ...base, ...subset, focus, initial, matrix: layout === "matrix", canMatrix };
}

export function groupsFor(edges) {
  const groups = new Map();
  for (const e of edges) {
    const key = JSON.stringify([e.from, e.to, e.status, e.directed !== false, e.fk ? e.index : null]);
    if (!groups.has(key)) groups.set(key, { edge: e, members: [], number: groups.size + 1 });
    groups.get(key).members.push(e);
  }
  return [...groups.values()];
}
// A copied figure has no activity strip. Describe the order its current
// projection actually preserves, including after Front or a quarter turn.
function sessionGuide(view, t) {
  const { space, pins } = view, { bundle } = space;
  const links = t("Links indicate session membership.");
  if (bundle.spread === 1 && !space.tilted && !space.offsets.size && !pins?.size) {
    const [,x,,,y] = axesFor(space);
    const axis = x < -.999999999 ? t("right to left")
      : x > .999999999 ? t("left to right")
      : y > .999999999 ? t("top to bottom")
      : y < -.999999999 ? t("bottom to top") : null;
    if (axis) return (bundle.byTime
      ? t("Read {0} in time order. Spacing does not encode duration. ", axis)
      : t("Read {0} in input order. ", axis)) + links;
  }
  return links + t(" Position does not indicate activity order or duration.");
}

export function viewCheck(graph, view) {
  const t = words(graph);
  switch (view.layout) {
    case "line": return view.nodes[0]?.data?.x === undefined
      ? t("Use only if the row order matters. No x values were supplied.")
      : t("Join points only if the x values describe a meaningful progression.");
    case "waterfall": return t("Each row must be a change that adds to the previous total.");
    case "treemap": return t("Check that the parts share a unit and do not overlap.");
    case "radar": return t("Check that every score uses the same 0–100 scale.");
    case "timeline": {
      const dated = view.nodes.filter(n => n.at).length;
      const partial = dated < view.nodes.length
        ? t("Dated objects {0}/{1}. Undated objects appear last.", dated, view.nodes.length) : "";
      if (dated === 1) return [partial, t("One timestamp cannot establish the order of two events.")].filter(Boolean).join(" ");
      return partial;
    }
    case "matrix":
      if (!view.edges.length) return t("No links in this selection.");
      break;
    case "erd":
      if (view.edges.some(e => e.fk.children === "?")) return t("? means the number of children per parent is unverified. The Mermaid view uses labeled arrows.");
      break;
  }
  return "";
}

// Keep interpretation limits with the picture and its text companions.
// A preview has its own field for checks. ERD and matrix have dedicated keys.
export function readingGuide(graph, selection, includeCheck = true) {
  const t = words(graph);
  const qualify = guide => includeCheck
    ? [guide, viewCheck(graph, selection)].filter(Boolean).join(" ") : guide;
  if (graph.view === "records") return qualify(t(graph.formats[selection.layout].guide));
  const arrows = selection.tuning?.arrows || "all";
  const direction = arrows === "off" ? t("Arrows off. See the table for direction.")
    : arrows === "focus" ? t("Only selected links show arrows. Check the table for direction.")
    : t("Arrows follow links.");
  const oblique = selection.layout === "constellation" && selection.space?.tilted;
  const grouping = selection.layout !== "constellation" ? t("G identifies estimated groups. Colors can repeat. ")
    : selection.tuning?.groupLabels === false ? t("Groups are estimated. Colors can repeat. ")
    : t("Bold names mark representatives of estimated groups. Colors can repeat. ");
  const network = (oblique
    ? t("Size depends on neighbors and perspective. Use Front to compare. ")
    : t("Dot size roughly reflects the number of distinct neighbors. "))
    + grouping + direction;
  switch (selection.layout) {
    case "clusters":
      return network + t(" Circles enclose groups.");
    case "radial":
      return t("Each ring adds one hop from the center. ") + network;
    case "constellation":
      if (selection.space?.bundle) return sessionGuide(selection, t);
      return selection.tuning?.axis && selection.tuning.axis !== "free"
        ? network + t(" Axis placement follows undirected hops in each component.")
        : network;
    case "matrix":
      return t(
        "Read from row to column. Numbers count occurrences, including repeats. Blank means none in this view.");
    case "timeline":
      return qualify(t("Ordered by recorded time, not to scale. Only drawn links are documented."));
    case "flowchart":
      return selection.nodes.some(n => n.kind === "decision")
        ? t("Follow the arrow matching the answer at each diamond.")
        : t("Follow each transition in the direction of its arrow.");
    default: return "";
  }
}
