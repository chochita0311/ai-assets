# Record views

Use a record view for a collection with a common schema, such as an ordered release plan, a typed design or a set of measurements. Direct drawing needs no code or document study. Choose the unit, direction and meaning before assigning fields. A theme affects none of them.

## Try the three entry paths

Run from the skill directory. Each example needs a new output folder.

```sh
python3 -B scripts/atlas.py assets/examples/records/gantt.csv --layout gantt --theme paper --out /path/to/plan
python3 -B scripts/atlas.py assets/examples/records/scatter.csv --review-only --out /path/to/review
python3 -B scripts/atlas.py assets/examples/records/sankey.csv --unit orders --analysis-only --out /path/to/totals
python3 -B scripts/atlas.py /path/to/totals/graph.json --layout sankey --theme night --out /path/to/flows
```

For a source with custom headers, map just the authorized columns. Keep the argument containing spaces quoted.

```sh
python3 -B scripts/atlas.py csv /path/to/weekly.csv --column label=Week --column 'value=Closed tickets' --unit tickets --layout bar --out /path/to/weekly
python3 -B scripts/atlas.py git /path/to/worktree --commits 20 --out /path/to/history
```

The Git collector reads a local worktree root with a `.git` directory or file.
By default it displays up to 24 commits from HEAD, parents first within the
selected topological window. Choose 1–100 with `--commits`. Use `--all-refs`
to consider all local refs. No fetch, checkout or commit is required.

The collector requests one extra commit to detect truncation. The fingerprint
covers Git's full response, including that extra row when present. Coverage
notes flag an extra row or parent IDs reported by Git outside the selection.
An absence of warnings cannot establish complete ancestry. Ref decorations
describe the current snapshot. A drawn lane cannot establish a branch name
when a commit was made.

## Input contract

**CSV.** Use a UTF-8 file with distinct nonempty headers. Unknown headers require an explicit mapping. Once a `--column field=header` is present, repeat it for **every** column to retain. Only selected fields become records. The source fingerprint still covers the file.

Empty cells supply no value. Enter numbers in decimal or scientific notation without separators or unit suffixes. Separate list entries with `|`.

- For objects, use one row per object. Supply `label` and the data fields required by the layout. You can also supply `kind` (default `record`), `detail` and `at`. If the selected columns omit `id`, each ID is the first physical line number of its row. If you select `id` directly or by mapping, every row must have a unique, nonempty ID. The source records the filename and row location.
- For a dependency or transition, include an explicit `id` for every row and set `parents` on the receiving row to one or more IDs separated by `|`. Each link points from that parent to this row. `relation` and `status` apply to all parents of the row. Defaults are `precedes` and `observed`. Supply the actual relation and evidence level when these defaults would mislead. Use JSON for different labels on links to the same row.
- For a weighted flow, use `from,to,value` and optionally `relation,status,detail`. Endpoints are identified by their exact names. Each row adds a directed link. The default verb is `flows to`. Use JSON to distinguish objects with the same display name.

**JSON.** See the [complete comparison](../assets/examples/records/delta.json). Use `version: 2`, `view: "records"`, `title`, `summary`, `nodes` and `edges`. Optional `lang` (`en` by default or `ko`), `warnings` and `inputs` follow the [common contract](inputs-and-outputs.md#author-a-model). Add `unit`, `xLabel`, `groupLabel`, `valueLabel` and `yLabel` as needed. The matching overrides are `--unit`, `--x-label`, `--group-label`, `--value-label` and `--y-label`. Numeric labels do not perform conversions. Normalize mixed units before comparing.

Name the group and the measured quantity independently. For a heatmap, x names the columns and the group label names the rows. A legacy y label fills in a missing group label on an opening heatmap or a missing value label on other opening charts. The reader keeps this interpretation across switches. Bars and radar spokes retain the group alongside each category. If a row includes a numeric x coordinate, its name stays with that coordinate when the chart uses category names instead. When redrawing a [review choice](inputs-and-outputs.md#read-a-preview) in a fresh process, apply its `labelFlags` to keep the same meanings. The full `graph.json` retains the original fields. If reusing a legacy model under a different layout without a preview, supply the group and value labels explicitly.

```sh
python3 -B scripts/atlas.py assets/examples/records/heatmap.csv --layout heatmap --x-label Day --group-label Stage --value-label Errors --unit events --out /path/to/errors
```

- Each object needs nonempty text `id`, `label`, `kind` and `source`. IDs are unique. Optional `detail` and `at` use the common contract. `data` is a dictionary of the fields below.
- An edge needs `from`, `to`, `label`, `source` and `status` (`observed`, `confirmed`, `inferred` or `proposed`). Both endpoints must exist. Edges are directed. Optional `detail` qualifies the relationship. `value` on an edge is reserved for weighted flows and `change` on an edge for comparison. Use `edges: []` for independent observations.
- Text fields are `group`, `state`, `start`, `end`, `ref`, `hash`, `action`, `touchpoint`, `pain`, `front`, `back`, `support`, `zone`, `host` and `change`. `attributes` and `methods` are arrays of text.
- Numeric fields are `value`, `x`, `stage`, `visibility` and `duration`. `samples` is a nonempty array of numbers. Use finite numbers with absolute value at most 9,007,199,254,740,991. Sums used in the figure must also fit. Preserve precision in the source when decimal rounding is consequential.

## Choose and check a layout

A named `--layout` must be compatible. `auto` first distinguishes weighted links, comparisons, evolution, service or user stages, dated or stateful work, distributions and numeric observations. It then checks deployment fields, process groups and typed roles. For measures, pairs suggest scatter, grouped cells suggest heatmap and single measures suggest bars. Time order, series, contribution to a total and causality require evidence. Ask for a line, waterfall, radar or another interpretation explicitly when that is the question. `--review-only` gives a starting choice and compatible alternatives. An alternative can require additional judgment even if its fields fit.

For numeric observations with `x` on only some rows, `auto` stops before guessing how to use the coordinates. Complete the pairs for a scatter plot or a scaled line. To compare the labeled values alone, request `--layout bar`. The model keeps the supplied coordinates and leaves missing ones empty.

Each link below opens an editable example. Limits are maximum objects / links for an intact figure. An object count alone denotes independent rows. Use `--analysis-only` to analyze a larger complete model before selecting a coherent scenario. Keep its field and topology rules. Display filters, focus and arbitrary truncation would distort totals or dependencies and are disabled for records.

### Development and systems

| Layout | Required meaning and direction | Limit |
| --- | --- | --- |
| [git](../assets/examples/records/git.csv) | `commit` or `revision`, parent precedes child in input, one link per distinct parent. Optional `hash` and `ref`. | 100 / 200 |
| [uml](../assets/examples/records/uml.csv) | `class` or `interface` with optional `attributes` and `methods`. Use `extends` or `implements` toward supertypes without cycles, `depends`, `associates`, or `composes` and `aggregates` from whole to part. | 32 / 64 |
| [state](../assets/examples/records/state.csv) | `initial`, `state` and `final`. Name events or guards. No incoming transition to an initial state or outgoing transition from a final state. | 32 / 64 |
| [swimlane](../assets/examples/records/swimlane.csv) | Each `start`, `process`, `decision` or `end` needs an owner in `group`. Supply transitions. Decisions need at least two distinct outgoing labels. Ends have no successors. | 36 / 50 |
| [dataflow](../assets/examples/records/dataflow.csv) | `external`, `process` or `store`. Name the data on each flow. Every flow touches a process. | 40 / 64 |
| [deployment](../assets/examples/records/deployment.csv) | Assign each artifact a `zone` and `host`. Label declared connections. | 40 / 64 |
| [delta](../assets/examples/records/delta.json) | Set `change` on every component and link. Use `added`, `removed` or `unchanged`. A component present on both sides with changed content or targets can use `modified`. Each link needs both endpoints on each side where it appears. | 40 / 80 |
| [fishbone](../assets/examples/records/fishbone.csv) | One `effect` with a link from each `cause` exactly once. Each cause needs a category in `group`. Mark unverified hypotheses as proposed. | 30 / 29 |

### Measures

| Layout | Required meaning and direction | Limit |
| --- | --- | --- |
| [bar](../assets/examples/records/bar.csv) | One signed `value` per label, measured from zero. | 100 |
| [line](../assets/examples/records/line.csv) | Two or more `value` rows for one series. Supply distinct numeric `x` throughout for scaled order or omit it throughout for equally spaced input order. | 100 |
| [scatter](../assets/examples/records/scatter.csv) | Numeric `x` and `value` on every observation. Repeated coordinates are allowed. Inspect the table for coincident points. | 400 |
| [heatmap](../assets/examples/records/heatmap.csv) | One `value` per `group` row and `label` column. Omit missing readings and retain measured zeros. Only groups and labels present in the data appear on the axes. Gaps between them count toward the 4,096-cell limit. | 400 |
| [treemap](../assets/examples/records/treemap.csv) | Positive `value` for area. Optional `group` partitions the total. | 100 |
| [sankey](../assets/examples/records/sankey.csv) | Directed acyclic flows. Every edge has a positive `value` in the same unit. Every endpoint participates. Inflow equals outflow at each intermediate node. Declare losses explicitly. | 48 / 120 |
| [waterfall](../assets/examples/records/waterfall.csv) | Ordered signed changes in `value` accumulated from zero. Exclude a separately supplied total. | 100 |
| [radar](../assets/examples/records/radar.csv) | 3–16 comparable axes with `value` on one 0–100 scale. | 16 |
| [boxplot](../assets/examples/records/boxplot.csv) | Raw `samples` per distribution. Quartiles interpolate at `(n − 1) × p`. Whiskers span the min and max. | 100 |

### Work and experience

| Layout | Required meaning and direction | Limit |
| --- | --- | --- |
| [gantt](../assets/examples/records/gantt.csv) | Inclusive `start` and `end` in YYYY-MM-DD, year 0100 or later, at most 366 days in view. Optional owner `group`. Dependencies point to tasks starting after the predecessor ends. | 24 / 32 |
| [kanban](../assets/examples/records/kanban.csv) | Supply `state` for every item, up to eight states. Column order follows first appearance and implies no transition. | 40 |
| [schedule](../assets/examples/records/schedule.csv) | Nonnegative `duration` and acyclic finish-to-start dependencies. Elapsed time starts at zero. Zero slack identifies critical work. No resource calendar. | 40 / 64 |
| [org](../assets/examples/records/org.csv) | `team`, `role` or `person`. Manager to direct report, at most one manager, no cycles. Separate roots are allowed. | 60 / 59 |
| [traceability](../assets/examples/records/traceability.csv) | Include a `requirement`. Move forward through `design`, `implementation` and `test`. Stages may be skipped. A test link gives no result. | 48 / 96 |
| [journey](../assets/examples/records/journey.csv) | Stage order follows the input. Supply `action`, `touchpoint` and sourced integer sentiment `value` from −2 through +2. Optional `pain`. | 12 |
| [blueprint-service](../assets/examples/records/blueprint-service.csv) | Ordered stages with `action`, `front`, `back` and `support`. Preserve the line of visibility. | 12 |
| [wardley](../assets/examples/records/wardley.csv) | Use integers for both `stage` from 1 (genesis) to 4 (commodity) and `visibility` from 0 to 100. Point toward dependencies without cycles. Document the judgments behind positions. | 24 / 32 |

Check the table, figure and model against at least one meaningful boundary such as a merge, return, missing cell, loss, shared dependency or negative amount. See [delivery and verification](delivery.md) for exporting or embedding a result.
