import { test } from "node:test";
import { pullTargets } from "../assets/space.mjs";
import assert from "node:assert/strict";
import { indexGraph, project, scopeLabel, readingGuide } from "../assets/model.mjs";
import { defaults } from "../assets/tuning.mjs";
import { present, positionsFor, sessionBundle } from "../assets/geometry.mjs";
import { draw } from "../assets/diagram.mjs";
import { networkLeaders } from "../assets/network.mjs";
import { frontView, turn, sceneBounds, axesFor, distanceInk, lensFor, pullPlan, placeInSpace, springStep } from "../assets/space.mjs";

function fixture({ extra = [], tuning = {}, layout = "constellation" } = {}) {
  const nodes = [], edges = [];
  for (let i = 0; i < 4; i++) {
    const id = "session" + i;
    nodes.push({ id, label: "Work " + i, kind: "session", source: id });
    for (let j = 0; j < i + 9; j++) {
      const item = id + "-" + j;
      nodes.push({ id: item, label: "Event " + j, kind: "event", source: item });
      edges.push({ from: id, to: item, label: "contains", status: "observed", source: item });
    }
  }
  nodes.push({ id: "lone", label: "Alone", kind: "event", source: "lone" });
  const graph = indexGraph({ view: "map", lang: "en", title: "Membership", summary: "Example", warnings: [],
    nodes, edges: edges.concat(extra) });
  const base = project(graph, { layout, limit: null, direction: "both", depth: 1, verified: false });
  const view = present(base, "night", { ...defaults, ...tuning });
  view.space = frontView();
  return { graph, view };
}
const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-6, `${a} versus ${b}`);
const move = (view, key, dx, dy, mode) => {
  const scene = positionsFor(view);
  const plan = pullPlan(scene, scene.byId.get(key), mode, view.tuning);
  return { ...view, ...placeInSpace(view, scene, plan, dx, dy, mode) };
};

test("front view is neutral, changing either axis projects actual depth, inverse drag recovers screen distance", () => {
  const { graph, view } = fixture();
  assert.doesNotMatch(readingGuide(graph, view), /perspective/);
  assert.match(draw(graph, { ...view, space: turn(view.space, 63, -19) }), /perspective/);
  const original = positionsFor({ ...view, space: undefined });
  const front = positionsFor(view);
  assert.equal(front, positionsFor(view));
  for (const p of front.points) {
    const q = original.byId.get(p.node.id);
    near(p.x, q.x); near(p.y, q.y); near(p.r, q.r);
  }
  for (const [x, y] of [[37, 0], [0, -32], [-92, 70], [154, -140], [3600, 27]]) {
    const pose = turn(view.space, x, y);
    near(Math.hypot(...pose.rotation), 1);
    const next = positionsFor({ ...view, space: pose });
    assert.ok(next.points.some(p => p.factor > 1));
    assert.ok(next.points.some(p => p.factor < 1));
    const lens = lensFor(next, pose);
    for (const p of next.points.filter(p => p.degree)) {
      const delta = lens.lift(78, -14, p.factor);
      const q = lens.project({ x: p.world.x + delta.x, y: p.world.y + delta.y, z: p.world.z + delta.z });
      near(q.x - p.x, 78); near(q.y - p.y, -14); near(p.depth, q.depth);
    }
    assert.ok(next.byId.get("lone").y >= front.byId.get("lone").y);
    assert.deepEqual([...networkLeaders(next, view)].map(([p]) => p.node.id),
      [...networkLeaders(front, view)].map(([p]) => p.node.id));
  }
  assert.equal(view.space.offsets.size, 0);
});

test("a drop can leave the original rectangle, and an exported figure encloses every dot and edge", () => {
  const { graph, view } = fixture();
  const next = move(view, "session0", -1270, 861, "group");
  const scene = positionsFor(next), frame = sceneBounds(scene), svg = draw(graph, next);
  assert.ok(frame.left < 0 && frame.bottom > scene.height);
  assert.ok(svg.includes(`viewBox="${frame.left} ${frame.top} ${frame.width} ${frame.height}"`));
  assert.equal((svg.match(/class="node-dot"/g) || []).length, view.nodes.length);
  assert.equal((svg.match(/class="thread"/g) || []).length, view.edges.length);
  assert.doesNotMatch(svg, /NaN|Infinity|undefined/);
  for (const p of scene.points) {
    assert.ok(p.x - p.r >= frame.left && p.x + p.r <= frame.right);
    assert.ok(p.y - p.r >= frame.top && p.y + p.r <= frame.bottom);
  }
});

test("group drag moves only the chosen group and respects a previously fixed sibling", () => {
  const { view } = fixture();
  const pose = { ...view, space: turn(view.space, -36, 26) };
  const anchored = move(pose, "session1-3", 25, 21, "pin");
  const before = positionsFor(anchored);
  const shifted = move(anchored, "session1-2", 114, -98, "group");
  const after = positionsFor(shifted);
  for (const p of before.points) {
    const q = after.byId.get(p.node.id);
    const moved = p.group === before.byId.get("session1").group && !p.pinned;
    // Projection can separate overlapping hit targets on an oblique view.
    // Verify the displacement before that transient contact correction.
    const beforeContacts = node => {
      if (!node.correction) return node;
      return lensFor(after, shifted.space).project({
        x: node.world.x - node.correction.x, y: node.world.y - node.correction.y, z: node.world.z - node.correction.z
      });
    };
    const position = beforeContacts(q), origin = moved ? p : beforeContacts(p);
    near(position.x - origin.x, moved ? 114 : 0);
    near(position.y - origin.y, moved ? -98 : 0);
    assert.equal(shifted.space.offsets.has(p.node.id), moved);
  }
  assert.equal(shifted.pins.size, 1);
  assert.equal(anchored.space.offsets.size, 0);
  assert.equal(view.pins.size, 0);
  assert.deepEqual(shifted.edges, view.edges);
  assert.deepEqual(shifted.memberships, view.memberships);
});

test("elastic pull keeps a new resting place with a damped overshoot and no implicit pin", () => {
  const { view } = fixture();
  const a = positionsFor(view), next = move(view, "session0", 200, 0, "pull"), b = positionsFor(next);
  const drift = key => b.byId.get(key).x - a.byId.get(key).x;
  assert.ok(drift("session0") < 200 && drift("session0") > drift("session0-1"));
  const followers = a.groups.find(g => g[0].node.id === "session0").slice(1).map(p => drift(p.node.id));
  assert.ok(drift("session0-1") > 0 && Math.max(...followers) < drift("session0") * .58);
  assert.ok(Math.max(...followers) - Math.min(...followers) > 9);
  near(drift("session3"), 0);
  assert.equal(next.pins.size, 0);
  const body = { x: 200, y: 0, vx: 0, vy: 0 }, goal = { x: drift("session0"), y: 0 };
  let overshoot = 0;
  for (let i = 0; i < 100; i++) {
    springStep(body, goal, 1 / 60, 14, .49);
    overshoot = Math.max(overshoot, goal.x - body.x);
  }
  assert.ok(overshoot > 1 && overshoot < 15);
  assert.ok(Math.abs(body.x - goal.x) < .01);
});

test("only supported event membership stars receive the vertical session arrangement", () => {
  const tuning = { unfold: 100 };
  const { view } = fixture({ tuning });
  const scene = positionsFor(view);
  const heads = [];
  for (const [hub, ...events] of scene.groups) {
    assert.ok(hub.columnWidth > 0);
    assert.ok(events.every(p => p.y > hub.y && Math.abs(p.x - hub.x) < hub.columnWidth / 2));
    heads.push(hub);
  }
  heads.sort((a, b) => a.x - b.x);
  assert.deepEqual(heads.map(p => p.node.id), ["session0","session1","session2","session3"]);
  for (const change of [{ label: "mentions" }, { status: "inferred" }, { directed: false }]) {
    const edge = { from: "session0", to: "session0-1", label: "contains", status: "observed", source: "extra", ...change };
    const other = fixture({ tuning, extra: [edge] });
    assert.ok(!positionsFor(other.view).points.some(p => p.columnWidth));
  }
});

test("clearing inspection preserves the view and omits selected-only arrows, radial geometry ignores the camera", () => {
  const { graph, view } = fixture({ tuning: { arrows: "focus" } });
  const cleared = { ...view, initial: undefined, highlight: null };
  assert.doesNotMatch(scopeLabel(graph, { ...cleared, initial: "session0" }), /Selected/);
  assert.doesNotMatch(draw(graph, cleared), /marker-end=/);
  assert.match(draw(graph, { ...view, highlight: "session1" }), /marker-end=/);
  const radial = fixture({ layout: "radial" }).view;
  assert.deepEqual(positionsFor(radial), positionsFor({ ...radial, space: turn(radial.space, -32, 61) }));
});
test("a covered center stays reachable and a low cluster cannot enter the unconnected list", () => {
  const { graph, view } = fixture();
  const opening = positionsFor(view);
  const a = opening.byId.get("session0-1"), b = opening.byId.get("session1-1");
  const placed = move(view, a.node.id, b.x - a.x, b.y - a.y, "pin");
  const scene = positionsFor(placed), pinned = scene.byId.get(a.node.id), other = scene.byId.get(b.node.id);
  near(pinned.x, b.x); near(pinned.y, b.y);
  assert.ok(Math.hypot(pinned.x - other.x, pinned.y - other.y) >= 11);
  const dropped = move(placed, "session3", 60, 940, "group");
  const low = positionsFor(dropped);
  const bottom = Math.max(...low.points.filter(p => p.degree).map(p => p.y + p.r));
  assert.ok(low.trayShift > 0 && bottom < low.scene + low.trayShift);
  assert.ok(low.byId.get("lone").y > bottom + 50);
  assert.ok(sceneBounds(low).bottom > low.byId.get("lone").y);
  const svg = draw(graph, dropped);
  assert.match(svg, /class="isolation"/);
  assert.ok(opening.byId.get("lone").y < low.byId.get("lone").y);
  assert.equal(positionsFor(view).byId.get("lone").y, opening.byId.get("lone").y);
});

test("a one-event session with the event first remains a session column", () => {
  const graph = indexGraph({
    view: "map", lang: "en", title: "Pair", summary: "Example", warnings: [],
    nodes: ["event0","session0","session1","event1","event2"].map(id => ({
      id, label: id, source: id, kind: id.startsWith("event") ? "event" : "session"
    })),
    edges: [0,1,2].map(i => ({ from: i ? "session1" : "session0", to: "event"+i,
      source: "line"+i, status: "observed", label: "contains" }))
  });
  const base = project(graph, { layout: "constellation", limit: null, depth: 1, direction: "both" });
  const view = present(base, "night", { ...defaults, unfold: 100 });
  const scene = positionsFor(view);
  assert.equal(scene.groups.length, 2);
  assert.ok(scene.groups.every(([hub]) => hub.node.kind === "session" && hub.columnWidth > 0));
  assert.ok(scene.byId.get("session0").y < scene.byId.get("event0").y);
});
test("all three screen axes pass 90 and 180 degrees and return, even from an oblique pose", () => {
  const start = turn(frontView(), -33, 29, 22);
  for (const axis of [[12,0,0], [0,12,0], [0,0,-12]]) {
    let pose = start;
    for (let step = 1; step <= 30; step++) {
      pose = turn(pose, ...axis);
      near(Math.hypot(...pose.rotation), 1);
      if (step !== 30) assert.ok(axesFor(pose).some((n,i) => Math.abs(n - axesFor(start)[i]) > .01));
    }
    axesFor(pose).forEach((n,i) => near(n, axesFor(start)[i]));
    assert.equal(pose.offsets, start.offsets);
  }
  const half = axesFor(turn(frontView(), 0, 180));
  near(half[4], -1);
  const flat = turn(frontView(), 0, 0, 90);
  const quarter = lensFor({width: 960, scene: 620}, flat).project({x:480, y:430, z:100});
  near(quarter.x, 360); near(quarter.y, 310); near(quarter.factor, 1);
  assert.deepEqual(turn(flat, 0, 0, 270).rotation, [1,0,0,0]);
});

test("side reading keeps group identity, dated order and every explicit relationship", () => {
  const { graph, view } = fixture();
  const group = view.memberships.get("session0");
  view.nodes.filter(n => n.id.startsWith("session0-")).forEach((n,i) => {
    n.at = `2025-07-01T08:00:0${8-i}+09:00`;
  });
  const bundle = sessionBundle(view, "session0-6", graph.edges);
  assert.equal(bundle.hub.id, "session0");
  assert.equal(bundle.group, group);
  assert.equal(bundle.byTime, true);
  assert.equal(bundle.events[0].id, "session0-8");
  const subset = present(view.base, "night", view.tuning, view.rows.map(r => r.group).filter(g => g !== group));
  subset.space = { ...turn(frontView(), 0, 0, 90), bundle: {...bundle, rank: 3, spread: 1} };
  const scene = positionsFor(subset);
  const path = [bundle.hub, ...bundle.events].map(n => scene.byId.get(n.id).x);
  for (let i=1;i<path.length;i++) assert.ok(path[i] < path[i-1]);
  assert.ok(path[0] - path.at(-1) > scene.width * .75);
  const svg = draw(graph, subset);
  assert.equal((svg.match(/class="thread"/g)||[]).length, 9);
  assert.equal(networkLeaders(scene, subset).get(scene.byId.get("session0")), 3);
  assert.doesNotMatch(svg, /NaN|Infinity|undefined/);
  const edge = graph.edges[0];
  for (const extra of [{ directed:false }, {status:"inferred"}, {from:"session1"}, {label:"related"}]) {
    assert.equal(sessionBundle(view, "session0", [...graph.edges,{...edge,...extra}]), undefined);
  }
  assert.equal(sessionBundle({...view, comparing:true}, "session0"), undefined);
  assert.equal(sessionBundle(view, "lone"), undefined);
  assert.equal(sessionBundle(view, "session1").byTime, false);
});
test("depth cues can be disabled in every skin without moving the graph", () => {
  assert.deepEqual(distanceInk(-100, 900, 0), {dot:1, light:1, link:1});
  const far = distanceInk(-800,900,100), nearLight = distanceInk(800,900,100);
  assert.ok(far.dot > .5 && far.dot < .7 && nearLight.dot === 1 && far.light < .3 && nearLight.light > 1.7);
  const {graph, view} = fixture();
  const off = {...view, tuning:{...view.tuning,atmosphere:0}};
  const first = positionsFor(view), last = positionsFor(off);
  assert.deepEqual(first.points.map(p=>[p.x,p.y]), last.points.map(p=>[p.x,p.y]));
  for (const theme of ["paper", "night", "mono", "charcoal"]) {
    const onSvg = draw(graph, { ...view, theme }), offSvg = draw(graph, { ...off, theme });
    assert.notEqual(onSvg, offSvg);
    const withoutAlpha = svg => svg.replace(/ opacity="[^"]+"/g, "");
    assert.equal(withoutAlpha(onSvg), withoutAlpha(offSvg));
  }
});
test("front and full turns frame the entire sideways session in standalone figures", () => {
  const { graph, view } = fixture();
  const bundle = sessionBundle(view, "session0", graph.edges);
  const subset = present(view.base, "night", view.tuning, view.rows.map(r => r.group).filter(g => g !== bundle.group));
  for (const angle of [0, 90, 180, 270, 360]) {
    subset.space = { ...turn(frontView(),0,0,angle), bundle:{...bundle, spread:1} };
    const scene = positionsFor(subset);
    const directions = ["top to bottom","right to left","bottom to top","left to right","top to bottom"];
    const guide = readingGuide(graph,subset);
    assert.ok(guide.includes(directions[angle / 90]));
    assert.match(guide,/input order/);
    const tilted = { ...subset, space:turn(subset.space,12,0) };
    assert.match(readingGuide(graph,tilted),/does not indicate activity order/);
    const manual = move(subset,bundle.hub.id,30,50,"pin");
    assert.match(readingGuide(graph,manual),/does not indicate activity order/);
    const svg = draw(graph, subset);
    assert.doesNotMatch(svg, />G\d+ · Event /);
    const [, x, y, width, height] = svg.match(/class="sky"[^>]+viewBox="([^ ]+) ([^ ]+) ([^ ]+) ([^"]+)"/).map(Number);
    for (const p of scene.points) {
      assert.ok(p.x - p.r >= x && p.x + p.r <= x + width, String(angle));
      assert.ok(p.y - p.r >= y && p.y + p.r <= y + height, String(angle));
    }
  }
});

test("a long single session keeps equal steps even at the largest dot size", () => {
  const events = Array.from({length:1999}, (_, i) => ({id:"e"+i,label:"Event "+i,kind:"event",source:"Item "+i}));
  const graph = indexGraph({ view:"map", lang:"en", title:"Replay", summary:"Long session", warnings:[],
    nodes:[{id:"s",label:"Session",kind:"session",source:"Root"}, ...events],
    edges:events.map(n=>({from:"s",to:n.id,label:"contains",status:"observed",source:n.source})) });
  const base = project(graph, {layout:"constellation",limit:2000,depth:1,direction:"both"});
  const view = present(base,"night",{...defaults,size:170,resolution:1});
  const bundle = sessionBundle(view,"s",graph.edges);
  assert.equal(bundle.events.length,events.length);
  view.space = { ...turn(frontView(),0,0,90), bundle:{...bundle,spread:1} };
  const scene = positionsFor(view);
  const steps = bundle.events.map(n=>scene.byId.get(n.id).x);
  const gap = (steps[0]-steps.at(-1)) / (steps.length-1);
  assert.ok(gap>0);
  for (let i=1;i<steps.length;i++) near(steps[i-1]-steps[i],gap);
});
