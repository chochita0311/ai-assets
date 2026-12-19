import { escape } from "./model.mjs";

export const sans = "system-ui, -apple-system, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif";
export const mono = "ui-monospace, Menlo, Consolas, monospace";
export const text = (x, y, str, size, color, weight = 500, anchor = "start", font = sans) =>
  `<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${color}" font-weight="${weight}" text-anchor="${anchor}">${escape(str)}</text>`;
export const rect = (x, y, w, h, fill, line = "none", r = 6, sw = 1) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${line}" stroke-width="${sw}"/>`;
export const sizeOf = (str, fixed = false) => Array.from(str).reduce((w, c) =>
  w + (/[^\x00-\x7F]/.test(c) ? 1.05 : fixed ? .62 : /[MWQ@%&mw]/.test(c) ? .95 :
    /[ .:,ilIfjt/]/.test(c) ? .38 : /[A-Z]/.test(c) ? .76 : .62), 0);

export function wrap(str, width, size, maxLines = Infinity, fixed = false) {
  const lines = [];
  let row = "";
  for (const c of str) {
    if (row && sizeOf(row + c, fixed) * size > width) {
      if (lines.length + 1 === maxLines) {
        lines.push(Array.from(row).slice(0, -2).join("") + "…");
        return lines;
      }
      const split = Math.max(row.lastIndexOf(" "), row.lastIndexOf("/"), row.lastIndexOf("_"), row.lastIndexOf("-"));
      const end = split >= row.length / 3 ? split + 1 : row.length;
      lines.push(row.slice(0, end).trimEnd());
      row = row.slice(end);
    }
    if (row || c !== " ") row += c;
  }
  if (row) lines.push(row);
  return lines;
}

// Solid headings and reverse labels use the same material as schema tables.
export function headingBand(width, height, color, r = 5) {
  return `<path class="role-ink" fill="${color}" d="M0 ${height}V${r}q0 -${r} ${r} -${r}H${width-r}q${r} 0 ${r} ${r}V${height}Z"/>`;
}

export function stampWidth(number) {
  return Math.max(27, 9 + sizeOf("#" + number, true) * 11);
}

export function numberStamp(x, y, number, fill, ink) {
  const width = stampWidth(number);
  return rect(x, y, width, 17, fill, "none", 3)
    + text(x + width / 2, y + 12.3, "#" + number, 11, ink, 710, "middle", mono);
}

// Each definition belongs to a real plotted series. Equal stops give plain
// ink on paper. The point boundary stays fixed across print and screen.
export function pointFills(paint, colors) {
  return "<defs>" + colors.map((tone,i) =>
    `<radialGradient id="point-${i}"><stop stop-color="${paint.point === "light" ? paint.ink : tone}"/>`
    + `<stop offset=".68" stop-color="${tone}"/><stop offset="1" stop-color="${tone}"/></radialGradient>`
  ).join("") + "</defs>";
}

export function symbol(kind) {
  if (kind === "interface") return "M1 8H6 M6 8a4.5 4.5 0 1 0 9 0a4.5 4.5 0 1 0 -9 0";
  if (kind === "class") return "M1 2H15V14H1Z M1 6H15M1 10H15";
  if (kind === "test") return "M2 8L6.5 12.5L14 4";
  if (kind === "team" || kind === "role") return "M8 8a3 3 0 1 0 0-6a3 3 0 1 0 0 6 M2 15C2 8 14 8 14 15";
  if (kind === "client") return "M3 1H13V15H3Z M6 3H10 M7 12.5H9";
  if (kind === "service") return "M1 2H15V7H1Z M1 10H15V15H1Z M4 4.5H6 M4 12.5H6";
  if (kind === "store") return "M1 4C1 0 15 0 15 4V12C15 16 1 16 1 12Z M1 4C1 8 15 8 15 4 M1 8C1 12 15 12 15 8";
  if (kind === "table") return "M1 2H15V14H1Z M1 6H15M6 6V14M1 10H15";
  if (kind === "question") return "M4 5a4 4 0 1 1 6 3c-2 1-2 2-2 3 M8 13v2";
  if (kind === "session") return "M2 2H14V11H8L4 14V11H2Z M5 5H11M5 8H9";
  if (["document", "local-context", "source"].includes(kind))
    return "M3 1H10L14 5V15H3Z M10 1V5H14 M6 8H11M6 11H10";
  if (["Python", "code", "npm", "Cargo"].includes(kind)) return "M5 4L1 8L5 12 M11 4L15 8L11 12 M9 2L7 14";
  if (kind === "URL" || kind === "external") return "M8 3H2V14H13V8 M9 1H15V7 M15 1L7 9";
  return "M8 1L15 8L8 15L1 8Z M6 8H10";
}

// Rounded orthogonal route. Reserve straight sections for the arrowheads
// and limit the radius independently at every short or reversing segment.
export function elbows(path, radius = 10) {
  const points = path.filter(([x,y], i) => !i || x !== path[i-1][0] || y !== path[i-1][1]);
  const toward = ([x,y], [u,v], r) => [x + Math.sign(u - x) * r, y + Math.sign(v - y) * r];
  let d = "M" + points[0].join(" ");
  for (let i = 1; i + 1 < points.length; i++) {
    const a = points[i-1], b = points[i], c = points[i+1];
    const span = p => Math.abs(p[0]-b[0]) + Math.abs(p[1]-b[1]);
    const r = Math.min(radius, span(a) * .42, span(c) * .42);
    const [x,y] = toward(b,a,r);
    d += (a[0] === b[0] ? "V" + y : "H" + x) + "Q" + b.join(" ") + " " + toward(b,c,r).join(" ");
  }
  return d + "L" + points.at(-1).join(" ");
}

export function stroke(d, edge, { colors, patterns }) {
  const { status, directed } = edge;
  const marker = directed === false ? "" : ` marker-end="url(#tip-${status})"`;
  return `<path d="${d}" stroke="${colors[status]}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" fill="none" stroke-dasharray="${patterns[status] || "none"}"${marker}/>`;
}
// A selected stroke can be several times thicker. Its arrowhead must still
// fit on short links, and both screen and print use the same path endpoint.
export function markers({ colors }, size, prefix = "tip") {
  return Object.entries(colors).map(([status, color]) =>
    `<marker id="${prefix}-${status}" viewBox="0 0 8 8" markerUnits="userSpaceOnUse" markerWidth="${size}" markerHeight="${size}" refX="7.5" refY="4" orient="auto"><path fill="${color}" d="M0 0 8 4 0 8 2 4Z"/></marker>`).join("");
}
