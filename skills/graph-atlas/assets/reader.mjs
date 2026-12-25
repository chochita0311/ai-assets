/* Embedded in the same module as diagram.mjs by the local builder. */
const $ = id => document.getElementById(id);
const payload = JSON.parse($("payload").textContent);
const graph = indexGraph(payload.graph, payload.formats, payload.options.layout);
const t = words(graph);
const isRecords = graph.view === "records";
const fixed = isRecords || ["sequence", "flowchart"].includes(graph.view);
const isMap = graph.view === "map";
const selfLinks = graph.edges.filter(e => e.from === e.to);
const hasTimes = graph.nodes.some(node => node.at);
const historyStack = [];
const prefersDark = matchMedia("(prefers-color-scheme: dark)");
const compact = matchMedia("(max-width:600px)");
const query = new URLSearchParams(location.search);
const themeParam = query.get("theme");
document.body.classList.toggle("embedded", window.top !== window && query.get("embedded") === "1");
const initialSettings = Object.hasOwn(themeNames, themeParam) ? { ...payload.settings, theme: themeParam } : payload.settings;
let options, base, selection, selected, sourceId, tableMode, zoom;
let settings, paint, omitted, pins, pickedIds, inspecting, previewKey;
let space = frontView(), pan = { x: 0, y: 0 };

function setOptions(id, entries, title) {
  const control = $(id);
  control.setAttribute("aria-label", title);
  control.title = title;
  for (const [value, label] of entries) control.add(new Option(label, value));
}

setOptions("pullMode", [["pull", t("Elastic")], ["group", t("Move group")],
  ["pin", t("Pin")]], t("Drag mode · Alt to move the group"));
$("orbit").querySelector("span").textContent = t("Orbit");
$("orbit").title = t("Drag to orbit. Shift + drag also works. Arrow keys turn by 12°.");
$("roll").querySelector("span").textContent = t("Roll");
$("roll").title = t("Drag left or right to rotate in the screen plane. Arrow keys turn by 12°.");
$("quarter").title = t("Rotate clockwise 90°. Shift for counterclockwise.");
$("quarter").setAttribute("aria-label", $("quarter").title);
$("angles").title = t("One axis shows a full turn. Mixed rotations show the shortest angle from front.");
$("front").textContent = t("Front");
$("front").title = t("Face forward and fit the entire arrangement");
$("restorePoints").textContent = t("Reset positions");
$("restorePoints").title = t("Clear manual placements and pins");
const labels = {
  reset: t("Reset"), map: t("Graphic"), list: isRecords ? t("Data table") : t("Link table"),
  bundle: t("Document ZIP ↓"), exportToggle: t("Export"), filterToggle: t("Filters"), compare: t("Compare views"),
  whole: t("Overview"), backToGraph: t("↑ Back to canvas"),
  selfLabel: selfLinks.every(e => e.label === "within-page")
    ? t("Hide internal links") : t("Hide self-links"),
  recall: t("Practice"), reveal: t("Reveal evidence"),
  return: t("Return to diagram"), nextQuestion: t("Next question"),
  instruction: t(
    "Recall the supporting evidence and where it stops. Check your explanation against the sources. This reader does not save or score answers."),
  fit: t("Fit"), back: t("← Back"), center: t("Explore neighbors"),
  route: t("Set as path start"),
  shared: t("Show shared targets"),
  hint: t(
    "Select an object or link for its source. Downloads use the visible selection plus collection notes. This HTML contains the full graph.")
};
for (const [id, labelText] of Object.entries(labels)) $(id).textContent = labelText;
for (const id of ["exportToggle", "filterToggle"]) {
  $(id).onclick = () => {
    const expand = $(id).getAttribute("aria-expanded") !== "true";
    $(id).setAttribute("aria-expanded", String(expand));
    if (id === "exportToggle") {
      $("downloads").hidden = !expand;
      if (!expand && !preparing) $("downloadStatus").textContent = "";
    }
  };
}
for (const [id, name] of Object.entries({
  smaller: t("Zoom out"), bigger: t("Zoom in"), viewport: t("Drawing"),
  markdown: isRecords ? t("Save editable records") : t("Save Mermaid Markdown and evidence"),
  dismissDownload: t("Dismiss download message"),
  figureMd: t("Save Markdown linked to figure.svg"),
  wiki: t("Save wiki caption and evidence"),
  svg: t("Save view as SVG"), png: t("Save view as PNG")
})) {
  $(id).setAttribute("aria-label", name);
  $(id).title = name;
}
$("search").placeholder = t("Search all objects or sources");
$("search").setAttribute("aria-label", $("search").placeholder);
setOptions("relation", [["", t("All relations")],
  ...[...new Set(graph.edges.map(e => e.label))].sort().map(l => [l, relationName(graph, { label: l })])],
  t("Relation type"));
setOptions("trust", [["all", t("All evidence")], ["solid", t("Observed & confirmed")]],
  t("Evidence status"));
setOptions("direction", [["both", t("Both ways")], ["in", t("Incoming")],
  ["out", t("Outgoing")]], t("Search direction"));
setOptions("depth", Array.from({ length: 8 }, (_, i) => [i + 1, hopCount(t, i + 1)]),
  t("Radius"));
for (const id of ["filterToggle", "filters", "scope"]) $(id).hidden = fixed;
$("selfOption").hidden = !isMap || !selfLinks.length;
$("layout").hidden = !isMap && (!isRecords || Object.keys(graph.formats).length < 2);
if (isRecords) $("markdown").textContent = "JSON ↓";
$("tabs").hidden = !isMap;
const formats = ["auto", ...viewKeys(graph).filter(key => key !== "timeline" || hasTimes)];
setOptions("layout", formats.map(key => [key, layoutName(graph, key)]), t("Visualization"));
$("notes").hidden = !graph.warnings.length;
$("notes").querySelector("summary").textContent = t("Coverage and limitations ({0})", graph.warnings.length);
$("notes").querySelector("ol").innerHTML = graph.warnings.map(w => `<li>${escape(w)}</li>`).join("");

function nodeButton(node) {
  return `<button class="result" data-jump="${node.number}">${escape(node.display)}</button>`;
}
function lookup(number) { return graph.nodes[Number(number) - 1]; }

function table() {
  const records = isRecords ? `<table><thead><tr><th>${t("Object")}</th><th>${t("Details")}</th><th>${t("Source")}</th></tr></thead><tbody>` +
    selection.nodes.map(n => `<tr><td>${nodeButton(n)}</td><td>${escape([kindName(graph,n), n.at, n.detail].filter(Boolean).join(" · "))}</td><td>${escape(n.source)}</td></tr>`).join("") + "</tbody></table>" : "";
  if (isRecords && !selection.edges.length) return records;
  const titles = [t("From"), t("Relation"), t("To"), t("Source")];
  let rows = selection.edges.map((e, i) => {
    const a = graph.byId.get(e.from), b = graph.byId.get(e.to);
    const label = `${i + 1}. ${relationName(graph, e)} ${arrow(e)}`;
    const status = stateName(graph, e.status);
    const name = `${label} · ${status} · ${a.display} ${arrow(e)} ${b.display}`;
    return `<tr><td>${nodeButton(a)}</td><td>
      <button class="result" data-edge="${e.index}" aria-label="${escape(name)}">${escape(label)}
        <br><em class="${e.status}">${status}</em></button>${escape(e.detail || "")}</td>
      <td>${nodeButton(b)}</td><td><code>${escape(e.source)}</code></td></tr>`;
  });
  const connected = new Set(selection.edges.flatMap(e => [e.from, e.to]));
  for (const n of selection.nodes.filter(n => !isRecords && !connected.has(n.id))) {
    rows.push(`<tr><td>${nodeButton(n)}</td><td colspan="2">${t("No visible link")}</td><td>${escape(n.source)}</td></tr>`);
  }
  return records + `<table><thead><tr>${titles.map(s => `<th>${s}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table>`;
}

function clearFocus() {
  if (!isNetwork(selection.layout) || tableMode) return;
  $("tip").hidden = true;
  sourceId = null;
  inspecting = false;
  inspect(null);
  if (!$("evidencePane").hidden) studio.show("adjust");
}

// Keep the paging control attached throughout its click, including the last
// page. Moving focus to the first new row also works with a keyboard.
function resultPages(list, rows, render, label, status) {
  const next = document.createElement("button");
  next.className = "next-page";
  next.textContent = label;
  list.append(next);
  let count = 0;
  function append(focus) {
    const batch = rows.slice(count, count + 30);
    const previous = next.previousElementSibling;
    next.insertAdjacentHTML("beforebegin", batch.map(render).join(""));
    count += batch.length;
    if (status) {
      status.textContent = rows.length
        ? t("Matches") + " · " + (count < rows.length ? count + " / " : "") + rows.length
        : t("No matches. Try a name, ID or source.");
    }
    if (focus) {
      const first = previous.nextElementSibling;
      first.focus();
      if (status) list.scrollTop = first.offsetTop - status.offsetHeight;
    }
    if (count === rows.length) next.hidden = true;
  }
  next.onclick = () => append(true);
  append(false);
}

let evidenceMarkup, relatedKey;
function inspect(id, scroll = false, picked = []) {
  const n = graph.byId.get(id);
  selected = id;
  pickedIds = picked;
  if (scroll) {
    motion.settle();
    $("tip").hidden = true;
    inspecting = true;
    studio.show("evidence");
  }
  const active = new Set(picked);
  const network = isNetwork(selection.layout);
  if (network) selection.highlight = id;
  let matrix;
  if (selection.matrix) {
    selection.matrixEdge = selection.edges.find(e => e.index === picked[0]);
    selection.highlight = inspectedObject();
    matrix = matrixData(graph, selection);
    if (!tableMode) {
      const example = matrixExample(graph, selection, matrix);
      const hint = selection.edges.length && !matrix.picked ? t("Select a count to inspect its sources.") : "";
      $("key").textContent = hint ? example + "   /   " + hint : example;
    }
  }
  const reason = options.layout === "auto" ? selection.reason : viewQuestion(graph, selection.layout);
  $("caption").textContent = [`${layoutName(graph, selection.layout)} · ${reason}`, scopeLabel(graph, selection)]
    .filter(Boolean).join("   /   ");
  if (!$("comparison").hidden) showComparison(true);
  for (const button of $("shortcuts").children) {
    button.classList.toggle("active", lookup(button.dataset.jump).id === id);
  }
  if (network) {
    const target = !tableMode && !space.bundle && sessionBundle(selection, selected, graph.edges);
    const button = $("sideView");
    button.hidden = !space.bundle && !target;
    button.textContent = space.bundle ? t("Go back")
      : compact.matches ? t("Read sideways") : t("Read one session sideways");
    button.setAttribute("aria-label", space.bundle ? t("Return to previous arrangement")
      : t("Read one session sideways"));
    button.title = space.bundle ? t("Restore the previous view")
      : target ? t("Read {0} from the right", target.hub.display) : "";
    for (const item of $("activityLine").querySelectorAll("button")) {
      item.setAttribute("aria-pressed", String(lookup(item.dataset.jump).id === id));
    }
  }
  const neighbors = new Set();
  const touching = new Set();
  for (const e of selection.edges) {
    if (e.from === id || e.to === id) {
      touching.add(e.index);
      neighbors.add(e.from === id ? e.to : e.from);
    }
  }
  neighbors.delete(id);
  $("paper").classList.toggle("inspecting", network && inspecting);
  for (const obj of $("paper").querySelectorAll("[data-node]")) {
    const nodeId = lookup(obj.dataset.node).id;
    const axis = obj.dataset.axis;
    const match = picked.length && axis ? graph.edges[picked[0]][axis === "row" ? "from" : "to"] : id;
    obj.classList.toggle("chosen", nodeId === match);
    if (nodeId === match) obj.setAttribute("aria-current", "true");
    else obj.removeAttribute("aria-current");
    if (network) obj.classList.toggle("related", neighbors.has(nodeId));
  }
  for (const button of $("paper").querySelectorAll("button[data-jump]")) {
    if (!picked.length && lookup(button.dataset.jump).id === id) button.setAttribute("aria-current", "true");
    else button.removeAttribute("aria-current");
  }
  for (const obj of $("paper").querySelectorAll("[data-edge]")) {
    const ids = obj.dataset.edge.split(",").map(Number);
    const pickedEdge = ids.some(i => active.has(i));
    obj.classList.toggle("picked", pickedEdge);
    if (pickedEdge) obj.setAttribute("aria-current", "true");
    else obj.removeAttribute("aria-current");
    const incident = ids.some(i => touching.has(i));
    obj.classList.toggle("incident", inspecting && incident && (network || !picked.length));
    if (network) {
      const arrow = obj.querySelector("[data-large-tip]");
      if (arrow) {
        const emphasis = (inspecting && incident) || obj.classList.contains("picked");
        arrow.setAttribute("marker-end", `url(#${emphasis ? "active" : "tip"}-${arrow.dataset.largeTip})`);
      }
      const thread = obj.querySelector("[data-tip]");
      if (thread && incident) thread.setAttribute("marker-end", `url(#tip-${thread.dataset.tip})`);
      else if (thread) thread.removeAttribute("marker-end");
    }
  }
  if (!n) {
    evidenceMarkup = relatedKey = undefined;
    $("inspector").textContent = t("Choose a point or link to see the evidence.");
    $("routeInfo").textContent = "";
    $("connections").replaceChildren();
    $("scope").hidden = true;
    return;
  }
  $("scope").hidden = fixed;
  let html = `<div class="eyebrow">${escape(kindName(graph, n))}  ·  #${n.number}</div>
    <h2>${escape(n.label)}</h2><code>${escape(n.source)}</code>`;
  if (n.prompt) html += `<p><strong>${escape(n.prompt)}</strong></p>`;
  if (n.at) html += `<time datetime="${escape(n.at)}">${escape(n.at)}</time>`;
  if (n.detail) html += `<p>${escape(n.detail)}</p>`;
  html += `<details><summary><small>${t("Identifier")}</small></summary><code>${escape(n.id)}</code></details>`;
  if (n.fields) {
    html += `<details><summary>${t("Columns")} (${n.fields.length})</summary><table>` +
      n.fields.map(c => `<tr><td>${escape(c.name)}<br><em>${c.keys.join(" ")}</em></td><td>${escape(c.type)}
        <br><small>${c.nullable ? "NULL" : "NOT NULL"}</small></td></tr>`).join("") + "</table></details>";
  }
  if (isMap && selection.nodes.length) {
    const facts = neighborhoodCounts(t, neighbors.size, touching.size);
    if (isNetwork(selection.layout)) {
      const point = positionsFor(selection).byId.get(id);
      if (point?.group) facts.push(escape(groupInfo(t, selection, point.group)));
      if (point?.hop !== undefined) facts.push(t("Hop {0}", point.hop));
    }
    html += `<p class="facts">${t("In view")} · ${facts.join("  ·  ")}</p>`;
  }
  if (picked.length) {
    const edge = graph.edges[picked[0]];
    const name = k => matrix?.names.get(k) || graph.byId.get(k).display;
    const keys = new Set(picked.map(i => graph.edges[i].detail).filter(Boolean));
    const details = keys.size && picked.every(i => graph.edges[i].detail?.startsWith("#"))
      ? t(keys.size === 1 ? " · {0} distinct anchor" : " · {0} distinct anchors", keys.size) : "";
    const outside = selection.edges.some(e => e.index === edge.index) ? "" : t(" · outside view");
    html += `<p class="pickedInfo">${escape(name(edge.from))} ${arrow(edge)} ${escape(name(edge.to))}<br>`
      + t(picked.length === 1 ? "{0} record" : "{0} records", picked.length) + details + outside + "</p>";
  }
  // A repaint should leave open columns, focus and loaded evidence in place.
  if (evidenceMarkup !== html) {
    $("inspector").innerHTML = html;
    evidenceMarkup = html;
  }
  renderConnections(id, picked, active);
  $("route").textContent = !sourceId ? labels.route : sourceId === id ? t("Cancel path")
    : t("Trace to this object");
  $("shared").hidden = !sourceId || sourceId === id;
  $("routeInfo").textContent = sourceId ? t("Start · ") + graph.byId.get(sourceId).display
    + t(" — select a second object to trace a path or compare targets. Uses the current filters.") : "";
  if (scroll) {
    const panel = document.querySelector("aside");
    panel.scrollTop = 0;
    if (matchMedia("(max-width:900px)").matches) panel.scrollIntoView({ block: "start" });
  }
}

function renderConnections(id, picked, active) {
  const related = selection.eligible.filter(e => e.from === id || e.to === id);
  const relevant = picked.length ? related.filter(e => active.has(e.index)) : related;
  const shown = new Set(selection.edges.map(e => e.index));
  // Rows are immutable for the lifetime of a reader. Track order and
  // visibility as well as the selected subset, including outside-view links.
  const key = JSON.stringify([id, picked, related.length, relevant.map(e => [e.index, shown.has(e.index)])]);
  if (relatedKey === key) return;
  relatedKey = key;
  const connections = $("connections");
  connections.innerHTML = `<h3>${picked.length ? t("Selected records") : t("Related evidence")} · ${relevant.length}</h3>`;
  if (related.length > relevant.length) {
    const all = document.createElement("button");
    all.textContent = t("All {0} related records", related.length);
    all.onclick = () => inspect(id);
    connections.append(all);
  }
  resultPages(connections, relevant, e => {
    const other = graph.byId.get(e.from === id ? e.to : e.from);
    const dir = e.directed === false ? "—" : e.from === e.to ? "↻" : e.from === id ? "→" : "←";
    const outside = shown.has(e.index) ? "" : t(" · outside view");
    const detail = [e.detail, e.source].filter(Boolean).map(escape).join("<br>");
    return `<button class="result${active.has(e.index) ? " picked" : ""}" data-jump="${other.number}">
      <small><em class="${e.status}">${stateName(graph, e.status)}</em> · ${escape(relationName(graph, e))}${outside}</small>
      ${dir} ${escape(other.display)}<code>${detail}</code></button>`;
  }, t("More connections"));
}

function panTo(next) {
  pan = next;
  const field = $("viewport").style;
  field.setProperty("--drift-x", Math.tanh(pan.x / 1100) * 8 + "%");
  field.setProperty("--drift-y", Math.tanh(pan.y / 840) * 9 + "%");
  $("paper").style.transform = $("viewport").classList.contains("movable")
    ? `translate(${pan.x}px, ${pan.y}px)` : "";
}
function fit(amount = 0, entire = false) {
  const paper = $("paper"), viewport = $("viewport"), svg = paper.querySelector("svg");
  if (!svg || tableMode) return;
  const size = svg.viewBox.baseVal;
  const orbitFit = !amount && (space.bundle || space.rotation[0] !== 1);
  const whole = (entire || orbitFit) && viewport.classList.contains("movable") ? positionsFor(selection) : null;
  const bounds = whole && sceneBounds(whole);
  const width = !whole ? size.width : size.width * (entire ? bounds.width
    : whole.width + 2 * Math.max(-bounds.left, bounds.right - whole.width)) / whole.width;
  const height = !whole ? size.height : size.height * (entire ? bounds.height
    : whole.height + 2 * Math.max(-bounds.top, bounds.bottom - whole.height)) / whole.height;
  // The incoming SVG can briefly add two scrollbars at its intrinsic size.
  // Measure the fixed frame so a repaint cannot shrink a fitted drawing.
  const scale = Math.min((viewport.offsetWidth - 16) / width, (viewport.offsetHeight - 16) / height);
  zoom = entire ? Math.min(scale, 1.28) : amount === 0 ? null
    : Math.max(.05, Math.min(isNetwork(selection.layout) ? 10 : 3, amount));
  const narrowPage = compact.matches && !isNetwork(selection.layout) && size.width <= 550;
  const minimum = narrowPage ? Math.min(1, (viewport.clientWidth - 18) / size.width)
    : isNetwork(selection.layout) ? .05 : size.width <= 520 && viewport.clientWidth < 520 ? .64 : .76;
  paper.style.width = `${size.width * (zoom || Math.min(1.28, Math.max(minimum, scale)))}px`;
  if (entire && whole) {
    const k = viewport.querySelector(".sky").getScreenCTM().a;
    panTo({ x: k * (whole.width - bounds.left - bounds.right) / 2,
      y: k * (whole.height - bounds.top - bounds.bottom) / 2 });
  } else if (!amount) panTo({ x: 0, y: 0 });
  $("fit").textContent = zoom ? Math.round(zoom * 100) + "%" : labels.fit;
  $("fit").setAttribute("aria-label", entire ? t("Return to reading size") : labels.fit);
  $("fit").dataset.entire = String(entire);
}

function activityStrip() {
  const bar = $("activityLine");
  bar.hidden = !space.bundle || tableMode;
  bar.replaceChildren();
  if (bar.hidden) return;
  const { hub, group, events, byTime } = space.bundle;
  const head = document.createElement("div");
  head.innerHTML = `<button data-jump="${hub.number}" style="color:${groupColor(paint, group)}">${escape(hub.display)}</button>`;
  const origin = document.createElement("span");
  origin.textContent = hub.detail || t(events.length === 1 ? "{0} activity" : "{0} activities", events.length);
  const order = document.createElement("small");
  const first = events[0].at;
  const zone = at => at.match(/(Z|[+-]\d\d:\d\d)$/)?.[1];
  const sharedDate = byTime && events.every(n => n.at.slice(0,10) === first.slice(0,10) && zone(n.at) === zone(first));
  const activityTime = at => sharedDate ? at.slice(11).replace(/(Z|[+-]\d\d:\d\d)$/,"") : at.replace("T", " ");
  order.textContent = byTime ? t("Time order") : t("Input order");
  if (sharedDate) order.textContent += " · " + first.slice(0,10) + " UTC" + (zone(first) === "Z" ? "" : zone(first));
  head.append(origin, order);
  const row = document.createElement("div");
  row.setAttribute("role", "group");
  row.setAttribute("aria-label", order.textContent);
  row.innerHTML = events.map(n => `<button data-jump="${n.number}">${escape(n.display)}`
    + (n.at ? `<time datetime="${escape(n.at)}">${escape(activityTime(n.at))}</time>` : "") + "</button>").join("");
  bar.append(head, row);
}
function shortcuts() {
  const list = $("shortcuts");
  activityStrip();
  const leaders = !space.bundle && !tableMode && selection.nodes.length && isNetwork(selection.layout)
    ? networkLeaders(positionsFor(selection), selection) : new Map();
  list.hidden = !leaders.size;
  $("stage").classList.toggle("with-shortcuts", !!leaders.size);
  list.innerHTML = [...leaders].map(([p, rank]) => {
    const color = groupColor(paint, p.group);
    const surface = paint.point === "light"
      ? `color:${landmarkInk(paint,color)};background:radial-gradient(closest-side,#ffffffdb,transparent 90%),radial-gradient(closest-side,${color} 80%,transparent)`
      : `background:${color}`;
    return `<button data-jump="${p.node.number}"><b style="${surface}">${"ABC"[rank - 1]}</b>`
      + `<span>${escape(p.node.display)}<small>${leaderInfo(graph, p, selection.layout)}</small></span></button>`;
  }).join("");
}

function paperFocus() {
  const active = document.activeElement;
  if (!$("paper").contains(active) || !active.matches("[data-node],[data-jump],[data-edge]")) return null;
  // Values in the drawing are generated numeric indices, not source text.
  const selector = ["node", "jump", "edge", "axis"].filter(key => active.dataset[key])
    .map(key => `[data-${key}="${active.dataset[key]}"]`).join("");
  const occurrence = [...$("paper").querySelectorAll(selector)].indexOf(active);
  return () => $("paper").querySelectorAll(selector)[occurrence]?.focus({ preventScroll: true });
}

function refresh(keepView = false) {
  const restoreFocus = keepView && paperFocus();
  gestures.cancel();
  motion.settle();
  if (!keepView) base = project(graph, options);
  paint = paletteFor(resolveTheme(settings.theme, isNetwork(base.layout), prefersDark.matches));
  const root = document.documentElement;
  root.dataset.theme = paint.name;
  root.dataset.finish = paint.point ? paint.name : "";
  for (const [key, value] of readerColors(paint)) root.style.setProperty(key, value);
  selection = present(base, paint.name, settings.tuning, omitted, pins);
  if (selection.layout === "constellation") selection.space = space;
  selection.scaleType = compact.matches ? 2 : 1;
  const x = $("viewport").scrollLeft, y = $("viewport").scrollTop;
  const savedPan = pan;
  $("tip").hidden = true;
  $("feedback").textContent = "";
  $("trust").value = options.verified ? "solid" : "all";
  $("relation").value = options.relation || "";
  $("direction").value = options.direction;
  $("depth").value = options.depth;
  $("hideSelf").checked = options.hide_self;
  const filters = [options.relation, options.verified, options.hide_self].filter(Boolean).length;
  $("filterToggle").textContent = labels.filterToggle + (filters ? ` (${filters})` : "");
  const name = layoutName(graph, selection.layout);
  $("mode").textContent = name;
  $("layout").options[0].textContent = layoutName(graph, "auto") + (options.layout === "auto" ? ` · ${name}` : "");
  $("layout").value = options.layout;
  if (!keepView && isMap) {
    for (const option of $("layout").options) {
      // Most views share the same eligibility rules. Test dates, directed
      // links and path length against the actual destination scope.
      if (option.value === "radial") option.disabled = !!(options.to || options.shared);
      else if (["timeline", "matrix"].includes(option.value) || options.to) {
        const next = option.value === base.layout ? base : switchProjection(graph, options, option.value);
        option.disabled = !!next.error || !next.nodes.length;
      } else option.disabled = false;
    }
  }
  $("back").disabled = !historyStack.length;
  $("whole").hidden = fixed || !(options.focus || selection.focus || options.relation || options.verified);
  $("more").hidden = !(selection.clipped && selection.limit < selection.maximum);
  if (!$("more").hidden) {
    const next = Math.min(selection.maximum, graph.nodes.length, Math.max(selection.limit * 2, 40));
    $("more").textContent = t("Show up to {0}", next);
    $("more").onclick = () => change({ limit: next });
  }
  $("map").setAttribute("aria-pressed", !tableMode);
  $("list").setAttribute("aria-pressed", tableMode);
  $("counts").textContent = counts(graph, selection);
  $("summary").textContent = sourceSummary(graph, selection);
  $("hint").textContent = (tableMode || !selection.nodes.length ? "" : zoomHint + " ") + labels.hint;
  const empty = !selection.nodes.length;
  $("compare").hidden = $("layout").hidden || empty;
  if (empty || !keepView) showComparison(false);
  shortcuts();
  syncDownloads();
  $("paper").classList.toggle("reading", tableMode);
  const movable = selection.layout === "constellation" && !tableMode && !empty;
  $("viewport").classList.toggle("movable", movable);
  $("viewport").style.setProperty("--distance", movable && paint.name === "night" && selection.edges.length
    ? settings.tuning.atmosphere / 100 : 0);
  $("spaceTools").hidden = !movable;
  $("restorePoints").hidden = !(space.offsets.size || pins.size);
  showOrientation(space);
  panTo(pan);
  $("viewport").classList.toggle("network", isNetwork(selection.layout) && !tableMode && !empty);
  $("paper").style.width = "";
  if (!keepView) $("viewport").scrollTo(0, 0);
  document.querySelector(".zoom").hidden = tableMode || empty;
  if (empty) {
    $("paper").textContent = selection.error || (selection.omitted?.size
      ? t("All groups hidden. Choose Show all under Groups.")
      : t("No matches. Change a filter."));
  } else if (tableMode) {
    $("paper").innerHTML = table();
  } else {
    $("paper").innerHTML = draw(graph, selection, false);
    const image = $("paper").querySelector("svg");
    image.setAttribute("role", "group");
    image.setAttribute("aria-labelledby", "diagram-title counts");
    image.setAttribute("aria-describedby", selection.matrix ? "caption key" : "caption");
    // Several drawings paint the path and label in separate layers. Leave
    // both clickable but expose one keyboard stop for their evidence bundle.
    const stops = new Set();
    for (const g of image.querySelectorAll("[data-node], [data-jump], [data-edge]")) {
      // Highlight the outer boundary once. Interior glyphs, dividers and
      // the plotted values retain their own ink. Repeated plates still light up.
      if (g.matches("[data-node]:not(.star)")) {
        const outline = g.querySelector(":scope > .start-outline")
          || g.querySelector(":scope > :is(rect,polygon,path,circle,ellipse)");
        outline?.classList.add("pick-outline");
      }
      const key = g.dataset.edge;
      const stop = key ? "edge:" + key : isRecords ? "node:" + (g.dataset.node || g.dataset.jump) : null;
      if (stops.has(stop) || (key && isNetwork(selection.layout) && selection.edges.length > 60)) {
        g.setAttribute("aria-hidden", "true");
        continue;
      }
      if (stop) stops.add(stop);
      g.setAttribute("tabindex", "0");
      g.setAttribute("role", "button");
      const item = key ? null : lookup(g.dataset.node || g.dataset.jump);
      const axis = g.dataset.axis && (g.dataset.axis === "row" ? t("From row") : t("To column"));
      const title = key ? edgeName(g) : [axis, item.display, item.gitBranch, isRecords && item.detail].filter(Boolean).join(" · ");
      g.setAttribute("aria-label", title);
      if (g.matches(".star")) {
        const native = g.querySelector(":scope > title");
        if (native) {
          g.setAttribute("aria-description", native.textContent);
          native.remove();
        }
      }
    }
    fit(keepView ? zoom || 0 : 0, keepView && $("fit").dataset.entire === "true");
  }
  if (keepView) {
    restoreFocus?.();
    $("viewport").scrollTo(x, y);
    if (movable && $("fit").dataset.entire !== "true") panTo(savedPan);
  }
  const key = $("key");
  if (tableMode) {
    key.textContent = selection.edges.length ? t("Select a relation to inspect its source.") : "";
  } else if (!selection.matrix) {
    const legend = selection.layout === "uml" ? [] : [...new Set(selection.edges.map(e => e.status))];
    key.innerHTML = legend.map(state => {
      const sample = `<svg width="36" height="6" aria-hidden="true"><path d="M0 3h36" stroke="${paint.colors[state]}" stroke-width="2" stroke-dasharray="${paint.patterns[state] || "none"}"/></svg>`;
      return `<span>${sample}${state === "confirmed" ? "✓ " : ""}${stateName(graph, state)}</span>`;
    }).join("");
    const guidance = readingGuide(graph, selection);
    if (guidance) key.append(guidance);
  }
  if (graph.view === "erd") {
    const bounds = document.createElement("span");
    bounds.textContent = t("Children per parent → parents per child");
    if (selection.edges.some(e => e.fk.children === "?")) bounds.append(t(" · ? count unverified"));
    key.append(bounds);
  }
  if ((!isNetwork(selection.layout) || selected !== null) && !selection.nodes.some(n => n.id === selected)) {
    selected = selection.highlight || selection.initial || selection.nodes[0]?.id;
    inspecting = false;
    pickedIds = [];
  }
  inspect(selected, false, pickedIds);
  studio.render(selection, settings.theme, paint);
  motion.sync();
}

function edgeName(g) {
  const indices = g.dataset.edge.split(",");
  const e = graph.edges[Number(indices[0])];
  const verbs = [...new Set(indices.map(i => relationName(graph, graph.edges[i])))].join(", ");
  const detail = isRecords && e.detail ? " · " + e.detail : "";
  return `${graph.byId.get(e.from).display} ${arrow(e)} ${graph.byId.get(e.to).display} · ${verbs} ×${indices.length} · ${stateName(graph, e.status)}${detail}`;
}

// Updates replace these objects, so history can retain the previous settings,
// mask and pins without copying a graph, scene or DOM snapshot.
function remember(gesture) {
  if (!gesture || previewKey !== gesture) {
    historyStack.push({ options, selected, sourceId, tableMode, zoom, settings, omitted, pins, space, pan, pickedIds, inspecting,
      entire: $("fit").dataset.entire === "true", x: viewport.scrollLeft, y: viewport.scrollTop });
    if (historyStack.length > 100) historyStack.shift();
  }
  previewKey = gesture;
}
function retune(delta, gesture) {
  if (!delta) { previewKey = null; return; }
  const from = delta.tuning && delta.tuning.atmosphere === settings.tuning.atmosphere ? motion.snapshot() : null;
  remember(gesture);
  if (delta.tuning && delta.tuning.resolution !== settings.tuning.resolution) {
    omitted = [];
    if (space.bundle) { space = frontView(); pins = new Map(); }
  }
  if (space.bundle && delta.tuning) {
    const spread = delta.tuning.axis === "free" ? delta.tuning.unfold / 100 : 0;
    space = { ...space, bundle: { ...space.bundle, spread } };
  }
  settings = { ...settings, ...delta };
  refresh(true);
  if (from) motion.move(from);
}
function place({ space: next = space, pins: fixedPoints = pins }, bounce = false) {
  const from = bounce && motion.snapshot();
  remember();
  space = next;
  pins = fixedPoints;
  $("fit").dataset.entire = "false";
  const offset = pan;
  refresh(true);
  panTo(offset);
  if (bounce) motion.move(from, false, true);
}
const motion = installMotion($("viewport"), graph, () => selection);
const studio = installStudio({ $, t, setOptions, save, update: retune, replay: motion.demo,
  setHidden(next) {
    remember();
    if (space.bundle) { space = frontView(); pins = new Map(); }
    omitted = next;
    refresh(true);
  },
  openMap() { switchLayout("constellation"); },
  clearPins() { place({ pins: new Map() }, true); }
});
function change(delta, id = "layout" in delta ? undefined : selected, showTable = tableMode) {
  remember();
  if (delta.to || delta.shared || delta.focus === null) sourceId = null;
  tableMode = showTable;
  if (Object.keys(delta).length) {
    delta = { preferred: undefined, ...delta };
    omitted = [];
    pins = new Map();
    space = frontView();
    pan = { x: 0, y: 0 };
    // Preserve an inspected object across a format switch. A new scope,
    // an edge and the default row must not silently become the export focus.
    inspecting = inspecting && "layout" in delta && (!("focus" in delta) || delta.focus === id)
      && !delta.to && !delta.shared && id === selected && !pickedIds.length;
    pickedIds = [];
  }
  if ("focus" in delta) delta = { to: null, shared: null, ...delta };
  options = { ...options, ...delta };
  if (options.limit > 40 && !isNetwork(options.layout)
      && (options.layout !== "auto" || options.to || options.shared || "focus" in delta
        || "relation" in delta || "verified" in delta)) options.limit = null;
  selected = id;
  refresh();
}
function expand(active) {
  document.body.classList.toggle("expanded", active);
  $("expand").setAttribute("aria-pressed", String(active));
  const label = active ? t("Exit large view") : t("Large view");
  $("expand").title = label;
  $("expand").setAttribute("aria-label", label);
}
$("expand").onclick = () => { motion.settle(); expand(!document.body.classList.contains("expanded")); };
prefersDark.addEventListener("change", () => { if (settings.theme === "system") refresh(true); });
compact.addEventListener("change", () => refresh(true));
function reset() {
  historyStack.length = 0;
  evidenceMarkup = relatedKey = undefined;
  settings = initialSettings;
  pins = new Map();
  space = frontView();
  pan = { x: 0, y: 0 };
  $("pullMode").value = "pull";
  gestures.stop();
  omitted = [];
  pickedIds = [];
  inspecting = false;
  previewKey = null;
  options = { ...payload.options };
  selected = options.focus || undefined;
  tableMode = false;
  sourceId = null;
  expand(false);
  if (!preparing) $("downloadStatus").textContent = "";
  $("exportPaint").value = "screen";
  $("downloads").hidden = true;
  $("exportToggle").setAttribute("aria-expanded", "false");
  $("filterToggle").setAttribute("aria-expanded", "false");
  clearSearch();
  refresh();
  studio.show(selection.layout === "constellation" && (!location.hash || location.hash === "#adjust") ? "adjust" : "evidence");
  $("rail").scrollTop = 0;
}
function jump(node) {
  if (!selection.nodes.some(n => n.id === node.id)) {
    change({ focus: node.id, layout: options.layout === "timeline" && !node.at ? "auto" : options.layout }, node.id);
  }
  inspect(node.id, true);
  revealOnCanvas(node);
  clearSearch();
}
function jumpToEvidence(edge) {
  if (!selection.edges.some(e => e.index === edge.index)) {
    change({ focus: edge.from, depth: 1, direction: "both", layout: "auto", limit: null, preferred: edge.index,
      hide_self: options.hide_self && edge.from !== edge.to,
      verified: options.verified && solid(edge), relation: edge.label }, edge.from);
  }
  inspect(edge.from, true, [edge.index]);
  clearSearch();
}
function clearSearch() {
  if ($("results").contains(document.activeElement)) $("search").focus();
  $("results").hidden = true;
  $("search").value = "";
}
function searchResult(item) {
  if (item.index === undefined) {
    return `<button class="result" data-jump="${item.number}"><span>#${item.number}</span>`
      + `<span>${escape(item.display)}<small>${escape([item.gitBranch, item.source].filter(Boolean).join(" · "))}</small></span></button>`;
  }
  const ends = `${graph.byId.get(item.from).display} ${arrow(item)} ${graph.byId.get(item.to).display}`;
  const detail = [relationName(graph, item), stateName(graph, item.status), item.detail, item.source]
    .filter(Boolean).join(" · ");
  return `<button class="result" data-record="${item.index}"><span>${item.index + 1}.</span>`
    + `<span>${escape(ends)}<small>${escape(detail)}</small></span></button>`;
}
function search() {
  const query = $("search").value.toLowerCase().trim();
  const contains = v => v && v.toLowerCase().includes(query);
  const found = graph.nodes.filter(n => [n.label, n.id, n.source, n.at, n.detail, n.prompt, ...(n.fields || []).map(f => f.name)]
    .some(contains));
  if (query) {
    for (const e of graph.edges) {
      if ([e.label, relationName(graph, e), e.source, e.detail].some(contains)) found.push(e);
    }
  }
  const list = $("results");
  while (list.childElementCount > 1) list.lastElementChild.remove();
  list.hidden = false;
  resultPages(list, found, searchResult, t("More results"), $("matches"));
  list.scrollTop = 0;
}

$("search").onfocus = () => {
  if ($("results").hidden) search();
};
$("search").oninput = () => {
  if ($("search").value.trim()) search();
  else $("results").hidden = true;
};
$("results").onkeydown = event => {
  if (event.isComposing || !["ArrowDown", "ArrowUp"].includes(event.key)) return;
  event.preventDefault();
  const current = event.target;
  if (event.key === "ArrowUp" && !current.previousElementSibling?.matches("button")) {
    $("search").focus();
  } else {
    const next = event.key === "ArrowUp" ? current.previousElementSibling : current.nextElementSibling;
    if (next && !next.hidden) next.focus();
  }
};
$("search").onkeydown = event => {
  if (event.isComposing) return;
  if (event.key === "ArrowDown" && $("results").hidden) search();
  const first = $("results").querySelector(".result");
  if (event.key === "ArrowDown") { event.preventDefault(); first?.focus(); }
  if (event.key === "Enter" && !$("results").hidden) first?.click();
};
document.addEventListener("keydown", event => {
  if (event.isComposing) return;
  if (event.key === "Escape") {
    if (!$("practice").hidden) { closePractice(); return; }
    if (!$("results").hidden) {
      // The native search field otherwise fires another input event on Escape.
      event.preventDefault();
      clearSearch();
      return;
    }
    if (!$("comparison").hidden) { showComparison(false); $("compare").focus(); return; }
    if (!$("downloads").hidden) { $("exportToggle").click(); return; }
    if (gestures.cancel()) { showOrientation(space); return; }
    if (inspecting && !tableMode && isNetwork(selection.layout)) { clearFocus(); return; }
    if (document.body.classList.contains("expanded")) { expand(false); return; }
    if (!tableMode && isNetwork(selection.layout)) { clearFocus(); return; }
    sourceId = null;
    inspecting = false;
    inspect(selected);
  }
  const g = event.target.closest("#paper svg [role=button]");
  if (g && ["Enter", " "].includes(event.key)) {
    event.preventDefault();
    g.dispatchEvent(new MouseEvent("click", { bubbles: true }));
  }
});
document.addEventListener("click", event => {
  const target = event.target;
  if (!target.closest(".find")) $("results").hidden = true;
  const button = target.closest("[data-jump]");
  const record = target.closest("[data-record]");
  const node = target.closest("[data-node]");
  const edge = target.closest("[data-edge]");
  const toggles = id => isNetwork(selection.layout) && !tableMode && inspecting && selected === id && !pickedIds.length;
  if (button) {
    const n = lookup(button.dataset.jump);
    if (button.closest("#shortcuts,#activityLine") && toggles(n.id)) clearFocus();
    else jump(n);
  }
  if (record) jumpToEvidence(graph.edges[Number(record.dataset.record)]);
  if (node) {
    const id = lookup(node.dataset.node).id;
    if (toggles(id)) clearFocus();
    else inspect(id, true);
  }
  if (edge) {
    const picked = edge.dataset.edge.split(",").map(Number);
    inspect(graph.edges[picked[0]].from, true, picked);
  }
});
document.addEventListener("focusin", event => {
  if (!event.target.closest(".find")) $("results").hidden = true;
});

// Follow a value directly to both headers without changing the
// selected evidence, viewport or keyboard focus.
function traceCell(cell) {
  if (!selection.matrix && selection.layout !== "heatmap") return;
  const record = cell?.dataset.node && lookup(cell.dataset.node);
  for (const head of $("paper").querySelectorAll("[data-axis]")) {
    const row = head.dataset.axis === "row";
    const match = record ? (row ? record.data.group : record.label) === head.dataset.value
      : Boolean(cell && (row ? cell.dataset.from : cell.dataset.to) === head.dataset.node);
    head.classList.toggle("traced", match);
  }
}
const matrixCell = "[data-from][data-to],.heat-cells [data-node]";
const focusedCell = () => document.activeElement?.closest(matrixCell);
$("paper").addEventListener("pointerover", event => traceCell(event.target.closest(matrixCell) ?? focusedCell()));
$("paper").addEventListener("pointerleave", () => traceCell(focusedCell()));
$("paper").addEventListener("focusin", event => traceCell(event.target.closest(matrixCell)));
$("paper").addEventListener("focusout", () => traceCell(null));

$("reset").onclick = reset;
$("back").onclick = () => {
  if (!historyStack.length) return;
  restoreView(historyStack.pop());
};
function restoreView(state) {
  gestures.stop();
  ({ options, selected, tableMode, sourceId, settings, omitted, pins, space, pan, pickedIds, inspecting } = state);
  const priorPan = pan;
  previewKey = null;
  refresh();
  if (state.zoom) fit(state.zoom, state.entire);
  panTo(priorPan);
  $("viewport").scrollTo(state.x, state.y);
}
$("whole").onclick = () => {
  change({ focus: null, relation: null, verified: false, limit: null, direction: "both", depth: 1,
    layout: options.layout === "clusters" ? "clusters" : "auto" }, selected, false);
};
$("backToGraph").onclick = () => {
  $("viewport").focus({ preventScroll: true });
  $("stage").scrollIntoView({ block: "start" });
};
// Compare only on request. Rotating, dragging and changing a theme never
// project six other maps. A spread-out or masked graph stays put while reading.
function inspectedObject() {
  return inspecting && !pickedIds.length ? selected : undefined;
}
function showComparison(open) {
  $("compare").setAttribute("aria-expanded", String(open));
  $("comparison").hidden = !open;
  if (!open) return;
  const report = reviewViews(graph, selection, inspectedObject());
  const notices = [report.check];
  if (isRecords && report.choices.length) notices.push(t("All views use the same {0} rows.", selection.nodes.length));
  if (selection.omitted?.size) notices.push(t("Changing views restores hidden groups. Back restores your selection."));
  if (pins.size || space.tilted || space.offsets.size) notices.push(t("Back restores the positions and angle."));
  $("compareNote").textContent = notices.filter(Boolean).join(" ");
  $("viewOptions").classList.toggle("same-rows", isRecords);
  $("viewOptions").innerHTML = report.choices.map(item => {
    const { objects, links } = item.changes;
    const changes = [];
    if (objects.added && objects.removed) changes.push(t("Objects +{0} / −{1}", objects.added, objects.removed));
    else if (objects.added) changes.push(t("Objects added: {0}", objects.added));
    else if (objects.removed) changes.push(t("Objects omitted: {0}", objects.removed));
    if (links.added && links.removed) changes.push(t("Links +{0} / −{1}", links.added, links.removed));
    else if (links.added) changes.push(t("Links added: {0}", links.added));
    else if (links.removed) changes.push(t("Links omitted: {0}", links.removed));
    const note = [item.check, item.context, item.limit && t("Limit changes to {0}.", item.limit)].filter(Boolean).join(" · ");
    const scope = changes.length ? item.scope : isRecords ? "" : t("Same objects and links");
    return `<button data-view="${escape(item.layout)}"><strong>${escape(item.name)}</strong>`
      + `<span>${escape(item.question)}<small>${escape(note)}</small></span>`
      + `<span class="view-scope">${escape(scope)}<small>${escape(changes.join(" · "))}</small></span></button>`;
  }).join("");
  $("viewLimits").innerHTML = report.unavailable.map(item =>
    `<p><b>${escape(item.name)}</b> · ${escape(item.reason)}</p>`).join("");
}
$("compare").onclick = () => showComparison($("comparison").hidden);
function switchLayout(layout) {
  const plan = switchProjection(graph, options, layout, inspectedObject());
  const delta = { layout, limit: plan.options.limit, preferred: plan.options.preferred };
  if (plan.options.focus !== options.focus) delta.focus = plan.options.focus;
  showComparison(false);
  // A fallback row describes the last layout. Only carry an actual object
  // inspection or an explicit clear. Otherwise use the destination's center.
  change(delta, selected === null ? null : inspectedObject(), false);
}
$("viewOptions").onclick = event => {
  const button = event.target.closest("[data-view]");
  if (!button) return;
  switchLayout(button.dataset.view);
  $("compare").focus();
};
$("layout").onchange = () => switchLayout($("layout").value);
$("hideSelf").onchange = () => change({ hide_self: $("hideSelf").checked });
$("center").onclick = () => change({ focus: selected, layout: isMap ? "radial" : options.layout }, selected, false);
$("direction").onchange = () => change({ direction: $("direction").value, focus: selected });
$("depth").onchange = () => change({ depth: Number($("depth").value), focus: selected });
$("trust").onchange = () => change({ verified: $("trust").value === "solid" });
$("relation").onchange = () => change({ relation: $("relation").value || null });
$("route").onclick = () => {
  if (sourceId && sourceId !== selected) {
    const from = sourceId;
    change({ focus: from, to: selected, layout: "auto" }, from, false);
  } else {
    sourceId = sourceId ? null : selected;
    inspect(selected);
  }
};
$("shared").onclick = () => {
  const from = sourceId;
  change({ focus: from, shared: selected, layout: "auto" }, from, false);
};
$("map").onclick = () => { if (tableMode) change({}, selected, false); };
$("list").onclick = () => { if (!tableMode) change({}, selected, true); };
$("fit").onclick = () => { motion.settle(); fit(0, $("fit").dataset.entire !== "true"); };
function adjust(ratio, event) {
  const svg = $("paper").querySelector("svg");
  if (!svg) return;
  const frame = $("viewport"), area = frame.getBoundingClientRect(), box = svg.getBoundingClientRect();
  const cx = event?.clientX ?? (area.left + area.width / 2);
  const cy = event?.clientY ?? (area.top + area.height / 2);
  const x = (cx - box.left) / box.width, y = (cy - box.top) / box.height;
  fit(box.width / svg.viewBox.baseVal.width * ratio);
  const next = svg.getBoundingClientRect();
  const dx = next.left + x * next.width - cx, dy = next.top + y * next.height - cy;
  if (frame.classList.contains("movable")) panTo({ x: pan.x - dx, y: pan.y - dy });
  else frame.scrollBy(dx, dy);
}
$("bigger").onclick = () => { motion.settle(); adjust(1.25); };
$("smaller").onclick = () => { motion.settle(); adjust(.8); };
new ResizeObserver(() => {
  if (zoom) return;
  // Showing or hiding the activity strip resizes the stage after restoreView.
  // Remeasure the available field without resetting the restored translation.
  const offset = pan;
  fit();
  panTo(offset);
}).observe($("viewport"));

function revealOnCanvas(node) {
  const item = $("paper").querySelector(`[data-node="${node.number}"]`);
  if (!item) return;
  const viewport = $("viewport"), frame = viewport.getBoundingClientRect();
  const box = (item.querySelector("[data-position]") || item).getBoundingClientRect();
  const dx = box.left + box.width / 2 - frame.left - frame.width / 2;
  const dy = box.top + box.height / 2 - frame.top - frame.height / 2;
  if (viewport.classList.contains("movable")) panTo({ x: pan.x - dx, y: pan.y - dy });
  else viewport.scrollBy(dx, dy);
}

const viewport = $("viewport");
const gestures = installGestures({ viewport, graph, current: () => selection, motion, commit: place,
  panTo, getPan: () => pan, clearFocus });
function readSideways(id) {
  if (tableMode || space.bundle) return;
  const bundle = sessionBundle(selection, id, graph.edges);
  if (!bundle) return;
  const scene = positionsFor(selection);
  bundle.rank = networkLeaders(scene, selection).get(scene.byId.get(bundle.hub.id));
  bundle.spread = 1;
  remember();
  gestures.stop();
  space = { ...turn(frontView(), 0, 0, 90), bundle, resume: historyStack.at(-1) };
  omitted = selection.rows.filter(r => r.group !== bundle.group).map(r => r.group);
  const tuning = settings.tuning;
  settings = { ...settings, tuning: { ...tuning, axis: "free", unfold: 100,
    labels: Math.min(60, Math.max(tuning.labels, bundle.events.length + 1)) } };
  selected = bundle.hub.id;
  pins = new Map();
  pan = { x: 0, y: 0 };
  pickedIds = [];
  zoom = sourceId = null;
  inspecting = false;
  $("fit").dataset.entire = "false";
  refresh(true);
  studio.show("adjust");
}
$("sideView").onclick = () => {
  if (!space.bundle) { readSideways(selected); return; }
  const initial = space.resume;
  const index = historyStack.indexOf(initial);
  if (index !== -1) historyStack.length = index;
  else historyStack.length = 0;
  restoreView(initial);
  studio.show(inspecting ? "evidence" : "adjust");
};
$("quarter").onclick = event => {
  gestures.stop();
  place({ space: turn(space, 0, 0, event.shiftKey ? -90 : 90) });
  fit(0, !!(space.offsets.size || pins.size));
};
$("front").onclick = () => {
  gestures.stop();
  place({ space: { ...space, rotation: frontView().rotation, tilted: false } });
  fit(0, !!(space.offsets.size || pins.size));
};
$("restorePoints").onclick = () => {
  place({ space: { ...space, offsets: new Map() }, pins: new Map() }, true);
  panTo({ x: 0, y: 0 });
  fit();
};
$("exportToggle").addEventListener("click", motion.settle);
$("downloads").addEventListener("pointerdown", motion.settle);
$("downloads").addEventListener("click", motion.settle, true);
let drag;
viewport.addEventListener("pointerdown", event => {
  if (!event.isPrimary || event.button !== 0 || tableMode || viewport.classList.contains("movable") || event.pointerType === "touch"
      || event.target.closest("[data-node], [data-edge], [data-jump]")) return;
  drag = { id: event.pointerId, x: event.clientX + viewport.scrollLeft, y: event.clientY + viewport.scrollTop,
    startX: event.clientX, startY: event.clientY };
  viewport.setPointerCapture(drag.id);
  viewport.classList.add("dragging");
  event.preventDefault();
});
viewport.addEventListener("pointermove", event => {
  if (drag?.id === event.pointerId) viewport.scrollTo(drag.x - event.clientX, drag.y - event.clientY);
});
viewport.addEventListener("pointerup", event => {
  if (drag?.id === event.pointerId && Math.hypot(event.clientX - drag.startX, event.clientY - drag.startY) < 4) clearFocus();
});
viewport.addEventListener("lostpointercapture", () => {
  drag = null;
  viewport.classList.remove("dragging");
});
const zoomHint = installNavigation({
  viewport, adjust, t,
  panBy(dx, dy) {
    if (!viewport.classList.contains("movable")) return false;
    panTo({ x: pan.x - dx, y: pan.y - dy });
    return true;
  },
  enabled: () => !tableMode && selection.nodes.length > 0
});
function showTip(event) {
  const g = event.target.closest(".star");
  const tip = $("tip");
  tip.hidden = !g || drag || viewport.classList.contains("settling") || !isNetwork(selection.layout);
  if (tip.hidden) return;
  const node = lookup(g.dataset.node), point = positionsFor(selection).byId.get(node.id);
  const area = $("stage").getBoundingClientRect(), box = g.querySelector(".node-dot").getBoundingClientRect();
  const label = g.querySelector(".map-label")?.getBoundingClientRect();
  const title = node.display.startsWith(`#${node.number} `) ? node.display : `#${node.number}  ${node.display}`;
  const group = point.group && selection.layout !== "constellation" ? `G${point.group}` : "";
  tip.textContent = [title, node.gitBranch, group, ...neighborhoodCounts(t, point.degree, point.links)]
    .filter(Boolean).join(" · ");
  const w = tip.offsetWidth, h = tip.offsetHeight;
  const bounds = viewport.getBoundingClientRect();
  const occupied = [label, viewport.querySelector(`[data-caption-for="${node.number}"]`)?.getBoundingClientRect()]
    .filter(Boolean);
  const cx = box.left + box.width / 2, cy = box.top + box.height / 2;
  const places = [[box.right + 13, cy - h / 2], [box.left - 13 - w, cy - h / 2],
    [cx - w / 2, box.top - h - 13], [cx - w / 2, box.bottom + 13]];
  const [x,y] = places.find(([x,y]) => x >= bounds.left+6 && x+w < bounds.right-6 && y >= bounds.top+4
    && y+h < bounds.bottom-4 && occupied.every(r => x+w < r.left || x > r.right || y+h < r.top || y > r.bottom))
    || places[cy - bounds.top > h + 18 ? 2 : 3];
  tip.style.left = Math.max(6, Math.min(area.width - w - 6, x - area.left)) + "px";
  tip.style.top = Math.max(4, Math.min(area.height - h - 4, y - area.top)) + "px";
}
for (const name of ["pointerover", "focusin"]) viewport.addEventListener(name, showTip);
viewport.addEventListener("pointerout", event => {
  if (event.target.closest(".star") && !event.target.closest(".star").contains(event.relatedTarget)) $("tip").hidden = true;
});
for (const name of ["pointerleave", "focusout", "scroll", "pointerdown"]) {
  viewport.addEventListener(name, () => { $("tip").hidden = true; });
}

function save(blob, file) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = file;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
function exportView() {
  const choice = $("exportPaint").value;
  const network = isNetwork(selection.layout);
  // A manually inspected object can differ from the root of the search.
  // An edge inspection does not select its source as a new root.
  const active = inspecting && !pickedIds.length ? selected : selection.initial;
  return { ...selection, theme: choice === "screen" ? selection.theme : choice,
    initial: network ? (selected === null ? undefined : selection.initial) : active,
    highlight: network ? selected : undefined };
}
function svgBlob(svg) {
  return new Blob([svg], { type: "image/svg+xml;charset=utf-8" });
}

async function rasterizeFigure(svg) {
  const url = URL.createObjectURL(svgBlob(svg));
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const width = img.naturalWidth * 2, height = img.naturalHeight * 2;
    if (Math.max(width, height) > 16000 || width * height > 32000000) return null;
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    canvas.getContext("2d").drawImage(img, 0, 0, width, height);
    const blob = await new Promise(resolve => canvas.toBlob(resolve, "image/png"));
    if (!blob) throw new Error("PNG");
    return blob;
  } finally {
    URL.revokeObjectURL(url);
  }
}

let preparing = false;
$("dismissDownload").onclick = () => {
  $("downloadStatus").textContent = "";
  $(document.body.classList.contains("expanded") ? "viewport" : "exportToggle").focus();
};
function syncDownloads() {
  for (const button of $("downloads").querySelectorAll("button")) {
    button.disabled = !selection.nodes.length || preparing;
  }
}

async function downloadFigure(id) {
  const status = $("downloadStatus");
  status.textContent = "";
  if (isRecords && id === "markdown") {
    save(new Blob([JSON.stringify(payload.graph, null, 2)], { type: "application/json" }), "graph.json");
    return;
  }
  const view = exportView();
  const textFile = { figureMd: "figure.md", markdown: "mermaid.md", wiki: "wiki.txt" }[id];
  if (textFile) {
    save(new Blob([companionFiles(graph, view)[textFile]], { type: "text/plain;charset=utf-8" }), textFile);
    if (id === "figureMd") status.textContent = t("Save the SVG from this view beside figure.md as figure.svg.");
    return;
  }
  const svg = draw(graph, view);
  if (id === "svg") {
    save(svgBlob(svg), "figure.svg");
    return;
  }

  // Freeze image and text before yielding. Even the active matrix cell can
  // change while the canvas is decoding the SVG.
  const companions = id === "bundle" && companionFiles(graph, view);
  preparing = true;
  syncDownloads();
  status.textContent = t("Preparing the figure…");
  try {
    let png, failure = t("Narrow the selection for PNG or use SVG.");
    try {
      png = await rasterizeFigure(svg);
    } catch {
      failure = t("Cannot create PNG.");
    }
    if (!companions) {
      if (png) save(png, "figure.png");
      status.textContent = png ? "" : failure;
      return;
    }
    const bytes = png && new Uint8Array(await png.arrayBuffer());
    save(figureArchive(svg, companions, bytes), png ? "figure.zip" : "figure-svg.zip");
    status.textContent = png ? t("ZIP ready. Keep figure.md and figure.svg together after extraction.")
      : failure + " " + t("The ZIP includes SVG and text without PNG.");
  } finally {
    preparing = false;
    syncDownloads();
  }
}
for (const button of $("downloads").querySelectorAll("button")) {
  button.onclick = () => downloadFigure(button.id).catch(() => {
    $("downloadStatus").textContent = t("Could not prepare the download. Try a smaller view or save individual files.");
  });
}
const main = document.querySelector("main");
const questions = graph.nodes.filter(n => n.kind === "question");
let questionIndex = 0;
function ask() {
  main.hidden = true;
  $("practice").hidden = false;
  $("questionNumber").textContent = t("Question") + `  ${questionIndex + 1} / ${questions.length}`;
  const item = questions[questionIndex];
  $("prompt").textContent = item.prompt || item.label;
  document.title = $("questionNumber").textContent + " · Graph Atlas";
  $("prompt").focus();
}
function closePractice() {
  $("practice").hidden = true;
  main.hidden = false;
  document.title = graph.title + " · Graph Atlas";
  fit();
  $("recall").focus();
}
if (questions.length) {
  $("recall").hidden = false;
  $("recall").onclick = ask;
  $("nextQuestion").hidden = questions.length < 2;
  $("nextQuestion").onclick = () => { questionIndex = (questionIndex + 1) % questions.length; ask(); };
  $("return").onclick = closePractice;
  $("reveal").onclick = () => {
    closePractice();
    const n = questions[questionIndex];
    if (!fixed && (options.relation || options.verified || options.to || options.shared || !selection.nodes.includes(n))) {
      change({ focus: n.id, depth: 2, direction: "both", verified: false, relation: null, layout: "auto" }, n.id);
    }
    inspect(n.id, true);
  };
}
main.hidden = false;
reset();
function openSection() {
  if (questions.length && location.hash === "#practice") { ask(); return; }
  if (!$("practice").hidden) closePractice();
  if (isMap) studio.show(["#adjust", "#groups"].includes(location.hash) ? location.hash.slice(1) : "evidence", true);
}
window.addEventListener("hashchange", openSection);
if (location.hash) openSection();
if (query.has("side")) readSideways(lookup(query.get("side"))?.id);
