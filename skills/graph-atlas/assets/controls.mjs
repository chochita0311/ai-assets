import { escape, isNetwork } from "./model.mjs";
import { groupColor } from "./network.mjs";
import { axes, arrowModes, defaults, dials, presets, readSettings } from "./tuning.mjs";
import { themeNames } from "./themes.mjs";

// The panel edits a visual recipe. The reader owns navigation, selection and
// history so an ordinary Back restores the evidence as well as the drawing.
export function installStudio({ $, t, setOptions, save, update, replay, setHidden, openMap, clearPins }) {
  let pane = "evidence", view, choice, paint, renderedLayout;
  let listRows, listLimit = 50, shaded;
  const names = {
    evidenceTab: t("Evidence"), adjustTab: t("Adjust"),
    resetTune: t("Defaults"), saveStyle: t("Save settings"),
    presetLabel: t("Preset"),
    loadStyle: t("Load settings"), showAll: t("Show all"),
    hideAll: t("Hide all"), openNetwork: t("Open constellation"),
    switchHint: t("The tuning controls are available on constellation, radial and cluster maps."),
    styleNote: t("Settings contain appearance only. No data, filters or pins."),
    exportNote: t("ZIP pairs Markdown with SVG and wiki text with PNG. Check source details and collection notes before sharing.")
  };
  for (const [id, label] of Object.entries(names)) $(id).textContent = label;
  const choices = dictionary => Object.entries(dictionary).map(([value, name]) => [value, t(name)]);
  setOptions("theme", choices(themeNames), t("Appearance"));
  setOptions("exportPaint", [["screen", t("As displayed")],
    ...["night", "paper", "mono", "charcoal"].map(key => [key, t(themeNames[key])])],
    t("Figure appearance"));
  setOptions("preset", [["custom", t("Custom")],
    ...Object.entries(presets).map(([value, spec]) => [value, t(spec.name)])], t("Preset"));
  $("preset").options[0].disabled = true;
  $("groupSearch").placeholder = t("Find a group or member");
  $("groupSearch").setAttribute("aria-label", $("groupSearch").placeholder);

  function show(next, scroll = false) {
    if ($(next + "Tab").hidden) next = "evidence";
    const changed = pane !== next;
    pane = next;
    for (const name of ["evidence", "adjust", "groups"]) {
      $(name + "Tab").setAttribute("aria-pressed", name === pane);
      $(name + "Pane").hidden = name !== pane;
    }
    if (changed) $("rail").scrollTop = 0;
    if (pane === "groups") groupList();
    else previewGroup(null);
    if (scroll && matchMedia("(max-width:900px)").matches) {
      $(next === "evidence" ? "rail" : "stage").scrollIntoView({ block: "start" });
    }
  }
  for (const key of ["evidence", "adjust", "groups"]) {
    $(key + "Tab").onclick = () => {
      if (key === "adjust") $("map").click();
      show(key, true);
    };
  }

  function valueText(key, value) {
    if (key === "resolution") return Number(value).toFixed(1);
    if (key === "labels") return value;
    if (key === "groupSize" || key === "blur") return value + " px";
    if (key === "length" || key === "gap" || key === "spacing") return value;
    return value + "%";
  }
  function fields(layout) {
    const force = layout === "constellation";
    const depth = layout === "radial";
    shaded = paint.point === "print";
    const via = force ? ["attraction", "maxPull", "gravity", "cohesion", "repulsion", "length", "friction"]
      : [depth ? "spacing" : "gap"];
    const sections = [
      [t("Grouping"), ["resolution"], t("Higher values favor smaller groups. Changing resolution shows all groups.")],
      [force ? t("Forces") : t("Placement"), via, force
        ? t("Pull limit caps how far neighboring points follow. At zero only the grabbed point moves.") : "", force ? t("Forces · length") : t("Spacing")],
      [shaded ? t("Lines & shading") : t("Lines & light"),
        ["arrows", "opacity", "weight", shaded ? "wash" : "glow", "spread", "blur"], "",
        shaded ? t("Arrows · width · shading") : t("Arrows · width · halos")],
      [t("Names & dots"), ["size", "labels", "labelSize", "groupLabels",
        ...(depth ? [] : ["groupSize"])],
        force ? t("Maximum names counts point labels and lettered landmarks. Highlighted representatives are separate. Crowded labels may be skipped.")
          : t("Crowded labels may be skipped. The group list names each set by a prominent member."), t("Count · size")]
    ];
    if (force) sections.unshift(sections.splice(1, 1)[0]);
    if (force) sections.splice(2, 0, [t("Layout depth"), ["axis", "depthPull", "spacing"],
      t(
        "From the focus or a hub in each component. Depth ignores direction and does not change the search."), t("Axis · strength")]);
    const selectLabels = { axis: t("Direction"), arrows: t("Arrows") };
    const field = key => {
      if (key === "groupLabels") {
        const label = layout === "radial" ? t("Group IDs in names")
          : layout === "constellation" ? t("Highlight representatives") : t("Group labels");
        return `<label class="check"><input type="checkbox" id="groupLabels">${label}</label>`;
      }
      if (selectLabels[key]) return `<label class="pick">${selectLabels[key]}<select id="${key}"></select></label>`;
      const [min, max, step, , name] = dials[key];
      const label = shaded && key === "blur" ? t("Softness")
        : shaded && key === "spread" ? t("Shaded area") : t(name);
      return `<div class="dial"><label for="${key}">${label}</label><output for="${key}"></output>`
        + `<input type="range" id="${key}" min="${min}" max="${max}" step="${step}"></div>`;
    };
    const shape = force ? `<div id="formation">
      <div class="shape-line">
        <button id="gather" type="button"><svg viewBox="0 0 22 16" aria-hidden="true"><path d="M4 10 8 4 14 3 18 9 13 13 7 12ZM8 4 13 13 14 3 7 12" fill="none"/><circle cx="4" cy="10" r="1.6"/><circle cx="8" cy="4" r="1.5"/><circle cx="14" cy="3" r="1.5"/><circle cx="18" cy="9" r="1.6"/><circle cx="13" cy="13" r="1.5"/><circle cx="7" cy="12" r="1.5"/></svg>${t("Gather")}</button>
        <button id="columns" type="button"><svg viewBox="0 0 22 16" aria-hidden="true"><path d="M4 4V12 M11 2V14 M18 4V12" fill="none"/><circle cx="4" cy="4" r="1.4"/><circle cx="4" cy="12" r="1.4"/><circle cx="11" cy="2" r="1.4"/><circle cx="11" cy="8" r="1.4"/><circle cx="11" cy="14" r="1.4"/><circle cx="18" cy="4" r="1.4"/><circle cx="18" cy="12" r="1.4"/></svg>${t("Vertical")}</button>
        <button id="playSpread" type="button" title="${t("Preview both shapes and return")}">${t("Preview")}</button>
      </div>${field("unfold")}${field("atmosphere")}<small id="motionNote" role="status"></small></div>` : "";
    $("adjustments").innerHTML = shape + sections.map(([title, keys, hint, brief], i) =>
      `<details class="setting" ${i < 2 || (!force && i === 2) ? "open" : ""}><summary>${title}`
        + (brief ? ` <span>${brief}</span>` : "") + "</summary>" + keys.map(field).join("")
        + (hint ? `<small>${hint}</small>` : "") + "</details>").join("");
    const preset = $("tuningTools").querySelector(".preset");
    if (force) {
      $("adjustments").after(preset);
      setOptions("axis", choices(axes), selectLabels.axis);
      $("gather").onclick = () => patch({ unfold: 0 });
      $("columns").onclick = () => patch({ unfold: 100 });
      $("playSpread").onclick = replay;
    } else $("tuningTools").prepend(preset);
    setOptions("arrows", choices(arrowModes), selectLabels.arrows);
    renderedLayout = layout;
  }
  function display(input, value) {
    input.value = value;
    const portion = (value - Number(input.min)) / (input.max - input.min);
    input.style.setProperty("--fill", `${portion * 100}%`);
    const label = valueText(input.id, value);
    input.previousElementSibling.textContent = label;
    input.setAttribute("aria-valuetext", label);
  }
  function refreshControls() {
    if (renderedLayout !== view.layout) fields(view.layout);
    else if (shaded !== (paint.point === "print")) {
      const panes = () => [...$("adjustments").querySelectorAll("details")];
      const open = panes().map(section => section.open);
      const rail = $("rail").scrollTop;
      fields(view.layout);
      panes().forEach((section, i) => { section.open = open[i]; });
      $("rail").scrollTop = rail;
    }
    const config = view.tuning;
    for (const key of Object.keys(dials)) {
      const slider = $(key);
      if (slider) display(slider, config[key]);
    }
    if ($("atmosphere")) {
      const dial = $("atmosphere").closest(".dial");
      dial.title = t("The far light and contrast are depth cues. Positions in depth have no data meaning.");
      const side = !!view.space?.bundle;
      $("formation").querySelector('label[for="unfold"]').textContent = side ? t("Activity spread") : t("Vertical spread");
      $("columns").lastChild.textContent = side ? t("Spread") : t("Vertical");
    }
    if ($("axis")) {
      const disconnected = !view.edges.some(e => e.from !== e.to);
      for (const key of ["gather", "columns", "unfold"]) $(key).disabled = disconnected;
      $("gather").setAttribute("aria-pressed", String(config.unfold === 0));
      $("columns").setAttribute("aria-pressed", String(config.unfold === 100));
      $("axis").value = config.axis;
      for (const key of ["depthPull", "spacing"]) $(key).disabled = config.axis === "free";
    }
    $("arrows").value = config.arrows;
    $("groupLabels").checked = config.groupLabels;
    if ($("groupSize")) $("groupSize").disabled = !config.groupLabels;
    const intensity = shaded ? config.wash : config.glow;
    $("spread").disabled = !intensity;
    $("blur").disabled = !intensity;
    $("labelSize").disabled = !config.labels;
    $("preset").value = Object.keys(presets).find(name => {
      const values = { ...defaults, ...presets[name].values };
      return Object.keys(defaults).every(key => values[key] === config[key]);
    }) || "custom";
    $("pinHelp").hidden = view.layout !== "constellation";
    $("largeHint").hidden = view.layout === "constellation" || view.base.nodes.length <= 350;
    $("largeHint").textContent = t("Release a slider to redraw this large map.");
    $("unpin").hidden = !view.pins?.size;
    $("unpin").textContent = t("Release all") + "  " + (view.pins?.size || 0);
    $("pinText").textContent = t(
      "Hold Alt to move the entire group. To pin, choose Pin or use Shift + arrow keys on a point. Shift + double-click or Shift + Delete releases it. Orbit with Shift + drag or use the arrow keys on Orbit.");
  }
  const patch = delta => update({ tuning: { ...view.tuning, ...delta } });
  $("adjustments").oninput = event => {
    const input = event.target;
    if (input.type !== "range") return;
    display(input, input.valueAsNumber);
    // Large maps wait for release rather than queuing stale, expensive layouts.
    if (view.base && view.base.nodes.length <= 350) {
      update({ tuning: { ...view.tuning, [input.id]: input.valueAsNumber } }, input.id);
    }
  };
  $("adjustments").onchange = event => {
    const input = event.target;
    const value = input.type === "range" ? input.valueAsNumber : input.type === "checkbox" ? input.checked : input.value;
    if (view.tuning[input.id] !== value) patch({ [input.id]: value });
    else update(null);
  };
  $("preset").onchange = () => update({ tuning: { ...defaults, ...presets[$("preset").value].values } });
  $("resetTune").onclick = () => update({ tuning: { ...defaults } });
  $("theme").onchange = () => update({ theme: $("theme").value });
  $("openNetwork").onclick = () => { openMap(); show("adjust", true); };
  $("unpin").onclick = clearPins;

  function groupList() {
    if (!view.rows || view.comparing) return;
    const rows = view.rows, omitted = view.omitted;
    const locked = view.locked !== undefined;
    const q = $("groupSearch").value.trim().toLowerCase();
    const count = rows.length - omitted.size;
    const constellation = view.layout === "constellation";
    $("groupIntro").textContent = (constellation
      ? t("Showing {0} of {1} sets by representative. Hiding a set also removes it from the table and exports.", count, rows.length)
      : t("Sets shown · {0} of {1}. Point or tab to a row to locate it. Hidden sets are omitted from the table and exports.", count, rows.length))
      + (locked ? t(" The focus stays visible.") : "");
    $("showAll").disabled = !omitted.size;
    $("hideAll").disabled = count === Number(locked);
    $("hideAll").textContent = locked ? t("Focus only") : names.hideAll;
    const isolated = t("Isolated objects");
    const matches = rows.filter(({ group, members }) => {
      if (!q) return true;
      const key = group ? "g" + group : isolated.toLowerCase();
      if (constellation && group ? key === q : key.includes(q)) return true;
      return members.some(({ node }) => [node.display, node.id, node.gitBranch].join(" ").toLowerCase().includes(q));
    });
    const list = $("members");
    previewGroup(null);
    const active = document.activeElement;
    const anchor = list.contains(active) ? active.id : "";
    list.innerHTML = matches.slice(0, listLimit).map(({ group, members, representative }) => {
      const checked = !omitted.has(group), fixed = group === view.locked;
      const id = group ? "G" + group : "—";
      const text = group ? representative.display : isolated;
      const name = escape(group ? text + " " + id : text);
      const size = members.length;
      const color = groupColor(paint, group);
      const label = constellation
        ? `<span class="representative" title="${name}" style="border-color:${color}">${escape(text)}</span>`
        : `<b style="color:${color}">${id}</b><span>${escape(text)}</span>`;
      return `<div class="groupRow" data-row="${group}"><label><input id="check-${group}" type="checkbox" data-g="${group}" `
        + `${checked ? "checked" : ""} ${fixed ? "disabled" : ""}>${label}`
        + `<small>${t(size === 1 ? "{0} item" : "{0} items", size)}</small></label>`
        + `<button id="solo-${group}" data-solo="${group}" aria-label="${t("Only show")} ${name}${locked && !fixed ? t(" and focus") : ""}">${t("Only")}</button></div>`;
    }).join("") || t("No matching groups.");
    if (anchor) $(anchor)?.focus({ preventScroll: true });
    $("moreGroups").hidden = matches.length <= listLimit;
    $("moreGroups").textContent = t("Show more") + ` (${matches.length - listLimit})`;
  }

  function previewGroup(row) {
    const paper = $("paper");
    const group = row?.dataset.row;
    const visible = group !== undefined && !view.omitted.has(Number(group));
    const key = visible ? group : "";
    if ((paper.dataset.group || "") === key) return;
    paper.dataset.group = key;
    paper.classList.toggle("locating", visible);
    for (const star of paper.querySelectorAll(".star")) {
      star.classList.toggle("located", star.dataset.group === key);
    }
  }
  for (const name of ["mouseover", "focusin"]) {
    $("members").addEventListener(name, e => previewGroup(e.target.closest(".groupRow")));
  }
  for (const name of ["mouseleave", "focusout"]) {
    $("members").addEventListener(name, () => previewGroup(null));
  }
  $("members").onchange = event => {
    const next = new Set(view.omitted), id = Number(event.target.dataset.g);
    if (event.target.checked) next.delete(id);
    else next.add(id);
    setHidden([...next]);
  };
  function hideExcept(only) {
    setHidden(view.rows.map(row => row.group).filter(id => id !== only && id !== view.locked));
  }
  $("members").onclick = e => {
    if (e.target.dataset.solo !== undefined) hideExcept(Number(e.target.dataset.solo));
  };
  $("showAll").onclick = () => setHidden([]);
  $("hideAll").onclick = () => hideExcept();
  $("groupSearch").oninput = () => { listLimit = 50; groupList(); };
  $("moreGroups").onclick = () => { listLimit += 50; groupList(); };
  $("saveStyle").onclick = () => {
    const body = JSON.stringify({ theme: choice, tuning: view.tuning }, null, 2) + "\n";
    save(new Blob([body], { type: "application/json" }), "atlas-settings.json");
  };
  $("loadStyle").onclick = () => $("styleInput").click();
  $("styleInput").onchange = async event => {
    const file = event.target.files[0];
    if (!file) return;
    event.target.value = "";
    try {
      if (file.size > 65536) throw new Error("Too large");
      const recipe = readSettings(JSON.parse(await file.text()));
      update(recipe);
      $("styleNote").textContent = t("Settings applied. ") + names.styleNote;
    } catch {
      $("styleNote").textContent = t("Could not read these settings. Choose an Atlas settings JSON.");
    }
  };

  function render(selection, theme, palette) {
    view = selection;
    choice = theme;
    paint = palette;
    const network = Boolean(view.rows);
    const count = view.rows?.filter(row => row.group).length || 0;
    $("theme").value = theme;
    for (const option of $("theme").options) {
      const key = option.value;
      // Older named links and recipes still open in their original palette.
      option.hidden = key === "blueprint" && key !== theme;
      option.textContent = t(themeNames[key]) + (key === theme && key !== paint.name
        ? " · " + t(themeNames[paint.name]) : "");
    }
    $("tuningTools").hidden = !network;
    $("switchNetwork").hidden = isNetwork(view.layout);
    $("adjustTab").hidden = $("tabs").hidden || (isNetwork(view.layout) && !network);
    $("groupsTab").hidden = !view.rows || view.comparing;
    $("groupsTab").textContent = t("Groups") + " " + count;
    if (network) refreshControls();
    if (listRows !== view.rows) {
      listRows = view.rows;
      listLimit = 50;
      $("groupSearch").value = "";
    }
    show(pane);
  }
  return { render, show };
}
