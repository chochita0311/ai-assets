/* Compare projections without drawing them or changing the reader's selection. */
import { counts, layoutName, project, readingGuide, scopeLabel, viewCheck, words } from "./model.mjs";

const layoutQuestions = {
  links: "Which objects are linked, and how?",
  matrix: "How often does each row point to each column?",
  constellation: "Where are the hubs and bridges?",
  clusters: "Which objects tend to group together?",
  radial: "What is one or more hops from the center?",
  timeline: "Which events came first?",
  erd: "Which columns form keys and references?",
  sequence: "Who sends each message, and in what order?",
  flowchart: "Where does each step lead?",
  bar: "Which values are higher or lower?",
  line: "How does one series change in order?",
  scatter: "How do two measurements vary together?",
  heatmap: "Which combinations have high or missing values?",
  treemap: "How much of the total does each part represent?",
  waterfall: "How does each change affect the running total?",
  radar: "How do scores compare across dimensions?",
  sankey: "How much flows from each source to each destination?",
  boxplot: "How do the medians and spreads compare?",
  git: "Where does the commit history branch or merge?",
  uml: "What do the classes declare and inherit?",
  state: "Which transitions are possible from each state?",
  swimlane: "Who takes over at each step?",
  dataflow: "Where does each piece of data go?",
  deployment: "Which hosts run each component?",
  delta: "What changed between these two versions?",
  fishbone: "Which possible causes should we investigate?",
  gantt: "When do tasks start, finish and overlap?",
  kanban: "What is in each work state?",
  schedule: "Which tasks determine the earliest finish?",
  org: "Who reports to whom?",
  traceability: "Which implementation and tests link to each requirement?",
  journey: "Where do users encounter friction?",
  "blueprint-service": "What supports each customer interaction?",
  wardley: "How visible and mature are the dependencies?"
};

export function viewQuestion(graph, layout) {
  return words(graph)(layoutQuestions[layout]);
}

export function viewKeys(graph) {
  if (graph.view === "map") return ["constellation", "radial", "clusters", "links", "matrix", "timeline"];
  return graph.view === "records" ? Object.keys(graph.formats) : [graph.view];
}

// An explicit cap belongs to the scope. Keep it on a switch unless the new
// layout requires a lower cap. A direct CLI request still validates strictly.
export function switchProjection(graph, options, layout, radialFocus) {
  const next = { ...options, layout };
  if (layout === "radial" && radialFocus && !options.to && !options.shared) {
    next.focus = radialFocus;
    if (radialFocus !== options.focus) delete next.preferred;
  }
  const candidate = project(graph, next);
  if (candidate.error && next.limit > candidate.maximum) {
    return project(graph, { ...next, limit: candidate.maximum });
  }
  return candidate;
}

function explainView(graph, view) {
  const t = words(graph);
  const reading = readingGuide(graph, view, false) || ({
    links: t("Follow arrows from source to target. A line without an arrow is symmetric."),
    sequence: t("Read messages from top to bottom. Repeated messages are separate exchanges."),
    erd: t("Read as child → parent. Bounds are children per parent → parents per child. ON DELETE applies when the parent is deleted.")
  })[view.layout];
  return {
    layout: view.layout, name: layoutName(graph, view.layout), question: viewQuestion(graph, view.layout),
    reading, check: viewCheck(graph, view), scope: counts(graph, view), context: scopeLabel(graph, view),
    coverage: { objects: view.nodes.length, totalObjects: graph.nodes.length,
      links: view.edges.length, totalLinks: graph.edges.length, clipped: !!view.clipped }
  };
}

// Equal counts can conceal a different set of objects or repeated citations.
function difference(before, after, key) {
  const prior = new Set(before.map(item => item[key]));
  let added = 0;
  for (const item of after) if (!prior.delete(item[key])) added++;
  return { added, removed: prior.size };
}

export function reviewViews(graph, current, radialFocus) {
  const t = words(graph);
  const choices = [], unavailable = [];
  for (const layout of viewKeys(graph)) {
    if (layout === current.layout) continue;
    const next = switchProjection(graph, current.options, layout, radialFocus);
    if (next.error || !next.nodes.length) {
      unavailable.push({ layout, name: layoutName(graph, layout),
        reason: next.error || t("No objects in this selection.") });
      continue;
    }
    // A live reader can carry a manually inspected item across the switch.
    // Preview the scope without claiming the opening anchor will be selected.
    const choice = explainView(graph, { ...next, tuning: current.tuning, highlight: null });
    if (next.options.limit !== current.options.limit) choice.limit = next.limit;
    choice.changes = {
      objects: difference(current.nodes, next.nodes, "id"),
      links: difference(current.edges, next.edges, "index")
    };
    choices.push(choice);
  }
  return { ...explainView(graph, current), reason: current.reason,
    mode: current.options.layout === "auto" ? "auto" : "explicit",
    alternatives: choices.map(item => item.layout), choices, unavailable, warnings: graph.warnings };
}
