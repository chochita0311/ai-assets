import { arrow, escape, groupsFor, neighborhoodCounts, relationName, stateName, words } from "./model.mjs";
import { positionsFor } from "./geometry.mjs";
import { rect, sizeOf, text, wrap } from "./svg.mjs";
import { defaults } from "./tuning.mjs";
import { sceneBounds, distanceInk } from "./space.mjs";

export const groupColor = (paint, index) => index ? paint.groups[(index - 1) % paint.groups.length] : paint.steel;
const round = v => Math.round(v * 10) / 10;
const circle = (x, y, r, attr) => `<circle cx="${round(x)}" cy="${round(y)}" r="${round(r)}" ${attr}/>`;
const unitFor = w => Math.min(3.5, Math.max(1, w / 1020));

function groupTitle(member, width, font) {
  const key = "G" + member.group;
  const room = width - (sizeOf(key) + 1) * font;
  return room < 4 * font ? key : key + "  " + wrap(member.node.display, room, font, 1)[0];
}

// One colored point even at maximum zoom. Its center is a tint of the
// group ink. No inner disk, white stroke or halo shares its hit target.
function starInks(paint) {
  if (paint.point !== "light") return "";
  const inks = [...paint.groups, paint.steel].map(color => {
    const tint = amount => "#" + color.slice(1).match(/../g).map(pair => {
      const c = parseInt(pair, 16);
      return Math.round(c + (255 - c) * amount).toString(16).padStart(2, "0");
    }).join("");
    const lead = `<radialGradient id="lead-${color.slice(1)}"><stop stop-color="${tint(.87)}"/>`
      + `<stop offset=".45" stop-color="${tint(.49)}"/><stop offset=".77" stop-color="${tint(.12)}"/>`
      + `<stop offset=".9" stop-color="${color}" stop-opacity=".94"/><stop offset="1" stop-color="${color}" stop-opacity=".22"/></radialGradient>`;
    return lead + `<radialGradient id="light-${color.slice(1)}"><stop stop-color="${tint(.87)}"/>`
      + `<stop offset=".22" stop-color="${tint(.47)}"/><stop offset=".54" stop-color="${tint(.05)}" stop-opacity=".99"/>`
      + `<stop offset=".77" stop-color="${color}" stop-opacity=".91"/><stop offset=".92" stop-color="${color}" stop-opacity=".56"/>`
      + `<stop offset="1" stop-color="${color}" stop-opacity=".08"/></radialGradient>`;
  });
  return `<defs>${inks.join("")}</defs>`;
}

// Lettered centers carry the same hue and falloff. A broader light area
// keeps the glyph legible at the smallest landmark radius.
const landmarkFill = (paint, color) => paint.point === "light" ? `url(#lead-${color.slice(1)})` : color;
function landmarkInk(paint, color) {
  if (paint.point !== "light") return paint.reverse;
  return "#" + color.slice(1).match(/../g).map(c =>
    (6 + Math.round(parseInt(c, 16) * .14)).toString(16).padStart(2, "0")).join("");
}
function dot(p, r, color, paint, landmark, tone) {
  const fill = paint.point !== "light" ? color : landmark ? landmarkFill(paint, color) : `url(#light-${color.slice(1)})`;
  const edge = paint.point === "light" ? "none" : paint.canvas;
  return circle(p.x, p.y, r, `class="node-dot" data-ink="${color}" fill="${fill}" stroke="${edge}" stroke-width=".9"${!landmark && tone ? tone : ""}`);
}

export function haloIntensity(paint, tuning) {
  return paint.point === "print" ? tuning.wash ?? 0 : tuning.glow;
}

// Each patch of light belongs to real records. Use overlapping local fields
// instead of a single oval, so a thin neighborhood stays thin as it moves.
function halos(scene, paint, tuning) {
  const light = haloIntensity(paint, tuning);
  if (!light || !scene.groups.length) return "";
  const world = unitFor(scene.width), space = paint.name === "night";
  const wash = paint.point === "print" ? (paint.dark ? .14 : .082) : (paint.dark ? .19 : .087);
  const strength = (space ? .36 : wash) * light / 100;
  const dense = scene.points.length > 350;
  const defs = new Map();
  let cloud = "";
  for (const group of scene.groups) {
    const color = groupColor(paint, group[0].group), name = "dust" + color.slice(1);
    if (!defs.has(name)) {
      defs.set(name, `<radialGradient id="${name}"><stop stop-color="${color}"/><stop offset=".42" stop-color="${color}" stop-opacity=".52"/><stop offset=".76" stop-color="${color}" stop-opacity=".12"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></radialGradient>`
        + `<radialGradient id="${name}s"><stop stop-color="${color}"/><stop offset=".32" stop-color="${color}" stop-opacity=".52"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></radialGradient>`);
    }
    for (const p of group) {
      const radius = (dense ? 26 : 51) * (1 + Math.min(1, p.r / 22)) * tuning.spread / 100 * world;
      const falloff = scene.pose ? distanceInk(p.depth, scene.width, tuning.atmosphere).light : 1;
      const brightness = falloff * strength * Math.min(.85, 2.05 / Math.sqrt(group.length)) * (dense ? .31 : 1);
      cloud += circle(p.x, p.y, radius, `data-lamp="${p.node.number}" fill="url(#${name})" opacity="${brightness.toFixed(3)}"`);
      if (space) cloud += circle(p.x, p.y, Math.max(8, p.r * 1.89), `data-lamp="${p.node.number}" fill="url(#${name}s)" opacity="${(falloff * strength * (dense ? .9 : 2.46)).toFixed(3)}"`);
    }
  }
  const soften = tuning.blur > 0 ? `<filter x="-30%" y="-30%" width="160%" height="160%" id="soften" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="${tuning.blur * world}"/></filter>` : "";
  const effect = soften ? ' filter="url(#soften)"' : "";
  return `<defs>${[...defs.values()].join("")}${soften}</defs><g class="starlight" aria-hidden="true" pointer-events="none"${effect}>${cloud}</g>`;
}

function guides(graph, scene, paint, tuning) {
  const t = words(graph);
  const occupied = [];
  let content = halos(scene, paint, tuning);
  for (const [i, r] of (scene.rings || []).entries()) {
    const x = scene.width / 2, y = scene.height / 2;
    content += circle(x, y, r, `fill="none" stroke="${paint.steel}" stroke-opacity=".64" stroke-dasharray="5 5"`);
    const name = t("Hop {0}", i + 1);
    const font = 12 * unitFor(scene.width) * tuning.scaleType;
    const left = x + 5, top = y - r - font - 20, w = sizeOf(name) * font + 12;
    if (top > 3 && !scene.points.some(p => p.x > left - p.r && p.x < left + w + p.r && Math.abs(p.y - top - font) < p.r + font)) {
      content += text(left + 4, top + font, name, font, paint.muted, 650);
      occupied.push({ x: left, y: top, w, h: font + 10 });
    }
  }
  for (const { members, r, x, y } of scene.disks) {
    const color = groupColor(paint, members[0].group);
    content += circle(x, y, r, `fill="${color}" fill-opacity=".045" stroke="${color}" stroke-opacity=".68"`);
    if (tuning.groupLabels) {
      const font = tuning.groupSize;
      const name = groupTitle(members[0], r * 1.1, font);
      content += text(round(x), round(y - r + 14 + font * .75), name, font, paint.ink, 700, "middle");
      occupied.push({ x: x - r * .62, y: y - r + 4, w: r * 1.24, h: font + 10 });
    }
  }
  if (scene.isolated?.length) {
    const unit = unitFor(scene.width);
    const label = t("No other neighbor in this view");
    const tray = scene.scene + (scene.trayShift || 0);
    content += `<g class="isolation">` + rect(20, tray + 3, scene.width - 40, scene.height - scene.scene - 16, paint.raised);
    content += text(36, round(tray + 27 * unit), label + "  ·  " + scene.isolated.length, round(13 * unit), paint.muted, 650);
    content += "</g>";
    occupied.push({ x: 25, y: tray + 5, w: 360 * unit, h: 30 * unit });
  }
  return { content, occupied };
}

// Join the displayed circles. Subpixel differences between math engines in
// the force solver should not change a stroke whose endpoints render alike.
// Shrink only the painted core. Keep the collision envelope and larger hit target.
const coreRadius = p => p.degree ? Math.max(1.65, p.r * Math.min(.77, .34 + .023 * p.degree)) : p.r;
function radiusOf(p, leaders, count) {
  // Sparse diagrams have room for touch-readable points. Keep compact stars for overviews.
  const r = coreRadius(p);
  if (count < 25) return Math.max(r, p.r * .74);
  return leaders.has(p) ? Math.max(8.2, r) : Math.max(1.65, r * .925);
}
const displayedDot = (p, r) => ({ x: round(p.x), y: round(p.y), r: round(r) });
export function networkPath(from, to, offset, start = coreRadius(from), endRadius = coreRadius(to)) {
  const a = displayedDot(from, start);
  if (from === to) {
    const r = a.r + 1, height = r + 21 + Math.abs(offset);
    return `M${round(a.x - r)} ${round(a.y)}c${round(-r - 9)} ${round(-height)} ${round(3 * r + 9)} ${round(-height)} ${round(2 * r)} 0`;
  }
  const b = displayedDot(to, endRadius);
  const dx = b.x - a.x, dy = b.y - a.y;
  const length = Math.hypot(dx, dy) || 1;
  const x = (a.x + b.x) / 2 - offset * dy / length;
  const y = (a.y + b.y) / 2 + offset * dx / length;
  const end = p => {
    const scale = (p.r + 2) / (Math.hypot(x - p.x, y - p.y) || 1);
    return `${round(p.x + (x - p.x) * scale)} ${round(p.y + (y - p.y) * scale)}`;
  };
  return `M${end(a)}Q${round(x)} ${round(y)} ${end(b)}`;
}


function networkLinks(graph, selection, scene, paint, tuning, framed, leaders, bundles, dense) {
  const present = new Set(bundles.map(({ edge }) => JSON.stringify([edge.from, edge.to])));
  const parallel = new Map();
  const active = selection.highlight === null ? null : selection.highlight || selection.initial;
  let content = "";
  for (const { edge, members } of bundles) {
    const a = scene.byId.get(edge.from), b = scene.byId.get(edge.to);
    const key = JSON.stringify([edge.from, edge.to]);
    const n = parallel.get(key) || 0;
    parallel.set(key, n + 1);
    const reverse = a !== b && present.has(JSON.stringify([edge.to, edge.from]));
    const arc = scene.pose?.bundle ? Math.max(-47, Math.min(47, -(b.y - a.y) * .26)) : 0;
    const offset = (reverse ? 15 : 0) + n * 17 + arc;
    const d = networkPath(a, b, offset, radiusOf(a, leaders, scene.points.length), radiusOf(b, leaders, scene.points.length));
    const bend = framed ? "" : ` data-bend="${offset}"`;
    const targeted = active === edge.from || active === edge.to;
    const pointer = edge.directed !== false && tuning.arrows !== "off";
    const marker = pointer && (tuning.arrows === "all" || targeted) ? ` marker-end="url(#tip-${edge.status})"` : "";
    const tip = pointer && !framed && tuning.arrows === "focus" ? ` data-tip="${edge.status}"` : "";
    const activeTip = dense && framed && targeted ? marker.replace("#tip-", "#active-") : marker;
    const highlightTip = pointer && dense && !framed ? ` data-large-tip="${edge.status}"` : "";
    const names = [...new Set(members.map(e => relationName(graph, e)))].join(", ");
    const title = `${a.node.display} ${arrow(edge)} ${b.node.display} · ${names} ×${members.length} · ${stateName(graph, edge.status)}`;
    const strength = bundles.length < 30 ? .96 : scene.rings ? (a.hop === b.hop ? .25 : .78)
      : a === b ? .36 : a.group !== b.group ? .24 : .47;
    const overview = bundles.length > 30 || scene.pose?.bundle;
    const tinted = paint.point === "light" && overview && a.group === b.group && edge.status === "observed" && a !== b;
    const ink = tinted ? groupColor(paint, a.group) : paint.colors[edge.status];
    const fade = scene.pose
      ? distanceInk((a.depth + b.depth) / 2, scene.width, tuning.atmosphere).link : 1;
    const opacity = Math.min(1, fade * strength * tuning.opacity / 100 * (tinted ? .77 : 1));
    const weight = ((scene.pose?.bundle ? 1.2 : bundles.length < 30 ? 1.9 : overview ? .8 : .98) + Math.min(Math.log2(members.length) * .2, .85)) * tuning.weight / 100;
    content += `<g data-edge="${members.map(e => e.index)}"${bend}><title>${escape(title)}</title>`
      + `<path class="thread" d="${d}" stroke="${ink}" opacity="${opacity.toFixed(3)}" stroke-width="${round(weight)}" fill="none" stroke-dasharray="${paint.patterns[edge.status] || "none"}"${activeTip}${tip}${highlightTip}/></g>`;
  }
  return content;
}

const overlap = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;

// On small maps prefer a label clear of the links. Approximate a curve by
// its chord and check the box axes and the normal to that chord.
function crossesLabel(a, b, box) {
  if (Math.max(a.x, b.x) < box.x || Math.min(a.x, b.x) > box.x + box.w
    || Math.max(a.y, b.y) < box.y || Math.min(a.y, b.y) > box.y + box.h) return false;
  const dx = b.x - a.x, dy = b.y - a.y;
  const offset = dx * (box.y + box.h / 2 - a.y) - dy * (box.x + box.w / 2 - a.x);
  return 2 * Math.abs(offset) <= Math.abs(dx) * box.h + Math.abs(dy) * box.w;
}

// Only extend a representative's caption when its guide has a clear route.
function offsetCaption(p, w, h, font, fits, occupied, ink) {
  const d = p.r + 6;
  for (const gap of [2, 4, 6, 8]) {
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const from = { x: p.x + a * d, y: p.y + b * d };
      const to = { x: from.x + a * gap * font, y: from.y + b * gap * font };
      const box = { x: to.x + (a - 1) * w / 2, y: to.y + (b - 1) * h / 2, w, h };
      if (!fits(box) || occupied.some(rect => crossesLabel(from, to, rect))) continue;
      occupied.push({ x: Math.min(from.x, to.x) - 1, y: Math.min(from.y, to.y) - 1,
        w: Math.abs(to.x - from.x) + 2, h: Math.abs(to.y - from.y) + 2 });
      box.guide = `<line x1="${round(from.x)}" y1="${round(from.y)}" x2="${round(to.x)}" y2="${round(to.y)}" stroke="${ink}" stroke-width="1" stroke-dasharray="1 3"/>`;
      return box;
    }
  }
}

function captions(scene, selection, occupied, leaders, paint, tuning) {
  const { width, points } = scene, bounds = sceneBounds(scene);
  const constellation = selection.layout === "constellation";
  const links = constellation && points.length < 26 && !scene.pose?.bundle
    ? points.flatMap(p => p.adjacent.filter(q => p.node.number < q.node.number).map(q => [p, scene.byId.get(q.node.id)])) : [];
  const heads = new Set(scene.groups.map(group => constellation
    ? scene.byId.get(scene.rows[group[0].group - 1].representative.id) : group[0]));
  const rank = p => p.node.id === selection.initial ? 1e6
    : p.degree + (heads.has(p) ? 4 : 0) + (constellation && p.node.gitBranch ? 4 : 0);
  const priority = [...points].sort((a, b) => rank(b) - rank(a));
  const scale = unitFor(width);
  for (const p of points) {
    const pad = p.r + 4;
    occupied.push({ x: p.x - pad, y: p.y - pad, w: pad * 2, h: pad * 2 });
  }

  // Place a representative at its own point. A floating heading over the
  // cluster could make one member's branch look like a property of the set.
  function caption(p, heading) {
    const prominent = p.node.id === selection.initial || p.degree > 4;
    const font = heading ? tuning.groupSize * scale : (prominent ? 13 : 12.5) * scale * tuning.labelSize / 100;
    const numbered = !constellation && tuning.groupLabels && p.group;
    const local = scene.pose?.bundle && p.node.kind === "event"
      && !scene.pose.bundle.events.some(n => n !== p.node && n.label === p.node.label);
    const title = (numbered ? `G${p.group} · ` : "") + (local ? p.node.label : p.node.display);
    const branch = constellation && p.node.gitBranch;
    for (const maxWidth of [184, 124, 92]) {
      const room = maxWidth * font / 14;
      const lines = wrap(title, room, font, !branch && points.length < 26 ? 2 : 1);
      if (constellation && maxWidth < 184 && lines.at(-1).endsWith("…")) break;
      if (branch) lines.push(...wrap(branch, room, font, 1));
      const w = Math.max(...lines.map(row => sizeOf(row))) * font + font;
      const line = font * 1.25, h = line * lines.length + 6;
      const x = p.x - w / 2, y = p.y - h / 2, d = p.r + 6;
      const positions = [[p.x + d, y], [p.x - d - w, y], [x, p.y + d], [x, p.y - d - h],
        [p.x + d, p.y + 2], [p.x - d - w, p.y + 2], [p.x + d, p.y - h - 2], [p.x - d - w, p.y - h - 2]];
      if (links.length) positions.push([p.x - d - w, p.y + d], [p.x + d, p.y + d],
        [p.x - d - w, p.y - d - h], [p.x + d, p.y - d - h]);
      if (heading && p.columnWidth && !scene.floating) positions.unshift([x, p.y - d - h]);
      if (scene.pose?.bundle && scene.byId.get(scene.pose.bundle.hub.id)?.x > p.x) {
        [positions[0], positions[1]] = [positions[1], positions[0]];
      }
      const fits = box => box.x >= bounds.left + 9 && box.x + w <= bounds.right - 9
        && box.y >= bounds.top + 6 && box.y + h <= bounds.bottom - 6 && !occupied.some(b => overlap(box, b));
      const candidates = positions.map(([x, y]) => ({ x, y, w, h }));
      const ink = heading ? groupColor(paint, p.group) : prominent ? paint.ink : paint.muted;
      let place = candidates.find(box => fits(box) && !links.some(([a, b]) => crossesLabel(a, b, box)));
      if (!place && links.length) place = candidates.find(fits);
      if (!place && maxWidth === 184 && (branch || (heading && !leaders.has(p) && p.degree >= 4))) {
        place = offsetCaption(p, w, h, font, fits, occupied, ink);
      }
      if (!place) continue;
      occupied.push(place);
      const glyphs = lines.map((row, i) => {
        const secondary = branch && i === 1;
        return text(round(place.x + w / 2), round(place.y + 3 + line * (i + .8)),
          row, round(secondary ? font * .9 : font), secondary ? paint.muted : ink,
          secondary ? 460 : heading ? 700 : prominent ? 540 : 460, "middle");
      }).join("");
      if (heading) return `<g class="group-name" data-caption-for="${p.node.number}" pointer-events="none" stroke="${paint.canvas}" stroke-width="4" paint-order="stroke">${place.guide || ""}${glyphs}</g>`;
      return `<g class="map-label" paint-order="stroke" stroke="${paint.canvas}" stroke-width="${round(font * .36)}" stroke-linejoin="round">${place.guide || ""}${glyphs}</g>`;
    }
    return "";
  }

  const names = new Map(), placed = new Set();
  let headings = "";
  if (constellation && tuning.groupLabels) {
    for (const p of [...heads].slice(0, 20)) {
      if (!p.degree || (points.length >= 26 && scene.rows[p.group - 1].members.length < 3)) continue;
      const glyphs = caption(p, true);
      if (!glyphs) continue;
      placed.add(p);
      headings += glyphs;
    }
  }
  for (const p of priority) {
    if (names.size + leaders.size >= tuning.labels) break;
    if (leaders.has(p) || placed.has(p)) continue;
    const glyphs = caption(p, false);
    if (glyphs) names.set(p, glyphs);
  }
  return { names, headings };
}

export function networkLeaders(scene, selection) {
  const leaders = new Map();
  const limit = (selection.tuning || defaults).labels;
  if (scene.pose?.bundle?.rank && limit > 0) {
    const { hub, rank } = scene.pose.bundle;
    leaders.set(scene.byId.get(hub.id), rank);
  } else if (scene.points.length >= 25 && selection.layout !== "radial" && limit > 0) {
    const top = scene.points.filter(p => p.degree >= 3 && (p.baseRadius ?? p.r) >= 9).sort((a, b) => b.degree - a.degree);
    top.slice(0, Math.min(3, limit)).forEach((p, i) => leaders.set(p, i + 1));
  }
  return leaders;
}

export function leaderInfo(graph, p, layout) {
  const group = layout === "constellation" ? "" : `G${p.group} · `;
  return `#${p.node.number} · ` + group + neighborhoodCounts(words(graph), p.degree, p.links).join(" · ");
}

function leadersKey(graph, scene, leaders, paint, layout) {
  if (!leaders.size) return "";
  const y = scene.height + 13;
  const width = (scene.width - 48) / leaders.size;
  let key = "";
  for (const [p, rank] of leaders) {
    const x = 24 + width * (leaders.size === 1 ? 0 : rank - 1);
    const name = wrap(p.node.display, width - 62, 14, 2);
    const info = leaderInfo(graph, p, layout), color = groupColor(paint, p.group);
    key += `<g data-jump="${p.node.number}"><title>${escape(p.node.display)} · ${info}</title>`
      + rect(x, y, width - 8, 74, paint.raised)
      + circle(x + 23, y + 22, 12, `fill="${landmarkFill(paint, color)}"`)
      + text(round(x + 23), y + 26, "ABC"[rank - 1], 12, landmarkInk(paint, color), 750, "middle")
      + text(round(x + 45), y + 26, info, Math.min(13, (width - 60) / sizeOf(info)), paint.muted, 600)
      + name.map((line, i) => text(round(x + 45), y + 46 + i * 17, line, 14, paint.ink, 650)).join("") + "</g>";
  }
  return key;
}

export function networkLayout(graph, selection, framed, paint) {
  const scene = positionsFor(selection), config = selection.tuning || defaults;
  const scaleType = framed ? 1 : selection.scaleType || 1;
  const tuning = { ...config, scaleType, labelSize: config.labelSize * scaleType,
    groupSize: Math.min(22, config.groupSize * scaleType) };
  const { width, height, points } = scene;
  const base = guides(graph, scene, paint, tuning);
  const leaders = networkLeaders(scene, selection);
  const bundles = groupsFor(selection.edges);
  // Repeated records can share one route. Keep full arrowheads for thick lines.
  const compactTips = bundles.length > 80 && tuning.arrows === "all" && tuning.weight <= 150;
  let content = base.content + networkLinks(graph, selection, scene, paint, tuning, framed, leaders, bundles, compactTips);
  const titles = captions(scene, selection, base.occupied, leaders, paint, tuning);
  content += starInks(paint) + titles.headings;
  const layers = scene.floating ? [...points].sort((a, b) => (a.depth || 0) - (b.depth || 0)) : points;
  for (const p of layers) {
    const { x, y, node } = p;
    const r = radiusOf(p, leaders, points.length);
    const tone = scene.pose && p.degree
      ? ` opacity="${distanceInk(p.depth, scene.width, tuning.atmosphere).dot.toFixed(3)}"` : "";
    const group = p.group && selection.layout !== "constellation" ? `G${p.group}` : "";
    const name = [node.display, node.gitBranch, group, node.source].filter(Boolean).join(" · ");
    const color = groupColor(paint, p.group);
    content += `<g data-node="${node.number}" data-group="${p.group}" class="star"><title>${escape(name)}</title>`;
    const ticks = leaders.has(p) ? ' pathLength="100" stroke-dasharray="19 6" stroke-dashoffset="-3" stroke-linecap="round"' : "";
    if (framed && node.id === (selection.highlight || selection.initial)) {
      content += circle(x, y, r + 3, `fill="none" stroke="${paint.clay}" stroke-width="${ticks ? 1.75 : 2.5}"${ticks}`);
    }
    if (!framed) content += circle(x, y, r + 4, `class="sight" fill="none" stroke="${paint.clay}" stroke-width="${ticks ? 1.75 : 2}"${ticks}`);
    content += circle(x, y, Math.max(p.r + 3, points.length < 25 ? 10 * scaleType : 11), 'fill="transparent"')
      + dot(p, r, color, paint, leaders.has(p), tone)
      + (leaders.has(p) ? text(round(x), round(y + Math.min(r, 12 * scaleType) * .34),
        "ABC"[leaders.get(p) - 1], Math.min(r * 1.04, 12 * scaleType), landmarkInk(paint, color), 750, "middle") : "")
      + (p.pinned ? circle(x, y - r - 3, 2.7, `fill="${paint.clay}" stroke="${paint.canvas}"`) : "")
      + (titles.names.get(p) || "") + "</g>";
  }
  const bounds = framed ? sceneBounds(scene) : { left: 0, top: 0, width, height };
  const scale = Math.min(1, 1080 / bounds.width);
  const frame = { width: Math.min(bounds.width, 1080), height: Math.ceil(bounds.height * scale) };
  content = `<svg class="sky" width="${frame.width}" height="${frame.height}" viewBox="${bounds.left} ${bounds.top} ${bounds.width} ${bounds.height}" overflow="hidden">${content}</svg>`;
  if (framed) content += leadersKey(graph, frame, leaders, paint, selection.layout);
  return { compactTips, width: frame.width, height: frame.height + (framed && leaders.size ? 106 : 0), content, annotations: [] };
}
