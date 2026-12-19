import { themeNames } from "./themes.mjs";

// A settings file is a portable visual recipe. It never contains graph IDs,
// filters, hidden groups, source paths, or a user's selected node.
export const dials = {
  unfold: [0, 100, 1, 0, "Vertical spread"],
  atmosphere: [0, 100, 5, 65, "Depth cues"],
  resolution: [0.1, 5, 0.1, 1, "Group resolution"],
  repulsion: [10, 300, 5, 100, "Node repulsion"],
  attraction: [10, 200, 5, 100, "Link tension"],
  length: [10, 140, 5, 35, "Link length"],
  gravity: [0, 220, 5, 100, "Center pull"],
  cohesion: [0, 200, 5, 60, "Group pull"],
  friction: [10, 100, 5, 65, "Damping"],
  maxPull: [0, 200, 5, 85, "Pull limit"],
  depthPull: [0, 200, 5, 100, "Depth strength"],
  spacing: [20, 220, 5, 100, "Depth spacing"],
  gap: [0, 200, 4, 24, "Group spacing"],
  size: [50, 170, 5, 90, "Dot size"],
  opacity: [10, 150, 5, 85, "Link visibility"],
  weight: [50, 200, 5, 100, "Stroke width"],
  labels: [0, 60, 1, 14, "Maximum names"],
  labelSize: [75, 150, 5, 100, "Name size"],
  groupSize: [10, 22, 1, 14, "Group type size"],
  blur: [0, 25, 1, 3, "Glow softness"],
  wash: [0, 100, 5, 0, "Group shading"],
  glow: [0, 100, 5, 55, "Halo intensity"],
  spread: [40, 200, 5, 100, "Halo spread"]
};
export const axes = {
  free: "Free", up: "Up ↑", down: "Down ↓",
  left: "Left ←", right: "Right →", outward: "Outward"
};
export const arrowModes = {
  all: "Always", focus: "On selection", off: "Off"
};
export const defaults = Object.freeze({
  ...Object.fromEntries(Object.entries(dials).map(([key, spec]) => [key, spec[3]])),
  axis: "free", arrows: "all", groupLabels: true
});

export const presets = {
  balanced: { name: "Balanced", values: {} },
  islands: { name: "Islands", values: { repulsion: 180, cohesion: 165, gravity: 35,
    length: 65, attraction: 65, gap: 80, arrows: "focus", labels: 9, opacity: 65, glow: 80, wash: 80 } },
  trace: { name: "Trace", values: { axis: "right", depthPull: 165, spacing: 155,
    cohesion: 20, opacity: 120, weight: 120, labels: 24, size: 80, glow: 15, wash: 15 } },
  quiet: { name: "Quiet", values: { labels: 6, arrows: "focus", opacity: 45,
    size: 75, weight: 85, glow: 20, wash: 0, groupLabels: false } }
};

export function readSettings(input = { theme: "auto" }) {
  const record = x => x !== null && typeof x === "object" && !Array.isArray(x);
  if (!record(input) || !Object.keys(input).length || Object.keys(input).some(key => !["theme", "tuning"].includes(key))) {
    throw new Error("Expected Graph Atlas visual settings");
  }
  const { theme = "auto", tuning = {} } = input;
  if (typeof theme !== "string" || !Object.hasOwn(themeNames, theme) || !record(tuning)) {
    throw new Error("Invalid theme or tuning");
  }
  for (const [key, value] of Object.entries(tuning)) {
    if (Object.hasOwn(dials, key) && Number.isFinite(value)) {
      const [min, max, step] = dials[key];
      const offset = (value - min) / step;
      if (value >= min && value <= max && Math.abs(offset - Math.round(offset)) < 1e-7) continue;
    } else if (key === "groupLabels" && typeof value === "boolean") continue;
    else if (key === "axis" && typeof value === "string" && Object.hasOwn(axes, value)) continue;
    else if (key === "arrows" && typeof value === "string" && Object.hasOwn(arrowModes, value)) continue;
    throw new Error("Invalid control: " + key);
  }
  // Before paper shading had its own control, a saved intensity drove both.
  const wash = tuning.wash ?? tuning.glow ?? defaults.wash;
  return { theme, tuning: { ...defaults, ...tuning, wash } };
}
