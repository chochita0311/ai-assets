/* Plain-text and editable companions for the same visible objects and relations. */
import { arrow, counts, escape, groupInfo, layoutName, readingGuide, relationName, scopeLabel, solid, sourceSummary, stateName, viewCheck, words } from "./model.mjs";
import { matrixNotes } from "./matrix.mjs";

const md = str => escape(str).replace(/[\\`*_[\]|~]|^[#+-](?= )/g, ch => "\\" + ch);
// Never turn source IDs or arbitrary strings into Mermaid syntax.
const label = str => str.replace(/[^\p{L}\p{N}\p{M} .,/_()+\-·→]/gu, c => `#${c.codePointAt(0)};`);

// A Mermaid host can collapse repeated self-loops. Spell out the multiplicity
// and keep the companion table as the record of individual citations.
function mapLinks(graph, edges) {
  const groups = new Map();
  for (const edge of edges) {
    const key = JSON.stringify([edge.from, edge.to, edge.directed !== false,
      ...(edge.from === edge.to ? [] : [edge.label, edge.status])]);
    if (!groups.has(key)) groups.set(key, { edge, labels: new Map(), verified: true });
    const group = groups.get(key);
    const name = [relationName(graph, edge), edge.fk && edge.detail, stateName(graph, edge.status)]
      .filter(Boolean).join(" · ");
    group.labels.set(name, (group.labels.get(name) || 0) + 1);
    if (!solid(edge)) group.verified = false;
  }
  return [...groups.values()];
}

function mermaid(graph, selection, links) {
  const id = key => "N" + graph.byId.get(key).number;
  const lines = [];
  if (graph.view === "sequence") {
    lines.push("sequenceDiagram", "    autonumber");
    for (const n of selection.nodes) lines.push(`    participant ${id(n.id)} as ${label(n.display)}`);
    for (const e of selection.edges) {
      lines.push(`    ${id(e.from)}${solid(e) ? "->>" : "-->>"}${id(e.to)}: ${label(e.label)} · ${stateName(graph, e.status)}`);
    }
  } else if (graph.view === "erd" && !selection.edges.some(e => e.fk.children === "?")) {
    lines.push("erDiagram");
    for (const n of selection.nodes) {
      lines.push(`    ${id(n.id)}["${label(n.display)}"] {`);
      const used = new Set(n.fields.map(c => c.name));
      for (const [i, col] of n.fields.entries()) {
        const type = /^[A-Za-z][A-Za-z0-9_]*$/.test(col.type) ? col.type : "value";
        let key = col.name;
        if (!/^[A-Za-z][A-Za-z0-9_]*$/.test(key)) {
          key = "field_" + i;
          while (used.has(key)) key += "_";
          used.add(key);
        }
        const keys = col.keys.length ? " " + col.keys.join(", ") : "";
        const note = (key === col.name && type === col.type ? "" : `${col.name} ${col.type} · `)
          + (col.nullable ? "NULL" : "NOT NULL");
        lines.push(`        ${type} ${key}${keys} "${label(note)}"`);
      }
      lines.push("    }");
    }
    for (const e of selection.edges) {
      const fk = e.fk;
      const relation = (fk.children === "0..1" ? "|o" : "}o")
        + (fk.identifying ? "--" : "..") + (fk.parents === "1" ? "||" : "o|");
      lines.push(`    ${id(e.from)} ${relation} ${id(e.to)} : "${label(e.label)} · ${stateName(graph, e.status)}"`);
    }
  } else {
    const process = graph.view === "flowchart";
    lines.push(process ? "flowchart TD" : "flowchart LR");
    for (const n of selection.nodes) {
      const content = `"${label(n.display)}"`;
      const shape = process && n.kind === "decision" ? `{${content}}`
        : process && ["start", "end"].includes(n.kind) ? `([${content}])` : `[${content}]`;
      lines.push(`    ${id(n.id)}${shape}`);
    }
    for (const { edge: e, labels, verified } of links || mapLinks(graph, selection.edges)) {
      const connector = e.directed === false ? (verified ? "---" : "-.-") : (verified ? "-->" : "-.->");
      const caption = [...labels].map(([text, count]) => text + (count > 1 ? " ×" + count : "")).join(" / ");
      lines.push(`    ${id(e.from)} ${connector}|"${label(caption)}"| ${id(e.to)}`);
    }
  }
  return lines.join("\n") + "\n";
}

// Dense maps can exceed a host's rendering limits. Keep the original editable
// source intact and offer bounded Markdown blocks over the same identities.
function editableBlocks(graph, selection, source, links) {
  const fence = value => ["```mermaid", value.trimEnd(), "```", ""];
  if (!links || (links.length <= 240 && selection.nodes.length <= 160 && source.length <= 36000)) {
    return fence(source);
  }
  const t = words(graph);
  const chunks = [];
  const seen = new Set();
  let ids = new Set(), items = [];
  function flush() {
    if (!ids.size) return;
    const nodes = selection.nodes.filter(n => ids.has(n.id));
    chunks.push(mermaid(graph, { nodes }, items));
    ids = new Set();
    items = [];
  }
  for (const link of links) {
    const { from, to } = link.edge;
    if (items.length >= 96 || ids.size > 78) flush();
    ids.add(from); ids.add(to);
    seen.add(from); seen.add(to);
    items.push(link);
  }
  for (const n of selection.nodes) {
    if (seen.has(n.id)) continue;
    if (ids.size >= 80) flush();
    ids.add(n.id);
  }
  flush();
  const note = t(
    "Read the blocks together. IDs are shared across blocks. Use figure.svg for the full view and figure.mmd for the full editable source. Large diagrams may exceed host limits.");
  return [note, "", ...chunks.flatMap((chunk, i) =>
    [`### ${t("Part")} ${i + 1} / ${chunks.length}`, "", ...fence(chunk)])];
}

export function companionFiles(graph, selection) {
  const t = words(graph);
  const name = key => `#${graph.byId.get(key).number} ${graph.byId.get(key).label}`;
  const links = graph.view === "map" ? mapLinks(graph, selection.edges) : null;
  const records = graph.view === "records";
  const source = records ? null : mermaid(graph, selection, links);
  const scope = [counts(graph, selection), scopeLabel(graph, selection)].filter(Boolean).join(" · ");
  const summary = sourceSummary(graph, selection);
  const intro = [`## ${md(graph.title)}`, "", md(summary), "", md(scope), ""];
  const format = layoutName(graph, selection.layout);
  const alt = `${format} · ${graph.title} · ${counts(graph, selection)}`
    + t(" — details and sources below");
  const wiki = [graph.title, "", t("Alt text"), alt,
    "", t("Caption"), summary, scope, ""];
  const guide = [readingGuide(graph, selection)].filter(Boolean);
  if (selection.matrix) guide.push(...matrixNotes(graph, selection));
  if (guide.length) wiki.push(...guide, "");
  const rows = [];
  const timeCheck = selection.layout === "timeline" && viewCheck(graph, selection);
  if (graph.view === "erd") {
    const key = t(
      "Read as child → parent. Bounds are children per parent → parents per child. ON DELETE applies when the parent is deleted.");
    rows.push(key, "");
    wiki.push(key, "");
    if (selection.edges.some(e => e.fk.children === "?")) {
      const unknown = viewCheck(graph, selection);
      rows.push(unknown, "");
      wiki.push(unknown, "");
    }
  }
  if (selection.edges.length) {
    wiki.push(t("Relationships"));
    rows.push(t("| # | Endpoints | Relation | Evidence | Source |"),
      "| --- | --- | --- | --- | --- |");
    selection.edges.forEach((e, i) => {
      const detail = [relationName(graph, e), e.detail].filter(Boolean).join(" · ");
      wiki.push(`${i + 1}. ${name(e.from)} ${arrow(e)} ${name(e.to)} · ${detail} · ${stateName(graph, e.status)} · ${e.source}`);
      rows.push(`| ${i + 1} | ${md(name(e.from))} ${arrow(e)} ${md(name(e.to))} | ${md(detail)} | ${md(stateName(graph, e.status))} | ${md(e.source)} |`);
    });
    rows.push("");
  } else if (!records) {
    const empty = t("No links in this selection.");
    rows.push(empty, "");
    wiki.push(empty);
  }
  rows.push(t("### Sources in this view"), "");
  wiki.push("", t("Sources in this view"));
  for (const n of selection.nodes) {
    const group = selection.memberships?.get(n.id);
    const membership = selection.layout === "constellation" ? groupInfo(t, selection, group) : group ? `G${group}` : "";
    const sourceInfo = [membership, n.at, n.source, n.prompt, n.detail].filter(Boolean).join(" · ");
    wiki.push(`${name(n.id)} · ${sourceInfo}`);
    rows.push(`- **${md(name(n.id))}** · ${md(sourceInfo)}`);
    for (const col of n.fields || []) {
      const field = [col.name, col.type, ...col.keys, col.nullable ? "NULL" : "NOT NULL"].join(" ");
      rows.push(`  - ${md(field)}`);
      wiki.push("  • " + field);
    }
  }
  if (graph.warnings.length) {
    rows.push("", t("### Coverage notes"), "");
    wiki.push("", t("Coverage notes"), ...graph.warnings);
    for (const warning of graph.warnings) rows.push("- " + md(warning));
  }
  const fragment = `![${md(alt)}](./figure.svg)`;
  if (records) return {
    "figure.md": [...intro, fragment, "", ...guide.flatMap(line => [md(line), ""]), ...rows, ""].join("\n"),
    "wiki.txt": [...wiki, ""].join("\n")
  };
  return {
    "figure.mmd": source,
    "figure.md": [...intro, fragment, "", ...guide.flatMap(line => [md(line), ""]), ...rows, ""].join("\n"),
    "mermaid.md": [...intro, ...(timeCheck ? [md(timeCheck), ""] : []), ...editableBlocks(graph, selection, source, links), ...rows, ""].join("\n"),
    "wiki.txt": [...wiki, ""].join("\n")
  };
}
