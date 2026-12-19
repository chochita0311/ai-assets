/* Structured software and work diagrams share the link router and palette.
   These profiles own the meaning, compartments and terminals of the marks. */
import { changeName, escape, kindName, stateName, words } from "./model.mjs";
import { categoryInk, roleInk } from "./themes.mjs";
import { elbows, headingBand, mono, numberStamp, rect, sizeOf, stampWidth, stroke, symbol, text, wrap } from "./svg.mjs";
import { decimalScale } from "./quantities.mjs";

export function scheduleTimes(nodes, edges) {
  const scale = decimalScale(nodes.map(n => n.data.duration));
  const jobs = new Map(nodes.map((n,i) => [n.id, { duration: scale.digits[i], start: 0n, after: [], pending: 0 }]));
  for (const e of edges) {
    jobs.get(e.from).after.push(jobs.get(e.to));
    jobs.get(e.to).pending++;
  }
  const queue = [...jobs.values()].filter(job => !job.pending);
  let finish = 0n;
  for (const job of queue) {
    job.end = job.start + job.duration;
    if (job.end > finish) finish = job.end;
    for (const child of job.after) {
      if (job.end > child.start) child.start = job.end;
      if (!--child.pending) queue.push(child);
    }
  }
  if (queue.length !== nodes.length) throw new Error("Circular schedule");
  for (const job of queue.reverse()) {
    job.latest = finish;
    for (const next of job.after) {
      const start = next.latest - next.duration;
      if (start < job.latest) job.latest = start;
    }
    job.float = job.latest - job.end;
  }
  for (const job of queue) {
    for (const field of ["duration","start","end","latest","float"]) job[field] = scale.number(job[field]);
  }
  return { jobs, finish: scale.number(finish) };
}

function structureGroup(node, x, y, body) {
  return `<g data-node="${node.number}" transform="translate(${x} ${y})"><title>${escape(node.display)}</title>${body}</g>`;
}

function structureLines(lines, x, y, size, color, weight = 600, fixed = false) {
  return lines.map((s, i) => text(x, y + i * (size + 5), s, size, color, weight, "start", fixed ? mono : undefined)).join("");
}

function organization(graph, view) {
  const { paint: p, nodes, edges, narrow, focus } = view;
  const w = narrow ? 165 : 214, gap = narrow ? 18 : 32;
  const boxes = new Map(nodes.map(node => [node.id, {
    node, title: wrap(node.display, w - 30, 16), type: wrap(kindName(graph, node), w - 87, 12), children: []
  }]));
  for (const e of edges) {
    const a = boxes.get(e.from), b = boxes.get(e.to);
    a.children.push(b);
    b.parent = a;
  }
  let x = 24;
  const bands = [];
  function place(box, depth) {
    box.depth = depth;
    box.height = 30 + box.title.length * 21 + box.type.length * 17;
    bands[depth] = Math.max(bands[depth] || 0, box.height);
    for (const child of box.children) place(child, depth + 1);
    if (box.children.length) box.cx = (box.children[0].cx + box.children.at(-1).cx) / 2;
    else {
      box.cx = x + w / 2;
      x += w + gap;
    }
  }
  for (const b of boxes.values()) if (!b.parent) place(b, 0);
  let y = 24;
  const starts = bands.map(h => { const top = y; y += h + 60; return top; });
  let content = "";
  for (const e of edges) {
    const a = boxes.get(e.from), b = boxes.get(e.to), dest = starts[b.depth];
    const d = elbows([[a.cx, starts[a.depth] + bands[a.depth]], [a.cx, dest - 32],
      [b.cx, dest - 32], [b.cx, dest - 1]]);
    content += `<g data-edge="${e.index}"><title>${escape(e.label)}</title>${stroke(d,e,p)}</g>`;
  }
  for (const b of boxes.values()) {
    const { node, depth, title, type } = b;
    const active = node.id === focus;
    const branch = categoryInk(p, depth);
    const fill = depth ? branch.fill : p.teal, tone = depth ? p.ink : p.reverse;
    content += structureGroup(node, b.cx - w / 2, starts[depth],
      rect(0,0,w,bands[depth],fill,active ? p.clay : branch.ink,4,active ? 2.6 : 1.35) +
      text(w-14,23,"#" + node.number,12,depth ? p.muted : tone,550,"end",mono) +
      `<path transform="translate(14 10) scale(.88)" d="${symbol(node.kind)}" stroke="${depth ? branch.ink : tone}" fill="none" stroke-width="1.7" stroke-linejoin="round"/>` +
      structureLines(type,36,23,12,depth ? branch.ink : tone,680) +
      structureLines(title,14,33 + type.length * 17,16,tone,710));
  }
  return { width: x + 24 - gap, height: y - 36, content, annotations: [] };
}

function classProfile(graph, view) {
  const p = view.paint, width = view.narrow ? 218 : 278;
  const measure = (node, degree) => {
    const title = wrap(node.label, width - 65 - sizeOf("#" + node.number, true) * 13, 17.5);
    const sections = ["attributes", "methods"].map(key =>
      (node.data?.[key] || []).flatMap(s => wrap(s, width - 32, 14, Infinity, true)));
    const header = 20 + title.length * 22 + (node.kind === "interface" ? 18 : 0);
    const height = Math.max(28 * degree + 15,
      header + sections.reduce((h, rows) => h + 19 + 19 * Math.max(1, rows.length), 0));
    return { node, width, height, header, title, sections, left: [], right: [] };
  };
  function body({ x, y, height, header, title, sections, node }) {
    const chosen = node.id === view.focus;
    const contract = node.kind === "interface", tone = contract ? p.focus : p.teal;
    const baseline = contract ? 45 : 27;
    let html = rect(0,0,width,height,p.face,chosen ? p.clay : p.steel,5,chosen ? 2.6 : 1.3)
      + headingBand(width, header, tone)
      + `<path transform="translate(14 ${baseline-14})" d="${symbol(node.kind)}" stroke="${p.reverse}" fill="none" stroke-width="1.6" stroke-linejoin="round"><title>${escape(kindName(graph,node))}</title></path>`
      + (contract ? text(40,21,"«interface»",12,p.reverse,650,"start",mono) : "")
      + text(width-14,baseline-1,"#" + node.number,12.5,p.reverse,550,"end",mono);
    title.forEach((line,i) => { html += text(40,baseline+22*i,line,17.5,p.reverse,690); });
    let pos = header;
    for (const [i,rows] of sections.entries()) {
      html += `<path stroke="${i ? p.steel : p.rule}" d="M1 ${pos}H${width-1}"/>`;
      html += structureLines(rows.length ? rows : ["—"],14,pos+24,14,
        !rows.length ? p.muted : i ? p.focus : p.ink,540,true);
      pos += 19 + 19 * Math.max(rows.length,1);
    }
    return structureGroup(node, x, y, html);
  }
  function connect(d,e) {
    const color = p.colors[e.status];
    const whole = ["composes","aggregates"].includes(e.label);
    const general = ["extends","implements"].includes(e.label);
    const marker = "uml-" + e.index;
    const dash = ["depends","implements"].includes(e.label) ? "6 4" : "none";
    const head = whole ? "M1 7L9 1 17 7 9 13Z" : general ? "M1 1L13 7 1 13Z" : "M1 1L12 7 1 13";
    const fill = e.label === "composes" ? color : whole || general ? p.canvas : "none";
    const defs = `<defs><marker id="${marker}" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="14" refX="${whole ? 17 : 13}" refY="7" orient="auto-start-reverse"><path d="${head}" fill="${fill}" stroke="${color}" stroke-width="1.65"/></marker></defs>`;
    return defs + `<path d="${d}" stroke="${color}" fill="none" stroke-width="1.7" stroke-dasharray="${dash}" marker-${whole ? "start" : "end"}="url(#${marker})"/>`;
  }
  return { measure, body, connect };
}

function groupedColumns(nodes, key) {
  const groups = new Map();
  for (const n of nodes) {
    const name = key(n);
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push(n);
  }
  return [...groups.values()];
}

function structureProfile(graph, view) {
  const { paint: p, layout: type, nodes, edges, narrow } = view;
  const t = words(graph);
  const profile = {};
  const schedule = type === "schedule" ? scheduleTimes(nodes, edges) : null;
  const range = job => job.start + " → " + job.end;
  let width = narrow ? 179 : 228;
  if (schedule) {
    for (const job of schedule.jobs.values()) {
      for (const value of [job.duration, job.float, range(job)]) {
        width = Math.max(width, 36 + Math.ceil(sizeOf(String(value), true) * 13));
      }
    }
  }
  const forward = new Set(nodes.filter(n => n.kind === "test").map(n => n.id));
  if (type === "traceability") {
    // Only follow links in the declared direction. Coverage says nothing about the test result.
    for (let i=0; i<3; i++) for (const e of edges) if (forward.has(e.to)) forward.add(e.from);
    profile.columns = ["requirement","design","implementation","test"]
      .map(k => nodes.filter(n => n.kind === k)).filter(col => col.length);
  }
  if (type === "deployment") {
    profile.columns = groupedColumns(nodes,n => n.data.zone).map(col => groupedColumns(col,n => n.data.host).flat());
    const hostNames = new Map(nodes.map(n => [n.data.host, wrap(n.data.host, width-16, 13, Infinity, true)]));
    const band = 29 + 18 * (Math.max(...[...hostNames.values()].map(lines => lines.length))-1);
    profile.rowGap = 35 + band;
    const titles = profile.columns.map(col => wrap(col[0].data.zone, width - 6, 15));
    profile.heading = Math.max(...titles.map(lines => lines.length)) * 20 + 19 + band;
    profile.backdrop = (stacks,height) => stacks.map((col,i) => {
      const left = col[0].x - 15;
      const header = profile.heading - band;
      let html = rect(left,12,width+30,height-24,p.face,p.steel,5)
        + `<g transform="translate(${left} 12)">${headingBand(width+30,header,p.teal)}</g>`
        + structureLines(titles[i],left+14,37,15,p.reverse,720);
      for (const host of groupedColumns(col,b => b.node.data.host)) {
        const a = host[0], b = host.at(-1);
        html += rect(left+7,a.y-band,width+16,b.y+b.height-a.y+band+7,p.raised,p.steel,4)
          + structureLines(hostNames.get(a.node.data.host),left+17,a.y-band+19,13,p.ink,600,true);
      }
      return html;
    }).join("");
  }
  if (schedule) {
    const label = t("Project duration"), finish = String(schedule.finish);
    const total = [finish, graph.unit].filter(Boolean).join(" ");
    const full = label + " " + total;
    const heading = sizeOf(full)*15 <= width ? [full] : [label, ...(sizeOf(total)*15 <= width
      ? [total] : [finish, ...wrap(graph.unit || "", width, 15)])];
    profile.heading = 16 + heading.length * 20;
    profile.backdrop = () => structureLines(heading,36,34,15,p.teal,730);
  }
  profile.measure = (node, degree) => {
    const job = schedule?.jobs.get(node.id);
    const title = wrap(node.label, width - 36, 16);
    let tag = kindName(graph,node);
    const meta = [];
    if (job) {
      tag = job.float === 0 ? t("Critical") : t("Task");
      meta.push([t("Duration"), String(job.duration)], [t("Float"), String(job.float)],
        [t("Earliest"), range(job)]);
    }
    if (type === "delta") {
      const sign = { added: "+ ", removed: "− ", modified: "Δ ", unchanged: "" }[node.data.change];
      tag = sign + changeName(graph, node.data.change);
    }
    if (type === "traceability" && node.kind !== "test") {
      meta.push([forward.has(node.id) ? t("Test linked") : t("No test link"), ""]);
    }
    // Keep numbers aligned with their own label. Put a long range on the
    // next baseline as a unit, even if just its last digit would wrap.
    const notes = meta.flatMap(([label,value]) => {
      if (sizeOf(label)*13 + 10 + sizeOf(value,true)*13 <= width - 34) return [[label,value]];
      const rows = wrap(label,width - 34,13).map(row => [row,""]);
      if (value) rows.push(["",value]);
      return rows;
    });
    const mark = type === "state" && ["initial","final"].includes(node.kind);
    const left = mark ? 39 : 17;
    const tags = wrap(tag,width - left - 26 - stampWidth(node.number),12);
    const height = Math.max(46 + tags.length*17 + title.length*21 + notes.length*18, 28*degree + 32);
    return { width, height, node, title, tags, job, notes, mark, left: [], right: [] };
  };
  profile.body = ({node, title, x, y, height, tags, job, notes, mark}) => {
    const picked = node.id === view.focus;
    const warn = node.data?.change === "removed" || (type === "traceability" && !forward.has(node.id));
    const active = job?.float === 0 || node.data?.change === "added";
    const start = type === "state" && node.kind === "initial";
    const key = type === "delta" ? node.data.change : node.kind;
    const roles = { design: "concept", requirement: "question", implementation: "process", test: "source",
      component: "process", state: "process", modified: "process", task: "process" };
    const role = roleInk(p, Object.hasOwn(roles, key) ? roles[key] : key);
    const tone = warn ? p.clay : active || mark ? p.teal : role?.ink ?? p.steel;
    const frame = picked ? p.clay : tone;
    const store = type === "dataflow" && node.kind === "store";
    const corner = type === "state" ? 15 : type === "dataflow" && node.kind === "process" ? 28 : 4;
    const color = start ? p.teal : active || mark ? p.mint : warn ? p.peach : role?.fill ?? p.face;
    const labelTone = start ? p.reverse : tone;
    let html = store ? `<path d="M0 0H${width}M0 ${height}H${width}M9 0V${height}" stroke="${frame}" stroke-width="${picked ? 2.75 : 2}"/>` :
      rect(0,0,width,height,color,frame,corner,picked ? 2.75 : active ? 2 : 1.35);
    if (mark) {
      html += `<circle cx="22" cy="20" r="5" fill="${labelTone}"/>`;
      if (!start) html += `<circle cx="22" cy="20" r="8" fill="none" stroke="${tone}" stroke-width="1.7"/>`;
    }
    const titleY = 34 + tags.length * 17;
    html += structureLines(tags,mark ? 39 : 17,24,12,labelTone,730)
      + numberStamp(width-16-stampWidth(node.number),12,node.number,start ? p.mint : tone,start ? tone : p.reverse)
      + structureLines(title,17,titleY,16,start ? p.reverse : p.ink,710);
    for (const [i,[name,value]] of notes.entries()) {
      const baseline = titleY + title.length * 21 + 2 + i * 18;
      if (name) html += text(17,baseline,name,13,warn ? p.clay : p.ink,540);
      if (value) html += text(width-17,baseline,value,13,tone,660,"end",mono);
    }
    return structureGroup(node,x,y,html);
  };
  return profile;
}

function compareArchitecture(graph, view, route) {
  const p = view.paint, t = words(graph);
  const profile = structureProfile(graph,view);
  // Rank the union once per plate with identical dimensions. Removing a link
  // must not make a surviving service appear to have moved.
  const plates = ["added","removed"].map(omit => route(graph,view,{
    ...profile, include: e => e.change !== omit,
    body: b => b.node.data.change === omit ? "" : profile.body(b),
    connect: (d,e) => {
      const sign = e.change === "added" ? p.teal : e.change === "removed" ? p.clay : null;
      return (sign ? `<path d="${d}" fill="none" stroke="${sign}" stroke-width="7" opacity=".2"/>` : "") + stroke(d,e,p);
    }
  }));
  const {width,height} = plates[0];
  let content = "";
  for (const [i, plate] of plates.entries()) {
    const y = i * (height+48);
    content += text(30,y+28,i ? t("After") : t("Before"),18,p.teal,720)
      + `<path d="M30 ${y+40}H${width-30}" stroke="${p.rule}"/><g transform="translate(0 ${y+42})">${plate.content}</g>`;
  }
  const annotations = new Map(plates.flatMap(plate => plate.annotations).map(note => [note.ref,note]));
  return { width, height: 2*(height+48), content, annotations: [...annotations.values()] };
}

export function structureLayout(graph, view, route) {
  if (view.layout === "org") return organization(graph,view);
  if (view.layout === "delta") return compareArchitecture(graph,view,route);
  const profile = view.layout === "uml" ? classProfile(graph,view) : structureProfile(graph,view);
  return route(graph,view,profile);
}
