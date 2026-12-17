# Interaction Evaluation

## Purpose

- Keep reusable interaction-quality evaluation rules for state changes, transitions, and browse or read continuity.
- Preserve durable checks for interaction stability without mixing them into project-governance docs.
- Support consistent evaluation across functional and UX review work.

## Ownership

- This document owns reusable interaction-evaluation checks and cautions.
- In a consuming repo, use `docs/agents/roles/functional-evaluator.md` for the functional evaluation role contract.
- In a consuming repo, use `docs/agents/roles/ux-heuristic-evaluator.md` for the UX heuristic evaluation role contract.
- In a consuming repo, use `docs/policies/harness/execution-loop-governance.md` for fail routing and loop handling.

## Use

- Apply these rules when evaluating visible state changes, navigation continuity, browse and read flows, or generated analysis that users interpret and act on. Select checks relevant to the approved feature; report a missing product capability through the existing scope-review route.
- Add new entries when the same class of interaction failure proves reusable beyond one feature.
- Promote an entry elsewhere only when it becomes broader product law rather than an evaluation asset.

## Category Index

- [Transition Stability And Continuity](#transition-stability-and-continuity)
- [Binding, Scope, And Responsive State Ownership](#binding-scope-and-responsive-state-ownership)
  - [Action And Status Scope Parity](#action-and-status-scope-parity)
  - [Information Needed To Choose](#information-needed-to-choose)
- [Execution Confirmation And Action Ownership](#execution-confirmation-and-action-ownership)
  - [Pending Outcomes After Submission](#pending-outcomes-after-submission)
  - [Input Errors And Corrections](#input-errors-and-corrections)
- [Analysis And Recommendation Flows](#analysis-and-recommendation-flows)
- [Menus, Disclosures, And Affordances](#menus-disclosures-and-affordances)
- [Repeated Controls And State Anchoring](#repeated-controls-and-state-anchoring)
  - [Actions That Share An Initial Input](#actions-that-share-an-initial-input)
- [Reading Surface Link Integrity](#reading-surface-link-integrity)
- [First-State Isolation And Handoff](#first-state-isolation-and-handoff)
- [Classification Guidance](#classification-guidance)

## Reusable Evaluation Notes

### Transition Stability And Continuity

#### Interaction Stability

- Click-driven view changes should swap to the next state only when the destination content is ready enough to avoid visible flicker, flash, or placeholder-only intermediate states.
- Do not expose internal source paths, loading scaffolds, or temporary copy during normal screen transitions if the user can avoid seeing them.
- Prefer atomic content swaps, cached data reuse, and background prefetching over clearing the current screen first and then rebuilding it.
- Verify important browse and read flows by clicking through them in a browser and checking for brief visual flashes, unstable sticky regions, or loading-state leaks.
- When destination warming is part of the change, compare a cold first visit, a click before warming finishes, and a warm revisit under representative delayed or failed asset loading. Prefetch hints or successful downloads alone do not establish that the destination is rendered and interactive; warming must not become a prerequisite for navigation.

#### Navigation Continuity

- A user should not lose orientation during normal browse or read transitions.
- Local view changes should preserve the surrounding shell and navigation anchors unless the approved feature explicitly changes them.
- Returning from a detail surface or changing a browse mode should not feel like a reset unless the feature explicitly requires one.

#### State Exposure Discipline

- Intermediate system states should stay as invisible as reasonably possible during normal interaction.
- Temporary copy, debug-facing labels, or source-oriented state descriptions should not leak into the user-visible surface.
- If loading or recovery states are required, they should appear intentional and bounded rather than as raw implementation leakage.

#### Initialization And Recovery Check Sequence

For an affected surface whose presentation or action readiness changes through
asynchronous initialization or refresh, apply the existing state, continuity and
evidence rules through the following checks. Select the phases relevant to the
approved change; a settled screenshot alone does not cover earlier phases.

- Begin observation before the initialization or interaction under review.
  Compare applicable initial, pending, ready, failed and recovered states on a
  first visit and revisit. Keep normal-speed observations distinct from injected
  delay or failure, and identify the surface and state owner being compared.
- For a delayed loading indicator, confirm that the slow-path probe actually starts the request. Observe whether quick entries remain quiet, the indicator is perceptible during a genuine wait, and it clears when the surface is usable. Exercise reduced motion during the wait so that suppressing animation still leaves meaningful feedback.
- Keep confirmed empty, unreadable or unavailable data, and not-yet-known action
  readiness distinct. Exercise relevant category or scope changes, retry and
  refresh: a navigation or transient message clear must not silently erase an
  unresolved read failure. Gate each action by its actual confirmed prerequisites;
  one unknown dependency does not automatically disable unrelated actions.
- When more results load on scroll, compare an overflowing list with one that fits, including after a batch is added. Use a known later item to check that supported inputs can still reach it, automatically or through an explicit control. Distinguish a request that never starts, a failed request and the actual end of the results.
- When initialization assets and data requests can fail independently, test both
  boundaries. If an initial gate isolates the background, verify that an approved
  active surface or recovery path remains usable when the controller cannot
  initialize, while preserving isolation and relevant URL scope. This is not a
  requirement for whole-application no-script support or a universal timeout.
- When a completion notice is hidden, verify that required rerun or recovery actions remain reachable outside any hidden ancestor. Check actual rendered visibility, including CSS that can override hidden attributes, and exercise the action after preparation completes. A healthy aggregate status must not swallow a query failure or erase existing results during a polling failure.
- Compare initial rendering and subsequent updates that represent the same
  lifecycle state. A missing artifact or empty output must not imply an earlier
  lifecycle state or silently replace confirmed content contrary to the approved
  preservation rule. Check the relevant polling, category or retry consumer as
  well as the first rendered page.
- When layout-dependent behavior can initialize before styles, fonts or asynchronous content settle, exercise the affected delayed or failed readiness path. Check usable current measurements, the final anchor relationship and readable bounds after layout settles, and absence of exposed measurement positions. Visibility or an error-free console alone does not establish correct geometry; compare the property actually claimed.
- A claim of stability across phases needs actual observations from the phases
  being compared. Empty evidence, one instant, or repeated observations from only
  one phase cannot establish that transition. Validate the sampling/oracle path;
  collect the missing evidence or mark it unverified under the coverage rules.
  Keep captured sample counts, phase coverage and actual rendered observations
  distinct from independent scenario counts or compositor-paint measurements.
- For transient state observed through polling or another sampled path, establish the producer duration, observation cadence and relevant delivery delay before interpreting an absent signal. Use a controlled witness that spans the required observation window or coordinate an observed transition, while assessing the product's freshness contract separately. A longer assertion timeout cannot recover a pulse that already fell between samples; do not silently change production timing or infer continuous visibility from the longer witness.

Fixture values, viewport boundaries, skeleton use, motion and persistence rules
remain with the consuming product. Do not turn this sequence into an exhaustive
screen/state cross-product or infer guidance effectiveness from a passing run.

#### Staged Handoff Timing

- Outgoing surface exit, incoming surface entry, and persistent-shell state changes should be timed as separate parts of one handoff.
- Destination disclosures, dropdowns, or contextual panels should not appear before the destination shell or content is ready enough to own them.
- Evaluators should sample early, middle, and late transition frames and verify computed durations or animation names when timing is part of the fix.

#### Exploratory View And Route Feedback Continuity

- When users can pan, zoom, or otherwise explore independently of selection, distinguish the current rendered view from the logically selected origin. A destination change should continue from the current view unless an explicit reset or origin return is part of the approved interaction.
- View movement and route feedback may serve different purposes: the view establishes a comfortable destination context while a trace explains the connection between items. Evaluate their relationship independently rather than requiring the view to follow every route bend.
- When route choice materially affects the interaction, confirm that the approved feature defines what is minimized or prioritized, such as distance, hops, time, or a semantic ordering. If it does not, report a spec gap rather than selecting a criterion; do not assume that one shortest-path interpretation fits every product.
- Evaluators should select from a manually moved or zoomed view, start closer to the destination than to the selected origin, and compare short, long, and multi-turn routes. Check for rewind, unnecessary zoom excursions, abrupt direction changes, and a destination that remains meaningfully visible near a boundary.

#### Continuous Route Motion And Completion

- When a moving trace represents one journey across several segments, its progression should read as one continuous movement. Segment boundaries should not restart timing or leave unexplained persistent highlights; intentional selection or completed-route states remain separate from transient travel feedback.
- Evaluate perceived speed through traveled distance, easing, current scale, and visible trace or tail length together. Increasing a nominal duration does not by itself establish a slower or smoother experience.
- Define completion for both the destination view and any remaining feedback. If a tail follows the leading trace, allow its approved arrival or fade to finish even when the view settles earlier; do not remove it merely because a separate camera timer ended.
- Evaluators should observe start, segment crossings, arrival, and feedback completion on short, long, and multi-turn routes. Computed styles, timer values, DOM presence, and an error-free console establish implementation facts, not the visible continuity or naturalness of motion.

#### Superseded Motion And Cleanup Ownership

- A new selection, manual navigation, reset, or route exit should cancel or replace superseded motion according to the approved interaction. Cleanup callbacks, timers, and animation completions from an earlier journey must not clear the current journey's view or feedback.
- Motion-reduction behavior should preserve destination selection and usable context while applying the product's approved reduced or immediate transition. Do not require decorative travel to complete before users can act.
- Evaluators should interrupt both active movement and trailing feedback with rapid consecutive selection, drag or zoom, reset, and exit where supported. Check the latest destination and its current feedback after the earlier journey would have completed, and compare the reduced-motion path when offered.

#### Deferred Interaction Reconciliation

- When hover, focus, or disclosure behavior is intentionally deferred during a transition, evaluators should test interactions that happen during the deferred window, not only before and after it.
- A deferred interaction gate should re-read current hover or focus ownership when it opens; otherwise the UI can end in a highlighted-but-not-interactive state.
- Evaluators should verify both paths: pointer leaves during the transition and the state clears, and pointer returns during the transition and the intended interaction becomes available after the destination can own it.

### Binding, Scope, And Responsive State Ownership

#### Interaction Binding Preservation

- UI updates must not silently destroy active interaction bindings on controls that should continue working after a rerender.
- If a surface rebuild replaces buttons, links, or controls with new nodes or components, the system must preserve or rebind the intended interactions as part of the same change.
- Re-rendering markup without restoring event behavior is a blocking defect, not an acceptable implementation detail.
- Pagination, mode toggles, navigation controls, and repeated actions should be explicitly rechecked after any interactive-surface replacement strategy.

#### Active Runtime And Mixed-Version Evidence

- A fresh isolated process does not by itself prove that an already running application survives an update when server code, templates, schemas, generated assets, or browser caches can refresh independently.
- Evaluators should check the active runtime before and after the intended restart or migration boundary, or record that mixed-version compatibility is unsupported and requires a bounded restart.
- If independently refreshed layers can temporarily disagree on required fields, markup, or state, that transition should fail safely instead of turning an otherwise valid route into an unhandled error.

#### Client Asset Freshness And Executable Fallback

- When a visible action depends on client code, evaluators should confirm that the rendered page loads the matching asset version and that the control is actually bound after navigation, rerendering, restart, and a warm-cache revisit.
- Endpoint success alone is insufficient evidence for a click-driven action because stale assets can leave new markup visible but inert.
- When progressive enhancement is part of the approved contract, the underlying form or link should remain a safe executable path and preserve the relevant user scope.

#### Native Host And End-To-End Action Evidence

- For packaged or embedded clients, startup evidence should reach the first meaningful rendered page and its required routes. A running process, open window, or successful health endpoint does not establish a usable or authenticated UI. Include fresh and retained launch state when the changed startup contract depends on it.
- For a native chooser or other operating-system action, exercise the rendered control through the actual supported host, the native interaction, and the resulting application state. A mocked bridge, admitted API request, or visible helper panel establishes only that checked segment. Verify a valid selection, cancellation, and relevant failure paths; cancellation must preserve the prior draft when the contract promises it.
- Keep diagnostic changes to asset delivery, readiness timing, focus, activation and input routing explicit. A fixture that changes those conditions can miss a delivered-host defect; compare the relevant original delivery path before treating its pass as equivalent. Match the layers actually claimed: executable-code parity after re-signing is different from whole-file byte identity.
- Identify the source revision, served or bundled assets, backend, and native host actually exercised, including unchanged or reused layers. A browser check, isolated embedded-view probe, and running packaged app are distinct targets; apply [Active Runtime And Mixed-Version Evidence](#active-runtime-and-mixed-version-evidence) when those layers can refresh independently.
- State the input mechanism with the observation: script-dispatched events, browser automation, operating-system events injected into an isolated view, or physical input in the target app. An event reported as trusted does not by itself establish physical input or execution in the target host.
- When observing a native reference, distinguish the reference application's behavior from delivery of the product being changed. Record the permission scope and helper actually exercised; screen capture, application automation and Accessibility access do not establish one another. A semantic accessibility press does not prove a coordinate-dependent pointer result. Keep observation within the approved action and protect pre-existing drafts; report later recovery without erasing earlier failures.
- For automated native input, identify and guard the intended window, focus, input source and target readiness before delivery. Stop or classify lost activation, concurrent-driver interference and unmet readiness as probe failures; do not send the remaining sequence to an unintended window. Restore temporary global input/focus changes when safe and record restoration. An isolated OS-input-method pass remains distinct from physical input or execution in a packaged target.
- Check the hosts and input paths required by the affected product contract. Mark missing host or end-to-end evidence as unverified rather than promoting a partial probe to full acceptance; the owning acceptance contract decides whether the gap blocks delivery.

#### Scope Transition State Contract

- For a scope link with shareable filters or view settings, exercise ordinary activation, return navigation and focus. Inspect the rendered href and follow it in a fresh tab. If saved preferences could supply a value the URL omits, also use a context with absent or different defaults. Compare the fields the action should carry or clear on each path.
- When a scope change redefines the result set, define preservation or reset per state owner instead of treating the whole page as one state. Query, filter, selection, disclosure, pane geometry, outer page scroll, and nested result or tree scroll may need different outcomes.
- When filters can combine, establish how they combine and when edits take effect. Try items matching each condition alone, both and neither. Compare the current choices, any summary of applied filters and the actual matching items before and after applying or cancelling, or after each change for live results.
- When the task requires removing a single filter, start with matching and nonmatching items. Apply the filter, then find and use a way to clear it. Check the visible and accessible action names, which items return under the remaining criteria, and what each count represents. Switching to the opposite subset does not restore the full set.
- When an empty result suggests a remedy, compare a filter hiding matches with an empty collection and a failed lookup where applicable. Follow the suggestion. Can it produce the promised result within the remaining scope? Distinguish a retry or an explicit offer to look elsewhere from a promise to find matches here.
- If global filtering and scoped search would conflict, the interaction should clear one state before entering the other instead of leaving both implicitly active.
- A destination scope should normally start its own result-local, tree-local, or preview-local state at an intentional anchor. Carrying hidden local scroll depth, disclosure, selection, or layout state from an unrelated scope is usually a continuity failure.
- Preserving the outer document position can still be intentional when it keeps the scope control or current task anchor stable; it is not automatically equivalent to inheriting the destination's local result state. Full-page versus partial navigation is an implementation detail and does not decide this contract by itself.
- Evaluators should exercise the transition after scrolling, across multiple scope choices, with shorter and longer destinations, and through back, forward, refresh, and direct entry as applicable. Verify each scroll container and state owner separately.

#### Preference Scope And Lifetime

- When a product promises to remember a preference, distinguish persistent user intent from navigation state whose lifetime is transient under the approved contract, such as hover or a temporary disclosure. Define what is remembered, its scope and lifetime, and the storage boundary rather than inferring persistence from the current screen.
- If a choice can apply once or become a default, try both over an existing value. Try switching back to one-time use before confirming. Check what this action uses, then what the next action offers and actually uses. Do this before a reset can hide an unintended save.
- To test the scope of a default, keep the user fixed, vary one part of the target at a time and return to the original. A note for one recipient might apply at every address or only at the specified one.
- Evaluate the promise across applicable refresh, new-tab, browser reopen, application or service restart, site-data removal, and cross-client cases. A preference scoped to one browser need not follow another client; an account-wide promise needs evidence at that boundary.
- Keep an absent preference distinct from an explicitly empty or cleared choice when they have different meanings. Defaults, migration, and precedence between saved values, current input, and legacy state should follow the approved contract without silently restoring a choice the user removed.
- Confirmation should distinguish pending, saved, and failed persistence. A queued request is still pending until the owning storage boundary confirms success; failure should preserve correctable intent and offer the approved retry, rollback, or reset path.
- For autosaved preferences, exercise rapid successive edits, delayed or out-of-order responses, concurrent changes, and closing or reopening while a write is pending. The latest accepted intent and confirmed storage must agree under the product's conflict and close behavior; stale responses must not overwrite newer choices or unrelated settings.
- A failed or lost response may leave persistence unknown rather than prove that storage rejected the change. Reconcile with the owning storage boundary before claiming saved or rolled back. If confirmation or readback also fails, preserve that uncertainty and the approved recovery path instead of presenting an unconfirmed value as durable.
- These checks follow the approved save model. They do not require autosave or remove an explicit-save form's separate draft, Save, and Cancel boundaries.
- Evaluators should observe the remembered value after the claimed lifecycle boundary and compare absent, explicit-empty, migrated, pending, failed, and recovered states. A fresh browser context establishes client isolation; it does not establish an actual browser-process restart or an application or service restart. Storage may be local or shared according to the product contract; these checks do not require a server database.

#### Equivalent Scope Consistency

- A problem reported for one tab, root, category, collection, or similar scope option should be traced to the shared control and state owner before it is treated as data-specific.
- When the behavior is shared, evaluators should sample multiple equivalent options and include selected, unselected, empty, or unavailable states that materially change disclosure or orientation.
- A fix should not hard-code the reported example when the approved behavior belongs to the whole scope family; evidence should state the family-wide rule and the representative cases used to verify it.

#### In-Place Analytical Switch Continuity

- Not every query-backed control changes the user's task scope. Switching metric units, aggregation, or composition inside the same analytical surface should usually preserve the surrounding document position and stable control anchors.
- Evaluators should distinguish a new result destination that has a meaningful beginning from an in-place re-expression of the same selected data. The former may reset to an intentional anchor; the latter should not make the page jump merely because the URL or server-rendered region changed.
- Test analytical switches after scrolling, with back and forward navigation, and across partial or full rendering paths. Verify page scroll, local scrollers, focus, selected state, and sticky regions rather than checking only the final values.

#### Action And Status Scope Parity

- A scoped action and the status or source summary placed beside it should describe the same operating boundary, or make their difference explicit.
- Adjacent counts, labels, or source entries should not imply that an action will affect data that it intentionally excludes.
- When a group and its members can both be selected, try selecting the members individually and clearing one after selecting the group. Check the visible and accessible summary, what the next group action does, and which members the result includes. A command to select all need not indicate current state.
- When an action can affect different sets, try two with the same count but different members. Verify what was included and excluded. For a share or export, inspect an authorized test result outside the originating view. Check that it carries the context needed to interpret it and respects the intended audience.
- When testing a revised choice, reach the same decision directly and by correcting an earlier choice at the last point the change should count. Where possible, keep the total steady. Compare the last confirmation, the feedback and the authorized result for both the chosen and displaced items. A permitted reorder can leave the right set intact. If the effect is unavailable, leave it unverified.
- When another device or application must read a code, use a safe test item at the intended display size. Change the selection and compare the label, what the reader decodes and what the receiving application opens. Verify any same-device path separately.
- Implementation annotations such as storage paths or internal identifiers should stay off ordinary product surfaces unless they are required for the approved user task.

#### Navigation Context Restoration

- Direct entry into a detail route should restore enough surrounding navigation context for the user to understand where the item belongs.
- If the same detail item reached from a list expands or highlights a category, collection, or parent group, a direct URL entry should produce the same orientation state.
- Evaluators should compare list-driven entry and direct-link entry for active navigation state, expanded groups, and visible parent labels.
- Before treating two ways back as interchangeable, try a supported route where the last page visited differs from the preceding task step. If edits are possible, change a value first. Check where each control leads, which edits it keeps or discards, and what the next action uses.
- When returning should restore a choice, start with a nondefault item. If the list can reorder, try a case where the prior item, the item now in its old position and the new default all differ. Check the restored selection, the intended focus destination and what the next action actually opens or changes.
- When restoration depends on asynchronous rendering, check pending and settled content, background suspension and resumed callbacks where supported. An early page lifecycle event or an intact stored snapshot does not establish restored scroll, selection or view state; verify the result after relevant late callbacks, and ensure superseded work cannot overwrite the current entry.
- If application-owned history is bounded separately from host history, exercise replacement, reload, branch creation and retained or unknown-entry boundaries. Available traversal must agree with the approved reachable history, without re-admitting an evicted entry merely because the host still retains it. The capacity and boundary recovery remain product decisions.
- Distinguish entry-owned restoration from current window or user preferences. A back/forward cache restore must follow each owner's approved lifetime rather than silently restoring an obsolete preference with the document.

#### Hierarchical Browse-To-Preview Continuity

- When selecting an item changes only a preview or detail region, stable navigation regions such as source rails, trees, and grouped lists should preserve their user-facing state unless the approved interaction intentionally resets their scope.
- Whether those regions remain mounted or are rebuilt, preview changes should preserve or deliberately restore user-owned disclosure, navigation scroll, focus, interaction bindings, and current-item visibility inside any required expanded ancestors.
- URL and history state, preview identity, visible selection, programmatic current or selected state, and bounded feedback should advance as one coherent update rather than settling independently.
- Back and forward navigation should restore the same orientation contract as click-driven entry, including the active item, necessary ancestors, and an intentional focus destination.
- Rapid consecutive selections should cancel or ignore superseded work so stale responses cannot overwrite the latest choice. Normal destination links should remain available as a no-script or failed-enhancement fallback when the product supports progressive enhancement.
- Evaluators should test deep selection, repeated sibling selection, preserved scroll and disclosure, back and forward restoration, rapid input, and failed-update fallback instead of validating only the final preview content.

#### Contextual Selection Focus And Scroll

- When a nested selection reveals or replaces a meaningful content region, focus and scroll should move to the most specific newly selected destination that establishes context, not to a generic page heading or shared ancestor.
- The destination should remain visible below sticky shell regions and use the nearest reachable document position when the exact offset cannot be attained near a scroll boundary.
- Click-driven selection, back or forward restoration, and initial direct entry should have explicit, separately tested focus and scroll behavior rather than sharing one unconditional jump routine.
- Repeated keyboard navigation must retain its intended control owner after relevant animation-frame or delayed focus callbacks. Compare two successive navigation keys with pointer activation; a pointer-appropriate editor or canvas focus must not silently consume the next key intended for a tablist or selector.

#### Information Needed To Choose

- Start with the user's goal and what they know on entry. If the judgment depends on an assumed goal, say what supports it beyond an audience label. Where the same person can have another supported goal, check whether that changes the judgment from the same starting state.
- For a consequential choice, try a plausible alternative that differs in one decisive fact. Check whether the user can discover that fact and predict the target and consequence while they can still change their mind. Information revealed only after commitment can come too late.
- For choices defined by ranges, test each cutoff and its nearest supported values on both sides. Compare the options implied by the labels, allowed by the rules and applied in practice. A gap or overlap can be intentional, and even a single match can be wrong.
- For optional offers, find and follow the supported paths to accept, decline or decide later. What cues distinguish a quieter action from an explanation or an unavailable control? The actions can differ in emphasis. Check what each does now and what persists on return. Flag a label that assigns the user a motive or implies a loss the action does not cause. Keep accurate warnings about real consequences.
- Follow the supported path to inspect a detail and resume. A clear inline distinction or a separate lookup can both work. When comparing alternatives, switch between them and identify which facts the user must remember or reopen. A summary can preserve a decisive difference even when only one panel stays open.
- Check that the relevant draft, selection, place and focus survive the return as required. Compare the available guidance and next action before and after input so an initial prompt does not obscure the current task.
- In an authorized test, compare the intended choice with what the action actually affected and what the feedback reports. If availability can change during review, include a choice that becomes unavailable before submission. Check the scope of any offered cancellation or undo.
- For an ongoing commitment, return after it starts and look for the way to end it. Can the user distinguish leaving this session or skipping one occurrence from stopping future ones? In an authorized test, check what remains available now and what happens when the change takes effect. If a temporary pause could look like a permanent stop, check again when the pause would end.
- When earlier changes affect what the user can do next, reach the same visible result directly and through those changes. Try the next action on both paths. Compare the options, any costs or limits, and which items actually change or remain in effect against the approved rules.
- When time changes the options, check that each time shown tells the user what will become available, expire or happen automatically. If those events can occur at different times, separate them in a test. Compare waiting with acting on either side of each relevant change.
- State what the evidence can establish. A script supplied with the right identifier tests execution but can skip the decision entirely. A mockup, preview or final message alone cannot establish the resulting effect. Keep predicted confusion separate from observed user behavior.

#### Temporary Inspection And Committed Selection

- When the approved surface supports both temporary inspection and committed selection, define their identities, action destinations, visible selection, and restoration separately. Inspection must not silently overwrite the committed item or unexpectedly move the camera or reflow the reading surface, including at narrow widths.
- Evaluators should commit item A, inspect item B through hover or the approved equivalent, then leave B. Check which identity remains held, what each available action would target, how selection is shown, and which reading state returns. An inspection action must not operate on a different item merely because the committed selection is unchanged.
- Dismissal followed by a rerender or relayout under a stationary pointer must not immediately reopen inspection solely because an item moved beneath that pointer. Reactivation and release should follow the approved exit, reentry, focus, or explicit-activation contract.
- Exercise the supported mouse, keyboard, and touch activation, release, dismissal, and restoration paths, including repeated or superseded inspection. The approved number of panels and eager or lazy data loading remain product choices; evaluate pending, failed, and stale-response behavior under the existing readiness contract rather than requiring a second card or forbidding deferred fetching.

#### Breakpoint Control-State Compatibility

- If a responsive breakpoint hides or removes a mode switch, toggle, or similar state-changing control, the interface must also normalize into a state that remains supported without that control.
- A hidden control must not leave the user stranded in a now-invisible or no-longer-supported mode merely because URL state, previous viewport state, or persisted runtime state still points there.
- Evaluators should resize into and out of the affected breakpoint and also test direct-link entry with stateful query parameters to confirm that the visible controls and active runtime mode still match.

#### Component Interaction Ownership Boundary

- Component-level interaction code should own local affordances, visible state, and emitted intents; route delays, shell classes, global storage, and cross-surface animation timing should belong to an explicit shell or navigation coordinator.
- If a component accumulates route-specific timers, body classes, storage markers, and unrelated surface checks, evaluators should flag the ownership drift even when the visible behavior currently passes.
- A component may expose a small controller or event surface for orchestration, but evaluators should confirm that the component can still be understood as the owner of its own interaction contract rather than the owner of the page transition.

#### Deferred Input And Restored View Ownership

- When input authority, connection or view lifetime can change, exercise pending composition, deferred callbacks and queued input through loss and reacquisition. Cancelled work must not regain authority merely because a new lease or connection becomes writable. Verify that fresh input still commits once afterward; cancellation alone does not establish recovery.
- Compare accepted and rejected paste or confirmation paths through keyboard and menu entry. A rejected action must retain or cancel the pending draft according to its contract; an earlier shortcut handler must not commit it before that decision. Preserve platform-specific literal-input and control-chord behavior.
- Distinguish per-packet admission from completion of the larger user action. After a rejected fragment, verify whether later fragments can still execute, what accepted prefix may already have reached the program, and whether unsent work is discarded or retried under the approved rule. Keep partial-input feedback through unrelated output or reconnect until its defined recovery or dismissal.
- Restored logical content must not blindly replace receiver-local focus, cursor initialization, input authority or current presentation preferences. Exercise a fresh and reused renderer after resize/reconnect, including a focused cursor and non-origin input-method anchor; cell equality alone does not establish the browser's final geometry.
- Cancellation should not repeatedly blur an idle read-only observer. Check observation/copy focus through later output as well as the writable input path. Propagate an actionable failure to its affected background-management consumers without implying that a healthy peer or service-wide state resolves it.

#### Shell And Local Keyboard Ownership

- Exercise shared commands from affected local controls that also consume the same keys. Recognized shell commands should reach their approved owner while ordinary local input remains local; compare modifier combinations, editable controls and composition rather than inferring behavior from a handler in isolation.
- Dismissal and global shortcuts must preserve active text composition under the supported input contract. Scripted composition events check event routing, while actual operating-system IME behavior remains a separate observation.
- Test commands while each affected native or custom modal or inert region owns interaction. A guard for one dialog implementation does not establish isolation for another; shell navigation and focus changes must respect the actual active owner.
- When a panel overlaps other controls, check which should remain usable. Tab in both directions to the last affected control and inspect what is visible as focus arrives, before scrolling. For a persistent panel the user opened, check whether they can reveal a covered control without advancing focus. Test pointer and keyboard actions separately, including any that should be blocked.
- For nested scrolling, reach each end of the inner region, scroll once more and reverse direction. Check which region moves and which item remains in view on return. Test deliberate scrolling outside the panel separately. A reader may need to continue into the surrounding text while a filter should preserve the place in the results.

### Execution Confirmation And Action Ownership

#### Preflight And Execution Separation

- A preview or preflight for a remote, costly, destructive, or multi-target action should establish the exact known scope, selected targets, expected operation count or limit, and user-visible consequence without performing the action it is meant to confirm.
- Readiness failures such as a missing connection, capability, executor, permission, or runtime dependency should gate execution rather than erase the preview. Preserve the user's inputs and target selection, explain the recovery path, and keep safe local navigation or organization work available.
- Defaults should be inspectable and overridable before submission. Page load, ordinary browse, search, setup, or preview must not silently become execution merely because the required dependency is available.
- When an action requires a separate confirmation, distinguish visual emphasis, initial focus and the default action. In a safe test, check whether holding the opening key or pressing Enter in a field can bypass that decision. Verify that dismissal leaves the target unchanged and deliberate confirmation acts once on the intended target.
- Evaluators should test preview with execution ready and unavailable, positive target data, zero targets, limit boundaries, partial failure, selected-only retry, and no-script fallback where progressive enhancement is part of the contract.

#### Pending Outcomes After Submission

- When the screen changes after submission while the outcome is still pending, distinguish immediate feedback from the confirmed effect. A lost reply can leave the outcome unknown. Check the supported way to verify or safely retry the action, including whether a repeated request can duplicate an effect.
- Where independent changes can overlap, let a later change succeed before an earlier one is rejected. Check the affected items, counts and available actions against the confirmed results. Restoring the whole earlier view can erase a later success or bring back a removed item.

#### Multi-Target Action Outcome Legibility

- When one action operates across independent sources, accounts, targets, or partitions, preserve a distinct outcome for each target and an honest aggregate result. An overall success message must not hide a skipped or failed target, and one failure must not visually erase completed peers.
- Distinguish `not attempted`, `unavailable or invalid configuration`, `completed with zero results`, and `completed with removals` when those states have different consequences. If prior indexed or saved data is retained after a readiness failure, say so at the point of feedback so the user does not infer silent deletion.
- Retry, reload, and recovery guidance should stay scoped to the failed target or clearly state when the only available action repeats the whole batch. Preserve the user's current filter, source selection, and readable successful results while recovery is pending.
- Evaluators should exercise all-success, partial-success, all-failed, missing or invalid target, valid empty target, and successful reconciliation states when they belong to the approved contract. Confirm both the visible summary and the per-target consequence.

#### Input Errors And Corrections

- Check whether the task requires a fresh answer or permits a default or saved value. Compare submitting without touching the field with deliberately choosing the same value. If leaving it unanswered is valid, try returning to that state without losing unrelated edits.
- When a field restricts or changes input, try the same value through relevant supported paths such as typing, inserting a whole value and restoring a draft. Check what remains during editing and when validation runs. A blocked keystroke alone cannot establish that an error state is unreachable.
- Distinguish formatting that preserves meaning from silently substituting a different value. For a detected input error, identify the field and describe the problem in text, including any automatic correction. Correct the entry and compare the displayed result with the value actually applied.
- When a value can remain set while editing is disabled, check that its value and editability are both clear and match actual behavior. Change only a neighboring field, save and reopen. Verify what the product should retain or clear. A value omitted from the submission does not by itself establish either outcome.

#### Effective Execution Input Confirmation

- When a product offers pre-execution confirmation for a command, job, or mutation, show the effective base request, user-supplied additions, executable invocation, and relevant input-channel boundaries such as arguments, standard input, environment, or files at the level needed for an informed decision.
- Distinguish base input from optional additions and make append, replace, or override semantics explicit; changes made in the form should update the confirmation coherently.
- The confirmation should derive from the same execution source as the real action rather than from a separately maintained approximation, while masking credentials or other values the user should not need to inspect.
- Where they affect the decision, distinguish the executing account or profile, runtime workspace, evidence scope, and intended change target. The directory from which the application was launched must not stand in for all four; use recognizable labels and disclose technical paths only when the user needs them.
- Evaluators should compare the visible confirmation with captured execution input for the normal path and each in-scope optional-input path.

#### First-Use Prerequisite Recovery

- When the primary task requires a registered connection, account, tenant, workspace, or similar prerequisite, the first-use path should offer an in-context way to reuse or create it instead of ending at an instruction-only dead end.
- Derive safe local facts from the user's input before requesting configuration, but do not infer a trust boundary, credential source, or access provider from a resource locator alone. Reuse may be automatic only when the match is unambiguous; multiple matches require an explicit choice.
- When prerequisite choices are dependent, establish the target scope before the connection, provider, or executor. Filter downstream choices to compatible options, and clear or reject an incompatible downstream selection when the target changes.
- Prerequisite creation should be atomic with the initiating local action. Validation failure must retain correctable input and leave no partial identity, while an intentionally unbound or local-only result must state that it is not yet ready for remote execution.
- Evaluators should test zero, one, and multiple prerequisite matches, target changes after downstream selection, optional later binding, invalid input, late failure rollback, direct entry, and the server-executable path when JavaScript is unavailable.

#### Optional Setup Must Not Become A Prerequisite

- Before applying a prerequisite-recovery pattern, establish whether the primary user task actually requires the connection, account, provider, executor, or other setup. A locator, import, draft, local save, or preview may remain valid without remote access even when a later task needs it.
- Optional setup should remain a distinct secondary task and must not participate in the primary action's required fields, validation, submission, or success condition. Copy, status badges, grouping, and visual emphasis should not imply that the primary task is incomplete when the optional setup is absent.
- Responsive composition should preserve primary-task-first reading and focus order when the tasks move from adjacent regions into a stack. Evaluators should test the primary task with zero configuration, later binding, independent validation failure, direct entry, and successful completion without unintended remote work or placeholder configuration.

#### Single Execution-Path Ownership

- One user task at one lifecycle stage should normally have one primary initiation action.
- A marker, preparation, or alternate run control that starts a competing path to the same practical outcome should be consolidated or removed unless its distinct side effects and lifecycle are clear to the user.
- One action can have several entry points to keep it within reach, as at both ends of a long list. Check that each uses the current targets and reflects the same pending work. Try the other entry while the first is busy and check for unintended duplicate effects. Distinguish an action on one row from an action on the selection by selecting a different row.
- Evaluators should confirm that action labels, progress, errors, cancellation or retry, and resulting history all belong to the same visible execution path.

#### Long-Running Action Progress Legibility

- A noticeably long action should keep feedback beside its initiating path and explain both the current activity and any exceptional reason, such as repair, migration, rebuild, or recovery, that makes this run differ from the ordinary path.
- Separate meaningful phases such as preparation, bounded processing, and finalization. Show determinate counts or percentages only when their denominator and update semantics are trustworthy; otherwise use honest phase or indeterminate feedback rather than fabricated precision.
- Progress feedback should preserve the action's established busy state, accessible status announcements, focus and retry behavior, and safe executable fallback. Do not expose private source paths, raw content, or internal diagnostics merely to make the operation appear informative.
- Evaluators should exercise fast completion, delayed progress, zero work, phase transitions, partial and terminal failure, interrupted streaming or polling, fallback execution, retry, and the final refresh or result handoff. Confirm that the action never appears inert and that completion feedback does not overstate work that was skipped or retained.

### Analysis And Recommendation Flows

#### Missing Evidence Requests

- Before requesting more material, account for facts and complete passages already supplied to the current analysis. Ask for the smallest missing item that could change the decision, explaining the remaining uncertainty; differently worded requests for the same established fact still impose duplicate work.
- Make the requested item recognizable through its subject, source, and nearby content or an approved stable reference. Distinguish omitted material from a clipped excerpt, and do not infer an unseen message's speaker, meaning, or outcome from its position alone.
- When the user supplies the requested material, the next result should acknowledge what it resolves and narrow or withdraw the request. If material is inaccessible, changed, or insufficient, state that specific limit rather than implying it has been reviewed. Do not imply cross-run memory that the feature does not provide.
- Evaluators should compare complete, clipped, missing, and subsequently supplied evidence, including a case that justifies no further request. A structurally valid output is insufficient evidence that a request is necessary or non-duplicative.

#### Recommendation Application And Follow-Through

- When advice is meant to be acted on, identify the smallest supported application route: what to change or say, where to deliver it, who performs setup and later execution, and the trigger and duration. Provide usable wording or a concrete edit when the evidence supports it; identify unresolved placement or activation facts instead of inventing a file, installation, or automatic loading behavior.
- Make one-time setup and recurring manual effort explicit. A recommendation that requires the user to repeat an instruction for every task or session must disclose that burden; it must not read like an already installed persistent behavior.
- Keep proposed, applied, effective, and explicitly deferred states distinct. An earlier proposal alone does not prove adoption or benefit and should not suppress useful application help when an evidenced need remains. Respect known successful use and explicit deferral rather than repeatedly prescribing the same intervention.
- Keep action, expected benefit, follow-up, and handoff at the same task stage and within the approved authority. For example, a review of an answer after work must not silently become a prerequisite for executing the work.
- Evaluators should trace the recommendation from the user's current state to one observable application and outcome check. Compare an unapplied proposal, known successful application, explicit deferral, and proposal history without underlying work evidence. Judge application quality by a supported delivery route and disclosed burden.

#### Generated Result Meaning And Evidence

- Evaluate generated explanations against the supplied goal, actual claims, applicability conditions, and observed work. An apology or a request for clarification alone does not establish a prior error or user fault. If an explanation changes a substantive claim, the result should make that change understandable.
- For variable outputs, declare the comparison inputs and configuration, review the original first outputs, and distinguish wording changes from changes in candidate, conclusion, or proposed action. Record whether model settings and execution context were requested or observed; fresh conversational context alone does not establish runtime isolation.
- Include applicable contrasts such as a supported opportunity, healthy clarification, changed requirements, missing context, and a justified no-change result. Do not reward recommendation count, novelty, or repeated generation until an appealing answer appears. Record a preserved defect and a later correction separately.
- Keep structural validity, grounded content, usable interface behavior, actual application, and user benefit as separate claims. A few consistent outputs, a schema pass, a browser pass, or more detailed advice do not establish improved comprehension or reduced effort. State which evidence was actually obtained and leave unobserved outcomes open.

### Menus, Disclosures, And Affordances

#### Immediate Dropdown Dismissal

- A transient hover-driven dropdown should close immediately when the selection completes its navigation task. Check whether a lingering panel covers the destination or its focus indicator.
- A checkable menu may intentionally stay open for several changes. Persistent navigation may support repeated moves between destinations. Test the next choice and the supported ways to finish or dismiss the panel according to the pattern in use.
- Verify the selected result, visible and accessible state, focus and dismissal for each supported input method. Check what persists after closing and reopening.

#### Data-Ready Disclosure Gate

- Async dropdowns should not expose placeholder markup, loading copy, or skeletal internal menus merely because hover or focus CSS can open the panel before data is ready.
- Panels should have an explicit readiness gate; if data is pending, keep the disclosure closed unless an intentional, styled loading menu is part of the approved behavior.
- Evaluators should test delayed or failed data fetch paths and confirm that final unavailable states are bounded and intentional.

#### Hover Focus Handoff And Release

- Pointer clicks can leave keyboard focus on a trigger; evaluators should test click-then-mouseleave to confirm highlight and expanded states clear unless keyboard focus intentionally remains.
- Temporary handoff locks used to bridge route transitions should be released once real hover or focus can own the state.
- Same-route navigation clicks should avoid both reload flicker and stale open or highlighted menu states.
- When an additional reading panel opens through hover or focus, the trigger, panel, and traversable gap should allow entry, reading, and return without premature dismissal. Define exit from the combined reading region, reentry, and explicit dismissal; a successful trigger hover alone does not establish the handoff.
- If a grace period bridges the gap, keep it finite and cancel obsolete dismissal on reentry or supersession by another inspection. Test slow traversal, leaving both regions, rapid reentry, and switching triggers. Timing and gap geometry follow the approved interaction rather than a universal delay or corridor shape.
- Test genuine keyboard entry, focus transfer, and release separately from incidental focus retained after a mouse click. Focus should retain or release the panel according to its actual input ownership and approved reading contract.
- Users should be able to read, select text, and scroll inside the panel without an invisible gap overlay stealing canvas drag, zoom, or other surrounding input. Verify full approved access through keyboard and touch as well as pointer traversal.
- When keyboard focus scrolls an offscreen trigger into view, distinguish that focus-owned scroll from a dismissal gesture. Check the resulting anchor and the approved ownership on scroll, blur, resize and explicit dismissal, including the last reachable controls in a short viewport.

#### Compact Control Menu Placement

- Compact controls such as page-size or sort menus should open in a way that preserves nearby content readability rather than covering the primary browse surface unnecessarily.
- The expanded menu should feel attached to its trigger through aligned width, boundary, and placement instead of appearing as a detached floating box.
- Evaluators should test both the closed and expanded states and verify that the chosen direction, spacing, and attachment do not create avoidable overlap with cards or other active content.

#### Click-Affordance Match

- Pointer, hover, and focus affordances should appear only on the part of a surface that is actually interactive.
- If only a title, summary, or other sub-area opens a destination, the surrounding card body must not advertise clickability through pointer cursor or full-surface hover treatment.
- Evaluators should compare real click targets with visible affordances and flag any surface that still feels clickable after the interactive area has been narrowed.

#### Disclosure Direction And Reading Order

- For a set of panels, establish whether none, one or several may be open together and which controls share that rule. From the same starting state, activate the current heading again and, separately, another heading. Check which content remains, including in a neighboring group. Distinguish selecting a tab from expanding a section even when both show one panel.
- Determine what the label, symbol and surrounding pattern communicate. A cue that promises a placement should agree with where the content opens. Test available space near an edge as well as the usual position.
- A chevron can indicate menu availability, expansion state or the action to collapse. A menu may open above its trigger or show an upward collapse cue while its content remains below. Check the actual transition, attachment and accessible expanded state before calling a direction misleading.
- A sequential `show more` control that extends a reading run should keep the collapse action at the boundary the user reaches after reading the revealed content. An accordion-style heading or native summary may instead remain before the content as its stable orientation anchor.
- The rendered position and programmatic sequence should support the chosen pattern. When visual and DOM placement differ, define an intentional reading and focus handoff; CSS ordering alone is not evidence that newly revealed content remains discoverable and reachable.
- Evaluators should check both closed and expanded states and confirm that the label, cue, control placement, revealed content, DOM order, and keyboard focus order remain coherent. In a sequential disclosure, the revealed content and collapse action should remain reachable without skipped targets or an unexplained reversal of visual progression; in an accordion, the stable heading should remain the anchor before its content. Collapsing should leave focus on a visible control.
- If a panel controls ongoing activity, check visibility and activity separately. Start one item, switch to another, hide the panel and return. Observe which items actually continue, pause or stop at each step. Where background activity is intentional, verify the promised way to monitor or stop it.

### Repeated Controls And State Anchoring

#### Sequential Control Input And Focus

- Exercise repeated controls as a sequence: open one, dismiss it through supported outside-click or Escape paths, open a peer, then return. Transient open, hover, and focus states must not alter another record's committed selection or leave obsolete menus active.
- Compare activation on the painted icon, text, and surrounding hit area rather than only the button center. Child event targets and host focus behavior can make visually equivalent parts behave differently; observe the reported path in each affected supported host or state the missing evidence.
- When asynchronous updates can change a control while the user targets it, compare DOM identity and painted hit bounds from pointer targeting through press and release. Exercise relevant badge removal, result acknowledgement or metadata refresh during that interval, and retain the intended activation or approved cancellation outcome. Keeping the same node does not preserve its position; a direct handler call or always reacquiring coordinates after updates does not exercise this race. Do not hide a missed hit with a retry that omits the intervening update.
- Keep keyboard focus on an item action through an automatic update, then activate it. Check the visible item, accessible name and actual target. A stable focus ring can hide a change of record. An explicit action such as opening the latest item may intentionally follow the current position.
- For content that advances automatically, check the applicable ways to control it, including what happens on focus, hover and departure. Verify that a requested pause lasts through the next scheduled change and that the control describes what activating it will do. Check manual navigation separately.
- For a sequence, identify what one position represents, such as an item or a page. After a change to the set, compare the visible and accessible position cues with the actual contents reached in both directions and by direct selection where offered. A correct total can hide a skipped or repeated destination.
- Distinguish the selected value from incidental focus retained after pointer activation. Test pointer-to-keyboard handoff and genuine keyboard navigation so selection, accessible state, and the focus indicator remain coherent without stale or doubled emphasis.
- A pointer-focus correction must preserve visible keyboard focus and the control's accessible meaning. Blanket focus suppression is not evidence that the interaction is fixed.

#### Actions That Share An Initial Input

- When actions share a first event, trace each path from press through recognition, commitment and feedback. For example, selecting a cell can be a valid first step toward editing it. Immediately navigating away can prevent the second click from reaching the cell.
- Exercise the short and extended actions, separate repeated inputs, and supported interruption or cancellation paths. Check what actually fired, in order, against the intended target and count. Look for a stray navigation or mutation even if the final screen looks correct.
- Check the supported keyboard and other alternatives to a timed or precise gesture. For pointer actions, inspect the effect of moving away before release and the applicable prevention, reversal or undo behavior. Use the platform and product contract for timing and any action that requires activation on press.

#### List Reordering Feedback And Commit

- A drag handle alone does not establish usable reordering. During manipulation, make the moving item and proposed destination legible through the approved lift, insertion marker, neighbor movement, or equivalent feedback; the settled order should clearly reflect the completed action.
- Distinguish preview, commit, and cancellation using the product's persistence contract. Under a commit-on-drop contract, cancellation, an unchanged drop, or release outside any valid destination must not write a new order. A drag must not accidentally activate the row's other action.
- Exercise supported pointer and keyboard reorder paths, edge scrolling, first/last-item moves, and interruption. Where motion is used, verify the reduced-motion branch without losing destination or completion feedback.
- Check persistence failure, concurrent order changes, and readback after refresh under [Preference Scope And Lifetime](#preference-scope-and-lifetime). Do not report an optimistic preview as saved; retain the approved recovery path and a meaningful focus target.
- Where several surfaces share a configured order, confirm propagation while preserving record identity, active selection, and independent filters. When Design Evaluation is installed, its `Nested Collection Hierarchy And Ordering` section owns display and per-level sort semantics; reordering does not authorize changing those contracts.

#### Technical Canvas Input Ownership

- Gesture shortcuts for a diagram or technical canvas should supplement visible controls rather than replace them. Users need a deterministic way to inspect the current scale, reach supported bounds, reset to a known baseline, and fit the canvas when that behavior is offered.
- Ordinary wheel or trackpad scrolling should remain owned by the page or bounded viewport unless the approved modifier or pinch gesture is active. Zoom should preserve the pointer or viewport neighborhood closely enough that users do not lose the content they were inspecting.
- Rerendered or replaced canvases need one current interaction binding and an explicit reset-or-preserve rule. Render failure and no-script states must retain the approved textual or navigational fallback instead of leaving inert controls.
- Evaluators should test plain scrolling, modifier gestures, visible buttons, keyboard focus, bounds, reset, fit, repeated replacement, narrow layouts, and unavailable rendering separately.
- For each approved pan or zoom gesture, declare the affected axes and those that should remain unchanged. Exercise horizontal-only `deltaX`, vertical-only `deltaY`, and combined wheel or trackpad input where supported; a fitted axis or reached edge may legitimately remain still, but must not cause usable movement on the other axis to be dropped. Compare single-axis fit and resize states with the approved preservation contract.
- Click, drag, and cancellation should have distinct outcomes. Verify the activation boundary, release outside the canvas, and supported cancellation paths so a completed or cancelled drag does not become an unintended item action.
- When manipulation is explicitly transient rather than a committed edit, release or cancellation should return the affected objects to their original anchors, finish settling, and stop idle animation. Evaluate the approved reduced-motion branch separately; do not apply this return rule to navigation or edits whose changed position is intentionally retained.
- When Design Evaluation is installed, its `Finite Canvas Coverage And Navigation Bounds` section owns usable-frame geometry, changing content extents, and approved elastic bounds. Evaluate input response against that geometry without imposing one modifier binding on every canvas.

#### In-Place Utility Action Continuity

- An auxiliary action inside a repeated record or detail heading should update only the state it owns and must not activate the surrounding destination link or unrelated row action.
- For inline text editing, compare pointer and keyboard entry with the approved caret or selection contract. A pointer-position contract needs a collapsed caret at the clicked text point rather than unconditional whole-value selection; check relevant text positions, padding, long or truncated values and supported engine fallbacks. Keyboard entry may follow a separately approved selection rule.
- The apparent editing field and actual editable hit area should agree. Check outline, surface and padded edges as well as text clicks; preserve the approved row/heading geometry and independent utility positions. Exercise save, clear/fallback, cancel, composition, pending and failure/retry paths according to the product's persistence contract.
- Successful in-place mutation should preserve the current query, filter, page, outer and nested scroll positions, and a meaningful focus target. Replacing state must not resize the control box, shift sibling metadata, or reorder the record unless ordering is an explicit consequence.
- On confirmed failure, preserve or restore the affected state without undoing independent changes. Keep feedback beside the owning action and preserve the primary task. For delayed outcomes, see [Pending Outcomes After Submission](#pending-outcomes-after-submission).
- Evaluators should test rows with and without optional child controls, list and detail entry points, parent-link isolation, idle/hover/focus/pressed presentation, mutation failure, and the exact scroll and focus positions before and after activation.
- When a utility shows help or result feedback, evaluate its declared anchor independently of pointer position. Small movement within the control should not move control-anchored feedback; parent clipping, usable viewport bounds, and approved alternate placement should keep it readable. Native and custom tooltips on the same control should not compete or duplicate the explanation.
- Evaluate action availability, help visibility, accessible identity and the hit cursor separately. A disabled action may retain approved hover help; removal of unavailable-state copy does not by itself remove that help. If a wrapper receives pointer events for a disabled control, test the actual hit surface, no activation and no unintended parent or native window-drag action. Preserve the approved accessible explanation; retaining hover help does not by itself require making a disabled control focusable.
- Base success feedback on the confirmed action result and keep pending, successful, and failed outcomes truthful. Verify the product-approved recovery path; for a copy action this may include inspecting and selecting the intended complete value for manual copying. Inspection or recovery should preserve the primary task's identity and context.
- Define the lifetimes of the operation outcome, feedback visibility, and hover/focus ownership separately. Exit, blur, explicit dismissal, and timeout should follow that contract rather than accidentally cancel or prolong one another. Reentry and repeat activation should preserve or restart the declared deadline coherently; superseded asynchronous results and callbacks must not overwrite the latest action.
- Check that the glyph, visible message, and accessible state remain coherent through confirmation and reset. Keep help presentation distinct from outcome announcements so incidental pointer movement does not cause repeated unnecessary announcements. Duration, anchor direction, and glyph styling remain product choices.
- When behavior is part of a reference contract, compare the observed sequence from hover/focus through activation, held feedback, exit/reentry, expiry, and return to idle rather than relying on a static screenshot or timer constant. Include repeated activation, keyboard entry, Escape, blur, scroll/resize, failure recovery, and applicable narrow or touch paths; state which environments were actually observed.

#### Repeated Footer Action Anchoring

- Repeated footer actions such as pagination buttons or page-size changes should preserve practical click reach after each state change.
- If the result length changes after the action, the interaction should keep the footer control area anchored closely enough that the user can continue acting without re-chasing the control.
- Evaluators should test short-final-page transitions, larger page-size transitions, and repeated previous or next actions near the bottom of the viewport.

### Reading Surface Link Integrity

#### Reference Link Rendering Integrity

- Reading surfaces that render references, citations, or Markdown links must preserve usable anchors in both the body content and any generated reference panel.
- Auto-linking raw URLs must not corrupt existing Markdown links by creating nested anchors, malformed `href` values, or duplicated visible URL fragments.
- Evaluators should test notes with raw URLs, Markdown links, trailing punctuation, and generated reference sections because link-rendering failures often appear only in mixed content.
- For generated reports whose citations come from a bounded source set, inspect the rendered DOM and follow representative links: admitted references should open their intended source, while missing or unapproved references should remain visibly non-interactive. Source Markdown or parser output alone does not establish this behavior.

#### Saved Result Reuse

- When the approved task includes reusing a result, make its copy, download, or handoff path discoverable from the selected result. Reopening an earlier record should retrieve its artifact even when current settings have changed or newer results exist.
- Reading, inspecting history, following citations, and retrieving an existing artifact must preserve their read-only meaning. They must not silently rerun analysis, charge for another attempt, or apply a recommendation.
- A successful analysis with no recommendation can still own a reusable report. Gate artifact access on actual artifact availability, and distinguish an unavailable or failed report from a successful no-change conclusion.
- Evaluators should activate the offered reuse path from direct entry and selected history, at narrow and wide layouts with keyboard access. Check artifact identity and content under the declared export contract, plus unavailable states and absence of new execution; a successful endpoint alone does not establish discoverability.

### First-State Isolation And Handoff

#### First-State Interaction Isolation

- If a landing, modal, overlay, or other first-entry surface is meant to be the active state, downstream interactive surfaces must not remain keyboard-focusable, pointer-active, or screen-reader-visible during that phase.
- Visual overlay alone is not sufficient evidence of isolation; evaluators should explicitly check `inert`, focus order, `aria-hidden`, or equivalent interaction-blocking behavior on deferred surfaces.
- A feature may still pass if downstream content remains visually mounted for continuity, but only after evaluators confirm that the inactive layer cannot steal interaction before the handoff.

#### First-State Handoff Consistency

- When shell navigation, direct URL entry, or other scope-changing interaction hands off from a first-entry state to a downstream surface, the first-entry state must be dismissed early enough that it cannot visually reappear during the same transition.
- Route interpretation, first-state visibility, and destination rendering should converge as one coherent handoff rather than exposing a frame where the old first state briefly competes with the chosen destination.
- Evaluators should test narrow and wide viewport cases, direct-link entry, and shell-driven navigation to confirm that a hidden landing or overlay does not resurface because dismissal state lags behind routing or render order.

## Classification Guidance

- Usually classify as `implementation bug` when the spec already requires stable transitions, continuity, or no-leak behavior.
- Usually classify as `spec gap` when the spec failed to define how view changes, loading behavior, or navigation continuity should work.
- Classify as `planning gap` when the interaction failure reveals a missing mode, missing flow definition, or wrong approved feature boundary.
