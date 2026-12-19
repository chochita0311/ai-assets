import { positionsFor } from "./geometry.mjs";
import { axesFor, turn, pullPlan, placeInSpace } from "./space.mjs";

// A short click and a drag have disjoint outcomes, even if the pointer ends
// over a different node. A background pan is never a request to clear focus.
export function installGestures({ viewport, graph, current, motion, commit, panTo, getPan, clearFocus }) {
  const find = name => document.getElementById(name);
  const orbit = find("orbit"), roll = find("roll");
  let drag, ignoreClick = false, mode = "";
  const rotating = () => mode;
  function setMode(next) {
    mode = next;
    orbit.setAttribute("aria-pressed", String(mode === "orbit"));
    roll.setAttribute("aria-pressed", String(mode === "roll"));
    viewport.classList.toggle("turning", !!mode);
  }
  orbit.onclick = () => setMode(mode === "orbit" ? "" : "orbit");
  roll.onclick = () => setMode(mode === "roll" ? "" : "roll");
  function clearDrag() {
    if (!drag) return;
    drag.star?.classList.remove("moving");
    viewport.classList.remove("dragging");
    const item = drag;
    drag = null;
    if (item.capture?.hasPointerCapture(item.id)) item.capture.releasePointerCapture(item.id);
    return item;
  }
  function cancel() {
    const item = clearDrag();
    if (item?.prior && !item.moved) motion.settle();
    if (item?.pose) showOrientation(item.view.space);
    if (!item?.moved) return false;
    ignoreClick = true;
    if (item.type === "pan") panTo(item.startPan);
    motion.settle();
    return true;
  }
  function at(event) {
    const view = current();
    if (!viewport.classList.contains("movable")) return;
    const scene = positionsFor(view);
    const star = event.target.closest(".star");
    const node = star && graph.nodes[Number(star.dataset.node) - 1];
    const point = node && scene.byId.get(node.id);
    return { view, scene, star, point };
  }
  viewport.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0) return;
    ignoreClick = false;
    if (drag) cancel();
    const item = at(event);
    if (!item) return;
    const { view, scene, star, point } = item;
    const type = point?.degree && event.altKey ? "point" : event.shiftKey
      ? (event.altKey ? "roll" : "orbit") : rotating() || (point?.degree ? "point" : "pan");
    const mode = event.altKey ? "group" : find("pullMode").value;
    const prior = type === "point" && motion.catchPoint(point.node);
    const capture = star || event.target.closest("[data-edge]") || viewport;
    const matrix = viewport.querySelector(".sky").getScreenCTM();
    drag = { ...item, type, mode, prior, capture, scale: matrix.a, id: event.pointerId,
      x: event.clientX, y: event.clientY, startPan: getPan() };
    if (type === "point") drag.plan = pullPlan(scene, point, mode, view.tuning);
    capture.setPointerCapture(event.pointerId);
  });
  function update(event) {
    if (drag?.id !== event.pointerId || drag.view !== current()) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    if (!drag.moved) {
      if (Math.hypot(dx, dy) < 4) return;
      drag.moved = true;
      find("tip").hidden = true;
      viewport.classList.add("dragging");
      if (drag.type === "pan") motion.settle();
      else drag.layer = motion.begin(drag.scene, drag.prior);
      if (drag.type === "point") {
        drag.star.classList.add("moving");
        drag.follow = motion.stretch(drag.layer, drag.plan, drag.view.tuning);
      }
    }
    if (drag.type === "pan") {
      panTo({ x: drag.startPan.x + dx, y: drag.startPan.y + dy });
    } else if (drag.type === "orbit" || drag.type === "roll") {
      const k = 240 / Math.max(280, Math.min(viewport.clientWidth, viewport.clientHeight, 640));
      drag.pose = drag.type === "roll" ? turn(drag.view.space, 0, 0, dx * k)
        : turn(drag.view.space, dx * k, dy * k);
      motion.orbit(drag.layer, drag.scene, drag.pose);
      showOrientation(drag.pose);
    } else {
      drag.dx = dx / drag.scale + (drag.prior ? drag.prior.x - drag.point.x : 0);
      drag.dy = dy / drag.scale + (drag.prior ? drag.prior.y - drag.point.y : 0);
      drag.follow(drag.dx, drag.dy);
    }
  }
  viewport.addEventListener("pointermove", update);
  viewport.addEventListener("pointerup", event => {
    if (drag?.id !== event.pointerId) return;
    update(event);
    const item = clearDrag();
    if (item.view !== current()) return;
    if (!item.moved) {
      if (item.prior) motion.settle();
      if (item.capture === viewport) clearFocus();
      return;
    }
    ignoreClick = true;
    if (item.type === "point") {
      commit(placeInSpace(item.view, item.scene, item.plan, item.dx, item.dy, item.mode), true);
    } else if (item.pose) commit({ space: item.pose });
  });
  for (const name of ["pointercancel", "lostpointercapture"]) viewport.addEventListener(name, event => {
    if (drag?.id === event.pointerId) cancel();
  });
  window.addEventListener("blur", cancel);
  viewport.addEventListener("click", event => {
    if (!ignoreClick || !event.detail) return;
    event.stopImmediatePropagation();
    event.preventDefault();
    ignoreClick = false;
  }, true);
  function release(item) {
    const pins = new Map(item.view.pins);
    const offsets = new Map(item.view.space.offsets);
    const key = item.point.node.id;
    if (!pins.delete(key) && !offsets.has(key)) return;
    offsets.delete(key);
    commit({ pins, space: { ...item.view.space, offsets } }, true);
  }
  viewport.addEventListener("dblclick", event => {
    if (!event.shiftKey) return;
    const item = at(event);
    if (item?.point?.degree) release(item);
  });
  const steps = { ArrowUp: [0, -12], ArrowDown: [0, 12], ArrowLeft: [-12, 0], ArrowRight: [12, 0] };
  function keys(event) {
    const view = current();
    if (!viewport.classList.contains("movable")) return;
    const vector = steps[event.key];
    if (event.shiftKey) {
      const item = at(event);
      if (item?.point?.degree && (vector || event.key === "Delete")) {
        event.preventDefault();
        if (!vector) release(item);
        else {
          const plan = pullPlan(item.scene, item.point, "pin", view.tuning);
          commit(placeInSpace(view, item.scene, plan, ...vector, "pin"));
        }
        viewport.querySelector(`.star[data-node="${item.point.node.number}"]`)?.focus({ preventScroll: true });
        return;
      }
    }
    if (!vector || ![viewport, orbit, roll].includes(event.target)) return;
    event.preventDefault();
    if (event.target === roll || event.target === viewport && rotating() === "roll") {
      commit({ space: turn(view.space, 0, 0, vector[0] || vector[1]) });
    } else if (event.shiftKey || rotating() || event.target === orbit) {
      commit({ space: turn(view.space, ...vector) });
    } else {
      const pan = getPan();
      panTo({ x: pan.x + vector[0] * 3, y: pan.y + vector[1] * 3 });
    }
  }
  viewport.addEventListener("keydown", keys);
  orbit.addEventListener("keydown", keys);
  roll.addEventListener("keydown", keys);
  return { cancel, rotating, stop: () => setMode("") };
}

// Single-axis turns read through 270° back to 0°. For a mixed pose, show
// the shortest angle from front while the three spokes identify the axes.
export function showOrientation(space) {
  const [a,b,c,d,e,f] = axesFor(space);
  const basis = [[a, d], [-b, -e], [c, f]];
  // Distant light follows a much slower projected basis than the points.
  // Coefficients are continuous even at the poles and after a full turn.
  const field = document.getElementById("viewport").style;
  field.setProperty("--far-x", (6 * c + 4 * b + a - 1) + "%");
  field.setProperty("--far-y", (7 * f + 3 * d + 2 * (e - 1)) + "%");
  field.setProperty("--bank", (-14 + 17 * d + 6 * c - 6 * f) + "deg");
  document.querySelectorAll("#orbit line").forEach((line, index) => {
    const [u, v] = basis[index];
    line.setAttribute("x2", String(12 + u * 9));
    line.setAttribute("y2", String(12 + v * 9));
  });
  const label = document.getElementById("angles");
  const [w,...components] = space.rotation;
  const axis = components.filter(Boolean).length === 1 ? components.findIndex(Boolean) : -1;
  const radians = axis < 0 ? Math.acos(Math.min(1, Math.abs(w))) : Math.atan2(components[axis], w);
  const angle = (360 + Math.round(360 * radians / Math.PI)) % 360;
  label.textContent = (axis < 0 ? "" : ["↕ ", "↔ ", "↻ "][axis]) + angle + "°";
  label.hidden = !angle;
}
