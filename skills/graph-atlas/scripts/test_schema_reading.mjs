import { test } from "node:test";
import assert from "node:assert/strict";
import { indexGraph, project } from "../assets/model.mjs";
import { present } from "../assets/geometry.mjs";
import { defaults as tuning } from "../assets/tuning.mjs";
import { draw } from "../assets/diagram.mjs";

function schema(theme = "paper", narrow = false, tail = "memo") {
  const field = (name, keys = []) => ({ name, type: "INTEGER", keys, nullable: false });
  const fk = {
    from: ["tenant", "owner_id"], to: ["store", "id"], parents: "0..1", children: "?",
    identifying: false, delete: "SET NULL", update: "NO ACTION"
  };
  const graph = indexGraph({
    view: "erd", lang: "en", title: "Who owns a record?", summary: "Synthetic", warnings: [],
    nodes: [
      { id: "owner", kind: "table", label: "owner", source: "schema:1",
        fields: [field("store", ["PK"]), field("alias", ["UK"]), field("id", ["PK"])],
        detail: "PK(store, id)" },
      { id: "record", kind: "table", label: "record", source: "schema:2",
        fields: [field("tenant", ["PK","FK"]), field("sequence", ["PK"]),
          ...Array.from({length: 8}, (_, i) => field("field_" + i)), field("owner_id"), field(tail)] }
    ],
    edges: [{ from: "record", to: "owner", source: "schema:3", status: "observed", fk,
      label: "tenant, owner_id → store, id", detail: "? → 0..1 · ON DELETE SET NULL · ON UPDATE NO ACTION" }]
  });
  const selection = present(project(graph, { layout: "erd", direction: "both", depth: 1 }), theme, tuning);
  return draw(graph, { ...selection, scaleType: narrow ? 2 : 1 }, false);
}

test("paper keeps both ends of a composite key, even outside the column preview", () => {
  for (const narrow of [true, false]) {
    const svg = schema("paper", narrow);
    assert.doesNotMatch(svg, /NaN|undefined|Infinity/);
    assert.match(svg, />owner_id<\/text>/);
    assert.match(svg, /tenant, owner_id → store, id/);
    assert.match(svg, /\? → 0\.\.1/);
    assert.match(svg, /SET NULL/);
    assert.match(svg, /NO ACTION/);
    assert.match(svg, /PK\(store, id\)/);
  }
});

test("all skins keep column names, composite joins and referential actions in the same places", () => {
  const structure = svg => svg.replace(/#[a-f0-9]{6}"/g, '#ink"').replace(/data-theme="[^"]+"/, "");
  for (const narrow of [false, true]) {
    const expected = structure(schema("paper", narrow));
    for (const theme of ["night", "mono", "charcoal"]) {
      const svg = schema(theme, narrow);
      for (const name of ["key-bracket", "column", "schema-notes"]) assert.ok(svg.includes(`class="${name}"`));
      assert.equal(structure(svg), expected);
    }
  }
});

test("plain fields and dual-role keys start on one baseline grid", () => {
  const svg = schema();
  function column(name) {
    const row = svg.split(`data-field="${name}">`)[1].split("</g>")[0];
    return new Map([...row.matchAll(/<text x="([^"]+)"[^>]*>([^<]+)<\/text>/g)].map(m => [m[2], +m[1]]));
  }
  const tenant = column("tenant"), plain = column("owner_id");
  assert.equal(tenant.get("tenant"), plain.get("owner_id"));
  assert.ok(tenant.get("PK") < tenant.get("FK"));
  assert.equal(plain.has("FK"), false);
  assert.ok(tenant.get("tenant") < tenant.get("PK"));
  assert.ok(column("alias").has("UK"));
});

test("a collapsed column does not shrink the visible text in a fitted ERD", () => {
  const width = html => html.match(/<svg[^>]+width="(\d+)"/)[1];
  assert.equal(width(schema()), width(schema("paper", false, "history_".repeat(15))));
});

test("one composite connector per tuple anchors to the participating rows only", () => {
  const svg = schema();
  const path = svg.match(/<path class="key-bracket" d="([^"]+)"/)[1];
  assert.equal(path.match(/H/g).length, 4);
  assert.equal(path.match(/V/g).length, 2);
  const notes = svg.split('class="schema-notes">')[1];
  assert.match(notes, />ON DELETE</);
  assert.match(notes, />SET NULL</);
  assert.match(notes, />ON UPDATE</);
  assert.match(notes, />NO ACTION</);
  assert.match(notes, />\? → 0\.\.1</);
});
