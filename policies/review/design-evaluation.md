# Design Evaluation

## Purpose

- Keep reusable design-evaluation assets derived from real review history.
- Preserve concrete evaluator rules that should be applied again in future features.
- Strengthen design review consistency without forcing every rule into the full design constitution.

## Ownership

- This document owns reusable design-evaluation checks and cautions.
- In a consuming repo, use `docs/agents/roles/design-evaluator.md` for the role contract.
- Use the consuming repo's design constitution or design policy for broader durable design law when one exists.
- Use the consuming repo's design-document governance when it defines how visual rules are promoted.

## Use

- Apply these notes when evaluating visible implementation work.
- When choosing where to start, try a record or state where two plausible readings of the surface would give different answers. Compare a nearby case that should still work.
- Add new entries when the same class of design failure proves reusable beyond one feature.
- Promote an entry into the constitution only when it becomes a broader product-wide visual law.

## Category Index

- [Layout Containment And Readability](#layout-containment-and-readability)
- [Information Hierarchy And Metric Meaning](#information-hierarchy-and-metric-meaning)
  - [Evidence For A Visible Claim](#evidence-for-a-visible-claim)
  - [Choosing Records in List and Grid Views](#choosing-records-in-list-and-grid-views)
  - [Matching Values And Actions To Records](#matching-values-and-actions-to-records)
- [Boundary And Scope Discipline](#boundary-and-scope-discipline)
- [Typography, Alignment, And Accent Consistency](#typography-alignment-and-accent-consistency)
- [Card Metadata And Footer Structure](#card-metadata-and-footer-structure)
- [Stateful Navigation And Selection](#stateful-navigation-and-selection)
- [First-State And Viewport Checks](#first-state-and-viewport-checks)
- [Evaluation Evidence](#evaluation-evidence)
- [Classification Guidance](#classification-guidance)

## Reusable Evaluation Notes

### Layout Containment And Readability

#### Card Content Containment

- Text must not escape card bounds.
- Tags must wrap or truncate without spilling outside the card.
- Metadata and footer content must remain contained inside the card.
- Long titles, dense tags, or narrow widths must not break the card box.

#### Breakpoint Containment Stability

- Grid cards must preserve containment across supported breakpoints.
- Responsive column changes must not cause content overlap, spill, or collapse.
- A layout that works only at one width is not a pass.

#### Bounded Scroll Frame And End-Inset Integrity

- A bounded list, disclosure, menu, popover, or secondary region should keep one stable outer frame for background, border, radius, shadow, and clipping.
- Vertical scrolling should normally belong to an inner content region so scrollbars and overflowing children do not erase, split, or square off the visible frame.
- Treat the outer-frame inset and the visible separation between content and the scrollbar as different relationships. When a scrollbar is present, measure the end edges of text, truncation boundaries, dividers, and focus surfaces against the scrollbar track rather than inferring breathing room from the panel edge alone.
- Preserve the approved content-to-scrollbar separation without inflating the opposite inset merely to create coordinate symmetry. The implementation may use a content-owned inner wrapper or another layout mechanism as long as the visible result and overflow ownership remain stable.
- For horizontal charts or grids with an intrinsic minimum width, inspect both leading and trailing content insets at the overflow threshold and at each reachable scroll end. Outside-frame padding alone does not establish space after the final bar, label or focus surface; verify the inset in the scrollable content's actual extent.
- Evaluators should inspect short, threshold, and long-list states, plus the breakpoint where nested scrolling becomes normal document flow. Compare all four edges, corner radii, overflow behavior, and active-scrollbar end insets, and confirm that scrollbar-specific compensation does not leave an unexplained gap after the scrollbar lane disappears.
- When a page scrolls beyond its visible content, inspect positioned, transformed, and visually hidden accessibility descendants as possible contributors to scroll extent. Verify their containing blocks and compare the last visible item with the actual document end on short and long lists. Removing accessible labels or clipping reachable content is not a valid containment repair.

#### Parallel Reading Region Scroll Ownership

- A secondary reference, navigation, or context region used for independent lookup should not require the user to traverse the full depth of a much longer primary reading surface merely to reach the secondary region's later items.
- When long primary and secondary regions remain side by side, keep the primary task's document scroll distinct from any intentionally viewport-bounded secondary scroll. Keep persistent orientation such as the secondary title outside the inner scroller when that title must remain visible, and preserve frame clipping, usable inner insets, scrollbar gutter, sticky offsets, and intentional scroll chaining.
- When the regions stack at a narrower breakpoint, release desktop-only maximum height and nested scrolling unless the narrow-layout contract explicitly retains them. A responsive reflow must not leave an unnecessary scroll trap inside the document.
- Evaluators should exercise short-primary/long-secondary, long-primary/short-secondary, and long-both combinations at wide and narrow viewports. Check top, middle, and end reachability with wheel, trackpad, keyboard, and touch as applicable, along with focus visibility, overscroll behavior, and both content-facing edges of the secondary frame.

#### Composite Record State Continuity

- A repeated record split into sibling interactive regions may use one continuous hover or focus-within surface so the regions still read as one record.
- Shared visual feedback must not merge distinct destinations or make non-clickable space advertise the wrong action.
- Optional child actions or disclosures should use a reserved or separately anchored utility layer so common metadata does not shift between otherwise equivalent records.
- A pressed or selected utility action may change its glyph, accessible state, or approved emphasis, but it should not resize its hit area, recolor an unrelated parent surface, or move sibling metadata.
- Evaluators should compare the full row tone, individual focus targets, pointer cursor, click boundaries, rows with and without optional children, and idle, hover, focus, and pressed states together.

#### Readability Before Density

- Browse surfaces must stay readable under realistic content length.
- When density rises, the system should preserve hierarchy and containment before adding more visible information.
- A visually compact layout that causes clipping, overlap, or scan breakdown is a failure, not a stylistic preference.

#### Long Technical Asset Containment

- Commands, code, schemas, diagrams, traces, and similarly wide technical assets must remain inside a bounded presentation region rather than widening the outer document.
- Choose the internal scrolling axis from the content shape, and keep the asset's label, purpose, and any essential instruction or action readable without requiring the user to traverse the full overflow region first.
- Evaluators should exercise representative maximum-length content at supported viewport boundaries and verify both that the asset remains keyboard- and touch-reachable without hover dependence and that the outer document does not acquire unintended overflow.
- Locate overflow ownership at the document, outer surface, reading body, generated wrapper, and leaf asset. Intentional horizontal overflow should belong to one bounded local owner; an equal document `clientWidth` and `scrollWidth` alone does not prove that intermediate cards or transformed leaves are contained.

#### Content-Triggered Rendering Evidence

- Technical prose, logs, paths, identifiers, URLs, stack traces, and code-like output must remain literal unless they unambiguously match an approved rich-content syntax. A punctuation pair such as dollar signs, brackets, backticks, angle brackets, or underscores must not silently convert unrelated text into math, links, emphasis, or another semantic element.
- A generic long string or lorem-ipsum fixture is not equivalent evidence for a content-triggered defect. Preserve the reported trigger's structural shape in a privacy-safe witness, including the relevant punctuation, indentation, line breaks, nesting, and unbroken-token behavior.
- Inspect the produced semantic DOM as well as the screenshot. Unexpected `math`, anchor, `pre`, `code`, table, or other generated elements can change sizing and accessibility even when the visible text initially looks plausible.
- After a correction, retain a deterministic regression at the lowest shared renderer or component that owns the trigger and render at least one representative consumer when the failure depends on browser layout.

#### Technical Canvas Control And Fallback Legibility

- Dense diagrams, maps, and other technical canvases should expose visible controls for supported navigation such as zoom, reset, or fit; a modifier gesture may accelerate the task but should not be the only discoverable path.
- Keep the control group, current scale or state, diagram legend, and canvas visually related without collapsing them into one ambiguous action cluster. Controls that depend on successful rendering should remain truthfully unavailable until the canvas is ready.
- Evaluators should compare wide and narrow layouts, long labels, disabled and bounded states, render failure, keyboard and touch reachability, and the non-interactive or textual fallback. Canvas navigation must not widen the outer document or make the fallback feel like an error residue.

#### Finite Canvas Coverage And Navigation Bounds

- When the approved canvas is bounded by a finite image or content region, its allowed zoom and translation should respect the actual rendered viewport and coverage region, including reserved shell space. A fixed minimum scale alone does not establish coverage across aspect ratios.
- For supported input paths, evaluate rendered coverage after wheel or pinch zoom, visible controls, dragging, reset, automatic focusing, animated intermediate states, and resizing. A valid final position does not excuse an uncovered or abruptly corrected intermediate frame. [Technical Canvas Input Ownership](interaction-evaluation.md#technical-canvas-input-ownership) owns gesture and control behavior.
- Evaluators should exercise minimum zoom, each edge and corner, focus near a boundary, and resize after panning at supported wide and narrow viewports. Observe both the rendered background and its transformed bounds; outer-document overflow checks alone cannot prove canvas coverage.
- Intentional margins, elastic overscroll, tiled maps, and unbounded canvases follow their own approved contracts. Do not impose finite-image coverage on them or use clipping to hide an unreachable destination.
- Measure the actual usable frame, including axis or label lanes, open panes, reserved controls, and the rendered content footprint. The nominal element box alone does not establish that a boundary item or its reading target remains visible and reachable.
- When visible membership, filtering, or pane geometry changes, recompute the relevant content extent and usable space. Preserve the approved anchor, refit, or clamp behavior rather than retaining bounds from a different visible set or silently resetting the view.
- Check each axis separately after fit and resize. Compare the preserved anchor in a fitted dimension and the available translation range in a still-overflowing dimension against the actual usable frame and approved refit or clamp rule. Gesture response belongs to [Technical Canvas Input Ownership](interaction-evaluation.md#technical-canvas-input-ownership).
- If bounded elastic overshoot is approved, observe its temporary limit and return to settled bounds on release. The overshoot must not become a persisted navigation position; compare interruption and resizing during the return under the product's contract.

#### Semantic Orientation Across Zoom

- Evaluate semantic orientation separately from geometric fit. Across the full approved visible scope, users should be able to identify the required groups, axes, and relationships and recover the reading context; fitting every box inside the viewport does not establish that coverage.
- Define which labels are retained, compressed, aggregated, or omitted at minimum zoom, overview, reading recovery, and narrow layouts. Check the approved recovery route for labels and relationships required for reading context rather than silently losing that orientation.
- Compare text, box, and heading scaling together at the supported levels. Check overlap, clipping, and unintended omission, including a heading that scales differently from its group or a readable label whose surrounding box no longer supports its role.
- Evaluators should inspect the complete required group, axis, and relationship coverage at overview and exercise the offered reading-recovery path. Font floors, always-visible labels, and uniform shrinking are product choices rather than universal acceptance rules.

#### Image-Backed Surface Foreground Hierarchy

- On image-backed interactive surfaces, foreground content, controls, selection, and transient feedback should remain distinguishable while the image retains its approved role, whether primary, contextual, or for inspection.
- Tone changes should be evaluated in both directions: an image can overwhelm foreground content, but excessive dimming can also erase the subject or useful spatial landmarks. Brightness, overlay, saturation, and vignette values are implementation choices, not reusable acceptance thresholds.
- Evaluators should compare bright and dark image regions, idle and selected content, active feedback, supported zoom levels, and wide and narrow layouts. Inspect the actual composite, including overlays and filters; a declared filter or stacking order alone does not prove legibility.
- When the background changes, inspect what passes directly behind important text and controls during playback or transitions. Check the initial image and any still or reduced-motion alternative separately. A bright area elsewhere may be harmless, and a single clear frame can miss a brief loss of contrast.
- Auxiliary overview or orientation tools should earn their screen area through an approved navigation need. When removing one, verify that the remaining controls and context still support orientation and recovery rather than treating removal as a universal simplification rule.

#### Scrollable Table Frame And Fill

- A table that scrolls locally should keep overflow and outer frame ownership in a wrapper while retaining native table layout inside it. When columns are narrower than the reading region, header and row surfaces should fill that region instead of ending at intrinsic cell width.
- Evaluators should compare short or two-column tables with wide multi-column tables. Check the wrapper edge, table edge, final header-cell edge, border and radius continuity, local overflow, and outer-document overflow rather than accepting the presence of a scrollbar as sufficient evidence.
- If one renderer or table primitive serves several reading surfaces, apply [Shared Owner And Propagation Evidence](#shared-owner-and-propagation-evidence) instead of treating the reported document or route as the entire defect scope.

#### Technical Reading Surface Role Separation

- Code embedded in a reading surface does not automatically share the visual role of a terminal, Run console, status panel, brand accent, or provenance marker merely because both use monospace text.
- Evaluators should inspect whether background, border, label, default text, and syntax colors express sustained reading without borrowing semantic roles that imply execution or status. Dedicated semantic reading roles are preferable when existing console or feedback roles create the wrong meaning or an unnecessarily harsh tone.
- A visual reference may calibrate hierarchy, contrast, and palette variety, but it does not require importing the reference theme, decorative chrome, gradients, or shell. Compare generic and highlighted code across every shared reading consumer in scope.

### Information Hierarchy And Metric Meaning

#### Presentation Eligibility Is A Separate Contract

- Persisted evidence is not automatically eligible for a user-facing metric, rank, date range, or category row.
- Diagnostic, synthetic, fallback, or error records may remain valuable for traceability while being excluded from ordinary analytical presentation when they do not represent the measured concept.
- Evaluators should confirm that summary, history, composition, coverage, and linked counts for the same measured concept use one coherent eligible set so an excluded record does not leak through a secondary consumer.
- Hiding background, child, test, or analysis work from an ordinary work inventory does not by itself exclude its consumed resources from accounting. Check each consumer's declared population, including unsuccessful work with observed usage; apply [Adjacent Metric Denominator Clarity](#adjacent-metric-denominator-clarity) when populations differ.
- Eligibility for a meaningful grouping value is distinct from retention of the record that carries it. Known semantic values, sentinel placeholders, reference-only markers, and unknown values should keep their source-established roles; normalize them in presentation only under a recognized source contract while preserving raw evidence and authority.
- Evaluators should compare all-known, all-unknown, and mixed populations. An ineligible grouping value must not become a meaningful category merely because its raw string is present, and excluding that value must not silently drop an otherwise retained record. [Nested Collection Hierarchy And Ordering](#nested-collection-hierarchy-and-ordering) owns how eligible and intentionally empty groups are presented.

#### Analytical Selection And Display-Domain Consistency

- Distinguish the selected record population, requested date bounds, aggregation interval, metric, and rendered axis extent. A display transformation should preserve the selection, totals, URL state, and date fields unless changing them is an explicit part of the approved interaction.
- For relative dates such as “today,” establish whose time zone and reporting boundary apply, and whether the view follows the clock or a saved snapshot. Check the date, weekday, visible marker and accessible name on both sides of that boundary. A selected day may legitimately differ from today.
- When readers compare quantities by length or position, check rendered marks against the intended scale, including small and intermediate values. Recheck after resizing. Equal end times should align on a shared timeline even if the intervals differ. Independent progress indicators may use different widths.
- Define whether the history retains, trims, aggregates, or compresses empty periods. Apply that policy to the currently selected data rather than retaining bounds from another source or using different rules for default and manually entered dates. Preserve intermediate time gaps or show their approved compression explicitly.
- Keep genuine zero, missing observations, unavailable calculation, and no matching records distinguishable under the metric's contract. A compact axis must not turn unknown coverage into zero activity or imply that the displayed endpoints are the requested query bounds.
- Evaluators should compare dense and sparse histories, empty leading/trailing and interior periods, all-zero and unavailable metrics, and source/metric/interval changes through controls, direct URLs, and back/forward navigation. Check selection and summary against the rendered extent; [Equivalent Scope Consistency](interaction-evaluation.md#equivalent-scope-consistency) and [In-Place Analytical Switch Continuity](interaction-evaluation.md#in-place-analytical-switch-continuity) own the associated transition behavior. Fixed axis padding, trimming, or bucket counts remain product choices.

#### Secondary Metric Explanatory Burden

- A derived or supporting metric should earn its space by improving a decision or interpretation beyond the primary observed values.
- For progress or completion, name the milestone the indicator measures. Where activity and outcome can vary independently, check a case where only one advances, then the reverse. Compare the visible and accessible labels and values with each source. An attendance badge can be accurate even when a course assessment is pending.
- If a secondary value needs extensive qualification, provenance, coverage, state, and timestamp copy but still adds little practical value, removing it may preserve hierarchy better than explaining it more loudly.
- Evaluators should compare information value, false-precision risk, and explanatory burden before accepting another KPI block or repeated estimate.

#### Evidence For A Visible Claim

- When the approved surface uses an example, chart or preview to explain a claim, identify the detail a reader needs to check it. Inspect that detail and its qualifying context at the actual display size, crop and state. An authentic screenshot can still hide the very feature it illustrates.
- For factual illustrations, compare the rendered detail and its text equivalent independently with the source. A mirrored or retouched view can reverse a physical relationship or duplicate an item even when the names and counts in the copy agree. Keep the intended viewpoint fixed. An arrow for the next page can follow reading direction while an entrance in a street view stays put.
- If a marker points to a particular feature, check where it points after the image or plot changes shape, including an intermediate layout when the crop differs there. If it should follow one item through a transition, inspect the moment a neighbor passes its old position. A marker can fall between items or point to the neighbor even when both endpoints are correct. For an interactive marker, separately verify which item its accessible name and action identify.
- Check what the surrounding words or an accessible equivalent already explain. Distinguish a missing source, an unsupported assertion and a presentation that obscures available evidence. Respect labeled samples, atmosphere and intentional abstraction where they serve the intended role. A factual claim needs support even when the illustration is decorative.
- Separate a fact from directions for finding it. An accurate summary can supply a value omitted from a crowded graph. “Read the dashed line” still needs an identifiable dashed line in the current view. Compare the actual mark, nearby text and accessible description for the same subject. If another view carries the evidence, check whether the task permits that route and whether the directions still work.

#### Instructional Copy Entitlement And Redundancy

- Persistent helper or explanatory copy should earn its place by adding a consequence, decision boundary, validation rule, recovery path, or other information not already conveyed by the field label, status, control state, bounded preview, or nearby feedback.
- When instructions point to a control, follow them from the reader's starting state. Can the reader identify the intended control among similar ones after a label or layout changes? Check the actual destination. Position, shape, color or sound can help, but the instructions must also make sense without those cues.
- When a heading, badge, helper, preview, and validation region repeat the same fact, keep one clear owning explanation instead of distributing near-equivalent prose across the task. Optional setup should not appear required merely because its explanation is louder or repeated more often than the primary action; when Interaction Evaluation is installed, use its `Optional Setup Must Not Become A Prerequisite` section as the canonical interaction contract for required fields, validation, submission, and success conditions.
- For a submitted search or lookup, evaluate the result state separately from its queryless setup entry. Healthy readiness, installation promotion and repeated instructions should not displace the requested results when they add no decision or recovery value. Keep preparation, partial coverage, query failure and relevant recovery actions explicit under the product contract.
- When copy is removed, evaluators should confirm that required labels, errors, recovery guidance, and accessibility semantics remain discoverable and that the layout closes the vacated space without leaving a dead band or breaking responsive rhythm.

#### Adjacent Metric Denominator Clarity

- Adjacent totals, costs, counts, and activity metrics may legitimately use different eligible populations, but the layout and labels must not imply that they reconcile one-to-one.
- Where the display does imply a calculation, work through an example using the underlying values, units, baseline, order of operations and rounding rules. Try inputs that separate plausible readings. If the basis is unknown or sources disagree, report the ambiguity or conflict without inventing a corrected value.
- When one metric includes background or child activity while another counts only primary work, the distinction should be visible at the point of comparison or in a bounded trust explanation.
- Evaluators should inspect denominator definitions together with hierarchy and supporting copy rather than assuming shared placement means shared scope.

#### Estimate State And Calculation Basis

- Distinguish past results, a forecast for this case and a commitment with conditions. When that distinction matters, compare the full explanation with the visible and accessible summaries where the user decides. Keep whichever qualifier carries the meaning. A high rate alone cannot establish a guarantee.
- When execution cost or another estimate is part of interpreting a result, keep the selected record's value and calculation state discoverable beside that result. An aggregate total alone does not explain the selected operation.
- Distinguish genuine zero, a positive amount below display precision, missing observations, unavailable calculation inputs or rates, partial coverage, and calculation failure. A blank, dash, rounded zero, or shared success treatment must not imply that all these states mean no consumption.
- Keep the calculation basis that belongs to the recorded estimate inspectable through a bounded explanation. Do not label a historical estimate with today's settings or present a provider-reported amount, local estimate, and actual bill as interchangeable.
- Evaluators should compare these states independently of execution success, plus a historical record whose basis differs from current defaults. Check list/detail consistency and expanded explanations without adding unnecessary metric panels.

#### Analysis Coverage And Selection Rationale

- A discovery, ranking, or analysis result should distinguish the eligible population, the selected input, and the candidate discussed. Describe actual inspection only to the extent supported by evidence. Report known sampling limits, omitted or clipped content, and material recency or distribution preferences without implying an exhaustive review.
- Explain why the candidate and its category fit the user's goal and observed work. Incidental words in source material, activity volume, spend, or a working directory alone do not establish the problem type or improvement priority.
- Explain the selection policy at the decision point and retain the actual scope with the result. Automatic selection must not imply randomness, project balance, a new candidate on every run, or a proven best opportunity unless the product establishes those properties.
- Evaluators should compare summaries and detailed coverage, historical results without the new metadata, and repeated outputs from the same input. Keep observed selection behavior separate from untested explanations of why the model chose it.

#### User-Facing Terminology Boundary And Consistency

- Compact technical notation, abbreviations, and relative path labels should expose the reference frame needed for the approved task, such as home, a configured base, workspace, repository, or source. Changing a label or display preference must not silently reassign a record or imply that its historical attribution changed. Compare current labels, stored identity, and retained historical snapshots where applicable; evaluate settings through the existing product contract rather than requiring a new configuration flow.
- Internal storage, schema, or type names do not automatically own the user-facing vocabulary; visible labels should express the user's concept without requiring the internal contract to be renamed.
- Once a user-facing term is chosen, apply it consistently across summaries, details, empty or unavailable states, errors, trust or calculation explanations, and accessibility text, including singular, plural, and number formatting.
- Evaluators should confirm that nearby labels still distinguish the concept from adjacent records or events and that internal aliases do not leak through secondary presentation consumers.

#### Compact Identifier Display And Action Identity

- When an identifier is shortened for reading, keep its displayed form distinct from the canonical identity, source namespace, and action target. Provide the approved complete-value inspection or reuse path when the user's task requires it, including keyboard and assistive access rather than hover alone.
- Define abbreviation and collision handling within the relevant identity scope. Different records that share a prefix must remain distinguishable; identical native values from different sources or tenants must not silently merge their identities. A fixed prefix length is not a universal requirement.
- Copy, reference, export, or resume actions should use the value and namespace required by their approved contract. When a complete identifier is required, the rendered prefix or a local navigation-row identifier must not silently replace it.
- Evaluators should compare short and long values, shared prefixes, identical values across source boundaries, narrow layouts, and the actual value delivered by the action. Visual abbreviation, full-value accessibility, and action identity should remain coherent; [In-Place Utility Action Continuity](interaction-evaluation.md#in-place-utility-action-continuity) owns feedback and interaction-state preservation.

#### Authority Region Separation

- A detail or inventory surface may combine externally observed facts, user-authored local memory, source evidence, organization state, execution history, and related context, but those authorities should not read as one interchangeable content block.
- Cached or last-known external facts must not visually imply a live read. Local notes or classifications must not look provider-owned, and evidence or execution status must not compete with the primary record as if it were current source content.
- A related or contextual item should state why it appears and where it came from; global proximity or recency alone should not look like an explained relationship.
- Evaluators should inspect fully populated, partially available, stale, failed, and secondary-panel error states together. Headings, provenance, timestamps, relationship reasons, status copy, and explicit external-navigation or refresh actions should make each authority and its update path understandable without relying on color alone.

#### Imported Transcript Provenance And Conservative Normalization

- Imported transcript, history, audit, or activity surfaces should keep user-authored content, provider- or system-injected context, and tool or command output in their truthful roles. Generated scaffolding must not impersonate a user message merely because the source format stores both through one message-shaped envelope.
- Source retention and user-facing presentation are separate decisions. A valid record may remain visible when it is sparse, command-only, or not safely normalized, while generated context may remain retained as provenance without becoming a visible title, message, search term, or derived reference.
- Normalize only source envelopes with a stable, recognized contract. Preserve the raw source, and render an unknown or ambiguous envelope literally, escaped, or with a truthful source label instead of guessing its meaning, dropping the record, or reattributing its content.
- Evaluators should compare a visible prompt paired with generated context, a command-only record, an unknown envelope, and a source-version change. Confirm both that retained evidence remains inspectable at its owning layer and that the presentation projection preserves authored content and role boundaries.
- Preserve authored input at the source's actual message boundaries: one turn or batch may contain an initial request, follow-up answers, and additional input. Deduplicate repeated source representations through the recognized identity or duplication contract; equal wording alone must not erase distinct authored messages. Keep question/answer association and source order intact.
- Evaluators should also inspect the first and last authored inputs, multiple inputs within one turn, split text blocks mixed with generated siblings, genuine retransmissions, and repeated wording across distinct records or turns. Confirm that removing a generated block cannot discard neighboring authored input, and retaining authored input cannot expose generated siblings.

#### Conversation Role And Completion Legibility

- Where a conversation or history distinguishes authored input, intermediate assistance, and completed responses, make those roles understandable without changing the body or source order. Use the approved combination of speaker identity, spacing, boundaries, tone, and accessible semantics; extra status labels or one particular border treatment are not universal requirements.
- A response-completion treatment should follow each source's declared terminal or phase contract. Missing, unknown, interrupted, or contradictory evidence should retain its truthful uncertainty rather than acquiring completion from message position or wording alone. A completed response does not establish successful execution of the user's task.
- Evaluators should compare intermediate, completed, and unmarked responses across supported source adapters, profiles, primary histories, and child histories. Shared presentation should retain source-specific evidence rather than require identical native fields. Check body contrast and structural cues when tint is reduced, and evaluate any necessary accessible completion meaning separately from the visible treatment.

#### Subject-Relative Relationship Evidence

- A relationship label should describe the observed evidence from the current record's perspective, not reuse an external resource title, transport name, parser label, or storage relation merely because that value is available.
- Distinguish direct evidence such as mention, lookup, attachment, or explicit reference from ambient coincidence such as a shared folder, workspace, tenant, or recent activity. Weak proximity should be omitted when it adds volume without helping the current task.
- Failed attempts may remain useful evidence, but they should be labeled as failed rather than presented as a successful relationship or silently removed from a group whose purpose includes traceability.
- When direct evidence is numerous, keep an intentionally bounded initial slice per semantic group, preserve the true total, and provide reversible disclosure. One noisy group should not consume the visibility budget of another.

#### Source Identity Cue Propagation And Redundancy

- A stable source identity should produce the same compact cue across inventory rows, pinned or saved views, detail headers, and parent-owned child rows. Derived child presentation should follow the owning record's source instead of falling back to a provider-wide default.
- Compact lettermarks, icons, and color accents require an accessible text identity; color alone must not distinguish sources that otherwise share a parser or visual family.
- Do not repeat a full provider or source label in every card, heading, badge, and child row when one nearby cue already establishes identity. Evaluators should remove redundant visible copy only after confirming that direct entry, mixed-source lists, assistive output, and narrow layouts remain understandable.

#### Nested Collection Hierarchy And Ordering

- A region title, semantic group, subgroup or kind, and repeated item should not collapse into one undifferentiated typographic tone. Use role-appropriate combinations of size, weight, spacing, and boundary strength so hierarchy remains legible without relying on color alone.
- When one category applies to a contiguous run of items, prefer one owning group heading over repeating the same category label in every row. Group boundaries should read more strongly than item separation; repeated row rules should remain lighter or give way to spacing so they do not compete with the semantic grouping. Apply [Single Boundary Ownership](#single-boundary-ownership) where adjacent regions meet.
- Define ordering independently at each hierarchy level. A stable categorical order may support predictable scanning while source occurrence, chronology, priority, or task order may better preserve meaning within a group; one global sort rule should not be assumed to serve both.
- When the contract promises name or path ordering, compare the actual comparator with the meaning displayed to the user. Shortened paths, aliases, and cached labels must not silently substitute a different sorting key; test mixed old/new or partially refreshed records, missing-value fallbacks, and stable tie-breaking by the approved identity.
- Label, path, or formatting changes should preserve a separately configured manual, chronological, priority, or per-group order unless the approved change includes reordering. Verify order after refresh and across consumers that promise to share it, while keeping the selected record tied to its identity.
- Evaluators should compare single- and multi-group states, single- and multi-item groups, intentional empty orientation groups, retained overflow, and narrow layouts. Confirm that pagination or disclosure does not duplicate headings, split boundaries ambiguously, or reorder items against the approved per-level contract.
- Derive ordinary headings from meaningful eligible grouping values. Sentinel, reference-only, or unknown values should not create a ghost category outside their declared presentation role. Compare all-known, all-unknown, and mixed states so retained ungrouped items are not mistaken for an empty collection. Keep intentionally empty orientation groups only under their approved role; source-specific value recognition follows [Presentation Eligibility Is A Separate Contract](#presentation-eligibility-is-a-separate-contract), while ordering and layout remain governed by the per-level contract.

#### Choosing Records in List and Grid Views

- When list and grid present the same results for the same decision, switch between them both on results spanning collections and within an explicitly selected collection. Compare the outer content and pagination edges and ask what each secondary field tells the reader on representative records. A scope heading can carry a value shared by every result in that scope. Independently configured views or different reading tasks can justify different fields.

#### Matching Values And Actions To Records

- For a comparison or choice, start with a realistic question and two easily confused records where available. Establish the answer from the underlying content. Read across the rendered view and back to the subject. Which item owns each decisive value, unit, period, calculation basis, condition and action? Check whether a neighbor could appear to own it instead.
- If individual values can differ but happen to match each other or a group summary, try a case where they differ. Where possible, hold the summary constant and change which item has which value. Matching examples alone cannot show whether each display follows its own record.
- Compare visible grouping with programmatic relationships. A date can remain inside the correct card in the DOM while appearing to belong to the next card. Correct visual alignment can also mask an incorrect reading order or label association.
- Where direction matters, check who does what to whom. Try a second example with the same names and reversed roles, especially when icons replace labels or the layout changes order. Compare both the visible and programmatic meaning with the source in each case. If the sources disagree, record the conflict and leave the direction open until authoritative evidence resolves it.
- Vary relevant content lengths and optional fields. Recheck the association after wrapping, reflow, scrolling or disclosure, including the last reachable item.
- Comparable fields should remain easy to locate. Follow the same position and the same emphasis across items, checking each separately. Does the bold figure always mean seats available, or does one item switch to total capacity? Different tasks can justify different positions, emphasis or levels of detail.

#### Display Aggregation And Original Records

- When records are aggregated only to reduce display density, preserve their original members, identifiers, true count, and approved individual inspection and action paths. Visual proximity, including a shared day, must not imply a business relationship or ancestry that the source does not establish.
- Logical selection should remain attached to the original selected record when zoom or regrouping changes its display host or representative. Distinguish member selection from group selection, and compare visible state and action identity before and after aggregation or expansion. [Temporary Inspection And Committed Selection](interaction-evaluation.md#temporary-inspection-and-committed-selection) owns temporary versus committed interaction state.
- Define the reduction used for each group-level source, pin, and status cue and retain the true member count. A reduced cue should express that summary without implying that every member has the representative's value; original per-member state remains inspectable. Badge glyphs, muted tones, or an any-member-pinned rule are not universal requirements.
- Evaluators should compare homogeneous and mixed-source, pin, and status groups, individual inspection and actions, changing representatives, and aggregation or expansion while an original member is selected. Check membership and count against the originals rather than accepting the rendered representative as the entire record set.

#### Independent State-Axis Legibility

- Content coverage, freshness, availability, attention, classification, and work organization are independent when the product contract says they can change separately. Do not compress them into one vague tracked, active, or synchronized treatment.
- Labels, badges, filters, and metadata order should let users distinguish meaningful combinations such as current reference-only content, stale indexed content, archived but recoverable content, or locally classified content with no work grouping.
- Evaluators should exercise cross-axis combinations and repeated visible identifiers from different source or tenant boundaries. Source identity and text labels must keep records distinguishable without assuming that one key, color, or status owns the whole record.
- When borrowing a state cue from a reference application, establish what supplies the signal and which conditions it represents before adopting its meaning. Compare selection, visibility, process or command activity, and program-reported title or progress signals separately where they can vary independently; a similar glyph or one static menu observation does not establish equivalent semantics. Retain version, setting and observation limits instead of turning a local reference into a universal convention.
- For a cue that reduces several states, define precedence, unknown handling and group aggregation against the approved product contract, and compare both the visible cue and its accessible explanation. Missing command telemetry must not become confirmed idle, and a live process or animated title must not become a claim about agent-internal work. Tests built around an assumed legend do not validate that interpretation; reconcile it with the requested meaning first. Exact glyphs and the choice to combine or separate indicators remain product decisions.

### Boundary And Scope Discipline

#### Shell Boundary Preservation

- Visual inspiration from a source artifact must not override the current approved shell boundaries.
- When a feature is scoped to one surface, unchanged shell regions must remain visually intact unless the approved feature explicitly includes them.
- Local surface redesign must not quietly restyle the left, top, or bottom shell.

#### Requested Control Preservation

- A placement, size, or overlap correction preserves the requested control type and task flow unless the approved task explicitly changes the interaction. Replacing a dropdown with radio choices does not establish that the dropdown defect is fixed.
- Turn the reported relationship into an observable comparison: for a menu requested below its control, inspect the expanded top edge, width relationship, trigger visibility, clipping, and selected-item states at the supported viewport boundaries.
- A passing layout test for a substituted interaction is evidence for that implementation only. Correct the acceptance target and repeat rendered evaluation before reporting the requested fix complete.

#### Shell Handoff Visual Continuity

- When navigation changes the active surface while keeping a shared shell, evaluate outgoing, mid-handoff, incoming, and settled frames separately.
- Persistent shell regions such as topbars, sidebars, reserved action slots, and search areas should not visibly jump, resize, or disappear unless the feature intentionally stages that change.
- If a control is hidden on one surface, preserve or intentionally animate its layout footprint when removing it would make the shell feel reloaded instead of continuous.

#### Source-Use Discipline

- A source artifact may guide layout direction inside the approved surface.
- A source artifact must not justify importing new controls, data, or shell behavior that the approved feature did not include.
- Visual borrowing is valid only inside the approved boundary.
- A single golden screen may bootstrap later work only when it yields a stable design grammar.
- When later features require patterns the approved sources do not cover, record the gap as uncertainty and request additional source material instead of improvising.

#### Single Boundary Ownership

- When two stacked surfaces meet, only one of them should own the boundary line unless a double-divider effect is explicitly intended.
- Repeated items may keep internal separators, but the final item before a footer or next section should usually drop its divider if the following surface already provides the section boundary.
- Evaluators should check last-item states, pagination edges, and empty states rather than validating only repeated middle items.

### Typography, Alignment, And Accent Consistency

#### Font Source And Fallback Evidence

- When a feature changes a webfont or type stack, evaluators should confirm both the declared CSS stack and the actual loaded font assets.
- Self-hosted display fonts should include source and license evidence near the committed assets; missing evidence is a design-system risk, not only a repository hygiene issue.
- Fallback stacks should be intentionally short enough to maintain readability while still covering expected language scripts and failed webfont loading.
- For required language or symbol coverage, distinguish byte decoding, glyph availability and cell or advance width. Inspect the actual painted font and representative characters; a configured family, successful UTF-8 round trip or visible Latin text does not establish coverage. Do not infer an encoding defect from a missing-glyph box alone.
- When a measured surface depends on a webfont, compare first use without the corresponding OS font, all required faces becoming ready, and delayed or failed font loading before accepting fitted geometry. Follow the approved fallback or feature-local recovery contract; another user's installed font must not silently become an undeclared prerequisite.
- Font source/license/provenance and inclusion in the delivered asset package are separate from glyph and width checks. A bundled font's coverage does not establish every private-use symbol, emoji sequence or shaping behavior; scope those claims to observed characters and supported renderers.

#### Font Weight Token Semantics

- Font-weight tokens should be named for the weight they actually represent, such as regular, semibold, or extrabold.
- If a token named `medium` resolves to normal text weight or a token named `bold` resolves to semibold, evaluators should flag the naming drift because future UI tuning becomes harder to reason about.
- Compact navigation and label surfaces should be compared by role before applying one global weight; top navigation, sidebar labels, tag chips, counts, and metadata may need different thickness even at the same font size.

#### Topbar Parity Drift Check

- When matching or preserving an existing topbar, evaluators should compare typography and spacing tokens before comparing copy or menu structure.
- Visual drift often appears first in `font-size`, `line-height`, `letter-spacing`, and reserved icon spacing rather than in the text labels themselves.
- Hidden or conditional icons must not leave idle-state spacing that makes one navigation item look wider or visually misaligned than its peers.

#### Reference Geometry Uses Internal Insets

- When a control must match a reference, compare text-relative padding, content width, selected-surface bounds, and indicator position in addition to the outer width and height.
- Equal outer tracks can still fail parity when labels have different lengths or the reference sizes segments from their content.
- Distinguish the outer frame, painted glyph or shape, and interactive hit area. A transformed icon or inset SVG path can have different visible edges despite equal CSS boxes; measure the painted relationship named by the request as well as its container.
- Compact visible geometry must preserve the approved hit area, keyboard focus visibility, and accessible control identity. Do not shrink the hit area merely to make icon bounds match; inspect closed, expanded, hover, selected, and focus states at the applicable narrow and scroll boundaries.
- Evaluators should test short and long labels and measure the selected geometry rather than inferring parity from one shared minimum width.
- For controls with a disclosure indicator, including native selects, measure the selected-text reserve, indicator bounds, and indicator-to-edge inset as separate relationships. Verify that one indicator remains legible without duplication and that focus, disabled, invalid, compact, narrow, and touch states preserve the intended alignment.

#### Conditional Topbar Affordance Parity

- Topbar items that sometimes own dropdowns, icons, or active states should still read as the same navigation family across surfaces.
- If a surface suppresses a dropdown, the hover and focus styling should match plain navigation items and should not leak reserved icon spacing or disclosure affordance.
- Evaluators should compare both idle and hovered states on each surface, including route-entry hold states.

#### Small Text Role Legibility

- Small navigation, metadata labels, sidebar captions, and footer copy may share a font size only when their weight, letter spacing, and contrast still match their role.
- For [WCAG text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), compare the unrounded ratio for each actual foreground and background pair against the threshold for its size and weight. An inactive control's exception does not extend to separate instructions explaining how to enable it.
- A 12 px label can pass for compact metadata or navigation, but evaluators should check that it does not become too heavy, too faint, or visually dominant compared with adjacent body text.
- Size normalization should use durable component classes or tokens rather than one-off selector overrides that make future typography changes brittle.

#### Small Accent Token Consistency

- Small accent surfaces such as category labels, chips, and compact action buttons should stay inside the approved token family before introducing custom in-between hex values.
- When tone tuning is needed, prefer existing foreground and container tokens that already belong to the active palette over ad hoc near-matches.
- Evaluators should compare compact accents against nearby chips, labels, and control states to catch subtle tonal drift that makes the interface feel less system-driven.

### Card Metadata And Footer Structure

#### Card Footer Baseline Consistency

- When a grid supports comparison across a row or specifies shared footer positions, corresponding tag rows, collection labels and dates must align within each rendered row. Recheck which cards share a row after reflow, with mixed title and summary lengths.
- In a collection designed for independent reading with variable card heights, metadata can follow its own content. Check that each value still belongs clearly to its card. In either layout, verify that aligning footers preserves distinguishing text when spacing increases.
- If footer content belongs to a fixed metadata zone, that zone should be anchored to the card box rather than to the variable text block above it.

#### Metadata Layer Separation

- Evaluate width allocation when compact metadata combines short, fixed-form values with long, variable fields. Compare localized dates, short and long identifiers or paths, wide layouts, and the actual reading-container width with adjacent panes open or closed. Check unexplained empty bands and clipping rather than assuming equal-width slots establish balanced density; control-state changes should preserve neighboring geometry.
- Distinct metadata layers inside a compact card should not visually occupy the same horizontal band.
- Tag chips and collection or locator labels should read as separate rows or clearly separated zones, not as partially overlapping content.
- Evaluators should check long-content cases, multi-tag cases, and short-summary cases to confirm the metadata hierarchy still reads cleanly.

#### Footer Control Row Separation

- Footer control rows and footer credit or attribution rows should be evaluated as separate information layers when they serve different purposes.
- Pagination, page-size, page labels, or similar active controls should not be compressed into the same visual row as passive credit text if that reduces scan clarity.
- Evaluators should confirm that row separation remains readable across desktop and smaller breakpoints.

#### Width-Based Title Truncation Consistency

- In repeated card grids, title truncation should respond to real card width rather than to the longest content in the dataset.
- Where truncation is intended, short titles should keep their natural width and long titles should end in an ellipsis. Verify that readers can still distinguish similar records before choosing one.
- Evaluators should check mixed-length title sets to confirm the title row reads as one consistent horizontal band across the grid.

#### Overflow Metadata Reveal Shape

- Hover or focus disclosure for overflow metadata should preserve the compact default card while revealing hidden items in a readable expanded panel.
- The expanded panel should align to its trigger in a predictable direction and should not imply a different disclosure direction than the control actually uses.
- Hidden metadata chips shown in the disclosure should size to their own content unless a stronger system rule explicitly requires uniform widths.

### Stateful Navigation And Selection

#### Visible And Programmatic Selection Parity

- A visible active or selected treatment should have the matching programmatic current or selected state when the control represents navigation or selection; color or background treatment alone is not sufficient evidence.
- Before choosing, can someone identify each option and its availability? When that depends on recognizing a [specific color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html), look for an equivalent visible cue even at high contrast. Check the accessible names and states separately.
- Check the selection cue against the content it can actually appear on. A check mark visible on one option may disappear on another. Include any equivalent visible label in the judgment.
- Where focus can move independently, select one item and focus another, then reverse their roles. Can the reader tell what remains selected and where the next key will act? Check both states against their programmatic values. If selection follows focus by design, verify that transition and the selection left visible when focus leaves.
- The current item should remain visibly reachable after navigation. In hierarchical surfaces, required ancestors should expose the item rather than leaving an active descendant hidden inside a collapsed group.
- Compact and narrow states should preserve the consuming product's approved target geometry, contrast, and readable state labels without forcing desktop density rules into touch-oriented layouts.
- Evaluators should compare visible selection, accessibility semantics, focus treatment, ancestor disclosure, and narrow-screen reachability as one state contract.

### First-State And Viewport Checks

#### First-State Surface Separation

- When a feature introduces a landing-first or overlay-first entry state inside an existing shell, the first-state surface should read as the primary canvas until the handoff completes.
- Downstream browse or read surfaces may remain technically mounted, but they should not visually compete so strongly that the first state feels like a weak layer floating over the real screen.
- Evaluators should inspect initial load, mid-transition, and handoff moments separately rather than judging only the static landing composition.

#### Viewport-Range Hero Anchor Stability

- When a hero or first-state surface intentionally anchors primary copy to a specific vertical band, that anchor should remain perceptually stable across common laptop and desktop viewport ranges rather than drifting because of mixed `vh` and `vw` tuning.
- Headline scale should also stay proportionate across those same ranges; smaller laptop widths should not make the same title feel meaningfully larger or heavier than intended when the surrounding shell typography remains stable.
- Evaluators should compare at least one narrower laptop-sized viewport and one wider desktop viewport and confirm both the copy position and headline scale still match the intended composition.

### Evaluation Evidence

#### Rendered State And Viewport Evidence

- When a surface reads as raised in one theme and inset in another, compare the same content at the same size in both themes. Inspect the face, its upper and lower edges, and the shadow on the surrounding canvas at rest. Compare a single card with the full grid, where the fill repeats across every result. For an interactive card, also check that hover and keyboard or reduced-motion states preserve its hit area and readable content.
- Claims about geometry, overflow, contrast, selection visibility, focus, or responsive composition should use rendered evidence when those properties cannot be established from source inspection alone.
- Before classifying or correcting a rendered mismatch, confirm the exact route, region, and scroll owner named by the report. A visually similar peer is useful comparison evidence, but it is not a substitute for observing the affected surface.
- Broad screen-family work should sample the consuming product's supported viewport boundaries and representative long-content, empty, unavailable, error, and active-interaction states. Exact widths and required states belong to the consuming product's contract.
- Before using a sample to judge layout, check whether its values can occur together under the product's rules. Try a valid combination that changes the space required, such as a month needing another week. An artificial stress case can expose a weakness, but establish reachability before attributing it to ordinary use.
- For width-sensitive content, check likely wrapping and layout transitions between the usual checkpoints even when both endpoints pass. With the same content, inspect supported widths on either side of a failure. Record where it starts and, if it recovers, where it ends.
- Identify which region actually changes. Opening a neighboring pane can change the available space without resizing the window. Compare the same item across that transition and record the region’s usable width when it explains the result. A value moving to a disclosure can satisfy the contract if it is still identifiable and reachable when needed.
- Record the effective viewport rendered by the page rather than assuming that a requested window size was applied exactly. Browser minimum-window constraints, device-pixel ratio, zoom, or tool clamping can change the observed width; use viewport or device emulation when needed to reach a required minimum boundary.
- At the supported minimum width, include a classic vertical scrollbar where the supported environment reserves space for one, and inspect expanded disclosures as well as the initial state. Record viewport width, document client width and scroll width: a page can fit the requested viewport while still exceeding the usable width after the scrollbar consumes space. Confirm that root minimum widths do not widen the document and that any intentional local scrolling remains reachable; clipping overflow is not evidence of containment.
- For changed initialization or refresh, compare the phases required by the active contract, using the [initialization and recovery check sequence](interaction-evaluation.md#initialization-and-recovery-check-sequence) when that review asset is installed. Compare relevant early, pending, settled and recovery frames, their content and shell anchors using actual rendered evidence, and retain missing phase coverage explicitly.
- Use synthetic or explicitly approved content when captures, fixtures, or audit artifacts could otherwise expose private runtime data.
- Attribute rendered error copy to its actual author: an injected response, a backend message or a frontend wrapper. An authored failure fixture is evidence for that controlled rendering, not the product's natural error wording or failure conditions. Inspect the actual error path before treating test text as a copy requirement, and evaluate dismissal/retry separately.
- If the required rendered evidence cannot be collected, record the evidence gap explicitly and do not describe unobserved runtime behavior as a verified pass. The owning feature, active spec, or selected profile decides whether that gap blocks acceptance.

#### Shared Owner And Propagation Evidence

- A mismatch first observed in one record, route, or fixture may belong to a shared renderer, component, token, or layout primitive. Evaluators should identify that owning layer before describing the finding as instance-specific.
- When the owner is shared, evidence should include the reported exemplar plus representative peer content or consumer surfaces, including narrow and wide states when geometry is involved. A one-record patch is not sufficient evidence for a shared-owner defect.
- Record the propagation boundary explicitly: which consumers receive the correction, which remain intentionally outside it, and whether already mounted pages require reload or asset refresh before comparison.

#### Positive-State Suppression Evidence

- When a change removes, hides, or excludes previously eligible content, an empty fixture is not sufficient evidence that the presentation boundary works.
- Evaluators should exercise a positive producer or read-model state that would have rendered the content before the change and verify that the current consumer still suppresses it.
- When storage retention is intentional, evidence should confirm both sides of the boundary: the record remains inspectable at its owning layer and does not leak into the excluded presentation consumers.

## Classification Guidance

- Usually classify as `implementation bug` when the spec already requires stable containment or shell preservation.
- Usually classify as `spec gap` when the spec failed to define wrapping, truncation, breakpoint behavior, or shell-boundary expectations clearly enough.
- Classify as `planning gap` when the visual failure reveals that the approved feature boundary itself was wrong.
