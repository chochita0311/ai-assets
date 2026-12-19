// The HTML controls and standalone SVG share ink roles. Exports contain literal
// colors and never depend on the host page, a web font, or external CSS.
// A skin assigns colors to the same roles. The view owns its geometry,
// information hierarchy, interaction targets and evidence patterns.
function roleColors(action, source, subject, question) {
  return {
    session: action, client: action, process: action,
    service: source, source, external: source,
    organization: subject, store: subject, concept: subject, question
  };
}

const paper = {
  point: "print", face: "#ffffff", heading: "#d7f4eb", focusFill: "#e2edff",
  page: "#f5f6f3", canvas: "#ffffff", panel: "#ffffff", raised: "#f0f4f3", rule: "#d0dadc",
  ink: "#112735", muted: "#425768", steel: "#405d71", teal: "#006456", clay: "#ab3518",
  focus: "#174bad", violet: "#6341a5", mint: "#cbf3e5", peach: "#fff0e9", reverse: "#ffffff",
  sand: "#ffe39a", brown: "#78410d", heat: ["#d4f5ee", "#8de2ce", "#40c3a6", "#006456"],
  groups: ["#00786b", "#3367af", "#a5561a", "#7950ab", "#b63d60", "#407731",
    "#107294", "#954c2b", "#5355a0", "#9d416e", "#236d4b", "#795e20"],
  roles: roleColors(["#e2edff", "#174bad"], ["#d7f4eb", "#006456"],
    ["#efe8ff", "#6341a5"], ["#ffe39a", "#78410d"])
};
const night = {
  roles: roleColors(["#15283a", "#85e6fa"], ["#0e2b2b", "#45e4d4"],
    ["#27203d", "#c1abff"], ["#36291b", "#ffbf76"]),
  point: "light", face: "#101018", heading: "#191925", focusFill: "#15283a",
  dark: true, page: "#090a10", canvas: "#06060b", panel: "#101018", raised: "#191925", rule: "#292a39",
  ink: "#f3f2fb", muted: "#b0afc4", steel: "#83869e", teal: "#baa8ff", clay: "#ffda8a",
  focus: "#85e6fa", violet: "#e3acff", mint: "#29233f", peach: "#392832", reverse: "#0a0912",
  sand: "#372939", brown: "#ffdaaa", heat: ["#1c1e32", "#2b2d4a", "#493e6e", "#baa8ff"],
  groups: ["#a891ff", "#45e4d4", "#ffbb62", "#fa77b0", "#62c5ff", "#c6e87d",
    "#ff886e", "#95a6ff", "#e494ff", "#f3d274", "#58eaba", "#84c1fd", "#ff99dd"]
};
const blueprint = {
  face: "#0f2b4c", heading: "#17375d", focusFill: "#17375d",
  roles: roleColors(["#17375d", "#adf6da"], ["#114956", "#9ceaff"],
    ["#293454", "#edc1ff"], ["#483925", "#ffe484"]),
  dark: true, sand: night.sand, brown: night.brown,
  page: "#0a2544", canvas: "#092344", panel: "#0f2b4c", raised: "#17375d", rule: "#34567d",
  ink: "#f4faff", muted: "#bdd5ed", steel: "#a4c3e5", teal: "#9ceaff", clay: "#ffe484",
  focus: "#adf6da", violet: "#edc1ff", mint: "#114956", peach: "#483925", reverse: "#082642",
  heat: ["#123657", "#1b4d72", "#225e87", "#9ceaff"],
  groups: ["#a8ebff", "#ffe18b", "#94f6d9", "#deb9ff", "#ffb0b5", "#a2bfff", "#c2f99d", "#facb9b"]
};
const grayPaper = {
  roles: roleColors(["#eeeeee", "#111111"], ["#f6f6f6", "#303030"],
    ["#e4e4e4", "#242424"], ["#d9d9d9", "#111111"]),
  point: "print", face: "#ffffff", heading: "#ededed", focusFill: "#dddddd",
  mono: true, page: "#f7f7f7", canvas: "#ffffff", panel: "#ffffff", raised: "#f0f0f0", rule: "#c9c9c9",
  ink: "#111111", muted: "#484848", steel: "#4c4c4c", teal: "#191919", clay: "#000000",
  focus: "#111111", violet: "#333333", mint: "#e9e9e9", peach: "#e3e3e3", reverse: "#ffffff",
  sand: "#ebebeb", brown: "#111111", heat: ["#ededed", "#c9c9c9", "#9a9a9a", "#191919"],
  groups: ["#171717", "#585858", "#313131", "#666666"]
};
const charcoal = {
  roles: roleColors(["#292929", "#ffffff"], ["#202020", "#e4e4e4"],
    ["#333333", "#eeeeee"], ["#373737", "#f7f7f7"]),
  point: "print", face: "#171717", heading: "#292929", focusFill: "#383838",
  dark: true, mono: true, page: "#121212", canvas: "#0b0b0b", panel: "#171717", raised: "#222222", rule: "#414141",
  ink: "#f1f1f1", muted: "#bcbcbc", steel: "#acacac", teal: "#e4e4e4", clay: "#ffffff",
  focus: "#ffffff", violet: "#d2d2d2", mint: "#303030", peach: "#353535", reverse: "#101010",
  sand: "#2c2c2c", brown: "#eeeeee", heat: ["#222222", "#3a3a3a", "#575757", "#e4e4e4"],
  groups: ["#ededed", "#acacac", "#d3d3d3", "#919191"]
};

export const themes = { paper, night, blueprint, mono: grayPaper, charcoal };
export const themeNames = {
  auto: "Automatic", system: "System", paper: "Paper",
  night: "Space", blueprint: "Blueprint",
  mono: "Monochrome", charcoal: "Dark mono"
};

// Share the first paint, runtime controls and system widgets. An offline
// reader should never flash an older palette while its SVG is loading.
export function readerColors(paint) {
  const colors = Object.entries(paint).filter(([, value]) => typeof value === "string" && value.startsWith("#"));
  return [["color-scheme", paint.dark ? "dark" : "light"], ...colors.map(([key, value]) => ["--" + key, value])];
}

export function resolveTheme(choice, network = false, prefersDark = false) {
  if (choice === "auto") return network ? "night" : "paper";
  if (choice === "system") return prefersDark ? "night" : "paper";
  if (!Object.hasOwn(themes, choice)) throw new Error("Unknown theme");
  return choice;
}

// Unknown record kinds keep the neutral card and the original kind text.
export function roleInk(paint, kind) {
  if (!Object.hasOwn(paint.roles, kind)) return undefined;
  const [fill, ink] = paint.roles[kind];
  return { fill, ink };
}

// Use paired surfaces for named categories. Keep the input order stable and
// repeat the label even when a palette has to reuse a tint.
const categoryRoles = ["source", "process", "concept", "question"];
export function categoryInk(paint, index) {
  return roleInk(paint, categoryRoles[index % categoryRoles.length]);
}

const patterns = { observed: "", confirmed: "11 3 2 3", inferred: "7 5", proposed: "2 5" };

export function paletteFor(name = "paper") {
  const p = themes[name];
  return { ...p, name, colors: { observed: p.steel, confirmed: p.teal, inferred: p.violet, proposed: p.focus },
    patterns };
}
