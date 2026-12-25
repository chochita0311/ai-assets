# Local build contract

Run from the skill directory or use the absolute path of [atlas.py](../scripts/atlas.py). Relative inputs and outputs resolve from the working directory. Give `--out` a new path for each run. The builder rejects an existing path, including an empty directory. Read the CLI help with `python3 -B scripts/atlas.py --help`. Supply UTF-8 text. No project imports, package installation, database connection, remote download or server are required.

[Outputs](#choose-the-output) · [Preview fields](#read-a-preview) · [Inputs](#choose-the-input) · [Model format](#author-a-model) · [Opening view](#choose-an-opening-view) · [Controls](#tune-the-view) · [Examples and regeneration](#select-and-regenerate)

## Choose the output

For advice alone, a plain-language answer can be sufficient. When running the builder, choose one of these paths. The two flags are mutually exclusive.

| Request | Flag | Files and runtime |
| --- | --- | --- |
| Recommend a view | `--review-only` | Python and Node.js validate the input and project the selection. Only `review.json` is written. |
| Analyze the sources | `--analysis-only` | Python writes [the evidence report](analysis.md#inspect-before-drawing) as `analysis.json` without Node.js. A nonempty study also produces `graph.json` with the full model for the selected source scope. |
| Draw a view | Neither | Python and Node.js create the [opening bundle](#files-and-replay). The reader can later save a [document ZIP](delivery.md#one-selection-one-download) from a different selection. |

Input requirements still apply. Git history needs a local Git client. Cargo manifests require Python 3.11+. Apply supported selection and style options when drawing the saved model. For a [change comparison](analysis.md#static-code-and-change-impact), choose `--layout links` during analysis if you need a neighborhood later. The default `delta` model keeps the comparison intact.

### Read a preview

The [comparison](../assets/review.mjs) uses the drawing's own selection rules without rendering a figure. Start with `mode` (auto or explicit), `layout`, `name`, `reason`, `question` and `reading`. Read `scope` and `context` alongside the source `warnings`. An explicit choice can be valid while `check` still names something to verify, such as whether costs represent changes or balances.

- `coverage` gives the displayed and full object and link counts. `clipped` means a display limit was reached. A filter or a neighborhood can narrow a selection even when this flag is false.
- `alternatives` lists layout keys. Each entry in `choices` gives the question, guide, scope and any check for that alternative. `changes.objects` and `changes.links` count identities added and removed from the current view. Two sets of equal size may differ. Repeated links count separately.
- To draw a choice, retain the input and filters and set `--layout` to its key. If the choice supplies `limit`, use it for `--limit` in place of the larger network cap. Remove any flags listed in `omitFlags` and their values. Apply the flag and value pairs in `labelFlags` when provided. They preserve the roles of the group and the measurement when crossing between a heatmap and another chart with a legacy `--y-label`. A direct request with an incompatible flag or limit still fails. Without an explicit limit each layout uses its own default.
- `unavailable` explains failed projections among the map formats. For [records](records.md), the preview checks a shortlist based on fields and roles, plus any explicitly requested layout. Drawing limits apply. For example, paired coordinates can suggest scatter and line while an explicit `--layout bar` can still compare the labeled values. A missing alternative alone does not rule it out. Fixed scenarios such as an ERD keep their own notation. Check each suggestion against the question.

## Choose the input

- [Record views](records.md) accept a version 2 model or a CSV file, detected automatically for single inputs. Use `git DIR` for an explicit local history query. A directory survey does not import arbitrary CSVs or Git history.
- [Scoped analysis](analysis.md) adds `calls`, `changes`, `concepts` and `cross`. These modes run only on request. Use the same output model later to change the presentation.

Write `atlas.py INPUT --out NEW` or `atlas.py auto INPUT --out NEW` for discovery. The first positional argument before the path can force an input mode. Independently, `--layout` chooses a presentation. Use `docs` to restrict a mixed tree to documents, or `code` to restrict it to static code relationships.

- For a directory, discovery selects Markdown, supported code or both. Mixed graphs include literal relative links from documents to collected source files. The collector never joins unrelated items by title. A survey of documents or code skips SQL with a coverage note. An explicit ERD or a directory containing only SQL among supported types selects one SQL file. Resolve several candidates to a single authoritative schema or a model before building. `--code-kind` narrows discovery to code.
- A single `.md` or `.markdown` file becomes a heading outline with file and line IDs, using visible `#` headings from levels 1–6. It reads no other file. Containment conveys hierarchy. For a process in the body, inspect the text and author the steps separately.
- A `.sql` file uses SQLite schema mode. A `.json` file needs a typed model, workflow projection, named workflow case or recognizable Graphify export. Automatic Graphify detection requires endpoint, relation and confidence fields plus legacy direction markers on each link or a revision marker on the snapshot. Use the explicit importer for a known producer with other supported fields. Reject unknown JSON rather than guessing its direction.

| Mode | Authoritative input and observable behavior | Limits to disclose |
| --- | --- | --- |
| `docs DIR` | Markdown files, first visible H1 or filename, explicit relative links, common reference links and `[[note#fragment\|alias]]`. Preserve source line, alias-independent identity and written fragment. Skip fenced examples, including fences inside Markdown block quotes. Ordinary quoted prose can still contain a real link. | A line-oriented subset. No full CommonMark, anchor validation, transclusions, autolinks, nested containers or inferred topic similarity. Ambiguous wiki names and unresolved relative targets generate notes. `--external` retains HTTP(S) hosts and URL digests without fetching pages. |
| `code DIR` | `--code-kind python` uses the AST for local module imports under a single import root. `cargo` uses declared package paths in direct, dev and build sections. `npm` matches names in dependency, dev, optional and peer declarations as inferred. Omitting this option scans all three. | Static links only. No environment or lockfile resolution, Python attribute resolution, dynamic imports, target-specific Cargo rules or inherited workspace dependencies. A Cargo manifest requires Python 3.11+. For other languages use source inspection and a model, or a verified graph export. |
| `erd FILE.sql` | Ordinary SQLite `CREATE TABLE` and `CREATE UNIQUE INDEX` in an isolated in-memory database. Read table, column, index and ordered FK metadata. Group composite keys. Child → parent is the referencing direction. | Supply a schema snapshot. No data, migrations, SQL dumps, extensions or live DB files. Nonunique standalone indexes and pragmas are skipped. Virtual tables, views and triggers are noted and omitted. Other unsupported statements, missing parent tables and invalid parent keys stop the build. A valid reference can still have an unknown child count (`?`). Schema intent does not prove runtime enforcement or row counts. |
| `sessions FILE.json` | Ready `localbrain.workflow-focus.v1` export. Preserve effective episode relations, authority and reasons. Resource identity combines family, source ID and evidence key. `--case NAME` reads just the named fixture's expected projection. | Use a deliberately scoped export. The collector never evaluates fixture setup SQL. Retained counts, stale groups and diagnostics can limit coverage. The displayed direction follows explicit source and target keys. Confirm a candidate only with separate evidence. |
| `graphify FILE.json` | Graphify node-link export with `nodes` and exactly one of `links` or `edges`. Honor consistent legacy `_src` and `_tgt` markers, otherwise use stored arc order, including Graphify's `directed: false` snapshots. Keep the confidence tag. | Only for a known Graphify writer. `EXTRACTED` is observed in that snapshot. Other or missing confidence is inferred. Validate the underlying revision before claiming a call. Hyperedges are outside this projection. |
| `model FILE.json` | Reviewed model for mixed sources or a single question. Reuse this mode with a previous `graph.json` to change the opening scope. | A valid model establishes shape. The author checks causality, completeness, consistency and source claims. |

Directory collection skips symlinks, dot-prefixed entries and directories named `node_modules`, `target`, `dist`, `build`, `vendor`, `__pycache__`, `venv` or `coverage`. Use repeatable `--exclude relative/subtree` for other noise or out-of-scope content. A directory scan does not interpret ignore files. Choose the narrowest suitable input and keep outputs outside the scanned files. In docs mode `within-page` separates a same-document fragment from `links` and `wiki`.

For Python under `src/` or a directory of runnable scripts, check the actual invocation. Use `--python-root src` or `--python-root scripts` to set a single import root relative to the collected directory. This keeps the same file IDs and document links. It changes where module names resolve. Files elsewhere in the tree remain visible, but they are outside this module namespace. No import is executed.

## Author a model

The following rules cover version 1. For measured, typed or staged records use the [version 2 contract](records.md). Both models keep presentation options outside the facts.

Use [the learning example](../assets/examples/learning.json) for a map, [the decision example](../assets/examples/decision.json) for a flowchart, [the retry example](../assets/examples/retry.json) for an ordered exchange and [orders.sql](../assets/examples/orders.sql) to produce an ERD model. Use one-line strings and stable IDs. Separate the human title and summary of the source scope from any selection that a reader may change.

```json
{
  "version": 1, "view": "map", "lang": "en",
  "title": "Who reads the catalog?", "summary": "The checkout design proposes a catalog lookup.",
  "nodes": [
    {"id":"a", "kind":"service", "label":"Checkout", "source":"Design A · section 1"},
    {"id":"b", "kind":"service", "label":"Catalog", "source":"Design A · section 2"}
  ],
  "edges": [
    {"from":"a", "to":"b", "label":"queries", "source":"Design A · section 3", "status":"proposed"}
  ],
  "warnings": ["No execution trace supplied."]
}
```

- Use `view` = `map`, `flowchart`, `sequence` or `erd`. A sequence preserves participant and message array order. Keep optional `detail` on a node or edge for qualifiers and reasons. Use `directed: false` only for a symmetric map association. A repeated source is still a separate record.
- A flowchart uses `kind` = `start`, `process`, `decision` or `end`. Each decision needs at least two distinct outgoing labels. An end has no outgoing edge. State the actual condition, exception and source on each relevant transition. If the source is incomplete, say so. An explicitly requested flowchart can also consume a map already using those roles and rules, without a map anchor. It becomes a flowchart on export.
- A map node can include `at`, an ISO timestamp with seconds, an optional three- or six-digit fraction and a time zone, e.g. `2026-03-02T14:21:00.123456+09:00`. A workflow session uses its recorded start. Mark dated events as `kind: "event"` for [automatic chronology](../assets/examples/timeline.json). Timeline order compares absolute instants to the microsecond, breaks ties in input order and puts untimed objects last. Keep original timestamps in text.
- A map node with `kind: "session"` can include `gitBranch`. In the [sample workflow export](../assets/examples/analysis/session.json), sessions mode copies `episode.git_branch` to `gitBranch` (`feature/retry`) and keeps `workspace_name` (`checkout`) in the details. Missing and blank values have no branch. A literal `HEAD` stays in the checkout details only. These fields never create edges, establish Git ancestry or determine group membership. Check branch and workspace names before sharing a figure or export.
- For `kind: "question"`, use optional `prompt` to make a self-contained practice question while keeping the label short. The reader offers a question-only opening at `index.html#practice` and can reveal the supporting sources.
- An optional `anchor` gives the initial object ID on maps and ERDs. Sessions mode adopts the selected episode. Use it for initial selection when visible and as the preferred automatic center when a view needs a neighborhood. An explicit timeline keeps chronological order. An explicit `--focus` takes precedence. Effective relations remain distinct from any prior assertion or undo described in detail.
- `observed` means directly present in the identified source. `confirmed` means an explicit confirmation or organization assignment. Retain the actor or authority in detail. `inferred` means interpretation or candidate. `proposed` means an intended relationship. An observed statement about a proposal does not establish implementation.
- An ERD node needs `fields` with `name`, `type`, `keys` (array of `PK`, `FK`, `UK`) and boolean `nullable`. Mark individual uniqueness only when justified. Document grouped uniqueness with the tuple in node detail. Every ERD edge needs `fk` containing aligned `from` and `to` field arrays, `children` (`0..1` or `0..*` per parent, or `?` if unresolved), `parents` (`0..1` or `1` per child), boolean `identifying`, and `delete` and `update` actions. Use the literal ordered label `child_a, child_b → parent_a, parent_b` with the real field names and omit edge detail so the builder derives it from the bounds and actions. Inspect the generated order example before authoring by hand.
- Use only the defined properties. Additional fields are rejected to keep accidental payloads out of the reader. Optional `inputs` maps source names to lowercase SHA-256 hex digests. The builder preserves author-supplied fingerprints without verifying them against external files.
- For SQLite, any nullable child component permits an absent match. A complete unconditional unique key on a referencing tuple or its subset can bound matching children to one **when comparison rules agree**. The parent applies its collation and type conversion. The collector requires matching declared types and index collations for this proof, excluding partial and expression indexes. If a candidate key cannot establish that bound, `children: "?"` marks an unresolved count. Mermaid uses labeled arrows for this case. Check the [SQLite FK contract](https://www.sqlite.org/foreignkeys.html) and [type conversions](https://www.sqlite.org/datatype3.html#type_conversions_prior_to_comparison).

## Choose an opening view

`--layout` accepts `auto` (default), `erd`, `flowchart`, `sequence`, `links`, `constellation`, `radial`, `clusters`, `matrix`, `timeline` or a [record layout](records.md). An explicit compatible choice wins. The CLI reports an incompatible choice instead of silently changing it. The agent can author a different model from sufficient evidence.

1. Preserve a typed ERD, flowchart or sequence. Sequence and flowchart scenarios stay whole. For maps, use a link diagram for a path or shared-target comparison.
2. For a focused map, choose radial if the scope contains a document or section, has more than ten candidates or requests more than one hop. Choose links for other small direct neighborhoods.
3. Without a focus, show a timeline for at least two events all carrying recorded times. Choose a constellation for five or more candidates including documents or sections, or for more than ten candidates of any kind.
4. Of the remaining maps, choose a matrix for four or more non-document objects when all edges have direction and the count of distinct ordered pairs reaches twice the object count. Otherwise choose links. This is an opening heuristic. Override it when the question demands another view.

In all three network views, group estimates use distinct unordered pairs without loops. Deterministic local moves favor connected neighbors and penalize large degree sums for up to 16 passes. Resolution scales that penalty. The result is a local estimate. Group numbers can change with scope, input order or resolution, and colors can repeat. Position, group and degree cannot establish a topic or dependency. `radial` uses shortest hop distances from the focus. Size and ranking use distinct visible neighbors. The evidence retains direction, repeats, statuses and loops.

In **Constellation**, each group takes the label of the member with the most distinct neighbors in the current scope before hiding groups. Ties favor a session, then the lowest node ID in string order. The label identifies one representative. Other members can belong to different packages or workspaces. Changing the scope or resolution can change the representative. Hiding groups, dragging points and switching themes preserve it. Search **Groups** by member, recorded branch or local code such as `G4`. The inspector and source lists pair each code with its representative. Keep `source` for the evidence locator.

## Tune the view

`--theme auto` opens constellation, radial and cluster readers at night and other views on paper. Static files use paper. `system` follows the reader's OS preference and also builds paper figures. Explicit Paper (`paper`), Space (`night`), Monochrome (`mono`) and Dark mono (`charcoal`) apply to both. Existing `blueprint` recipes still load. The default menu keeps that compatibility option hidden. `mono` is light grayscale and `charcoal` reverses it. The header switches themes on every layout. The same view keeps its labels, paths, key marks, controls, zoom, pose and selection. Space uses light around network points. The other three skins use group shading. Their default intensities are independent. A link such as `index.html?theme=mono#groups` sets a temporary opening choice. Use `#adjust` for controls and `#practice` for an available recall question.

| Intent | Control and effect |
| --- | --- |
| Get a starting arrangement | `--preset balanced`, `islands`, `trace` or `quiet`. A preset replaces the tuning values. Trace emphasizes distance from the focus or a component hub. Only actual directed links establish flow. |
| Recompute groups | `--resolution 0.1` through `5.0` in tenths, default `1.0`. Higher values favor smaller groups. This does not guarantee a particular count. Direct preset and resolution flags require a network layout. |
| Locate or isolate sets | Find a group or member in Groups. Point or tab to its row to outline members. Hide, show or isolate groups after traversal. **Isolated objects** lists items without another neighbor (internal group 0). The focus group stays visible and comparisons cannot be masked. A new scope, layout or resolution clears the mask. Back restores it. |
| Reposition dots | Constellation supports repulsion, link attraction and length, gravity, group pull and friction. Optional depth anchors use undirected steps separately in each component. Strength and spacing affect placement. Radial controls ring spacing and clusters control the gaps between enclosures. |
| Pull and arrange | In a constellation, drag a connected point. Visible links transmit tension up to three hops. Larger or more connected neighbors resist more. Pull limit bounds their travel while held. The dragged point can settle in a new position. Move group or Alt + drag carries unpinned members together. Directly connected groups can yield temporarily. Contact correction keeps centers selectable when released. Reduced motion skips animation. Pin or Shift + arrow keys fixes a position. Shift + double-click or Shift + Delete releases one point. Release all clears pins. Reset positions clears both pins and manual offsets. Changing scope or layout clears placements. Select an inspected network point again to clear its highlight. |
| Look around | Drag the background to pan. Click it or press Escape to clear inspection without changing the graph scope. Orbit or Shift + drag turns around the horizontal and vertical screen axes with no stops. Roll turns the drawing in its own plane. Use 90° for quarter turns and hold Shift to reverse. Arrow keys on either rotation control turn by 12°. A mixed pose shows the shortest angle from Front. Front fits a face-on view. Use the evidence pane to compare degree when nearer objects look larger. |
| Vary depth | Adjust Depth cues (0–100%) on constellations in any theme. At zero, far objects keep full contrast and the moving light in Space disappears. Geometric perspective remains. The depth coordinate carries no evidence. Exports preserve projected points and omit the moving background. |
| Read parallel sessions | In a constellation, use free depth and vertical spread. Each connected group in the selection must contain one `kind: "session"` and one or more `kind: "event"` objects linked only by directed, observed or confirmed `contains` edges from the session to its own events. A workflow export can instead contain shared resources and episode links. Mixed networks retain the general force layout. At full spread the columns and events follow input order. Sort the model accordingly. Height and spacing do not encode elapsed time. |
| Follow one session | In the constellation drawing, outside a path or shared-target comparison, select a session or event and choose **Read sideways**. Only the selected group needs the membership pattern above, but all its events must be visible. The reader checks the full graph for outside links, other owners and nonmembership links, even when filtered out. Read from the right in timestamp order when every event has a time, or in input order otherwise. Equal steps indicate position in that order only. The strip remains ordered when points move. **Go back** restores the previous view. A `?side=55#adjust` link starts with the eligible group containing object 55. Never treat a session branch name as an activity-level transition. |
| Read a dense region | Adjust dot size, label budget and scale, group labels, arrow visibility, stroke visibility and width, halo intensity and spread. In a constellation, **Maximum names** counts ordinary labels and lettered landmarks. **Highlight representatives** can add names even when that budget is zero. Some labels are suppressed to avoid collisions. Large networks with over 350 objects before group filtering apply sliders on release. Zoom changes the viewport only. The relationship table gives exact directions. |

Settings saved by the reader are JSON with only `theme` and `tuning`. They contain no source text, selection, IDs, pins, manual offsets, camera angles or filters. Apply the file in the reader or with `--settings FILE` up to 64 KiB. Use a preset or a settings file in a single invocation. Explicit theme and resolution flags override file values. Only controls applicable to the chosen layout affect the drawing. See [tuning.mjs](../assets/tuning.mjs) for accepted values, increments and defaults. Back retains up to 100 navigation and style changes in the open page. Reset returns to the opening recipe. Reloading discards interactive edits.

## Select and regenerate

Run these examples from the skill directory. Replace `/path/to` with a private output location outside the package. Reuse the same prefix when a later command reads an earlier `graph.json`.

The `references` examples deliberately survey only the guides. Links to scripts or examples outside that directory appear as coverage notes. Check the target against the chosen root before treating a note as a broken link. To inspect this package's Python calls separately, use `calls scripts --language python --analysis-only` with a new output path.

```sh
python3 -B scripts/atlas.py erd assets/examples/orders.sql --lang en --out /path/to/orders
python3 -B scripts/atlas.py auto references --lang en --out /path/to/survey
python3 -B scripts/atlas.py docs references --layout constellation --theme night --preset islands --out /path/to/network
python3 -B scripts/atlas.py docs references --layout radial --focus inputs-and-outputs.md --depth 2 --out /path/to/neighbors
python3 -B scripts/atlas.py model assets/examples/decision.json --layout flowchart --out /path/to/decision
python3 -B scripts/atlas.py model /path/to/orders/graph.json --focus orders --direction in --out /path/to/dependents
python3 -B scripts/atlas.py model assets/examples/retry.json --out /path/to/retry
python3 -B scripts/atlas.py model assets/examples/learning.json --focus s2 --to reuse --out /path/to/reason
python3 -B scripts/atlas.py docs references --layout clusters --preset islands --resolution 1.5 --out /path/to/groups
python3 -B scripts/atlas.py model /path/to/groups/graph.json --layout clusters --theme mono --out /path/to/print
```

- Extracted graphs default to English. A model can set `lang` to `en` or `ko`. Override it with `--lang en` or `--lang ko`. Localized controls, built-in captions and known relation names follow that setting. Source labels, identifiers and authored descriptions keep their original text. Use `--title` and `--summary` for custom framing. The [collector messages](../assets/locales/collector.ko.json) and [reader messages](../assets/locales/reader.ko.mjs) supply Korean translations. English readers omit the translation catalog.
- For a map or ERD, use exact IDs from `nodes[].id` in `graph.json`. To find them before drawing, run `--analysis-only` without preview, selection or styling flags. Keep the same source options, including `--layout erd` for a schema in a mixed directory or `--layout links` for a map of changes. Read `objects[].id` in `analysis.json`.
- For a neighborhood set `--focus ID`, `--direction in|out|both` and `--depth 1..8` (defaults to both, one hop). `--relation LABEL` matches the original label. `--observed-only` includes observed and confirmed edges. Symmetric associations participate only in both-way neighborhoods.
- `--limit` is 2–2,000 for constellation, clusters and radial. The default is 600 for an overview, 120 with a focus or for a radial view. Other adjustable layouts accept 2–40, defaulting to 40 for matrix and timeline and 10 for links and ERD. A clipped network overview takes the input prefix. When an eligible anchor falls outside it, the last slot holds the anchor and the caption names the exception. A clipped timeline takes the earliest records. Neither is a representative sample. An unfocused radial view or an oversized links, matrix or ERD view uses the eligible anchor or an object with the most distinct neighbors as its center. Equal scores and breadth-first expansion follow input order. Search reaches other objects in the full model.
- Both-way neighborhoods include all eligible relationships among the reached objects. Inbound and outbound neighborhoods keep directed arcs traversable from inside the specified depth. The outer ring cannot extend the walk. An explicit focus remains visible if filtering removes every incident link. Use `--hide-self` on a map to exclude same-object relations from the view.
- `--focus ID --to ID` selects one shortest directed path by edge count. By default the CLI uses observed and confirmed edges. Explicit `--all-evidence` also permits candidates and proposals. Interactive paths use the displayed evidence filter. Split an over-limit route or raise the limit. A failed route leaves no new bundle. An empty match cannot establish disconnection outside the search.
- `--focus A --shared-with B` finds distinct third objects directly targeted by both A and B. It preserves each supporting edge and uses the same CLI evidence defaults as paths. Add `--relation` to restrict both sides to one verb. Symmetric associations, self-links and indirect matches cannot establish a shared outgoing target. The minimum limit is three. In the reader, set a path start, select another object, then choose Show shared targets.
- Use `matrix` for directed links. Each entry counts records sharing a source, destination, verb and evidence class. Use `timeline` only when at least one displayed node has a time. Use `radial` for neighborhoods, outside comparisons. Author a separate scenario to narrow a sequence or flowchart.
- Searching for a specific record outside the view opens a one-hop, both-way neighborhood using its relation type. When the display limit would omit its destination, the search match gets a place first. The caption reports this exception on clipped results. Changing the theme preserves the selected evidence.

### Files and replay

| Drawing bundle | What to use it for |
| --- | --- |
| `index.html` | Open the self-contained reader locally. It retains the full model, even when the opening view is filtered. |
| `graph.json` | Reuse the full model. Extracted sources include SHA-256 input digests. This is the editable source for version 2 quantities, groups and typed relationships. |
| `view.json` | Inspect the opening options, settings, figure theme, layout, reason, limit, focus and highlight when present, visible IDs and zero-based edge indices. |
| `figure.svg`, `figure.md`, `wiki.txt` | Use the opening figure with its text. For PNG or a later selection, use the [reader's export controls](delivery.md#one-selection-one-download). |
| `figure.mmd`, `mermaid.md` | Edit a version 1 diagram as raw or fenced Mermaid source. |
| `analysis.json` | Inspect the additional report for `calls`, `changes`, `concepts` and `cross`. |

To reproduce the opening view, pass `model` the path to `graph.json`. Read `options` in `view.json` for the original request. Top-level fields describe the result. For example, an automatic center can appear in `focus` while `options.focus` remains null.

1. Reapply non-null `layout`, `focus`, `to`, `direction`, `depth`, `limit` and `relation` with the corresponding flags. Use `--shared-with` for `shared` and `--hide-self` for `hide_self: true`.
2. For a path or shared targets, `verified: false` requires `--all-evidence`. The default comparison excludes inferred and proposed links. For other views, `verified: true` requires `--observed-only`. Otherwise keep the default for that request.
3. Save just the `settings` object as the JSON file for `--settings`. Compare visible IDs and edge indices before comparing presentation.
