/* Compose offline artifacts from one projection. No browser, service or network required. */
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { counts, escape, indexGraph, isNetwork, layoutName, project, words } from "../assets/model.mjs";
import { reviewViews } from "../assets/review.mjs";
import { paletteFor, readerColors, resolveTheme } from "../assets/themes.mjs";
import { presets, readSettings } from "../assets/tuning.mjs";
import { present } from "../assets/geometry.mjs";
import { frontView } from "../assets/space.mjs";
import { draw } from "../assets/diagram.mjs";
import { companionFiles } from "../assets/exports.mjs";

const asset = name => readFileSync(new URL(`../assets/${name}`, import.meta.url), "utf8");
const write = (name, body) => writeFileSync(join(process.argv[2], name), body, { flag: "wx" });
function reader(payload, svg, layout) {
  const json = JSON.stringify(payload).replaceAll("<", "\\u003c");
  const theme = resolveTheme(payload.settings.theme, isNetwork(layout));
  const colors = readerColors(paletteFor(theme)).map(pair => pair.join(":")).join(";");
  const locale = payload.graph.lang === "ko" ? asset("locales/reader.ko.mjs") : "const korean = null;";
  const extra = [...new Set(Object.values(payload.formats).map(format => format.family))];
  if (extra.some(family => ["measures", "structures", "sankey"].includes(family))) extra.unshift("quantities");
  const files = { TITLE: escape(payload.graph.title), LANG: payload.graph.lang,
    STYLE: `:root {${colors}}\n` + asset("reader.css") + "\n" + asset("motion.css"), DATA: json, SVG: svg,
    SCRIPT: locale + "\n" + ["model", "review", "themes", "tuning", "svg", "space", "geometry", "network", "matrix", "process", ...extra, "diagram", "exports", "archive", "controls", "pins", "navigation", "motion", "reader"]
      .map(name => asset(name + ".mjs").replace(/^import .*;$/gm, "")).join("\n") };
  return asset("reader.html").replace(/\{\{([A-Z]+)\}\}/g, (_, key) => files[key]);
}

const payload = JSON.parse(readFileSync(0, "utf8"));
payload.formats ??= {};
const graph = indexGraph(payload.graph, payload.formats, payload.options.layout);
const base = project(graph, payload.options);
const networkFlags = [payload.preset && "--preset", payload.explicitResolution && "--resolution"].filter(Boolean);
try {
  if (payload.preset) {
    const saved = payload.settings.tuning;
    const priorWash = saved && saved.glow !== undefined && saved.wash === undefined ? { wash: saved.glow } : {};
    payload.settings.tuning = { ...presets[payload.preset].values, ...priorWash, ...saved };
    if (!base.error && !isNetwork(base.layout)) throw new Error("A preset needs a network layout");
  }
  if (payload.explicitResolution && !base.error && !isNetwork(base.layout)) {
    throw new Error("Resolution needs a network layout");
  }
  delete payload.explicitResolution;
  delete payload.preset;
  payload.settings = readSettings(payload.settings);
} catch (error) {
  console.error("Atlas settings error: " + error.message);
  process.exit(2);
}
const { theme, tuning } = payload.settings;
const selection = payload.reviewOnly ? base : present(base, resolveTheme(theme), tuning);
if (selection.error || !selection.nodes.length) {
  console.error(selection.error || "No nodes match this view.");
  process.exitCode = 2;
} else if (payload.reviewOnly) {
  const recommended = reviewViews(graph, { ...base, tuning });
  for (const choice of recommended.choices) {
    if (networkFlags.length && !isNetwork(choice.layout)) choice.omitFlags = networkFlags;
    // A fresh invocation rebinds the legacy y label to the requested axis.
    // Carry the field roles already resolved for the source reader.
    if (graph.yLabel && (base.layout === "heatmap") !== (choice.layout === "heatmap")) {
      const t = words(graph);
      choice.labelFlags = { "--group-label": graph.groupLabel ?? t("Group"),
        "--value-label": graph.valueLabel ?? t("Value") };
    }
  }
  write("review.json", JSON.stringify(recommended, null, 2) + "\n");
  console.log([recommended.name, recommended.reason, recommended.scope].join(" · "));
  console.log([recommended.question, recommended.check].filter(Boolean).join(" "));
} else {
  // A front-facing constellation still has depth-dependent lighting.
  // Match the reader before its first rotation or drag.
  if (selection.layout === "constellation") selection.space = frontView();
  const svg = draw(graph, selection);
  write("graph.json", JSON.stringify(payload.graph, null, 2) + "\n");
  write("view.json", JSON.stringify({ options: payload.options, settings: payload.settings,
    figureTheme: selection.theme, focus: selection.focus, highlight: selection.highlight || selection.initial,
    layout: selection.layout, reason: selection.reason, limit: selection.limit,
    nodes: selection.nodes.map(n => n.id), edges: selection.edges.map(e => e.index) }, null, 2) + "\n");
  write("figure.svg", svg + "\n");
  for (const [name, body] of Object.entries(companionFiles(graph, selection))) write(name, body);
  write("index.html", reader(payload, svg, selection.layout));
  console.log(`${layoutName(graph, selection.layout)} · ${selection.reason} · ${counts(graph, selection)}`);
}
