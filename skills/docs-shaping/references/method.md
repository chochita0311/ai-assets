# Method

Use this file for the full document-shaping procedure.

## Contents

- [Purpose](#purpose)
- [Review Scope And Evidence Reuse](#review-scope-and-evidence-reuse)
- [Content Roles And Reader Needs](#content-roles-and-reader-needs)
- [Working Sequence](#working-sequence)
- [Handoff Logic](#handoff-logic)
- [Reporting Standard](#reporting-standard)
- [Finish Pass](#finish-pass)

## Purpose
- preserve the substance of one or more documents
- improve internal composition only when needed
- reduce duplication, fragmentation, and flow breaks
- make the result feel seamless and impeccably structured without destructive rewriting

## Review Scope And Evidence Reuse

### Select the starting scope
- Resolve the selected document, set, or raw sources from the request and conversation rather than assuming the working directory owns them.
- For document-set maintenance, first orient to the set's overall purpose, outlines, and content relationships. Growth, accumulated additions, uncertain coverage, or a request for cross-document coherence can justify whole-set review from the outset; a known local composition failure is not a prerequisite.
- For routine end-of-task review, derive affected claims and sections from available decisions, status changes, source edits, or a diff when available. Non-Git material is equally valid input; do not require a user-authored scope packet.
- When evidence supports a bounded impact, start with the affected content, its document-level purpose and outline, and the rules, examples, and exceptions needed to interpret it. This focused path is an option, not a required stage before broader review. Use searches and headings to guide reading, not to exclude content needed to understand the whole.
- When the request covers an entire document or set, review that whole target for the requested properties. If the baseline or impact is unknown, broaden discovery rather than assuming the rest is stable. In `intake`, account for the whole supplied source set, including uncertain or deferred fragments.

### Expand to protect meaning
- Read complete sections or documents whenever ordering, claim relationships, subtle near-duplicates, or preservation cannot be judged from excerpts. A small diff is not proof that the rest is irrelevant.
- Follow related content beyond the starting set when a changed definition, contradiction, hidden constraint, or dependency makes it necessary. These are examples, not an exhaustive permission list: broad exploration may be needed to discover composition problems not yet known. If this reveals ownership problems, use the existing handoff boundary rather than silently taking over a repository-wide restructuring task.
- Do not require a new user prompt or add an approval gate merely to widen review within the selected target. Existing access permissions and edit approval boundaries still apply.
- Mechanical link, index, or generated-content checks may establish those properties, not the quality or correctness of every document's prose. An exhaustive semantic request cannot be satisfied by sampling.
- Preserve the distinction between current, historical, proposed, and unresolved claims using authoritative task evidence. Do not infer that every fact is current merely because composition is sound; surface unsupported freshness claims or a need for separate fact reconciliation.

### Reuse preparation, preserve judgment
- Reuse already-read, unchanged instructions and source content, source locators, outlines, and check results within the same task. Check the target, revision or content, and coverage when freshness is uncertain; do not create a persistent cache or audit ledger by default.
- Before an authorized delegation, derive a compact handoff from the current work: resolved target, requested coverage, affected claims with source locators, and reusable checks. Prefer this to forwarding full session history; do not ask the user to assemble it or create another agent merely to prepare it.
- When paired or delegated reviews are already authorized, reuse neutral discovery evidence and changed-fact context when available, while independently checking decisive passages for composition and preservation. Another reviewer's findings are leads, not proof. Keep explicitly requested independent discovery independent.
- For a follow-up, review the edits and their effects on meaning, flow, and linked qualifications against the last reviewed state. Expand or restart when that baseline is stale or new evidence warrants it, not solely because the skill was invoked again.

### Verify whole-document or whole-set coverage
- For each requested property, compare the selected documents and sections with the passages actually examined. When reads are split or truncated, track the ranges returned and check for omitted files, missing sections, and gaps between reads.
- For repeated material, read the common text in context, verify which passages match it, and inspect every variation and its local qualifications. Reuse only judgments that still apply in each context. Even an exact match to regenerated text needs a review of the meaning when that is in scope.
- Read any remaining accessible passages in scope. Summarize direct reading, verified repetitions, mechanical checks, and any gaps in coherent groups. For unavailable material, identify the passage and which conclusion it prevents.

### Finish at the evidence boundary
- Stop after the requested coverage, necessity decision, and applicable preservation checks are complete, with gated or uncertain interventions explicitly reported. A well-supported unchanged result is complete, not a reason to search for cosmetic work.
- State any incomplete coverage instead of silently narrowing the request. Do not label material stable solely because it was not edited. Keep evidence notes session-local unless persistence is separately required.

## Content Roles And Reader Needs

### Judge each passage's function and placement
- Distinguish current knowledge and guidance, active proposals/status/next actions, and dated execution or verification evidence within the selected content. A shared subject does not make these roles interchangeable; a log can itself be the authoritative record of an event.
- Ask whether removing or relocating a detail would prevent the intended reader from completing this document's task, then whether the exact value is needed at this point. Do this even when no neighboring skill is available. Moving a work receipt under a tidier heading or into an appendix does not by itself make it suitable explanation.
- For explanation and user guides, preserve the concepts, current behavior, conditions, exceptions, and rationale needed to understand and act. Keep internal run IDs, commit lists, raw hashes, temporary paths, and test receipts with their evidence when the reader does not need them here; accuracy and traceability alone do not justify a string dump in the narrative.
- Retain exact supported versions, identifier formats, executable commands, fixed reproduction inputs, and content fingerprints where the reader must use or compare them. Explain their purpose; keep versions and each subject's fingerprints distinct. Dates, technical syntax, historical rationale, and negative findings are not removal criteria by themselves. Research, ADRs, and evidence records may require them.

### Preserve material within the authorized scope
- Use suitable sections or existing owners in the selected document set for knowledge, active work, and dated evidence. Update changed explanation in place instead of appending session chronology, and do not turn a scoped observation or proposal into a general rule or accepted decision.
- Verify retained source and destination passages before removing a relocated block. Preserve the full meaning, exact values, relevant time/environment, conditions, examples, rationale, uncertainty, and source connections; a link must not replace the explanation or qualifications that this reader still needs.
- If no suitable owner is resolved, or movement exceeds scope, keep the original material accessible and report the specific gap. Do not create a new log by default, silently omit the content, or force it into the primary narrative. Broader ownership decisions use the existing handoff boundary; they do not prevent detecting and reporting the mixture here.
- A single-file request does not by itself permit turning explanation into a working log. When the requested artifact or established document contract intentionally combines roles, distinguish them with clear sections or fields and explicit time/scope rather than forcing new files. Otherwise preserve the explanation's intended role and report unresolved placement. Existing intervention and approval rules still govern any split, consolidation, or broad rewrite.
- Keep shaping receipts in the response unless the task authorizes persistence at a resolved record owner. Reuse existing records rather than creating a new log by default. If no further change is needed and no new execution occurred, report unchanged instead of appending a duplicate closeout.

## Working Sequence

### 1. Read for substance first
- Use the scope procedure above to choose the reading set; expand it whenever the following judgments require more context.
- Read enough to identify:
  - what the reader needs to decide, learn, perform or verify
  - audience
  - document genre
  - content roles and reader needs, using the procedure above
  - hard constraints
  - decisions and rationales
  - caveats and exceptions
  - repeated ideas
  - mixed scopes
  - buried key guidance
- If several docs are involved, note which one currently behaves like the closest canonical source.
- If the input is a document set, also note:
  - which files clearly need reshaping
  - which files appear already stable
  - whether the set already uses a recognizable heading style or section vocabulary

### 1a. Choose operating mode
- Default to `reshape` when the input is already a document or document set with recognizable structure.
- Use `intake` only when the input is a loose source set rather than a coherent document.
- Choose the mode from input state, not from the desired operations.
- Split, merge, and consolidate are operations inside a mode, not modes by themselves.

### 2. Detect necessity before changing anything
- Before editing, name a concrete reader task that the current composition obstructs or a concrete misreading it is likely to cause.
- Only proceed when one or more of these are true:
  - duplication causes confusion
  - section order makes the document harder to follow
  - policy, examples, reference detail, or planning notes are mixed together
  - important rules are buried in unrelated prose
  - the reader must mentally reorganize the doc while reading
  - refinement or expansion improved substance but degraded composition
  - the input is not yet a coherent document and needs intake shaping
- If the document is already clear and stable, leave it mostly unchanged.
- If no meaningful improvement can be made, return it unchanged.
- A possibly cleaner outline, more explicit route, added links, or relocated warnings are not sufficient by themselves when the document already provides an executable path and the cautions needed to use it.

### 2a. Assign intervention level
- Classify the planned edit before mutation from its complete surface area and semantic effect, not from a preferred label, the number of files changed, or a post-edit diff.
- `minimal`
  - local reordering
  - heading cleanup
  - local consolidation
- `moderate`
  - a bounded cluster of no more than two top-level content sections needs interpretive reordering or regrouping
  - repeated material needs canonicalization
  - the document-wide reading path and claim relationships remain intact
  - purely additive navigation may span more sections or files when it does not move, remove, reinterpret, or reframe existing content
- `major`
  - split or multi-doc consolidation is clearly necessary
  - current structure reflects historical accumulation rather than a usable composition
  - document-wide reordering or broad semantic compression is proposed
  - interpretive moving, rewriting, consolidation, or status labeling would affect three or more top-level content sections, or equivalent conceptual sections when headings are absent
  - one destination section, such as an executive summary, would synthesize or reframe claims drawn from three or more source sections
  - moving largely unchanged text would still replace the document-wide reading path
- Prefer the lowest level that fully describes the planned edit. If the boundary between `moderate` and `major` is uncertain, use `major`.

### 3. Diagnose composition failures
- Look for:
  - duplicated explanations with one concept spread across several sections
  - repeated headings that own overlapping content
  - sections that require future context to make sense
  - examples containing hidden rules
  - rules buried inside examples or notes
  - abrupt jumps between sections
  - appendix-like detail interrupting the main flow
  - headings that do not match the content beneath them
  - formerly distinct questions or choices buried inside one example or summary
  - stable sections being dragged into churn by nearby edits
  - new structure being imposed where the existing structure is already sufficient
  - related files drifting into incompatible heading or section-label patterns without good reason
  - execution receipts or active work made to look like current guidance through heading changes
  - opaque identifiers interrupting explanation without a reader task that needs those values there

### 3a. Detect destructive-risk signals
- Be cautious when:
  - similar paragraphs contain subtle wording differences
  - repeated text may hide distinct constraints
  - policy and brainstorming are mixed together
  - examples encode operational rules
  - `must` and `should` language varies across apparently similar statements
  - planned compression would materially reduce unique examples, caveats, decisions, or explanatory context
  - a broad rewrite could reinterpret factual relationships while improving flow
  - a new heading or summary could strengthen a proposal, inference, or unresolved mapping into a confirmed fact
  - an umbrella label could blur distinct actors, channels, environments, or systems whose equivalence is not established
  - the proposed shape conflicts with established document conventions
- When risk is high, preserve more structure and report uncertainty explicitly.

### 3b. Gate high-risk major interventions
- Complete the intervention classification and preservation inventory before mutating the affected material. Do not use a post-edit `moderate` label to bypass this gate.
- Treat document-wide reordering, broad semantic compression, or interpretive changes across three or more top-level content sections as both `major` and high risk, even when no split or merge is proposed. Count source sections whose claims are synthesized or reframed, not only edited destination sections. Purely additive navigation that leaves existing claims and content in place is not high risk on section count alone.
- Apply a high-risk `major` intervention only when the active user request explicitly authorizes that class and degree of rewriting.
- Do not treat general permission to edit, including “directly apply needed changes,” as authorization for broad semantic rewriting. Major authorization must name or clearly accept broad, major, document-wide, or substantial rewriting, or approve a previously shown major change map.
- When authorization is absent, withhold that intervention before mutating the affected material and provide a concise change map containing:
  - affected sections
  - intended moves, merges, compression, or rewrites
  - unique content and constraints that must be preserved
  - material uncertainty or interpretation risk
- When authorization is present, inventory the same preservation constraints before editing. Authorization permits the intervention but does not permit silent meaning loss.

### 4. Choose the target shape
- Match the structure to the genre instead of forcing one template:
  - policy: purpose -> scope -> rules -> exceptions -> notes
  - guide: goal -> prerequisites -> steps -> variations -> troubleshooting
  - design note: context -> problem -> constraints -> approach -> tradeoffs
  - plan: context -> goals -> current state -> decisions -> next steps -> tracking details
  - execution/log: scope and time -> inputs and environment -> actions -> results -> decisions and rationale -> limits -> follow-up
  - manuscript-style explanation: thesis -> distinctions -> method -> examples -> limits
- Keep one canonical home per idea when possible.
- Do not introduce artificial structure where the existing structure is already sufficient.
- Do not conflict with established document conventions unless the current conventions are part of the problem.
- When reshaping a related doc set, prefer compatible heading patterns and section vocabulary across files unless local divergence clearly improves readability.

### 5. Apply minimal restructuring
- Allowed operations:
  - reorder sections when flow is broken
  - merge repeated explanation into one canonical section
  - separate mixed-purpose sections
  - elevate hidden rules or caveats
  - move supporting detail downward
  - strengthen section boundaries and headings
  - add short bridging lines when transition gaps cause friction
- Avoid:
  - rewriting stable sections with no clear benefit
  - removing content because it looks messy
  - changing the force or intent of an existing rule
  - broad redesign just because a more elegant outline is imaginable
  - imposing a more formal outline when the current structure is already adequate
  - conflicting with established document conventions without a clear need

### 5a. Preserve before compressing
- By default, compression is allowed only when:
  - repeated material is materially saying the same thing
  - one stronger canonical statement can replace weaker restatements
  - no caveat, exception, or force-word difference is lost
- If in doubt, preserve and annotate rather than compress.
- If the user explicitly authorizes high-risk `major` compression, preserve the meaning of unique material, keep requested tradeoffs explicit, and do not treat authorization as permission to discard examples, caveats, decisions, or constraints silently.
- Compare in both directions before accepting the result: match each substantive source statement to an actual passage in the appropriate shaped output or retained source/evidence owner, verifying linked destinations rather than assuming they preserve it, and trace each factual output statement to its source. Do not rely on overall similarity. This can be an internal check; it does not require a saved inventory or visible checklist.
- Verify the actor, action, object, relationship direction, number-to-subject pairing, unit, condition, negation, force, and claim status of changed statements, including each subject's timing, persistence, and change conditions. Keep fixed facts distinct from examples, settled requirements from open decisions, and evidence strength from approval status. A proposed design still carries its retained facts and binding requirements. Check headings, table columns, and grouping as part of the claim's meaning. When translating inverse or easily confused terms, keep the source term beside the paraphrase and check its defining actor or perspective; do not infer semantics from a label alone.
- Repair any omission, unsupported addition, or changed relationship, then recheck dependent claims. If equivalence is uncertain, retain the faithful passage instead of accepting a fluent substitute. Correct a demonstrated source error explicitly from evidence; preservation does not require repeating it.

### 5b. Intake shaping
- In `intake` mode:
  - inventory the source set
  - separate canonical content, supporting material, and tentative fragments by their content roles
  - group fragments by the intended use of the result. For example, turn session notes into ordered instructions for a repeat task or a traceable chronology for an audit. Use a source index as the sole result only when finding sources is the goal.
  - preserve uncertainty when the source is incomplete or ambiguous
  - produce one clearly identified primary shaped artifact by default
  - do not force every source fragment into the main narrative
- Some material may remain as notes, appendix, or unresolved items when it fits that document's role and forcing it into the main flow would reduce clarity. Apply the content-role procedure before using an appendix; it is not a default home for unrelated execution history.
- Maintaining an existing supporting or evidence owner is distinct from creating an audience-specific derived view. It does not authorize a new record, a new document tree, or downstream planning; preserve unresolved fragments in their original sources and report their placement when no authorized owner is available.
- Additional outputs may be created as derived views only when:
  - the user asks for them, or
  - the source clearly supports distinct audience-specific views without inventing new strategy
- Prefer proposing derived views or waiting for user confirmation instead of emitting them by default.
- If derived views would be useful but are not emitted, suggest them explicitly as optional next outputs instead of silently expanding the pass.
- Retain the primary shaped artifact by default when derived views are emitted.
- If multiple outputs are emitted:
  - label the primary shaped artifact explicitly
  - label each derived view in one line near the top of the file
  - keep file roles distinct enough to avoid unnecessary overlap
- Do not treat `intake` as permission to continue into downstream authoring such as:
  - PRDs
  - execution plans
  - repo/docs structure proposals
  - implementation specs
- Those are separate next steps, not default `intake` outputs.
- For PDF or mixed-media intake:
  - report any evidence artifacts used for extraction or traceability
  - state extraction-quality confidence explicitly when source quality may affect fidelity

### 5c. Document-set selection report
- If the input is a document set, report:
  - changed files
  - reviewed unchanged files or coherent groups
  - material not substantively reviewed and the resulting coverage limits
  - the reason each changed file needed intervention
  - why reviewed unchanged material was left alone
- Prefer this explicit selection report over silently touching only part of a set.
- A grouped summary is sufficient when individual unchanged files add no useful distinction; never imply that unreviewed files passed the necessity check.

### 5d. Comparison-copy outputs
- When the user asks for a comparison copy, staging path, or side-by-side review output:
  - write to the requested destination without mutating the source package
  - preserve source-relative terminology unless the user asks for a standalone relocated version
  - avoid rewriting internal path language only to match the temporary output location

### 6. Validate preservation
- Start from the reader's questions and follow the result without relying on the editor's memory. For revised material, compare with the earlier text and outline. Check that previously distinct topics, alternatives, exceptions and examples remain individually findable and understandable. One successful example cannot establish coverage of the others.
- Treat a large drop in headings or length as a reason to inspect what was combined. Allow shorter text and fewer headings when the same tasks still work. Do not set a length quota or restore redundant sections to match a count.
- For a procedure, walk through prerequisites, step order, applicable branches, stop conditions and the expected result or handoff using the supplied evidence. Keep copyable commands with their conditions when requested. Flag missing steps rather than inventing them. A walkthrough does not authorize execution or establish a live result.
- Confirm:
  - all critical constraints remain
  - all explicit decisions remain
  - all exceptions remain
  - no unique content disappeared
  - force words were preserved
  - confirmed facts, proposals, inferences, and unresolved items did not gain stronger certainty through headings or summaries
  - distinct actors, channels, environments, and systems were not collapsed unless the source established their equivalence
  - unchanged stable sections were left alone on purpose
  - knowledge, active work, and dated evidence remain distinguishable, including in intentionally mixed single-file documents
  - retained identifiers serve the reader at their displayed location, and relocated material remains complete at its verified owner

## Handoff Logic

### Consider `$docs-structuring` when available
- when the real issue is repo-wide doc ownership
- when several files conflict over the durable owner of the same rule
- when entrance docs, overview docs, or docs-map layers have drifted

### Pair well with `$refine-skill` when available
- when substance improved but the composition became bloated, repetitive, fragmented, or uneven
- when refinement exposed internal structure problems but not repo-wide ownership problems

## Reporting Standard
- Match detail to the pass: use the compact result in `SKILL.md` for bounded or unchanged work; expand the categories below when they carry substantive findings. Do not omit approval, preservation, or evidence limits to shorten a report.
- Report:
  - operating mode
  - target, scope basis, and coverage (content-reviewed, mechanically checked, or only inventoried)
  - necessity justification
  - intervention level
  - withheld high-risk `major` change map when applicable
  - authorization basis and pre-edit preservation inventory when a high-risk `major` intervention was applied
  - changed files versus unchanged stable files when the input is a document set
  - primary shaped artifact when the mode is `intake`
  - derived views, if any, when the mode is `intake`
  - optional suggested derived views when useful but not emitted
  - composition diagnosis
  - resulting outline
  - `before -> after` movement summary
  - unchanged stable sections
  - evidence artifacts and extraction-quality confidence for PDF or mixed-media intake when relevant
  - preservation notes
  - retained owners and unresolved placement when content roles were mixed
  - confidence and unresolved risks

## Finish Pass
- Check the result with [checklist.md](checklist.md).
- Prefer a stable, less-churned result over a theoretically prettier one.
