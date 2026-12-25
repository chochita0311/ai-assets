// Optional, offline browser checks. Only the bundled examples and generated
// records below enter the page. Nothing is added to distributed readers.
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

function examples() {
  const root = mkdtempSync(join(tmpdir(), "atlas-reader-"));
  const skill = fileURLToPath(new URL("../", import.meta.url));
  const render = (name, ...args) => {
    const out = join(root, name);
    execFileSync("python3", ["-B", "scripts/atlas.py", ...args, "--out", out], { cwd: skill });
    return readFileSync(join(out, "index.html"), "utf8");
  };
  try {
    const source = join(root, "example.json");
    const nodes = Array.from({ length: 65 }, (_, i) =>
      ({ id: "n" + i, label: "Record " + i, kind: "source", source: "Sample " + i }));
    const edges = nodes.slice(1).map(n => ({ from: "n0", to: n.id, label: "uses",
      status: "observed", source: "Row " + n.id }));
    writeFileSync(source, JSON.stringify({ version: 1, view: "map", title: "Coverage", summary: "Test", nodes, edges }));
    function chain(n) {
      const path = join(root, "route" + n + ".json");
      writeFileSync(path, JSON.stringify({ version: 1, view: "map", title: "Path", summary: "Test",
        nodes: nodes.slice(0, n), edges: edges.slice(0, n - 1).map((e, i) => ({ ...e, from: nodes[i].id })) }));
      return path;
    }
    const groups = join(root, "groups.csv");
    writeFileSync(groups, "label,group,value\nJan,East,10\nJan,West,20\nFeb,East,30\n");
    const sessions = join(root, "sessions.json");
    writeFileSync(sessions, JSON.stringify({ version: 1, view: "map", title: "Review", summary: "Test",
      nodes: ["main", "feature/one", "feature/one", "main", "main"].map((gitBranch, i) => ({
        ...nodes[i], gitBranch, kind: "session", label: i ? "Review " + i : "<Search> & Cart"
      })), edges: [edges[0], edges[1], { ...edges[3], from: "n3" }] }));
    return {
      Catalog: readFileSync(join(skill, "assets/catalog.html"), "utf8"),
      Branches: render("branches", "model", sessions, "--layout", "constellation"),
      Route: render("route", "model", chain(42), "--layout", "constellation", "--limit", "42",
        "--focus", "n0", "--to", "n41"),
      Center: render("center", "model", chain(3), "--layout", "links"),
      Axes: render("axes", "csv", groups, "--y-label", "Region"),
      Search: render("search", "model", source, "--layout", "constellation"),
      Scope: render("scope", "model", source, "--layout", "constellation", "--focus", "n0", "--limit", "3"),
      Delivery: render("delivery", "csv", "assets/examples/records/bar.csv"),
      Matrix: render("matrix", "model", "assets/examples/learning.json", "--layout", "links"),
      Schema: render("schema", "erd", "assets/examples/orders.sql", "--lang", "ko")
    };
  } finally {
    rmSync(root, { recursive: true });
  }
}

async function run(sources) {
  const frame = document.querySelector("iframe"), status = document.querySelector("p");
  const paints = ["paper", "night", "mono", "charcoal"];
  const errors = [];
  function check(ok, message) {
    if (!ok) throw new Error(message);
  }
  async function exercise(name, doc) {
    const win = doc.defaultView;
    const get = selector => doc.querySelector(selector);
    const all = selector => [...doc.querySelectorAll(selector)];
    const set = (selector, value, type = "change") => {
      get(selector).value = value;
      get(selector).dispatchEvent(new win.Event(type, { bubbles: true }));
    };
    const key = value => doc.activeElement.dispatchEvent(new win.KeyboardEvent("keydown",
      { key: value, bubbles: true, cancelable: true }));
    if (name === "Catalog") {
      const card = get("#line"), panel = get(".window"), image = get(".picture img");
      card.querySelector(".open").click();
      key("ArrowRight");
      check(get("#name").textContent === card.nextElementSibling.querySelector(".type").textContent,
        "Cannot browse immediately after opening an example");
      key("ArrowLeft");
      for (const paint of paints) {
        get("#specimen .theme-trigger").click();
        get("#reader-themes-" + paint).click();
        await image.decode();
        check(card.querySelector(".drawing").src === image.src && image.src === get("#export").href
          && get("#export").download === "line-" + paint + ".svg", "Preview and SVG disagree");
        check(get(".prompt").textContent.includes("--layout line --theme " + paint), "Wrong prompt theme");
        const area = panel.getBoundingClientRect(), plot = image.getBoundingClientRect();
        check(Math.abs(plot.left - area.left - (area.right - plot.right)) < 1
          && Math.abs(2 * (plot.top - area.top) - (area.bottom - plot.bottom)) < 1, "Figure alignment");
      }
      for (let step = 0; step < 8; step++) get("#more").click();
      panel.scrollTo(100, 80);
      get("#data").click();
      panel.scrollTo(0, 100);
      get("#figure").click();
      check(panel.scrollLeft === 100 && panel.scrollTop === 80, "Figure position lost");
      get("#data").click();
      check(panel.scrollTop === 100, "Source position lost");
      return;
    }
    check(get("#paper svg"), "Drawing missing");
    if (name === "Branches") {
      get('#paper [data-node="2"]').focus();
      key("Enter");
      for (const paint of paints) {
        set("#theme", paint);
        check(!/\bG\d+\b/.test(get("#paper svg").textContent), "Group IDs on the map");
        const info = get("#inspector").textContent;
        check(info.includes("Git branch · feature/one") && info.includes("<Search> & Cart (G1)"), "Wrong session context");
        check(!get("#inspector search"), "Unescaped label");
        get("#groupsTab").click();
        set("#groupSearch", "feature/one", "input");
        check(all(".groupRow").length === 1 && get(".representative").textContent === "<Search> & Cart", "Member lookup");
        set("#groupSearch", "G2", "input");
        check(get(".representative").textContent === "Review 3", "Local group ID lookup");
        set("#groupSearch", "", "input");
        get("#solo-1").click();
        check(all("#paper .star").length === 3, "Isolating a named group");
        get("#showAll").click();
        check(all("#paper .star").length === 5, "Restoring named groups");
      }
      return;
    }
    if (name === "Route") {
      for (const paint of paints) {
        set("#theme", paint);
        check(get("#layout option[value=auto]").disabled, "Auto cannot show this route");
        check(!get("#layout option[value=clusters]").disabled, "Valid path disabled");
        get("#compare").click();
        check(!get("#viewOptions [data-view=links]") && !get("#viewOptions [data-view=matrix]")
          && get("#viewLimits").textContent.includes("42 objects"), "Incomplete route allowed");
        get("#viewOptions [data-view=clusters]").click();
        check(get("#counts").textContent.includes("42/42"), "Lost route");
        get("#back").click();
      }
      return;
    }
    if (name === "Center") {
      for (const paint of paints) {
        set("#theme", paint);
        get("#compare").click();
        const radial = get("#viewOptions [data-view=radial]");
        check(radial.textContent.includes("Auto focus #2"), "Default row treated as a center");
        radial.click();
        check(get('#paper [data-node="2"].chosen') && !get("#caption").textContent.includes("Selected #1"),
          "Automatic center was not highlighted");
        let saved;
        const original = win.URL.createObjectURL;
        win.URL.createObjectURL = blob => { saved = blob; return "about:blank"; };
        win.HTMLAnchorElement.prototype.click = () => {};
        get("#svg").click();
        win.URL.createObjectURL = original;
        const text = await saved.text();
        check(text.includes("Auto focus #2") && !text.includes("Selected #1"), "Wrong saved center");
        get("#back").click();
        set("#layout", "clusters");
        check(get('#paper [data-node="2"].chosen'), "Default network hub differs from direct opening");
        get("#back").click();
        get('#paper [data-node="1"]').focus();
        key("Enter");
        set("#layout", "radial");
        check(get('#paper [data-node="1"].chosen') && get("#caption").textContent.includes("Focus #1"),
          "Discarded intentional center");
        get("#reset").click();
      }
      return;
    }
    if (name === "Axes") {
      for (const paint of paints) {
        set("#theme", paint);
        check(get(".heat-cells") && get("#paper").textContent.includes("Region"), "Missing heatmap row heading");
        get("#compare").click();
        get("#viewOptions [data-view=bar]").click();
        const bars = get("#paper");
        check(bars.textContent.includes("East · Jan") && bars.textContent.includes("West · Jan"),
          "Ambiguous categories on switch");
        check(bars.textContent.includes("Region") && bars.textContent.includes("Value"), "Axis changed meaning");
        get("#back").click();
      }
      return;
    }
    if (name === "Delivery") {
      // Intercept only the final local save inside this disposable frame.
      // Keep the browser's real SVG decoder and PNG encoder for the first run.
      const urls = new Map();
      const create = win.URL.createObjectURL.bind(win.URL);
      win.URL.createObjectURL = blob => {
        const url = create(blob);
        if (blob.type === "application/zip") urls.set(url, blob);
        return url;
      };
      let capture;
      win.HTMLAnchorElement.prototype.click = function() {
        capture?.({ file: this.download, blob: urls.get(this.href) });
      };
      function download() {
        return new Promise((resolve, reject) => {
          const timer = setTimeout(() => reject(new Error("No archive download")), 5000);
          capture = result => { clearTimeout(timer); resolve(result); };
          get("#bundle").click();
        });
      }
      get('#paper [data-node="3"]').focus();
      key("Enter");
      get("#compare").click();
      check(get("#viewOptions [data-view=waterfall] small").textContent, "Cumulative assumption");
      check(get("#back").disabled, "Comparing changed history");
      key("Escape");
      check(get("#comparison").hidden && doc.activeElement === get("#compare"), "Escape from comparison");
      get("#compare").click();
      get("#viewOptions [data-view=waterfall]").click();
      check(get("#layout").value === "waterfall" && get("#comparison").hidden, "Choose a format");
      check(get("#key").textContent.includes("Each row must be a change"), "Lost the interpretation condition");
      get("#back").click();
      check(get('#paper [data-node="3"].chosen') && get("#layout").value === "auto", "Restore selection");
      get("#exportToggle").click();
      for (const paint of paints) {
        set("#theme", paint);
        get("#compare").click();
        check(get("#viewOptions [data-view=radar]"), "Missing alternative");
        check(doc.body.scrollWidth <= win.innerWidth + 1, "Open controls overflow");
        get("#compare").click();
      }
      set("#exportPaint", "paper");
      const pending = download();
      set("#layout", "line");
      set("#exportPaint", "night");
      const full = await pending;
      check(full.file === "figure.zip" && full.blob, "Missing full archive");
      const body = await full.blob.text();
      check(body.includes("figure.png") && body.includes("./figure.svg") && body.includes("Bar chart")
        && body.includes("Selected #3") && !body.includes("graph.json"), "Archive changed with reader");
      check(!get("#bundle").disabled, "Download stayed busy");
      win.HTMLCanvasElement.prototype.toBlob = done => done(null);
      const failedPNG = download();
      get("#exportToggle").click();
      const fallback = await failedPNG;
      set("#theme", "paper");
      check(get("#downloads").hidden && get("#downloadStatus").offsetHeight > 0, "Hidden PNG warning");
      const text = await fallback.blob.text();
      check(fallback.file === "figure-svg.zip" && text.includes("Line chart")
        && !text.includes("figure.png") && get("#downloadStatus").textContent.includes("without PNG"), "Missing fallback");
      get("#dismissDownload").click();
      check(!get("#downloadStatus").textContent && doc.activeElement === get("#exportToggle"), "Dismiss warning");
      return;
    }
    if (name === "Scope") {
      for (const paint of paints) {
        set("#theme", paint);
        const initial = get("#counts").textContent;
        get("#compare").click();
        check(get("#viewOptions [data-view=links]") && !get("#viewOptions [data-view=timeline]"), "Local eligibility");
        check(get("#viewLimits").textContent.includes("No recorded times"), "Missing reason");
        get("#viewOptions [data-view=links]").click();
        check(get("#counts").textContent === initial && initial.includes("3/65"), "Lost explicit cap");
        check(get("#layout").value === "links", "Wrong switch");
        get("#adjustTab").click();
        get("#openNetwork").click();
        check(get("#layout").value === "constellation" && get("#counts").textContent === initial, "Adjust lost cap");
        get("#back").click();
        check(get("#layout").value === "links", "Adjust return");
        get("#back").click();
        check(get("#layout").value === "constellation", "Wrong return");
      }
      return;
    }
    let tableSelection;
    if (name === "Search") {
      get("#search").focus();
      set("#search", "Sample", "input");
      check(all("#results .result").length === 30, "Initial page");
      for (const offset of [30, 60]) {
        get("#results button:last-child").click();
        check(!get("#results").hidden && doc.activeElement === all("#results .result")[offset], "Page " + offset);
      }
      check(all("#results .result").length === 65, "Final page");
      key("ArrowDown");
      check(doc.activeElement.dataset.jump === "62", "Next result");
      key("Escape");
      check(get("#results").hidden && doc.activeElement === get("#search"), "Return from search");
      set("#search", "Absent", "input");
      check(!get("#results .result") && get("#results").innerText.trim(), "Empty search");
      key("Escape");
      set("#search", "Record 0", "input");
      key("Enter");
      get("#connections button:last-child").click();
      check(doc.activeElement === all("#connections .result")[30], "More evidence");
    } else if (name === "Matrix") {
      get('#paper [data-node="2"]').focus();
      key("Enter");
      set("#layout", "matrix");
      get("#list").click();
      tableSelection = !!get('#paper button[data-jump="2"][aria-current=true]');
      get("#map").click();
    } else {
      for (const summary of all("#inspector summary")) summary.click();
    }
    for (const paint of paints) {
      set("#theme", paint);
      check(doc.documentElement.dataset.theme === paint, "Wrong theme");
      check(doc.body.scrollWidth <= win.innerWidth + 1, "Horizontal page overflow");
      if (name === "Schema") {
        check(all("#inspector details[open]").length === 2, "Closed schema evidence");
      } else if (name === "Search") {
        check(all("#connections .result").length === 60, "Lost evidence page");
      } else {
        check(all('#paper [data-node="2"].chosen').length === 2, "Visible row and column");
        function checkExample(label, row) {
          const live = (get("#paper").textContent + " " + get("#key").textContent).replace(/\s+/g, " ");
          const examples = live.match(/(?:Reading example|Selected cell) · Row /g);
          check(examples?.length === 1 && live.includes(label + " · Row " + row + " → column Order 42 log · 1 × cites"),
            "Live matrix example for " + row);
        }
        checkExample("Reading example", "02 Order retry");
        // Observe the actual SVG before the native save action. Both hooks
        // disappear with this disposable fixture. Also verify a real file by hand.
        let saved;
        win.URL.createObjectURL = blob => { saved = blob; return "about:blank"; };
        win.HTMLAnchorElement.prototype.click = () => {};
        async function figure() {
          saved = null;
          get("#svg").click();
          return new DOMParser().parseFromString(await saved.text(), "image/svg+xml");
        }
        const fill = win.getComputedStyle(doc.documentElement).getPropertyValue("--peach").trim();
        function axes(image) {
          return [...image.querySelectorAll("[data-axis]")].filter(a => a.querySelector("rect").getAttribute("fill") === fill)
            .map(a => a.dataset.axis + a.dataset.node).join(" ");
        }
        const image = await figure();
        check(axes(image) === "col2 row2", "Saved row and column");
        check(tableSelection, "Link table");
        const text = doc => doc.documentElement.textContent.replace(/\s+/g, " ");
        check(text(image).includes("Row 02 Order retry → column Order 42 log"), "Selected example");
        get('#paper [data-from="2"][data-to="3"]').focus();
        key("Enter");
        checkExample("Selected cell", "02 Order retry");
        check(doc.activeElement === get('#paper [data-from="2"][data-to="3"]'), "Keep cell focus");
        const cell = await figure();
        check(axes(cell) === "col3 row2" && text(cell).includes("Selected cell #2 → #3"), "Saved cell");
        get("#list").click();
        const row = get('#paper button[data-edge="1"][aria-current=true]');
        check(row && !get("#key").textContent.includes("count"), "Selected relation in table");
        const first = get('#paper button[data-edge="0"]');
        first.focus();
        first.click();
        check(first.getAttribute("aria-current") === "true" && !row.hasAttribute("aria-current"), "Change record");
        get("#map").click();
        check(get('#paper [data-from="1"][data-to="3"].picked'), "Cell from table");
        checkExample("Selected cell", "01 Response timeout");
        get('#paper [data-axis="row"][data-node="2"]').focus();
        key("Enter");
        checkExample("Reading example", "02 Order retry");
      }
    }
  }
  const widths = [1200, 390];
  for (const width of widths) for (const [name, html] of Object.entries(sources)) {
    const item = document.createElement("li");
    document.querySelector("ol").append(item);
    item.textContent = name + " · " + width + " px";
    frame.width = width;
    const loaded = new Promise(resolve => { frame.onload = resolve; });
    frame.srcdoc = html;
    await loaded;
    try {
      await exercise(name, frame.contentDocument);
      item.append(" · passed");
    } catch (error) {
      errors.push(error.message);
      item.append(" · " + error.message);
    }
  }
  frame.remove();
  status.textContent = errors.length ? errors.length + " failed" : (widths.length * Object.keys(sources).length) + " passed · 4 themes";
  document.body.dataset.result = errors.length ? "failed" : "passed";
}

if (process.argv.length !== 3) throw new Error("Provide a new local HTML output path");
const data = JSON.stringify(examples()).replaceAll("<", "\\u003c");
writeFileSync(process.argv[2], `<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Graph Atlas reader checks</title>
<style>body{font:16px/1.6 system-ui;margin:5vw}iframe{position:fixed;left:110vw;top:0;border:0;height:820px}
p{font-weight:650}[data-result=passed] p{color:#006456}[data-result=failed] p{color:#ab3518}</style>
<h1>Graph Atlas reader checks</h1><p>Running…</p><ol></ol><iframe title="Synthetic reader"></iframe>
<script>(${run})(${data})</script></html>`, { flag: "wx" });
