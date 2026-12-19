# Design ownership

The [constitution](design-constitution.md) owns Graph Atlas's drawing grammar, visual roles, component states and accessibility rules. The user's audience, question, target medium and established product constraints determine which view to use. An explicit destination style can change its presentation while preserving evidence, direction and readable contrast.

The source set recorded there provides creative evidence. Archify's `DESIGN.md` governs Archify. It is not a theme subscription for this package. Diagram Design's examples, Graphify's screenshots and GitNexus's panel belong to their upstream projects. A new screenshot, generated token export, consumer-specific override or preview does not update the baseline.

The shared visual rules cover exploration, comparison, processes, exchange order, schema explanation, work and measured data. Each layout owns its placement and representation. The shared projection owns the selected objects, evidence filters and opening reason. A switch between reader, static image and textual evidence must preserve that scope. Update the visual rules with the renderer when this boundary or a visual encoding changes.

Apply the same constitution to the drawing resources in `assets/` and both delivery paths. The [command-line builder](../scripts/build.mjs) writes the opening view to disk. The [reader](../assets/reader.mjs) exports the current selection and uses the [archive writer](../assets/archive.mjs) for Document ZIP. Both paths use the same [companion generator](../assets/exports.mjs) for Markdown, wiki text and any Mermaid source.

Update the constitution for a durable change to color meaning, layout, type, routing or control behavior. Record the reason and source, then reconcile the affected assets and verify the exported result and the interactive state on narrow and wide surfaces. Keep proposals, implementation sequencing and unverified experiments in their existing work owner. Generated examples are outputs of the chosen model and renderer. Regenerate them after a change to either input.
