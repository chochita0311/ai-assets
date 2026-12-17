# Screen improvement comparison

Use this scaffold to prepare content for the required HTML review, not as a
Markdown substitute for it. Keep internal working notes in the task-owned
workspace; use the HTML contract for the interactive artifact and decision export.

## Baseline

- Target, visitor's job and the affected region's role in this state:
- Starting information and intended outcome, or intended impression:
- Baseline source identity and affected shared dependencies:
- Comparison conditions: route, viewport, content, theme, scroll/selection, motion:
- Changed components and DOM selectors; measured regions only for image fallback:
- Inspectable DOM snapshots and matching component selectors, or explicit fallback:
- Existing user changes and frozen regions:
- Intentional character to retain and room to explore. Which detail helps here, and how?
- Rendering or source-access limits:
- Review identity, round, and stage: proposal / applied / retained:

## Proposals

Repeat this unit for each independently selectable change. Use a bundle for
changes that cannot stand on their own; give mutually exclusive variants distinct
IDs within the same alternative group.

### [ID] — [specific change]

- Observation and visual evidence:
- Interpretation, uncertainty and relevance to the visitor's job:
- Comparison question in the visitor's words, without hints for task checks:
- Evaluation criteria kept separate from the question, including success
  and a plausible mistake or loss where relevant:
- Before: [actual baseline DOM/replay or necessary image fallback]
- Alternative A [variant ID]: [actual preview, or explicitly labeled concept]
  - Change and expected benefit:
  - Tradeoff, including when to prefer the original or why it fails a requirement:
  - Preserved content, behavior and character. Where does the useful detail
    still do its job, or what might be lost?
- Additional alternative, when useful: [distinct variant ID, preview and approach]
- Affected components, files/regions and shared-style reach:
- Whole-screen context and component focus; any inseparable multi-component bundle:
- Element reference for feedback: before/after side, view, preview, selector and text:
- Required design-rule or product-scope decision, if any:
- Any changes to facts, choices or behavior that limit the visual comparison:
- Prerequisites, compatible selections and incompatible alternatives:
- Preview evidence: rendered / concept only / missing:
- States and comparison conditions checked; relevant states still untested:
- Per-proposal choice: pending / accept [variant] / reject / defer / revise:
- User feedback and what needs another draft:
- For partial/revise: what to take, what to preserve, and any shared-style reach:

## Selection

Summarize the concrete choices and any material combined effect. For example,
“Accept variant N01-B, reject N02 and defer N03.” Include the unchanged original
as an overall choice. A submitted `retain-original` decision has no accepted IDs.

- Overall feedback, including disagreement with a no-change judgment:
- Draft preferences versus submitted application request:
- Readable request to copy into the conversation; optional structured receipt:
- Partial/revise choices excluded from the accepted set pending a revised preview:
- Exact selected combination and its rendered preview, or missing-preview status:
- Integrated whole-screen DOM or verified capture for that set; live behavior checked:
- HTML artifact and whether it can be opened without a preview server:
- Decision receipt identity, or equivalent explicit selection in the conversation:

## Applied outcome — only after authorized implementation

- Authorization and selected IDs/variants:
- Source freshness check and reconciliation, if needed:
- Integrated result and comparison with original / last accepted state:
- Evidence for each question in the integrated result, including what could
  have been lost. Preference remains a human judgment.
- Preservation and project checks actually run; result and evidence limits:
- Unselected items, unrelated existing issues and remaining decisions:
- Temporary artifact cleanup or explicit handoff owner:
