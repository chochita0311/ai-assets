// A unit quaternion rotates the scene in screen coordinates. A turn about
// the visible horizontal axis is still horizontal after crossing either pole.
// Neither a camera pose nor a displacement becomes part of the source graph.
export const frontView = () => ({ rotation: [1, 0, 0, 0], tilted: false, offsets: new Map() });

export function turn(space, dx, dy, roll = 0) {
  const degrees = Math.hypot(dx, dy, roll);
  if (!degrees) return space;
  const angle = degrees * Math.PI / 360, k = Math.sin(angle) / degrees;
  const [a, b, c, d] = space.rotation;
  const w = Math.cos(angle), x = -dy * k, y = dx * k, z = roll * k;
  const q = [w*a - x*b - y*c - z*d, w*b + x*a + y*d - z*c,
    w*c - x*d + y*a + z*b, w*d + x*c - y*b + z*a];
  const length = Math.hypot(...q) * (q[0] < 0 ? -1 : 1);
  const rotation = q.map(v => Math.abs(v) < 1e-12 ? 0 : v / length);
  return { ...space, rotation, tilted: !!(rotation[1] || rotation[2]) };
}

export function axesFor(space) {
  const [w,x,y,z] = space.rotation;
  return [1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y),
    2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x),
    2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)];
}

// Keep a measurable plan view at the front, including when the page is
// rolled flat. Lift a pointer delta at constant eye depth using R transpose.
export function lensFor(scene, space) {
  const { width, scene: height } = scene;
  const [a,b,c,d,e,f,g,h,i] = axesFor(space);
  const tilt = Math.min(1, Math.hypot(g, h, 1 - i));
  const strength = tilt / (width * 1.19);
  function project(world) {
    const u = world.x - width / 2, v = world.y - height / 2, w = world.z;
    const depth = g*u + h*v + i*w;
    const factor = 1 / Math.max(.56, Math.min(1.7, 1 - strength * depth));
    return { x: width / 2 + (a*u+b*v+c*w)*factor, y: height / 2 + (d*u+e*v+f*w)*factor, factor, depth };
  }
  function lift(dx, dy, factor) {
    return { x: (a*dx + d*dy) / factor, y: (b*dx + e*dy) / factor, z: (c*dx + f*dy) / factor };
  }
  return { project, lift };
}

// Light falloff affects the drawing alone. Keep sight marks, lettering
// and labels at full contrast and give faraway records a visible floor.
export function distanceInk(z, width, power) {
  const signed = Math.tanh(3.9 * (z || 0) / width) * (power || 0) / 100;
  return { dot: 1 + Math.min(0, signed) * .46, light: 1 + signed * .78, link: 1 + Math.min(0, signed) * .6 };
}
const shifted = (a, b) => b ? { x: a.x + b.x, y: a.y + b.y, z: a.z + b.z } : a;
const zero = { x: 0, y: 0, z: 0 };
export function inSpace(scene, space, pins) {
  const lens = lensFor(scene, space);
  const { bundle } = space;
  const order = bundle && new Map(bundle.events.map((n, i) => [n.id, i]));
  // At the 2,000-item limit a six-row fan can put two event centers
  // closer than their contact disks. Add rows before resolving collisions
  // so a sideways reading never silently reverses two successive events.
  const lanes = order && Math.max(6, Math.ceil(14 * (order.size - 1) / (.655 * scene.width)));
  function origin(p, z) {
    if (!bundle) return { x: p.x, y: p.y, z };
    // Roll by a quarter turn to read from a common root on the right.
    // Only the longitudinal coordinate encodes rank. Lanes separate labels.
    const i = order.get(p.node.id), count = order.size;
    const u = (i ?? 0) / Math.max(1, count - 1);
    const row = (i ?? 0) % lanes;
    const lane = lanes === 6 ? [-.5, 1.5, -2.5, 2.5, -1.5, .5][row] : (row / (lanes - 1) - .5) * 5;
    const w = scene.width, h = scene.scene;
    const along = i == null ? -.392 : -.254 + u * .655;
    const across = i == null ? 0 : lane * (.067 + .064 * u) + .012 * Math.cos(6 * u);
    const blend = bundle.spread;
    return { x: p.x + (w / 2 + h * across - p.x) * blend,
      y: p.y + (h / 2 + w * along - p.y) * blend, z };
  }
  const points = scene.points.map(p => {
    if (!p.degree) return { ...p };
    const pin = pins?.get(p.node.id);
    const depth = (.167 * Math.sin(p.group * 2.4) + .087 * Math.sin(p.node.number * 1.58 + p.group)) * scene.width;
    const world = pin ? { x: pin.x * scene.width, y: pin.y * scene.scene, z: pin.z ?? depth }
      : shifted(origin(p, depth), space.offsets.get(p.node.id));
    const projected = lens.project(world);
    return { ...p, world, ...projected, pinned: !!pin, baseRadius: p.r, r: p.r * projected.factor };
  });
  const byId = new Map(points.map(p => [p.node.id, p]));
  const groups = scene.groups.map(group => group.map(p => byId.get(p.node.id)));
  const isolated = points.filter(p => !p.degree);
  return { ...scene, points, byId, groups, isolated, pose: space,
    floating: !!(bundle || space.offsets.size || pins?.size || space.rotation[0] !== 1) };
}

// Measured in the current SVG coordinate system. The reader can pan beyond the
// initial rectangle. A standalone figure must still contain every projection.
export function sceneBounds(scene) {
  let left = 0, top = 0, right = scene.width, bottom = scene.height + (scene.trayShift || 0);
  if (scene.floating) for (const p of scene.points) {
    if (!p.degree) continue;
    const margin = p.r + 54;
    left = Math.min(left, Math.floor(p.x - margin));
    right = Math.max(right, Math.ceil(p.x + margin));
    top = Math.min(top, Math.floor(p.y - margin));
    bottom = Math.max(bottom, Math.ceil(p.y + margin));
  }
  return { left, top, right, bottom, width: right - left, height: bottom - top };
}

// Build an acyclic outward traversal of the displayed links. Pinned points
// are anchors. Proximity and color cannot transfer force without a link.
export function pullPlan(scene, root, mode, tuning) {
  const plan = new Map();
  const stiffness = tuning.attraction / (tuning.attraction + 68);
  const bind = tuning.cohesion / (tuning.cohesion + 70);
  const limit = Math.min(145, scene.width * .12) * tuning.maxPull / 100;
  function add(p, hops) {
    const mass = Math.sqrt(1 + .14 * (p.degree - 1) + .004 * (p.baseRadius || p.r) ** 2);
    const local = p.group === root.group;
    const transmitted = (local ? .54 + .65 * bind : .44) * stiffness;
    const cap = limit * (local ? 1 : .54) / (mass * Math.max(1, hops));
    plan.set(p.node.id, { p, hops, parents: [], mass, cap,
      direct: !hops, permanent: local && (mode === "pull" || !hops),
      transfer: transmitted / mass, slack: tuning.length * .12,
      recoil: mode !== "pull" || p.pinned ? 0 : (.19 + .13 * stiffness + .07 * Math.min(1, mass - 1)) });
  }
  add(root, 0);
  if (mode === "pin") return plan;
  if (mode === "group") {
    for (const p of scene.points) if (p !== root && !p.pinned && p.group === root.group) add(p, 0);
  }
  // Map iteration visits newly added elements in insertion (breadth-first) order.
  for (const [id, entry] of plan) {
    if (entry.hops >= (mode === "group" ? 1 : 3)) continue;
    for (const neighbor of entry.p.adjacent) {
      const p = scene.byId.get(neighbor.node.id);
      if (p.pinned) continue;
      if (!plan.has(p.node.id)) add(p, entry.hops + 1);
      const child = plan.get(p.node.id);
      if (child.hops !== entry.hops + 1) continue;
      const x = entry.p.x - p.x, y = entry.p.y - p.y;
      child.parents.push({ id, x, y, length: Math.hypot(x,y) });
    }
  }
  return plan;
}

// Each stretched link pulls along its new direction. Shortening a link
// transfers only a small sideways motion. Saturate the resultant once per
// follower so fan-in cannot pull a heavy hub as far as a single small leaf.
export function pullTargets(plan, dx, dy, release = false) {
  const shifts = new Map();
  const distance = Math.hypot(dx, dy);
  for (const [id, entry] of plan) {
    const { direct, recoil, transfer, slack, cap, parents, permanent } = entry;
    if (release && !permanent) { shifts.set(id, { x:0, y:0 }); continue; }
    if (direct) {
      const gain = release && distance ? 1 - Math.min(.88 * cap + 30, distance * recoil) / distance : 1;
      shifts.set(id, { x:dx * gain, y:dy * gain });
      continue;
    }
    let x = 0, y = 0;
    for (const link of parents) {
      const source = shifts.get(link.id);
      const u = link.x + source.x, v = link.y + source.y;
      const length = Math.hypot(u,v);
      const strain = Math.max(0, length - link.length - slack) / (length || 1);
      x += .20 * source.x + .80 * strain * u;
      y += .20 * source.y + .80 * strain * v;
    }
    const load = Math.hypot(x,y);
    const effort = transfer * load / Math.sqrt(parents.length);
    const k = cap && load ? cap * Math.tanh(effort / cap) / load : 0;
    shifts.set(id, { x:x * k, y:y * k });
  }
  return shifts;
}

export function placeInSpace(view, scene, plan, dx, dy, mode) {
  const { space } = view, lens = lensFor(scene, space);
  const offsets = new Map(space.offsets), pins = new Map(view.pins);
  const shifts = pullTargets(plan, dx, dy, true);
  for (const [key, { p, direct, permanent }] of plan) {
    const step = shifts.get(key);
    if (!permanent || (!step.x && !step.y)) continue;
    const delta = lens.lift(step.x, step.y, p.factor);
    if (direct && (mode === "pin" || p.pinned)) {
      const position = shifted(p.world, delta);
      pins.set(key, { x: position.x / scene.width, y: position.y / scene.scene, z: position.z });
      offsets.delete(key);
    } else offsets.set(key, shifted(shifted(offsets.get(key) || zero, p.correction), delta));
  }
  // A bridge gives neighboring groups their own response. A free bunch
  // can share a contact correction as long as its members are unpinned.
  const rigid = mode === "group" && [...plan.values()].every(entry => entry.direct && !entry.p.pinned)
    ? new Set(plan.keys()) : null;
  return { space: { ...space, offsets, rigid }, pins };
}

export function springStep(body, goal, dt, rate, damping, limit) {
  const slices = Math.max(1, Math.ceil(dt * 120)), h = dt / slices;
  for (let i = 0; i < slices; i++) {
    body.vx += ((goal.x - body.x) * rate * rate - 2 * damping * rate * body.vx) * h;
    body.vy += ((goal.y - body.y) * rate * rate - 2 * damping * rate * body.vy) * h;
    body.x += body.vx * h;
    body.y += body.vy * h;
    // Under light damping the mass can overshoot a bounded target. While
    // held, clip only outward velocity and keep the tangential swing.
    if (limit?.cap == null) continue;
    const { p, cap } = limit;
    const dx = body.x - p.x, dy = body.y - p.y;
    const distance = Math.hypot(dx, dy);
    if (distance <= cap) continue;
    const x = dx / distance, y = dy / distance;
    body.x = p.x + x * cap;
    body.y = p.y + y * cap;
    const outward = Math.max(0, body.vx * x + body.vy * y);
    body.vx -= x * outward;
    body.vy -= y * outward;
  }
}
