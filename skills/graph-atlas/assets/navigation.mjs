// WheelEvent does not identify the device. Classify a burst once so that a
// fast swipe and its slowing tail cannot switch between zooming and panning.
export function wheelIntent(event, device, embedded, prior) {
  const unit = event.deltaMode; // Read before the deltas. Some browsers adjust units on access.
  const x = event.deltaX, y = event.deltaY;
  const modified = event.ctrlKey || event.metaKey;
  if ((!x && !y) || (embedded && !modified)) return "scroll";
  if (modified) return y ? "zoom" : "scroll";
  if (device === "trackpad" || !y || event.shiftKey) return "pan";
  if (device === "mouse" || unit !== 0) return "zoom";
  if (prior && event.timeStamp >= prior.time && event.timeStamp - prior.time < 160) return prior.intent;
  return x || Math.abs(y) < 40 || !Number.isInteger(y) ? "pan" : "zoom";
}

export function wheelFactor(event, sensitivity, height) {
  const unit = event.deltaMode;
  const pixels = event.deltaY * (unit === 1 ? 16 : unit === 2 ? height : 1);
  // Normalize wheel detents and cap exceptional jumps irrespective of modifiers.
  return Math.exp(Math.max(-.5, Math.min(.5, -pixels * .002 * sensitivity)));
}

export function installNavigation({ viewport, enabled, adjust, panBy, t }) {
  const byId = id => document.getElementById(id);
  const panel = byId("zoomSettings"), button = panel.querySelector("summary");
  const device = byId("zoomInput"), speed = byId("zoomSpeed");
  const embedded = window.top !== window;
  viewport.classList.toggle("in-document", embedded);
  button.title = t("Zoom settings");
  button.setAttribute("aria-label", button.title);
  byId("zoomTitle").textContent = button.title;
  byId("zoomInputLabel").textContent = t("Input device");
  byId("zoomSpeedLabel").textContent = t("Zoom sensitivity");
  byId("zoomReset").textContent = t("Defaults");
  byId("zoomDevice").hidden = embedded;
  device.add(new Option(t("Auto-detect"), "auto"));
  device.add(new Option(t("Mouse"), "mouse"));
  device.add(new Option(t("Trackpad"), "trackpad"));
  const sensitivity = () => speed.valueAsNumber / 100;
  const hint = embedded
    ? t("Scroll to read the page. Pinch or use ⌘ / Ctrl + wheel to zoom the drawing.")
    : t("Wheel to zoom. Use two fingers to pan and pinch to zoom.");
  let burst, gesture;
  function describe() {
    burst = null;
    byId("zoomHelp").textContent = embedded ? hint
      : device.value === "mouse" ? t("Scroll to zoom at the pointer. Drag empty space to pan.")
      : device.value === "trackpad" ? t("Use two fingers to pan. Pinch or use ⌘ / Ctrl + wheel to zoom.")
      : hint + t(" Choose your device if detection is off.");
    const value = speed.value + "%";
    const portion = (speed.valueAsNumber - Number(speed.min)) / (Number(speed.max) - Number(speed.min));
    speed.style.setProperty("--fill", portion * 100 + "%");
    byId("zoomValue").value = value;
    speed.setAttribute("aria-valuetext", value);
  }
  device.onchange = speed.oninput = describe;
  byId("zoomReset").onclick = () => {
    speed.value = speed.defaultValue;
    device.value = "auto";
    describe();
  };
  describe();
  function closeOutside(event) {
    if (panel.open && !panel.contains(event.target)) panel.open = false;
  }
  document.addEventListener("pointerdown", closeOutside);
  document.addEventListener("focusin", closeOutside);
  document.addEventListener("keydown", event => {
    if (!panel.open || event.key !== "Escape") return;
    event.stopPropagation();
    panel.open = false;
    button.focus();
  }, true);

  // A framed desktop diagram yields the wheel to the document. Its hidden
  // scrollbars must not take away arrow-key access to an enlarged drawing.
  if (embedded) viewport.addEventListener("keydown", event => {
    if (event.target !== viewport || !enabled() || event.defaultPrevented ||
        event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const dx = event.key === "ArrowRight" ? 40 : event.key === "ArrowLeft" ? -40 : 0;
    const dy = event.key === "ArrowDown" ? 40 : event.key === "ArrowUp" ? -40 : 0;
    if (!dx && !dy) return;
    if (panBy?.(dx, dy)) {
      event.preventDefault();
      return;
    }
    const x = viewport.scrollLeft, y = viewport.scrollTop;
    viewport.scrollBy(dx, dy);
    if (x !== viewport.scrollLeft || y !== viewport.scrollTop) event.preventDefault();
  });

  viewport.addEventListener("wheel", event => {
    if (!enabled() || event.defaultPrevented || !event.cancelable) return;
    const intent = wheelIntent(event, device.value, embedded, burst);
    if (intent === "scroll") return;
    burst = event.ctrlKey || event.metaKey ? null : { intent, time: event.timeStamp };
    if (intent === "pan") {
      // Bounded drawings keep native two-axis scrolling and momentum.
      if (panBy?.(event.deltaX, event.deltaY)) event.preventDefault();
      return;
    }
    event.preventDefault();
    if (!gesture) adjust(wheelFactor(event, sensitivity(), viewport.clientHeight), event);
  }, { passive: false });

  // Safari can report trackpad pinch as relative scales instead of Ctrl+wheel.
  viewport.addEventListener("gesturestart", event => {
    if (!enabled() || event.defaultPrevented) return;
    event.preventDefault();
    gesture = 1;
  }, { passive: false });
  viewport.addEventListener("gesturechange", event => {
    if (!gesture || !enabled() || !(event.scale > 0)) return;
    event.preventDefault();
    adjust((event.scale / gesture) ** sensitivity(), event);
    gesture = event.scale;
  }, { passive: false });
  viewport.addEventListener("gestureend", () => { gesture = null; });
  window.addEventListener("blur", () => { gesture = burst = null; });
  return embedded ? hint : t(
    "Drag empty space to pan. Pinch or use + / − to zoom. Choose your wheel behavior beside +.");
}
