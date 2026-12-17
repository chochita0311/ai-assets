# Screen Alignment Checklist

Start with the mode and inputs for every pass.

## Mode

- mode was selected explicitly: `match`, `adapt`, `extend`, or `reframe`
- the selected mode fit the current screen, available design rules and target or family references
- the selected mode's authority rules were followed

## Inputs

- current screen was inspected as rendered output for `match`, `adapt` and `extend`, or when the `reframe` decision relied on its appearance
- constitution or durable design rules were read when available
- user-provided screenshots/redlines were incorporated when available
- target screen was inspected for `match`
- target plus preservation constraints were inspected for `adapt`
- related family screens were inspected for `extend`
- the target's conflict with the existing screen family or its design rules was stated explicitly for `reframe`

For `reframe`, stop implementation, reframe the task as redesign, constitution
revision or a narrower constitution-preserving adaptation, and go directly to
[Closure](#closure). If the mode changed after edits, report which changes
were verified and which checks remain open. For `match`, `adapt` or `extend`,
continue with the implementation checks below.

## Comparison Discipline

- mismatch or consistency list was concrete and visual
- placement, size, or overlap fixes preserved the requested control and task flow unless the approved task changed them
- acceptance checked the named visible relationship rather than only a substitute control or equal CSS boxes
- issues were classified into narrow categories
- edits were applied in owning layers
- rendered verification happened after each narrow pass, including the affected relationship on both sides of a relevant layout change

## Design Integrity

- `match`: result reads materially closer to target
- `adapt`: directional borrowing improved alignment without violating constitution
- `adapt`: user-frozen regions stayed literally preserved or were excluded from the adaptation deliverable
- `adapt`: no target-only controls or metadata were added unless backed by current repo data
- `adapt`: no target-only interactions, workflows, or stateful controls were added unless backed by current repo behavior
- `adapt`: target sketch copy did not replace real current-repo content unless that remapping was explicitly requested
- `extend`: new or revised areas read native to existing system
- no constitutional rule was violated silently
- no redesign was introduced under cleanup wording
- constitution-critical controls (for example search and primary navigation) remained discoverable
- no AI-assistant/profile framing cues were introduced in archive shell composition unless constitution explicitly allowed them
- remaining differences are minor or intentionally accepted
- final result is defensible against constitution, target/family references, preservation constraints, and direct human visual comparison

## Common Failure Checks

- topbar rhythm did not drift from target/family pattern
- typography did not become unnecessarily heavier, darker, or louder
- controls did not become rounder, boxier, or more elevated than target/family
- borders and shadows did not become louder than target/family
- layout widths did not create dead zones or compression
- remaining differences were not just cache artifacts
- relevant outer-frame, painted-shape, and hit-area bounds were checked independently while preserving keyboard focus and accessible identity
- unexpected scroll extent was checked against positioned and visually hidden descendants without removing needed accessible content
- affected repeated controls were exercised through dismissal, peer switching, icon/hit-area activation, and pointer-to-keyboard handoff
- no foreign component language was introduced during extension work
- no structurally foreign target was treated as ordinary parity work
- directional targets were not copied more literally than preservation constraints allow
- sketch-only fields such as sort controls, read times, counters, or utility metadata were not imported without current-repo support
- sketch-only workflows such as filters, menus, bulk actions, saved views, pagination, or hover tools were not imported without current-repo support

## Data Versus Style

- remaining differences were checked as content-driven vs style-driven
- data-density differences were not misdiagnosed as style errors
- local/inline prototype overrides were identified explicitly
- target-only sketch fields were separated from real current-repo fields before adaptation
- target-only sketch behaviors were separated from real current-repo behavior before adaptation
- target placeholder or fabricated content was separated from real current-repo content before adaptation

## Closure

- temporary screenshots, metrics, and parity artifacts were removed
- temporary local overrides were removed or explicitly documented as temporary
- if parity could not be completed honestly, that was stated explicitly
- for rendered or host checks performed, the report identified the observed assets, host, input mechanism and effective viewport and distinguished partial probes from full native or end-to-end acceptance
- required but unavailable rendered or host checks remained explicit evidence gaps
