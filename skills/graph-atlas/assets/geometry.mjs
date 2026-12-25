/* Deterministic spatial projections. No coordinates ever create a relation. */
import { hub, isNetwork, neighborSets, chronological } from "./model.mjs";
import { defaults } from "./tuning.mjs";
import { inSpace, lensFor } from "./space.mjs";

const golden = Math.PI * (3 - Math.sqrt(5));
const tau = 2 * Math.PI;

// One local modularity pass, repeated to a fixed point or a bounded iteration
// count. Use one undirected vote per distinct pair, ignoring self-links. The
// original directed evidence is used separately when drawing and navigating.
function communities(points, resolution) {
  const masses = points.map(p => p.degree);
  const total = masses.reduce((a, b) => a + b, 0);
  points.forEach((p, i) => { p.group = i; });
  for (let pass = 0; total && pass < 16; pass++) {
    let moved = false;
    for (const p of points) {
      const counts = new Map([[p.group, 0]]);
      for (const n of p.adjacent) counts.set(n.group, (counts.get(n.group) || 0) + 1);
      masses[p.group] -= p.degree;
      let best = p.group, score = -Infinity;
      for (const [key, count] of counts) {
        const next = count - resolution * masses[key] * p.degree / total;
        if (next > score + 1e-9) { best = key; score = next; }
      }
      moved ||= best !== p.group;
      p.group = best;
      masses[best] += p.degree;
    }
    if (!moved) break;
  }
  const members = new Map();
  for (const p of points) {
    if (!members.has(p.group)) members.set(p.group, []);
    members.get(p.group).push(p);
  }
  const groups = [...members.values()].sort((a, b) => b.length - a.length);
  groups.forEach((group, i) => {
    group.sort((a, b) => b.degree - a.degree);
    for (const p of group) p.group = i + 1;
  });
  return groups;
}

// Pack larger disks first, then find a non-overlapping seat near the center.
// This keeps disconnected components apart without drawing artificial links.
function pack(disks, gap) {
  const placed = [];
  // Equal disks can start at the last tried position: every earlier one
  // is still occupied. Scale the sampling step for many small components.
  let start = 0, last = 0;
  const step = disks.length > 80 ? disks.at(-1).r * .65 : 16;
  for (const disk of disks) {
    if (last !== disk.r) start = 0;
    last = disk.r;
    for (let i = start; ; i++) {
      const radius = Math.sqrt(i) * step;
      const x = Math.cos(i * golden) * radius * 1.62;
      const y = Math.sin(i * golden) * radius;
      if (placed.every(b => (x - b.x) ** 2 + (y - b.y) ** 2 >= (disk.r + b.r + gap) ** 2)) {
        Object.assign(disk, { x, y });
        placed.push(disk);
        start = i + 1;
        break;
      }
    }
  }
}

function clusterLayout(groups, tuning) {
  const disks = groups.filter(g => g[0].degree).map(members => {
    // The two largest dots occupy the tightest center-to-first-ring gap.
    const pitch = Math.max(members.length <= 8 ? 39 : 29, members[0].r + (members[1]?.r || 0) + 8);
    return { members, r: 48 + pitch * Math.sqrt(members.length) };
  });
  pack(disks, tuning.gap);
  for (const disk of disks) {
    disk.members.forEach((p, i) => {
      const radius = (disk.r - 40) * Math.sqrt(i / disk.members.length);
      p.x = disk.x + radius * Math.cos(i * golden);
      p.y = disk.y + radius * Math.sin(i * golden) + 8;
    });
  }
  return disks;
}

// Layout depth uses unordered shortest steps. Each disconnected component
// starts at its own highest-degree object, unless a focus belongs to it.
function depthBands(points, focus) {
  const roots = [...points].sort((a, b) => b.degree - a.degree);
  const anchor = points.find(p => p.node.id === focus);
  if (anchor) roots.unshift(anchor);
  for (const root of roots) {
    if (root.layer !== undefined) continue;
    root.layer = 0;
    const queue = [root];
    for (const p of queue) {
      for (const n of p.adjacent) {
        if (n.layer !== undefined) continue;
        n.layer = p.layer + 1;
        queue.push(n);
      }
    }
    const mid = queue.at(-1).layer / 2;
    for (const p of queue) p.band = p.layer - mid;
  }
}

// A cluster keeps its neighbors as we move from a disk to separate vertical
// columns. Depth is a layout constraint. It never edits the directed graph.
function groupTargets(groups, extent, t) {
  const disks = groups.map(members => ({ members, r: Math.sqrt(members.length) * 22 + 19 }));
  // Blend the restoring forces, not the target and its stiffness separately.
  // Otherwise a stronger horizontal spring first widens a dense community.
  const kx = .12 * (1 - t) + .70 * t, ky = .17 * (1 - t) + .40 * t;
  pack(disks, 18);
  const minX = Math.min(...disks.map(g => g.x - g.r)), maxX = Math.max(...disks.map(g => g.x + g.r));
  const minY = Math.min(...disks.map(g => g.y - g.r)), maxY = Math.max(...disks.map(g => g.y + g.r));
  const cx = (maxX + minX) / 2, cy = (maxY + minY) / 2;
  const w = extent.width, h = extent.scene;
  const width = Math.min(w * .94, w * (.42 + .16 * groups.length));
  const ordered = [...disks].sort((a, b) => a.x - b.x || a.y - b.y);
  const sum = ordered.reduce((s, g) => s + g.r, 0);
  let left = -width / 2;
  for (const disk of ordered) {
    const { members, r } = disk;
    const center = left + width * r / sum / 2;
    left += width * r / sum;
    // Use the group's own link distances so unrelated neighborhoods do not
    // all collapse into a single set of global depth bands.
    const local = new Map([[members[0], 0]]);
    for (const [p, level] of local) {
      for (const q of p.adjacent) if (p.group === q.group && !local.has(q)) local.set(q, level + 1);
    }
    const byLevel = [...members].sort((a, b) => (local.get(a) ?? Infinity) - (local.get(b) ?? Infinity)
      || b.degree - a.degree || a.node.number - b.node.number);
    const rank = new Map(byLevel.map((p, i) => [p, i]));
    const size = members.length;
    const tall = h * Math.min(.85, .18 + Math.sqrt(size) * .129);
    const drift = Math.sin(1.74 * members[0].group) * (h - tall) * .28;
    members.forEach((p, i) => {
      const a = (i + p.group * 3) * golden, radius = .92 * r * Math.sqrt(i / size);
      const horizontal = (disk.x - cx + Math.cos(a) * radius * (1 - t)) / (maxX - minX);
      const y = ((disk.y - cy) + Math.sin(a) * radius) / (maxY - minY);
      const xx = center + Math.cos(a) * Math.min(35, width * r / sum * .25);
      const yy = drift + (rank.get(p) - (size - 1) / 2) / Math.max(1, size - 1) * tall;
      p.tx = (horizontal * w * .76 * .12 * (1 - t) + xx * .70 * t) / kx;
      p.ty = (y * h * .96 * .17 * (1 - t) + yy * .40 * t) / ky;
      p.x = p.tx;
      p.y = p.ty;
      p.vx = p.vy = 0;
    });
  }
  return { kx, ky };
}

function forceLayout(points, groups, tuning, focus, extent) {
  if (!points.length) return;
  const { gravity, attraction, length, repulsion, cohesion, friction, axis, spacing, depthPull } = tuning;
  const t = (tuning.unfold || 0) / 100;
  const { kx, ky } = groupTargets(groups, extent, t);
  const springs = points.flatMap(p => p.adjacent.filter(n => n.node.number < p.node.number).map(n => {
    const stiffness = p.group === n.group ? .00135 * (1 - .75 * t) : .00028 * (1 - .94 * t);
    return [p, n, stiffness * attraction * Math.min(1, 7 / Math.sqrt(p.degree * n.degree))];
  }));
  const steps = points.length > 500 ? 44 : 105;
  const depth = axis !== "free" && depthPull > 0;
  if (depth) depthBands(points, focus);
  const sign = axis === "left" || axis === "up" ? -1 : 1;
  for (let step = 0; step < steps; step++) {
    const temperature = 16 * (1 - step / steps) + .25;
    for (const members of groups) {
      let x = 0, y = 0;
      for (const p of members) { x += p.x; y += p.y; }
      x /= members.length;
      y /= members.length;
      for (const p of members) {
        p.dx = (p.tx - p.x) * kx - p.x * .00049 * gravity
          + (x - p.x) * .00048 * cohesion;
        p.dy = (p.ty - p.y) * ky - p.y * .00055 * gravity
          + (y - p.y) * .00052 * cohesion * (1 - .76 * t);
        if (depth) {
          const rate = depthPull * .0037;
          if (axis === "outward") {
            const d = Math.hypot(p.x, p.y) || 1;
            p.dx += (p.x / d * p.layer * spacing - p.x) * rate;
            p.dy += (p.y / d * p.layer * spacing - p.y) * rate;
          } else if (axis === "left" || axis === "right") {
            p.dx += (p.band * sign * spacing - p.x) * rate;
          } else {
            p.dy += (p.band * sign * spacing - p.y) * rate;
          }
        }
      }
    }
    // Sweep on large graphs. Ignore only the very soft far field there.
    const order = points.length > 350 ? [...points].sort((p, q) => p.x - q.x) : points;
    for (let i = 1; i < order.length; i++) {
      const p = order[i];
      for (let j = i - 1; j >= 0; j--) {
        const q = order[j], dx = p.x - q.x, dy = p.y - q.y;
        if (order !== points && dx > 180) break;
        const d2 = dx * dx + dy * dy || .1;
        if (order !== points && d2 > 32400) continue;
        const strength = 1.8 * repulsion / (d2 * (1 + d2 / 7000));
        p.dx += dx * strength; p.dy += dy * strength;
        q.dx -= dx * strength; q.dy -= dy * strength;
      }
    }
    for (const [a, b, stiffness] of springs) {
      const dx = b.x - a.x, dy = b.y - a.y;
      const k = stiffness * (1 - length / (Math.hypot(dx, dy) || 1));
      a.dx += dx * k; a.dy += dy * k;
      b.dx -= dx * k; b.dy -= dy * k;
    }
    for (const p of points) {
      const vx = p.dx + p.vx * (1 - friction / 100);
      const vy = p.dy + p.vy * (1 - friction / 100);
      const scale = Math.min(1, temperature / (Math.hypot(vx, vy) || 1));
      p.vx = vx * scale; p.vy = vy * scale;
      p.x += p.vx; p.y += p.vy;
    }
  }
}

// A sideways session is a reading of recorded membership. Inspect full
// incident evidence too: filters cannot make a shared activity look private.
export function sessionBundle(view, id, edges = view.base?.edges || view.edges) {
  if (view.layout !== "constellation" || view.comparing || !id) return;
  const group = view.memberships?.get(id);
  if (!group || view.omitted.has(group) || (view.locked != null && group !== view.locked)) return;
  const nodes = view.nodes.filter(n => view.memberships.get(n.id) === group);
  const hub = nodes.find(n => n.kind === "session");
  const events = nodes.filter(n => n.kind === "event");
  if (!hub || !events.length || events.length + 1 !== nodes.length) return;
  const ids = new Set(nodes.map(n => n.id));
  const seen = new Set();
  for (const e of edges) {
    if (!ids.has(e.from) && !ids.has(e.to)) continue;
    if (e.from !== hub.id || !ids.has(e.to) || e.to === hub.id || e.label !== "contains"
        || e.directed === false || !["observed", "confirmed"].includes(e.status)) return;
    seen.add(e.to);
  }
  const visible = new Set(view.edges.filter(e => e.from === hub.id).map(e => e.to));
  if (seen.size !== events.length || !events.every(n => visible.has(n.id))) return;
  const byTime = events.every(n => n.at);
  return { hub, group, byTime, events: byTime ? chronological(events) : events.sort((a,b) => a.number - b.number) };
}

// Only exact membership stars qualify. Shared references, inferred links,
// several owners or a different resolution must not masquerade as sessions.
function spreadSessions(groups, selection, extent, tuning) {
  if (tuning.axis !== "free" || !groups.length || !tuning.unfold) return;
  const sessions = new Set(selection.nodes.filter(n => n.kind === "session").map(n => n.id));
  if (!sessions.size || !selection.edges.every(e => sessions.has(e.from) && e.label === "contains"
    && e.directed !== false && (e.status === "observed" || e.status === "confirmed"))) return;
  if (!groups.every(([hub, ...events]) => sessions.has(hub.node.id) && hub.degree === events.length
    && events.every(p => p.node.kind === "event" && p.degree === 1 && p.adjacent[0] === hub))) return;
  const columns = [...groups].sort((a, b) => a[0].node.number - b[0].node.number);
  const lane = extent.width * .978 / columns.length;
  const t = (tuning.unfold / 100) ** 2;
  const most = Math.max(...columns.map(g => g.length - 1));
  columns.forEach(([hub, ...events], column) => {
    const center = (column + .5 - columns.length / 2) * lane;
    const height = extent.scene * (.30 + .445 * Math.pow(events.length / most, .72));
    const top = -extent.scene * .38;
    function align(p, x, y) {
      p.x += (center + x - p.x) * t;
      p.y += (top + y - p.y) * t;
    }
    align(hub, 0, 0);
    if (t > .8) hub.columnWidth = lane;
    events.sort((a, b) => a.node.number - b.node.number);
    events.forEach((p, i) => {
      const u = (i + .6) / events.length;
      const side = i % 2 ? 1 : -1;
      const taper = .5 + .5 * Math.sin(Math.PI * u);
      const reach = Math.min(52, lane * .345) * taper * (.74 + .25 * Math.sin(i * golden + column));
      const flutter = Math.min(7, 3 + .02 * tuning.repulsion);
      align(p, side * reach + flutter * Math.sin(5 * u + column) + flutter * Math.sin(i * golden),
        38 + u * (height - 38));
    });
  });
}

function radialLayout(points, distance, tuning) {
  const layers = [];
  for (const p of points) {
    p.hop = distance.get(p.node.id);
    (layers[p.hop] ||= []).push(p);
  }
  const rings = [0];
  // A filtered group can remove every object on an intermediate ring.
  // Keep that ring so the radii still describe the original traversal.
  for (let hop = 0; hop < layers.length; hop++) {
    const layer = layers[hop] || [];
    if (hop) {
      // Keep descendants near the bearings of their closest parents.
      for (const p of layer) {
        const parents = p.adjacent.filter(n => n.hop === hop - 1);
        p.bearing = Math.atan2(parents.reduce((s, n) => s + n.y, 0), parents.reduce((s, n) => s + n.x, 0));
      }
      layer.sort((a, b) => a.bearing - b.bearing || a.group - b.group || b.degree - a.degree);
      const diameter = Math.max(46, ...layer.map(p => 2 * p.r + 10));
      const radius = diameter / (2 * Math.sin(Math.PI / Math.max(2, layer.length)));
      rings.push(Math.max(rings[hop - 1] + Math.max(diameter, 62 + tuning.spacing * .66), radius));
    }
    layer.forEach((p, i) => {
      const angle = layer.length === 1 ? (p.bearing || 0) : tau * (i + .5) / layer.length - Math.PI;
      p.x = rings[hop] * Math.cos(angle);
      p.y = rings[hop] * Math.sin(angle);
    });
  }
  const outer = Math.ceil(rings.at(-1));
  const width = Math.max(800, 2 * outer + 350), height = Math.max(470, 2 * outer + 170);
  for (const p of points) { p.x += width / 2; p.y += height / 2; }
  return { width, height, rings: rings.slice(1) };
}

function fieldSize(count, active) {
  return { width: Math.max(900, Math.sqrt(count) * 80), scene: active ? Math.max(490, Math.sqrt(active) * 50) : 0 };
}

function frameNetwork(points, disks, clustered) {
  // Use a fixed field of view for forces. Re-fitting both axes cancels gravity and tension.
  const isolated = points.filter(p => !p.degree);
  const shapes = disks.length ? disks : points.filter(p => p.degree);
  const area = points.length - isolated.length;
  let { width, scene } = fieldSize(points.length, area);
  if (clustered && shapes.length) {
    const left = Math.min(...shapes.map(p => p.x - p.r)), top = Math.min(...shapes.map(p => p.y - p.r));
    const dx = Math.max(...shapes.map(p => p.x + p.r)) - left;
    const dy = Math.max(...shapes.map(p => p.y + p.r)) - top;
    width = Math.max(width, dx + 96);
    scene = Math.max(scene, dy + 80);
    for (const p of [...points, ...disks]) if (p.degree !== 0) {
      p.x += width / 2 - left - dx / 2;
      p.y += scene / 2 - top - dy / 2;
    }
  } else if (area) {
    for (const p of shapes) {
      p.x = Math.min(width - 40, Math.max(40, p.x + width / 2));
      p.y = Math.min(scene - 40, Math.max(40, p.y + scene / 2));
    }
    separate(shapes, width, scene);
  }
  const unit = Math.max(1, width / 1080);
  const slots = Math.max(1, Math.floor((width - 64) / (isolated.length > 40 ? 52 : 160 * unit)));
  isolated.forEach((p, i) => {
    p.x = 48 + (i % slots + .5) * (width - 96) / slots;
    p.y = scene + 65 * unit + Math.floor(i / slots) * 56;
  });
  const height = scene + (isolated.length ? 52 * unit + Math.ceil(isolated.length / slots) * 56 : 0);
  return { width: Math.ceil(width), height: Math.ceil(height), isolated, scene };
}

// Relax local collisions after fitting the force field to its final frame.
function separate(points, width, height) {
  for (let pass = 0; pass < 18; pass++) {
    let moved = false;
    const buckets = new Map();
    for (const a of points) {
      const u = Math.floor(a.x / 64), v = Math.floor(a.y / 64);
      for (let x = u - 1; x <= u + 1; x++) {
        for (let y = v - 1; y <= v + 1; y++) {
          for (const b of buckets.get(x * 10000 + y) || []) {
            const dx = a.x - b.x, dy = a.y - b.y;
            const d = Math.hypot(dx, dy), min = a.r + b.r + 5;
            if (d >= min - .1) continue;
            const shift = (min - d) / 2;
            const sx = d ? dx / d * shift : shift, sy = d ? dy / d * shift : 0;
            a.x += sx; a.y += sy; b.x -= sx; b.y -= sy;
            moved = true;
          }
        }
      }
      const key = u * 10000 + v;
      if (!buckets.has(key)) buckets.set(key, []);
      buckets.get(key).push(a);
    }
    if (!moved) return;
    for (const p of points) {
      const pad = Math.max(40, p.r + 10);
      p.x = Math.max(pad, Math.min(width - pad, p.x));
      p.y = Math.max(pad, Math.min(height - pad, p.y));
    }
  }
  reserveSpace([...points].sort((a, b) => b.r - a.r), { width, height });
}

// Strong attraction, large dots and user pins can leave collisions. Keep the
// earlier points and move later ones to the nearest vacant spiral sample.
function reserveSpace(points, { width, height, block }) {
  const occupied = new Map();
  const cell = Math.max(...points.map(p => p.r * 2)) + 10;
  function free(point, x, y) {
    if (width !== undefined && (x < point.r + 6 || x > width - point.r - 6 || y < point.r + 6 || y > height - point.r - 6)) return false;
    const u = Math.floor(x / cell), v = Math.floor(y / cell);
    for (let a = u - 1; a <= u + 1; a++) {
      for (let b = v - 1; b <= v + 1; b++) {
        for (const p of occupied.get(a * 10000 + b) || []) {
          if ((x - p.x) ** 2 + (y - p.y) ** 2 < (point.r + p.r + 4) ** 2) return false;
        }
      }
    }
    return true;
  }
  for (const point of points) {
    // The dragged block is ordered last. Seek one nearby opening before
    // separating individual centers in a crowded or foreshortened view.
    if (point === block?.[0]) {
      for (let i = 0; i < 128; i++) {
        const d = 3 * Math.sqrt(i), dx = d * Math.cos(i * golden), dy = d * Math.sin(i * golden);
        if (!block.every(p => free(p, p.x + dx, p.y + dy))) continue;
        for (const p of block) { p.x += dx; p.y += dy; }
        break;
      }
    }
    for (let i = 0; i < 4096; i++) {
      const d = (point.r + 4) * Math.sqrt(i);
      const x = point.x + d * Math.cos(i * golden), y = point.y + d * Math.sin(i * golden);
      if (!free(point, x, y)) continue;
      point.x = x; point.y = y;
      break;
    }
    const key = Math.floor(point.x / cell) * 10000 + Math.floor(point.y / cell);
    if (!occupied.has(key)) occupied.set(key, []);
    occupied.get(key).push(point);
  }
}
// Keep a directly pickable center even when a pin lands exactly on another
// point. Resolve contacts in the viewing plane without imposing a frame.
function clearContacts(scene, space) {
  if (!scene.floating) return;
  const disks = [];
  for (const p of scene.points) {
    if (!p.degree) continue;
    // A release onto another group is not a link. Leave fixed and
    // untouched centers in place and give the dropped point the free slot.
    const priority = p.pinned ? 2 : !space.offsets.has(p.node.id) ? 1 : space.rigid?.has(p.node.id) ? -1 : 0;
    const ink = scene.points.length < 25 ? .74 : Math.min(.77, .34 + .023 * p.degree);
    disks.push({ point: p, priority, x: p.x, y: p.y, r: Math.max(4, p.r * ink) });
  }
  if (!disks.length) return;
  disks.sort((a, b) => b.priority - a.priority || b.r - a.r);
  const block = space.rigid && disks.filter(d => d.priority < 0);
  reserveSpace(disks, { block });
  let bottom = 0;
  const lens = lensFor(scene, space);
  for (const { point: p, x, y } of disks) {
    if (p.x !== x || p.y !== y) {
      p.correction = lens.lift(x - p.x, y - p.y, p.factor);
      for (const axis of ["x", "y", "z"]) p.world[axis] += p.correction[axis];
      p.x = x; p.y = y;
    }
    bottom = Math.max(bottom, p.y + p.r);
  }
  // The isolation strip is a separate list. A low orbit or free drag must
  // never imply that a connected point is a member of that list.
  if (scene.isolated.length && bottom + 22 > scene.scene) {
    scene.trayShift = Math.ceil(bottom + 22 - scene.scene);
    for (const p of scene.isolated) p.y += scene.trayShift;
  }
}
function pointsFor(selection) {
  const neighbors = neighborSets(selection.nodes, selection.edges);
  const points = selection.nodes.map(node => ({ node, degree: neighbors.get(node.id).size, links: 0 }));
  const byId = new Map(points.map(p => [p.node.id, p]));
  for (const e of selection.edges) {
    byId.get(e.from).links++;
    if (e.from !== e.to) byId.get(e.to).links++;
  }
  for (const p of points) p.adjacent = [...neighbors.get(p.node.id)].map(id => byId.get(id));
  return { points, byId };
}

// Members are already sorted by distinct neighbor count. Break ties without
// reordering the points used for placement. Prefer a session on equal degree.
function representative(members) {
  const tied = members.filter(p => p.degree === members[0].degree);
  tied.sort((a, b) => Number(b.node.kind === "session") - Number(a.node.kind === "session")
    || (a.node.id < b.node.id ? -1 : a.node.id > b.node.id ? 1 : 0));
  return tied[0].node;
}

// Freeze both membership and names before masking. Hiding a neighboring
// group can change visible degree, but must not rename the remaining rows.
const partitions = new WeakMap();
function partition(base, resolution) {
  const previous = partitions.get(base);
  if (previous?.resolution === resolution) return previous;
  const { points } = pointsFor(base);
  const clusters = communities(points.filter(p => p.degree), resolution);
  const rows = clusters.map((members, i) => ({
    group: i + 1, members,
    representative: base.layout === "constellation" ? representative(members) : members[0].node
  }));
  const isolates = points.filter(p => !p.degree);
  if (isolates.length) rows.push({ group: 0, members: isolates });
  const memberships = new Map();
  for (const row of rows) {
    for (const p of row.members) memberships.set(p.node.id, row.group);
  }
  const result = { resolution, rows, memberships };
  partitions.set(base, result);
  return result;
}

export function present(base, theme, tuning = defaults, hidden = [], pins = new Map()) {
  const view = { ...base, theme, tuning };
  if (!isNetwork(base.layout) || !base.nodes.length) return view;
  const { rows, memberships } = partition(base, tuning.resolution);
  const locked = memberships.get(base.focus);
  const comparing = Boolean(base.options?.to || base.options?.shared);
  const omitted = new Set(comparing ? [] : hidden.filter(id => id !== locked));
  Object.assign(view, { rows, memberships, locked, comparing, omitted, pins, base });
  if (omitted.size) {
    const visible = id => !omitted.has(memberships.get(id));
    view.nodes = base.nodes.filter(n => visible(n.id));
    view.edges = base.edges.filter(e => visible(e.from) && visible(e.to));
    if (!visible(base.initial)) view.initial = undefined;
  }
  if (view.nodes.length) view.highlight = view.initial || hub(view.nodes, view.edges);
  return view;
}

function scalePoints(points, layout, tuning) {
  const scale = points.length < 15 && layout !== "clusters" ? 1.4 : points.length > 300 ? .72 : 1;
  for (const p of points) {
    p.r = Math.max(2.6, scale * tuning.size / 100 * Math.min(18, 4.5 + Math.sqrt(p.degree) * 2.2));
  }
}

const layouts = new WeakMap(), projections = new WeakMap();
export function pinnedPoint(p, pin, scene) {
  const clamp = (fraction, extent) => Math.max(p.r + 7, Math.min(extent - p.r - 7, fraction * extent));
  return { ...p, pinned: true, x: clamp(pin.x, scene.width), y: clamp(pin.y, scene.scene) };
}

export function positionsFor(selection) {
  const { layout, distance, tuning = defaults } = selection;
  const { resolution, size, gap, spacing, depthPull, axis, repulsion, attraction, length, gravity, cohesion, friction } = tuning;
  const key = JSON.stringify([tuning.unfold, resolution, size, gap, spacing, depthPull, axis, repulsion, attraction, length,
    gravity, cohesion, friction, [...(selection.omitted || [])]]);
  const base = selection.base || selection;
  let scene = layouts.get(base);
  if (scene?.key !== key) {
    const { points, byId } = pointsFor(selection);
    const { rows, memberships } = selection.memberships ? selection : partition(selection, resolution);
    const sets = new Map();
    for (const p of points) {
      p.group = memberships.get(p.node.id);
      if (!p.degree) continue;
      if (!sets.has(p.group)) sets.set(p.group, []);
      sets.get(p.group).push(p);
    }
    const groups = [...sets.values()].sort((a, b) => a[0].group - b[0].group);
    for (const group of groups) group.sort((a, b) => b.degree - a.degree
      || Number(b.node.kind === "session") - Number(a.node.kind === "session"));
    scalePoints(points, layout, tuning);
    const disks = layout === "clusters" ? clusterLayout(groups, tuning) : [];
    if (layout === "constellation") {
      const connected = points.filter(p => p.degree);
      const extent = fieldSize(points.length, connected.length);
      forceLayout(connected, groups, tuning, selection.focus || selection.initial, extent);
      spreadSessions(groups, selection, extent, tuning);
    }
    const bounds = layout === "radial" ? radialLayout(points, distance, tuning)
      : frameNetwork(points, disks, layout === "clusters");
    scene = { ...bounds, points, groups, byId, disks, rows, key };
    layouts.set(base, scene);
  }
  if (layout !== "constellation") return scene;
  if (selection.space) {
    const last = projections.get(selection);
    if (last?.layout === scene && last.pose === selection.space && last.pins === selection.pins) return last.result;
    const result = inSpace(scene, selection.space, selection.pins);
    clearContacts(result, selection.space);
    projections.set(selection, { layout: scene, pose: selection.space, pins: selection.pins, result });
    return result;
  }
  if (!selection.pins?.size) return scene;
  // Keep pins in normalized coordinates. A pin displaces its direct neighbors by a bounded spring response.
  const points = scene.points.map(p => {
    const pin = selection.pins.get(p.node.id);
    if (!p.degree || !pin) return { ...p };
    return pinnedPoint(p, pin, scene);
  });
  const connected = points.filter(p => p.degree);
  const offsets = new Map();
  for (const p of connected) {
    if (!p.pinned) continue;
    const original = scene.byId.get(p.node.id);
    for (const q of original.adjacent) {
      const offset = offsets.get(q.node.id) || { x: 0, y: 0, count: 0 };
      offset.x += p.x - original.x;
      offset.y += p.y - original.y;
      offset.count++;
      offsets.set(q.node.id, offset);
    }
  }
  for (const p of connected) {
    const offset = offsets.get(p.node.id);
    if (!offset || p.pinned) continue;
    const follow = attraction / (attraction + 45 * (1 + p.degree)) / offset.count;
    p.x += offset.x * follow;
    p.y += offset.y * follow;
  }
  connected.sort((a, b) => Number(!!b.pinned) - Number(!!a.pinned) || b.r - a.r);
  reserveSpace(connected, { width:scene.width, height:scene.scene });
  const byId = new Map(points.map(p => [p.node.id, p]));
  const groups = scene.groups.map(members => members.map(p => byId.get(p.node.id)));
  return { ...scene, points, byId, groups };
}
