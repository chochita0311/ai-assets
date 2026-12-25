# Diagram format coverage

This table classifies 54 reference types as **Direct**, **Adapt** or **Defer**. Open the [offline diagram catalog](../assets/catalog.html) for sample data and prompts for each supported layout.

Use this table to answer a request by name. The numbering follows the [Diagram Design gallery](https://github.com/cathrynlavery/diagram-design/blob/f2013f5efdaedc65706aaf4fecedce7687c1223e/skills/diagram-design/assets/index.html#L286) at a fixed revision. The [variant notes](https://github.com/cathrynlavery/diagram-design/blob/f2013f5efdaedc65706aaf4fecedce7687c1223e/README.md#L367) group box plots with scatter. Each row is a type of diagram. Individual marks, palettes and variants have no separate reference number.

The skill exposes **34 explicit layouts**. The [classic models](inputs-and-outputs.md) support links, a connection matrix, constellation, radial neighborhoods, clusters, timeline, flowchart, ERD and sequence. The [record model](records.md) contributes 25 layouts. Automatic selection is a policy. Four themes paint the selected layout.

- **Direct** (29) means an implemented layout represents the core question within the stated scope. One layout can cover two rows, such as ER and database schema.
- **Adapt** (14) means an existing view answers a narrower question. Name the narrower scope. If the user needs the missing visual grammar, disclose the gap.
- **Defer** (11) means the distinctive grammar needs its own model or renderer. Never silently substitute a lookalike.

| No. | Reference | Status | Use and boundary |
| --- | --- | --- | --- |
| 01 | Architecture | Adapt | `links` for a checked component map. Draw boundaries separately when nesting matters. |
| 02 | Architecture delta | Direct | `delta` places both snapshots on the same grid. Record component and link membership independently. |
| 03 | IT current-state | Adapt | `deployment` for current assets and zones. Capture obsolescence or modernization plans as separate claims. |
| 04 | Flowchart | Direct | `flowchart` for ordered steps, guarded decisions and returns. |
| 05 | Sequence | Direct | `sequence` for explicitly ordered exchanges, including repeats. |
| 06 | State | Direct | `state` for event-labeled transitions and terminals. Scope to one flat state machine. |
| 07 | ER | Direct | `erd` for field and key participation. A conceptual relationship alone supplies no physical FK. |
| 08 | Timeline | Direct | `timeline` orders timestamped events with an offset. Spacing does not encode elapsed time. |
| 09 | Swimlane | Direct | `swimlane` for steps with an owner and named handoffs. |
| 10 | Quadrant | Adapt | `scatter` preserves measured coordinates. Add an explicit classification table when thresholds matter. No quadrant boundaries. |
| 11 | Radar | Direct | `radar` for 3–16 comparable axes on the same 0–100 scale. |
| 12 | Polar | Defer | Cyclic angular coordinates and a calibrated radius need their own scale. |
| 13 | Loop | Adapt | `links` or `state` can show a directed cycle. They do not infer reinforcement or causal polarity. |
| 14 | Nested | Defer | General containment needs explicit parent bounds. Treemap area would assert a quantity. |
| 15 | Tree | Adapt | `links` shows explicit parents. Use `org` only for reporting relationships. |
| 16 | Org chart | Direct | `org` represents a reporting forest with at most one parent per object. |
| 17 | Layers | Adapt | `links` shows dependencies. Ranks cannot establish architectural layers. |
| 18 | Exploded axonometric | Defer | Needs part geometry, physical alignment and an explosion axis. |
| 19 | Axonometric plan | Defer | Needs scaled footprints, elevation and spatial constraints. |
| 20 | Venn | Defer | Needs set membership and an intersection grammar. Link counts are insufficient. |
| 21 | Pyramid | Adapt | `bar` can compare values in a supplied order. No implied containment, funnel or ranked tiers. |
| 22 | Bar | Direct | `bar` compares signed categories from a common zero. |
| 23 | Waterfall | Direct | `waterfall` accumulates an ordered series of signed changes from zero. |
| 24 | Treemap | Direct | `treemap` assigns positive areas, optionally partitioned by one grouping field. |
| 25 | Heatmap | Direct | `heatmap` marks missing intersections among the rows and columns present in the data. |
| 26 | Line | Direct | `line` orders one numeric series by x or uses a declared ordinal sequence. |
| 27 | Gantt | Direct | `gantt` draws inclusive dates and declared finish-to-start dependencies. |
| 28 | Scatter | Direct | `scatter` shows numeric pairs. `boxplot` summarizes samples with interpolated quartiles. |
| 29 | High-Level | Adapt | `deployment` shows the physical arrangement or `links` the logical path. No inferred cluster topology. |
| 30 | Process | Adapt | `flowchart` for decisions or `swimlane` for handoffs. Supply order and responsibility. |
| 31 | Medallion | Adapt | `dataflow` shows named transformations. Supply tier semantics in the model. |
| 32 | Data flow | Direct | `dataflow` distinguishes an external party, process and store. Annotate the data on each path. |
| 33 | DP integration | Adapt | `dataflow` for sources through named transformations to consumers. Supply ownership separately. |
| 34 | DP security matrix | Defer | Requires grants, denials, inheritance and unknown states. A link count cannot establish access. |
| 35 | Sankey | Direct | `sankey` for conserved positive quantities that split or merge on an acyclic graph. |
| 36 | Fishbone | Direct | `fishbone` groups possible causes of one effect. Keep hypotheses qualified. |
| 37 | Wardley map | Direct | `wardley` places capabilities by explicit evolution stage and visibility, with dependencies. |
| 38 | Kanban | Direct | `kanban` presents an ordered set of status columns. It does not update a live board. |
| 39 | User journey | Direct | `journey` aligns stages, actions, touchpoints, sentiment and optional pain points. |
| 40 | Deployment | Direct | `deployment` groups artifacts by zone and host. Require the placement data. |
| 41 | Dependency graph | Adapt | `links`, `matrix` or `constellation` for a dependency graph. Static analysis reports cycles separately. |
| 42 | UML class | Direct | `uml` shows classes, interfaces, attributes, operations and six link types. No full UML metamodel. |
| 43 | Story map | Defer | A backbone with release slices needs two distinct categorical axes and multi-item cells. |
| 44 | Database schema | Direct | `erd` uses column-first keys, composite joins and referential actions from SQLite or a reviewed model. |
| 45 | Service blueprint | Direct | `blueprint-service` aligns actions and visible, internal and support work by stage. |
| 46 | SBGN | Defer | Formal biological notation requires its own entity, process and compartment rules. |
| 47 | Requirement traceability | Direct | `traceability` shows links to design, implementation and tests and flags absent test paths. |
| 48 | Event modeling | Adapt | `sequence` shows ordered messages with known actors. A command, event and read model still require distinct evidence. |
| 49 | Steps | Adapt | `flowchart` for a linear procedure. No special numbered rail. |
| 50 | Unit Grid | Defer | Requires one glyph per discrete unit and an explicit rounding rule. |
| 51 | Schedule network | Direct | `schedule` computes earliest times and total float for finish-to-start dependencies. |
| 52 | Git graph | Direct | `git` displays commit parentage, merges and known refs. A lane alone has no branch name. |
| 53 | Packet structure | Defer | Needs bit offsets, lengths, ordering and boundary validation. |
| 54 | Procedure chart | Defer | Needs the prescribed procedure symbols and document-routing conventions. A swimlane covers handoffs alone. |

## Extending coverage

Prioritize repeated requests where one missing field or mark would resolve several cases. First consider shared categorical axes for quadrants and story maps, explicit grouping for layers and nested ownership, and positioned units for counts. Add domain-specific notation only with a checked source, semantics and counterexamples. A new color set or label alone never adds support for a type. Use the [extension prompt](lead-prompt.md), [design rules](design-constitution.md) and [verification steps](delivery.md) before changing a status.
