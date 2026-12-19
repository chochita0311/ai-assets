import { positionsFor } from "./geometry.mjs";
import { lensFor, springStep, distanceInk } from "./space.mjs";
import { paletteFor } from "./themes.mjs";
import { networkPath, haloIntensity } from "./network.mjs";
import { words } from "./model.mjs";
import { pullTargets } from "./space.mjs";

// The settled geometry is shared by paper and screen. During a gesture keep
// the current position and velocity, including when the target changes again.
export function installMotion(viewport, graph, current) {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const t = words(graph);
  let frame = 0, field, model, playing = false;
  const id = name => document.getElementById(name);
  function eligible(view) {
    return view.layout === "constellation" && view.nodes.length > 1
      && !reduce.matches && !id("paper").classList.contains("reading");
  }
  function sync() {
    const button = id("playSpread");
    if (!button) return;
    const view = current();
    const connected = view?.edges.some(e => e.from !== e.to);
    button.disabled = !connected || !eligible(view);
    button.hidden = button.disabled;
    button.textContent = playing ? t("Stop") : t("Preview");
    button.setAttribute("aria-pressed", String(playing));
    button.title = playing ? t("Stop and return") : t("Preview both shapes and return");
    const message = id("motionNote");
    const hint = !connected ? t("Show two linked items to adjust their arrangement.")
      : playing ? t("Previewing the other arrangement and returning.")
      : reduce.matches ? t("Reduced motion · immediate changes")
      : view.base?.nodes.length > 350 ? t("Large graph · changes on release. Details return on rest.")
      : t("Pull one point. Alt + drag moves a group. Click again or click outside to clear. Shift + drag to orbit.");
    if (message.textContent !== hint) message.textContent = hint;
  }
  // On a large graph a transient bitmap avoids replacing thousands of SVG
  // path strings on every frame. The original accessible SVG stays mounted.
  function startCanvas(layer, scene) {
    const sky = viewport.querySelector(".sky"), paper = id("paper");
    const bounds = viewport.getBoundingClientRect(), host = paper.getBoundingClientRect();
    const skyToScreen = sky.getScreenCTM();
    if (!bounds.width || !bounds.height) return;
    const canvas = document.createElement("canvas");
    const scale = Math.min(devicePixelRatio, 2560 / bounds.width, 1800 / bounds.height);
    canvas.width = Math.round(bounds.width * scale);
    canvas.height = Math.round(bounds.height * scale);
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    Object.assign(canvas.style, { position:"absolute", pointerEvents:"none",
      width:bounds.width+"px", height:bounds.height+"px", left:(bounds.left-host.left)+"px", top:(bounds.top-host.top)+"px" });
    canvas.setAttribute("aria-hidden", "true");
    const k = skyToScreen.a * scale;
    const originX = (skyToScreen.e - bounds.left) * scale;
    const originY = (skyToScreen.f - bounds.top) * scale;
    ctx.setTransform(k, 0, 0, k, originX, originY);
    const palette = getComputedStyle(document.documentElement);
    const fog = new Map();
    const tuning = current().tuning;
    const light = haloIntensity(paletteFor(current().theme), tuning);
    for (const obj of layer.items.values()) {
      const core = obj.el.querySelector(".node-dot");
      obj.color = core.dataset.ink || core.getAttribute("fill");
      obj.chosen = obj.el.classList.contains("chosen");
      if (fog.has(obj.color) || !light) continue;
      const tile = document.createElement("canvas");
      tile.width = tile.height = 80;
      const stamp = tile.getContext("2d"), grad = stamp.createRadialGradient(40, 40, 0, 40, 40, 40);
      grad.addColorStop(0, obj.color);
      grad.addColorStop(1, obj.color + "00");
      stamp.fillStyle = grad;
      stamp.fillRect(0, 0, 80, 80);
      fog.set(obj.color, tile);
    }
    const stroke = palette.getPropertyValue("--steel");
    const selected = palette.getPropertyValue("--clay");
    paper.classList.add("motion-paper");
    paper.append(canvas);
    layer.release = () => { canvas.remove(); paper.classList.remove("motion-paper"); };
    layer.redraw = () => {
      ctx.clearRect(-originX / k - 1, -originY / k - 1, canvas.width / k + 2, canvas.height / k + 2);
      ctx.globalAlpha = 1;
      for (const p of layer.items.values()) {
        if (!p.p.degree || !fog.size) continue;
        ctx.globalAlpha = (p.tone?.light || 1) * light / 1800;
        const r = Math.max(18, .95 * tuning.spread);
        ctx.drawImage(fog.get(p.color), p.x-r, p.y-r, 2*r, 2*r);
      }
      ctx.globalAlpha = tuning.opacity / 910;
      ctx.strokeStyle = stroke;
      ctx.lineWidth = tuning.weight / 85;
      ctx.beginPath();
      for (const { a, b } of layer.links) {
        if (a === b) continue;
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
      }
      ctx.stroke();
      ctx.globalAlpha = 1;
      for (const obj of layer.items.values()) {
        ctx.globalAlpha = obj.chosen ? 1 : obj.tone?.dot || 1;
        ctx.fillStyle = obj.color;
        ctx.beginPath();
        ctx.arc(obj.x, obj.y, Math.max(1.9, obj.radius * (obj.scale || 1)), 0, Math.PI * 2);
        ctx.fill();
        if (obj.chosen) {
          ctx.strokeStyle = selected;
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.arc(obj.x, obj.y, obj.radius + 6, 0, Math.PI * 2);
          ctx.stroke();
        }
      }
    };
  }
  function bind(scene) {
    const items = new Map();
    for (const el of viewport.querySelectorAll(".star")) {
      const node = graph.nodes[Number(el.dataset.node) - 1], p = scene.byId.get(node.id);
      if (p) items.set(node.id, { el, p, x: p.x, y: p.y, vx: 0, vy: 0, light: [],
        radius: Number(el.querySelector(".node-dot").getAttribute("r")) });
    }
    for (const glow of viewport.querySelectorAll("[data-lamp]")) {
      const node = graph.nodes[Number(glow.dataset.lamp) - 1];
      items.get(node.id)?.light.push(glow);
    }
    const links = [];
    for (const g of viewport.querySelectorAll("[data-bend]")) {
      const edge = graph.edges[Number.parseInt(g.dataset.edge, 10)];
      const a = items.get(edge.from), b = items.get(edge.to);
      links.push({ a, b, d: g.querySelector(".thread"), bend: Number(g.dataset.bend) });
    }
    const clouds = [];
    const outlines = viewport.querySelectorAll('ellipse[fill^="url(#light-"]');
    const groups = scene.groups.filter(members => members.length >= 2);
    if (outlines.length === groups.length) for (const [i, el] of outlines.entries()) {
      clouds.push({ el, items: groups[i].map(p => items.get(p.node.id)) });
    }
    const headings = [];
    for (const el of viewport.querySelectorAll("[data-caption-for]")) {
      const member = graph.nodes[Number(el.dataset.captionFor) - 1];
      headings.push({ el, item: items.get(member.id) });
    }
    const power = current().tuning.atmosphere;
    if (power) {
      for (const obj of items.values()) {
        obj.core = obj.el.querySelector(".node-dot[opacity]");
        obj.tone = obj.initial = distanceInk(obj.p.depth, scene.width, power);
        obj.lightBase = obj.light.map(lamp => Number(lamp.getAttribute("opacity")) / obj.initial.light);
      }
      for (const link of links) {
        const z = (link.a.p.depth + link.b.p.depth) / 2;
        link.alpha = Number(link.d.getAttribute("opacity")) / distanceInk(z, scene.width, power).link;
      }
    }
    return { items, links, clouds, headings, power, width: scene.width };
  }
  function paintFrame(layer, settled) {
    if (layer.redraw) { if (settled) layer.release(); else layer.redraw(); return; }
    for (const obj of layer.items.values()) {
      const { p, el, light, x, y } = obj;
      if (settled) {
        el.removeAttribute("transform");
        for (const lamp of light) lamp.removeAttribute("transform");
      } else {
        const move = obj.scale
          ? `translate(${x} ${y}) scale(${obj.scale}) translate(${-p.x} ${-p.y})`
          : `translate(${x - p.x} ${y - p.y})`;
        el.setAttribute("transform", move);
        for (const lamp of light) lamp.setAttribute("transform", move);
      }
      if (layer.changingDepth && p.degree) {
        if (settled) obj.tone = obj.initial;
        if (obj.core) obj.core.setAttribute("opacity", obj.tone.dot.toFixed(3));
        light.forEach((lamp,i) => lamp.setAttribute("opacity", (obj.lightBase[i] * obj.tone.light).toFixed(3)));
      }
      obj.dot = settled ? p : { x, y, r: p.r, degree: p.degree };
    }
    for (const { d, a, b, bend, alpha } of layer.links) {
      d.setAttribute("d", networkPath(a.dot, b.dot, bend, a.radius * (settled ? 1 : a.scale || 1), b.radius * (settled ? 1 : b.scale || 1)));
      if (layer.changingDepth) {
        const z = settled ? (a.p.depth + b.p.depth) / 2 : (a.depth + b.depth) / 2;
        d.setAttribute("opacity", (alpha * distanceInk(z, layer.width, layer.power).link).toFixed(3));
      }
    }
    for (const { el, item } of layer.headings) {
      if (settled) el.removeAttribute("transform");
      else el.setAttribute("transform", `translate(${item.x - item.p.x} ${item.y - item.p.y})`);
    }
    for (const { el, items } of layer.clouds) {
      if (settled) el.removeAttribute("transform");
      else {
        let dx = 0, dy = 0;
        for (const obj of items) { dx += obj.x - obj.p.x; dy += obj.y - obj.p.y; }
        el.setAttribute("transform", `translate(${dx / items.length} ${dy / items.length})`);
      }
    }
  }
  function settle() {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    if (field) paintFrame(field, true);
    field = undefined;
    model = undefined;
    viewport.classList.remove("settling");
    viewport.removeAttribute("aria-busy");
    playing = false;
    sync();
  }
  function snapshot() {
    const view = current();
    if (!eligible(view)) return;
    if (field) return new Map([...field.items].map(([key, { x, y, vx, vy }]) => [key, { x, y, vx, vy }]));
    return positionsFor(view).byId;
  }
  function move(from, demo = false, release = false) {
    const view = current();
    if (!from || !eligible(view)) return;
    const scene = positionsFor(view);
    if (!scene.points.some(p => p.degree)) return;
    const layer = bind(scene);
    if (!layer.items.size) return;
    let span = 0;
    for (const [key, obj] of layer.items) {
      const prior = from.get(key);
      if (!prior || !obj.p.degree) continue;
      obj.x = prior.x; obj.y = prior.y;
      obj.vx = prior.vx || 0; obj.vy = prior.vy || 0;
      span = Math.max(span, Math.hypot(obj.x - obj.p.x, obj.y - obj.p.y));
    }
    if (!demo && span < .2) return;
    const { attraction, friction, unfold } = view.tuning;
    const target = unfold < 50 ? 100 : 0;
    const pose = view.space?.bundle ? { ...view.space, bundle: { ...view.space.bundle, spread: target / 100 } } : view.space;
    const other = demo ? positionsFor({ ...view, space: pose, tuning: { ...view.tuning, unfold: target } }) : null;
    field = layer;
    if (layer.items.size > 350 || layer.links.length > 1900) startCanvas(layer, scene);
    playing = demo;
    model = view;
    sync();
    viewport.classList.add("settling");
    viewport.setAttribute("aria-busy", "true");
    id("tip").hidden = true;
    const speed = Math.sqrt(.25 + attraction / 110);
    const rate = (demo ? 6 : release ? 14 : 11) * speed;
    const damping = release ? .22 + friction * .0042 : .52 + friction * .006;
    const limit = Math.max(.75, (release ? 6 / damping : 11) / rate);
    let started = performance.now(), last = started - 8, returning = false;
    function step(time) {
      if (field !== layer || model !== current() || !eligible(view)) { settle(); return; }
      const seconds = (time - started) / 1000;
      const dt = Math.max(.001, Math.min(.048, (time - last) / 1000));
      last = time;
      let remaining = 0;
      for (const [key, obj] of layer.items) {
        const goal = other && !returning ? other.byId.get(key) : obj.p;
        springStep(obj, goal, dt, rate, damping);
        remaining = Math.max(remaining, Math.abs(goal.x - obj.x), Math.abs(goal.y - obj.y),
          Math.abs(obj.vx) / rate, Math.abs(obj.vy) / rate);
      }
      paintFrame(layer, false);
      if (other && !returning) {
        if (seconds > limit + .7) { returning = true; started = last = time; }
      } else if (seconds > limit || remaining < .12) { settle(); return; }
      frame = requestAnimationFrame(step);
    }
    paintFrame(layer, false);
    frame = requestAnimationFrame(step);
  }
  function demo() {
    const running = playing;
    settle();
    if (!running) move(snapshot(), true);
  }

  // Bind once per gesture. Keep native SVG hit targets alive during orbit,
  // and allow direct manipulation even with reduced motion enabled.
  function catchPoint(node) {
    if (!field || field.redraw) return;
    const target = field.items.get(node.id);
    if (!target) return;
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    playing = false;
    viewport.removeAttribute("aria-busy");
    sync();
    return { x: target.x, y: target.y };
  }
  function begin(scene, caught) {
    if (caught && field) return field;
    settle();
    const layer = bind(scene);
    field = layer;
    if (layer.items.size > 350 || layer.links.length > 1900) startCanvas(layer, scene);
    viewport.classList.add("settling");
    return layer;
  }

  function orbit(layer, scene, space) {
    if (layer !== field) return;
    const lens = lensFor(scene, space);
    layer.changingDepth = !!layer.power;
    for (const obj of layer.items.values()) {
      if (!obj.p.degree) continue;
      const next = lens.project(obj.p.world);
      obj.x = next.x; obj.y = next.y;
      obj.scale = next.factor / obj.p.factor;
      if (layer.changingDepth) {
        obj.depth = next.depth;
        obj.tone = distanceInk(next.depth, scene.width, layer.power);
      }
    }
    paintFrame(layer, false);
  }

  function stretch(layer, plan, tuning) {
    const rate = 12 * Math.sqrt(.25 + tuning.attraction / 100);
    // A second drag can interrupt the return of a different neighborhood.
    // Let it finish under its existing velocity instead of snapping it home.
    const active = new Map(plan);
    for (const [key, obj] of layer.items) {
      if (!active.has(key) && (obj.vx || obj.vy || obj.x !== obj.p.x || obj.y !== obj.p.y)) {
        active.set(key, { p: obj.p, mass: 1, direct: false });
      }
    }
    const damping = .28 + tuning.friction * .005;
    let last = performance.now();
    function follow(time) {
      frame = 0;
      if (layer !== field) return;
      const dt = Math.max(.001, Math.min(.055, (time - last) / 1000));
      last = time;
      let moving = false;
      for (const [key, entry] of active) {
        const { direct, mass } = entry;
        const obj = layer.items.get(key);
        if (direct || reduce.matches) {
          obj.x = obj.goal.x; obj.y = obj.goal.y;
          obj.vx = obj.vy = 0;
        } else {
          springStep(obj, obj.goal, dt, rate / Math.sqrt(mass), damping, entry);
          if (Math.hypot(obj.x - obj.goal.x, obj.y - obj.goal.y, obj.vx / rate, obj.vy / rate) > .12) moving = true;
        }
      }
      paintFrame(layer, false);
      if (moving) frame = requestAnimationFrame(follow);
    }
    return (dx, dy) => {
      if (layer !== field) return;
      const shifts = pullTargets(plan, dx, dy);
      for (const [key, { p, direct }] of active) {
        const obj = layer.items.get(key);
        const shift = shifts.get(key);
        obj.goal = { x: p.x + (shift?.x || 0), y: p.y + (shift?.y || 0) };
        if (direct) { obj.x = obj.goal.x; obj.y = obj.goal.y; }
      }
      if (!frame) {
        last = performance.now() - 8;
        frame = requestAnimationFrame(follow);
      }
    };
  }
  reduce.addEventListener("change", settle);
  window.addEventListener("resize", settle);
  viewport.addEventListener("wheel", () => { if (field?.redraw) settle(); }, {passive: true});
  document.addEventListener("visibilitychange", () => { if (document.hidden) settle(); });
  return { settle, snapshot, move, demo, sync, begin, stretch, orbit, catchPoint };
}
