# Graph Atlas design constitution

A reader must be able to name what a line means, follow it in the right direction and recover its evidence. At the scale of a collection the eye should find clusters and bridges first. On selection, the chosen item, incident links and source records take priority. On paper, the question, direction and qualifications must survive reduction. Preserve the same scope, objects, order and evidence across these states.

[Sources](#source-basis) · [Format and theme](#one-format-per-view) · [Palette and type](#palette-and-type) · [New views](#carry-an-existing-treatment-into-a-new-view) · [Reading surfaces](#reading-surfaces)

## Source basis

The baseline is a multi-screen source set paired with requirements for offline use, Korean and English text, Markdown and wiki delivery. These are external references. No third-party artwork, fonts or runtime is required.

| Source and observed scope | Adopted decision and limit |
| --- | --- |
| [Diagram Design schema](https://github.com/cathrynlavery/diagram-design/blob/f2013f5efdaedc65706aaf4fecedce7687c1223e/skills/diagram-design/assets/example-db-schema.html) and [dependency drawing](https://github.com/cathrynlavery/diagram-design/blob/f2013f5efdaedc65706aaf4fecedce7687c1223e/skills/diagram-design/assets/example-dependency.html), light desktop HTML/CSS and matching gallery PNGs | Structural anchor. Rank related objects, use restrained linework, align keys by column, isolate one focus and describe the figure in text. Replace fixed minimum canvas widths and remote fonts for offline reading. |
| [Archify ERD](https://github.com/tt-a1i/archify/blob/694919b8b402137380e97b4f65f0f9ae244cf622/docs/assets/archify-erd.png), [selected route](https://github.com/tt-a1i/archify/blob/694919b8b402137380e97b4f65f0f9ae244cf622/docs/assets/archify-demo-route.png) and [DESIGN.md](https://github.com/tt-a1i/archify/blob/694919b8b402137380e97b4f65f0f9ae244cf622/DESIGN.md), light and dark desktop stills plus project guidance | Use a large reading area, key legend, path selection and compact controls. Choose paper over its dark-first console for document embedding. Keep detail outside the drawing so controls cannot obscure evidence. |
| [GitNexus reference panel](https://github.com/abhigyanpatwari/GitNexus/blob/a83df35fba7ba00664f50faa20809783b4cb0046/gitnexus-web/src/components/CodeReferencesPanel.tsx), component source, and [Graphify graph](https://github.com/Graphify-Labs/graphify/blob/eb02e19fdc098cae53fec3b65788902c29dd61a1/docs/graph-hero.png), desktop still | Offer a searchable index, local detail and counts. Preserve neighbor identity when navigating. Avoid treating clusters, density or proximity as evidence. No interaction timing or mobile behavior is inferred from stills. |
| [Graphify resolution](https://github.com/Graphify-Labs/graphify/blob/eb02e19fdc098cae53fec3b65788902c29dd61a1/graphify/cluster.py#L531) and [GitNexus graph hook](https://github.com/abhigyanpatwari/GitNexus/blob/a83df35fba7ba00664f50faa20809783b4cb0046/gitnexus-web/src/hooks/useSigma.ts), implementation sources | Separate recomputing estimated groups from repositioning dots, filtering and navigating evidence. Use the package's own deterministic solver and bounds. Do not promise algorithmic parity or equal cluster IDs. |
| [Nadieh Bremer, Top Contributor Network](https://www.visualcinnamon.com/2025/01/github-top-contributor-network/), article dated 28 January 2025, [PDF.js example](https://www.visualcinnamon.com/img/blog/2023/github-contributor-network/top_contributor_network_pdfjs.png) | Keep a legible path from peripheral labels back to a shared center. Use a few lettered landmarks and a separate text key when many names collide. A document's connectivity supplies no contributor role or authority. |

The original mark joins points across a broken ring. Its accent recurs at the selected point. The network uses light around real groups and dots only. Unlinked decoration would fabricate data. Glow, depth spacing, the order of presets and the palette values below are local decisions. The constellation and the print drawing share a point of focus, names, evidence vocabulary and line grammar.

## One format per view

Keep one drawing for each view in the [catalog](view-catalog.md). At a fixed viewport, output mode and reading state, all four themes share the same object bounds, paths, markers, line patterns, identifiers, type metrics, column order, legends and interactions. A narrow reader may reflow and a standalone figure may add a title and evidence key. Those decisions depend on the available space and delivery mode.

Assign colors and light effects in [themes.mjs](../assets/themes.mjs). Keep geometry and content decisions in the view. A palette entry must never enable a feature. Check the [rendered structures](../scripts/test_print.mjs) for wide and narrow readers and exported SVG. In a browser, switch skins while zoomed or rotated and check the selected object and camera.

Use the same [reader colors](../assets/themes.mjs) for startup, live controls and native light or dark appearance. Distinguish actions, the current selection and keyboard focus. A selected row must remain recognizable without hue. Inspect the dark controls against their actual panel and the print marks against the page. Reserve a luminous field for data points and groups.

For a new layout, assign the marks and units before applying ink. Give a critical task a text label, each changed component a stable before/after position and a status, each quantity a scale and unit, and each dependency a source. Use the same label, direction and status under every palette. Test a narrow reader and a standalone figure independently.

UML dashes and diamonds carry relationship semantics. Use the adjacent text for evidence status in a class diagram. Preserve the distinction between a missing cell and zero in a heatmap, signed values in a waterfall, and widths measured in a single unit throughout a Sankey diagram. In a service blueprint the line of visibility carries process meaning, independently of theme.

## Palette and type

Use the same color roles across HTML, SVG and PNG. In automatic mode a dark field lets colored neighborhoods separate from receding links on screen. Paper keeps schema keys, ordered exchanges, and captions continuous with a document. Use it for other default views and for all automatic static builds. Both conventions can be overridden. [Theme and control behavior](inputs-and-outputs.md#tune-the-view) defines the reader and file choices.

| Theme | Canvas, ink, action | Intended reading |
| --- | --- | --- |
| Space | `#06060b`, `#f3f2fb`, `#baa8ff` | Follow luminous neighborhoods and use lavender headings on a dark page. |
| Paper | `#ffffff`, `#112735`, `#006456` | Read records and include a figure on a light page. |
| Blueprint (legacy recipes) | `#092344`, `#f4faff`, `#9ceaff` | Keep technical paths and their endpoints visible on a blue field. |
| Monochrome | `#ffffff`, `#111111`, `#191919` | Preserve line patterns, group numbers and names on grayscale paper. |
| Dark mono | `#0b0b0b`, `#f1f1f1`, `#e4e4e4` | Keep the same non-color cues at reversed luminance. |

Diagram Design separates the field, ink, supporting labels and accent. Carry that hierarchy through every view. A solid start and a tinted terminal distinguish opposite ends. Keep each role's symbol or written name. Evidence remains a property of the links.

| Role | Paper | Space | Monochrome and Dark mono |
| --- | --- | --- | --- |
| Table header, primary key, start and end | Deep teal | Lavender | Dark or light neutral accent |
| Client, session, process and foreign key | Blue | Ice blue | High contrast on a neutral tint |
| Service and source | Mint | Turquoise | Subtle neutral tint |
| Concept, organization and store | Violet | Lilac | Stronger neutral tint |
| Decision, question and unique key | Ochre | Amber | Distinct value with explicit lettering |
| Selection | Clay | Warm yellow | Black or white |

Reserve clouds for network neighborhoods in Space. A bright center can identify a network point, an actual commit or a plotted sample on a line, scatter or radar chart. Confine light to the mark on quantitative axes. Leave the center of a merge open and the field around it clear. Keep text-bearing surfaces flat. Paper uses the following opaque colors.

| Primitive | Semantic use | Minimum contrast |
| --- | --- | --- |
| White `#ffffff`, page `#f5f6f3`, raised `#f0f4f3`, mint `#cbf3e5`, peach `#fff0e9` | Drawing, page, secondary area, active control, selected object | Light hosts |
| Ink `#112735`, slate `#425768` | Titles and normal text, supporting text and identifiers | 12.81, 6.26 |
| Steel `#405d71` | Essential borders, observed connectors | 5.79 |
| Teal `#006456`, clay `#ab3518` | Action, confirmation and hover, selected detail or warning | 5.91, 5.38 |
| Violet `#6341a5`, blue `#174bad` | Inferred edges, proposed edges and keyboard focus | 6.18, 6.61 |

Ratios use opaque sRGB against the least contrasting of the five hosts. White on ink is 15.38 and white on teal is 7.10. Keep normal text at 4.5 or higher and essential boundaries at 3 or higher. Keep role names on their own tinted grounds and key codes in aligned columns. Preserve numbers and the separate diagonal pattern in a matrix. Decorative separators can be lighter. Do not rely on a hover color for a required distinction.

For all themes, check normal text against the page, panel, canvas, raised and active surfaces. Use reverse ink over action and landmark fills, ordinary ink on the first three matrix levels and reverse ink on the strongest level. Check diagonal labels against their dedicated fill. The [palette tests](../scripts/test_diagram.mjs) enforce opaque contrast. A dense overview softens overlapping paths to show distribution. Selection restores full opacity. Alpha blending, overdraw, scaling and export media need separate visual checks. Provide the precise endpoints and status through a readable table or a focused figure.

- Use system sans plus available Korean system glyphs for titles (24–32 px, 650–700, 1.2) and body (14–16 px, 400–600, 1.5). The source's regular Instrument Serif title (1.5–2 rem, 1.15) gives way to consistent multilingual metrics. Keep the sans hierarchy of its Geist body.
- Use the local monospace stack with system fallback for technical IDs, key marks, row numbers and compact context (12–14 px, 500–700, 1.4). Enlarge the source's 0.66 rem eyebrow. Track only short Latin labels. Never space out Hangul. Preserve exact identifiers in detail.
- Apply the 4, 8, 12, 16, 24 and 32 px spacing rhythm adapted from Archify's 0.25–2 rem scale. Use restrained corners (4 px on standard objects and 5 px on tables), thin rules and flat surfaces. Avoid ornamental elevation and motion.

## Carry an existing treatment into a new view

Start with the closest established reading task. Put both rendered drawings next to each other at the same type size. Compare where the eye lands, how it reaches the next mark and what remains legible with hue removed. Keep the format's own notation.

| Starting point | Transfer | Check in the new view |
| --- | --- | --- |
| ERD | Solid name band, left glyph, stable right reference and ruled technical rows | A class and an interface remain distinguishable by name and symbol. Separate operations from attributes. Leave the class diamond at the whole and the triangle at the parent. |
| Flowchart and sequence | Identifiable entry, named roles, numbered steps and a clear handoff | Follow a state transition, swimlane crossing or dependency. Distinguish an endpoint from a selection outline and an untested requirement from a failing test. |
| Timeline and work records | Aligned labels, task identity and a scale appropriate to the evidence | Use a sorted full owner roster in both Gantt and Kanban. Keep the written owner and supplied dates. Colors can repeat or change when the roster changes. Keep elapsed time, earliest start and slack distinct. |
| Matrix | Readable row and column headers, explicit unit and labels at the data | Distinguish a zero from a gap, a stage from its measure, and visible work from internal work. Keep the sign, median or total in an aligned value column when comparing rows. |
| Constellation and grouped links | Stable point identity with a recoverable explanation | Follow a Git parent, locate a small treemap entry in its key and trace a flow from its source color to its destination. A Sankey ribbon encodes amount by width. Its ledger must retain the number intact. |

Use the [shared drawing helpers](../assets/svg.mjs) for the marks that have the same job. Check an ordinary example and a stress case with the [design tests](../scripts/test_design.mjs). Inspect the initial and selected states on the actual host fill, including reversed monochrome. A comparison that strips color can catch layout drift but cannot establish contrast or visual hierarchy.

## Reading surfaces

- **Drawing.** Give the question or title the strongest position. Bind every line to two identifiable endpoints. Observed links are solid. Confirmed links use a dash-dot line and a check in the key in every theme. Inferences use dashes and proposals dots. State the status in words. The arrow tip ends at the destination. Symmetric associations never receive one. A reverse traversal leaves the arrow pointing in the documented direction. When tips are suppressed the key must direct readers to the table. Keep arrows clear of text and unrelated nodes. Give multiple relations separate keys or a named bundle with all members recoverable. Never use proximity to imply dependency.
- **ERDs.** Give each table a single heading row when it fits. Lead with the column name. Align key roles and data types in the next two slots across the selection. Wrap long identifiers in their own row and name any collapsed columns. Keep PK, FK and UK labels explicit and distinguish a unique tuple from a single-column UK.
  - Attach each link to its field. Identify both endpoints, bracket the participating rows at both ends of a composite reference and show whether a reference can be absent. Distinguish the direction of the reference from the effects of deleting a parent. A conceptual model must never invent physical constraints.
  - In the relationship table below the drawing, keep the column mapping and both counts on the same row as the ON DELETE and ON UPDATE actions. Stack the same facts on a narrow screen.
- **Reading order.** Let the diagram type determine how much ink a role receives. Anchor a table by its solid header, a process by a small step mark beside its name and a message by its numbered source. Match a time link to its numbered key. Highlight a matrix cell's row and column on pointer or keyboard focus. Keep all counts and directions readable in print.
- **Ordered exchange.** Keep participants stable across rows. Order messages by declared occurrence, number each, and preserve returns, self-actions and repeated calls. A sequence is a supplied scenario, with no invented elapsed time.
- **Lettered landmarks.** On the luminous field, broaden the same light center as a regular point. Tint the dark letter with its group color. Every theme uses a four-part focus outline with the same diameter. Use the same mark in the reader, key and SVG. Paper and both monochrome appearances retain solid reverse lettering.
- **Network exploration.** Use soft fields for approximate grouping, rings for hop counts and enclosures for a cluster comparison. A focus ring means selection. Separate source IDs (`#`), group IDs (`G`) and optional lettered landmarks (`A–C`). Repeated colors are expected. Dot size grows with distinct visible neighbors up to a cap. Count repeated and internal links separately. Provide full names on focus and in text. Reduce label density first. List visible isolates separately. Preserve original hop distance when an intermediate group is hidden.
- **Tuning.** Keep the graphic and controls visible together. Use one side panel for evidence, placement and group visibility. Show controls only when the layout can use them. Disclose estimated membership, omissions and labels lost to crowding. Reversing a change restores scope and evidence. A filter or new layout can recompute groups. A color, force or dot change cannot silently alter group membership. Keep the local settings format free of source data.
- **Pair comparison.** Repeated citations need exact counts. Use readable names on both axes with the source on the left, the destination above, and a worked row-to-column example. Increase contrast with frequency. Mark self-links with two slashes and a separate fill. Print counts even without color. Separate multiple verbs or evidence classes within the cell. A blank means no displayed link. Select a populated cell to inspect its underlying records.
- **Process and time.** Use rounded terminals, rectangular actions, diamond decisions and labeled transitions. Keep decision text inside the boundary and distinguish a return from a forward step. For time order, use aligned source timestamps and a separate untimed area. Connect only documented pairs, with numbered references when space is limited. Vertical spacing is ordinal.
- **Practice.** Present the question without the map, answer text or source drawer until the reader asks for evidence. Make an unscored return possible. Preserve the evidence label and the unresolved question when returning to the drawing.
- **Identity.** Follow the second item from search to a different compatible view, its relationship table and an exported image. Keep a visible name unique even when a source name already contains a generated number. Distinguish an absent group from a group whose name happens to match the fallback. Keep a numeric amount or range intact on a narrow line.
- **Continuity.** Separate the result number, name and source. Keep the loaded count visible during paging. Move focus to the first new item and let Escape return to search. Explain an empty result. Preserve the open evidence and loaded pages when repainting the same selection. Highlight both matrix axes for a selected object. For a selected cell, keep its source row, destination column, count and outline together. Use that relationship in the worked example. If only an object is selected, use one of its visible relationships, including a self-link when that is the only one. When none is visible, say so. Carry the number of a shortened heading into the example. Export the selection independently of transient hover.
- **Explorer.** Give the drawing the largest area. Keep selection, inbound and outbound relationships, exact locators and evidence state accessible from the index and the figure. Distinguish the displayed selection from the full input. Show limits and empty or missing results in text, including when filters remove a route. Changes of scope must be reversible.
- **Zoom and scrolling.** In a standalone drawing the wheel zooms at the pointer, following [Obsidian graph navigation](https://obsidian.md/help/plugins/graph). Let a document keep ordinary scrolling over an embedded drawing, as in the [Flourish 3D viewer's modifier option](https://helpcenter.flourish.studio/hc/en-us/articles/8761538217615-3D-viewer-an-overview). A modifier requests zoom at the same sensitivity in either setting. A trackpad scroll moves the standalone drawing within its bounds. Provide an explicit device override because browsers can report the same wheel data for different devices. Keep sensitivity local to the reader, outside figure styles, graph data and exports. Preserve table scrolling and keyboard access to Fit and the zoom buttons.
- **Small screens and exports.** Stack controls and details before shrinking type into illegibility. Provide scrolling or zoom for wide figures and a text path to the same facts. Use a visible keyboard focus ring, named buttons and keyboard selection. Do not require hover, motion or color perception. Render a stable local result without a loading animation. On failure, explain the missing input or unsupported form. No automatic network fallback.
- **Document.** Include a concise alternative, a reading key and adjacent relationship text for details that do not survive reduction. Check the intended column width. Split large subjects by question with explicit exclusions. A static figure must remain meaningful without the reader's inspector.
