import { test } from "node:test";
import assert from "node:assert/strict";
import { defaults, readSettings } from "../assets/tuning.mjs";
import { indexGraph, project } from "../assets/model.mjs";
import { present, positionsFor } from "../assets/geometry.mjs";
import { frontView, placeInSpace, pullPlan, pullTargets, springStep } from "../assets/space.mjs";

function network() {
  const points = [];
  const node = (id, x, group, r = 6) => {
    const point = { node: { id }, x, y: 0, r, group, degree: 0, adjacent: [] };
    points.push(point);
    return point;
  };
  const link = (a,b) => {
    a.adjacent.push(b); a.degree++;
    b.adjacent.push(a); b.degree++;
  };
  const root = node("root", 0, 1, 14), leaf = node("leaf", -50, 1);
  const large = node("large", -50, 1, 24), ahead = node("ahead", 50, 1);
  const bridge = node("bridge", -20, 2), remote = node("remote", -80, 2);
  const anchored = node("pinned", -120, 1), unrelated = node("other", -12, 3);
  anchored.pinned = true;
  link(root, leaf); link(root, large); link(root, ahead);
  link(root, anchored); link(root, bridge); link(bridge, remote);
  link(unrelated, node("another", -20, 3));
  return { scene:{ width:900, points, byId:new Map(points.map(p => [p.node.id,p])) }, root };
}
function plan(mode, config = {}) {
  const { scene, root } = network();
  return pullPlan(scene, root, mode, { ...defaults, ...config });
}

test("tension engages with extension and saturates instead of towing the group", () => {
  const p = plan("pull");
  const first = pullTargets(p, 40, 0), held = pullTargets(p, 250, 0), far = pullTargets(p, 2200, 0);
  assert.ok(first.get("leaf").x > first.get("ahead").x);
  assert.ok(first.get("leaf").x < held.get("leaf").x);
  assert.ok(far.get("leaf").x <= p.get("leaf").cap);
  assert.ok(far.get("leaf").x - held.get("leaf").x < 30);
  assert.ok(held.get("large").x < held.get("leaf").x);
  assert.ok(held.get("bridge").x < held.get("leaf").x);
  assert.ok(held.get("remote").x < held.get("bridge").x);
  assert.equal(far.get("root").x, 2200);
  assert.ok(!p.has("other") && !p.has("pinned"));
  const rest = pullTargets(p, 250, 0, true);
  assert.equal(rest.get("bridge").x, 0);
  assert.ok(rest.get("leaf").x < rest.get("root").x && rest.get("root").x < 250);
});
test("the limit caps neighbors independently of stiffness and root travel", () => {
  const follow = config => pullTargets(plan("pull", config), 300, 0).get("leaf").x;
  assert.equal(follow({ maxPull:0 }), 0);
  assert.ok(follow({ maxPull:25 }) < follow({ maxPull:100 }));
  assert.ok(follow({ attraction:35 }) < follow({ attraction:190 }));
  assert.throws(() => readSettings({ tuning:{ maxPull:201 } }));
  assert.throws(() => readSettings({ tuning:{ maxPull:-1 } }));
  assert.equal(readSettings({ tuning:{ maxPull:0 } }).tuning.maxPull, 0);
});
test("Alt translates the active group rigidly, transmitting temporary strain only along a bridge", () => {
  const p = plan("group");
  const held = pullTargets(p, 130, -80);
  const rest = pullTargets(p, 130, -80, true);
  for (const key of ["leaf","large","ahead","root"]) {
    assert.deepEqual(held.get(key), {x:130, y:-80});
    assert.deepEqual(rest.get(key), held.get(key));
  }
  assert.ok(held.get("bridge").x > 0 && held.get("bridge").y < 0);
  assert.deepEqual(rest.get("bridge"), {x:0,y:0});
  assert.ok(!p.has("remote") && !p.has("other") && !p.has("pinned"));
  assert.equal(plan("pin").size, 1);
});
test("even a low-friction follower stays inside its reach as the pointer swings", () => {
  for (const maxPull of [0, 25, 85, 200]) {
    const links = plan("pull", { maxPull }), entry = links.get("leaf");
    const { p, cap, mass } = entry;
    const body = { x:p.x, y:p.y, vx:0, vy:0 };
    for (const [dx, dy] of [[3600,800],[-2200,3600],[0,0]]) {
      const shift = pullTargets(links,dx,dy).get("leaf");
      const goal = {x:p.x + shift.x, y:p.y + shift.y};
      for (let i = 0; i < 160; i++) {
        springStep(body, goal, 1/60, 13 / Math.sqrt(mass), .33, entry);
        assert.ok(Math.hypot(body.x-p.x,body.y-p.y) <= cap + 1e-8);
      }
      assert.ok(Math.hypot(body.x-goal.x,body.y-goal.y) < .05);
    }
  }
});
test("a dropped group avoids a stationary disconnected hub without nudging it aside", () => {
  const names = ["left","l","right","r"];
  const graph = indexGraph({view:"map", lang:"en", title:"Two groups", summary:"Test", warnings:[],
    nodes:names.map((id,i)=>({id,label:id,source:id,kind:i%2?"event":"session"})),
    edges:[0,2].map(i=>({from:names[i],to:names[i+1],label:"contains",source:"fixture",status:"observed"}))});
  const base=project(graph,{layout:"constellation",limit:null,direction:"both",depth:1});
  const view=present(base,"night",{...defaults,unfold:100});
  view.space=frontView();
  const before=positionsFor(view), first=before.byId.get("left"), second=before.byId.get("right");
  const plan=pullPlan(before,first,"group",view.tuning);
  const drop=placeInSpace(view,before,plan,second.x-first.x,second.y-first.y,"group");
  const after=positionsFor({...view,...drop});
  const still=after.byId.get("right"), moved=after.byId.get("left");
  assert.deepEqual([still.x,still.y],[second.x,second.y]);
  assert.ok(Math.hypot(moved.x-still.x,moved.y-still.y)>=12);
  const leaf = before.byId.get("l"), next = after.byId.get("l");
  for (const key of ["x","y"]) {
    assert.ok(Math.abs((leaf[key]-first[key]) - (next[key]-moved[key])) < 1e-5);
  }
});
