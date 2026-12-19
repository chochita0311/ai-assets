# Checklist

Use this as the final quick validator after a document-shaping pass.

## Final Validation
- Was the target and starting scope inferred from the request and task evidence without requiring a special prompt or Git diff?
- Was review breadth sufficient for the task, allowing whole-target discovery without a prior local defect or special request, while honoring whole-target requests and preservation needs rather than relying only on changed hunks?
- Was reused evidence still current and applicable, with independent composition judgments preserved in paired reviews?
- For whole-content reviews, was every in-scope passage read or matched to reviewed text with local variations checked?
- Did the report distinguish content review from inventories or mechanical checks and identify any gaps and their effect on the conclusions?
- Was restructuring actually necessary?
- If no meaningful improvement was available, was the document left unchanged?
- Before editing, was a concrete obstructed reader task or likely misreading identified rather than only a potentially cleaner presentation?
- Were stable sections left untouched unless there was a clear reason to change them?
- If the input was a document set, were changed files and reviewed unchanged files or groups reported explicitly, without an unnecessary untouched-file catalog?
- If `intake` mode was used, was one primary shaped artifact identified explicitly?
- If `intake` mode emitted derived views, was the primary shaped artifact retained by default?
- Was the minimum effective restructuring applied?
- Was the intervention classified before editing from its complete planned surface area, counting source sections whose claims were synthesized or reframed rather than only destination sections edited?
- If a high-risk `major` intervention was not explicitly authorized, was that intervention withheld before the affected material was mutated and a concise change map provided instead?
- If a high-risk `major` intervention was explicitly authorized, did the report name the authorization basis and pre-edit preservation inventory, were the inventoried unique content and constraints preserved, and were any requested tradeoffs kept explicit?
- Is the result easier to follow, with each distinct topic, choice and exception still findable after consolidation?
- Does an intake artifact support the requested use, including step order, conditions and results for repeatable procedures?
- Do headings now match the content they own?
- Are current explanation, active work, and dated evidence distinguishable without making work history look like guidance through heading changes?
- Does each displayed execution identifier or technical value serve the reader here, while necessary compatibility, identifier-format, and reproduction details remain exact?
- Was misowned material retained at a verified authorized owner, or kept accessible in its source with the placement gap reported instead of a default new log or catch-all appendix?
- Are repeated ideas consolidated into one canonical place where appropriate?
- Were rules, caveats, and exceptions preserved?
- Were force words such as `must`, `should`, `only`, `never`, and `unless` preserved accurately?
- Were claim status and identity boundaries preserved without upgrading uncertainty or collapsing distinct actors, channels, environments, or systems?
- Was preservation checked in both directions, with each substantive source statement matched to an actual output or retained source/evidence passage, linked destinations verified, and each factual output statement supported?
- Were relationship direction, number-to-subject pairings, units, timing, persistence, change conditions, fixed-versus-illustrative facts, settled-versus-open requirements, and separate evidence/approval states retained accurately, including through headings, table columns, and grouping?
- Did proposed designs keep retained facts and requirements binding, and were easily confused paraphrases checked against their source terms and definitions?
- Were discovered omissions or incorrect paraphrases repaired and dependent claims rechecked before accepting the result?
- Were examples kept near the rules or concepts they qualify?
- Did the pass avoid aesthetic-only rewrites?
- Did the pass avoid introducing artificial structure where the existing structure was already sufficient?
- Did the pass avoid conflicting with established document conventions unless necessary?
- If the input was a related document set, did the pass keep heading patterns reasonably compatible unless divergence clearly helped?
- Does the document now read more seamlessly from section to section?
- Does the structure feel deliberate rather than historically accumulated?
- Were unchanged stable areas reported explicitly?
- Were low-confidence compressions, merges, or splits avoided or called out?
- If `intake` mode was used, were unresolved or low-confidence fragments handled explicitly?
- Did `intake` distinguish maintaining existing supporting/evidence owners from optional audience-specific derived views, without forcing all fragments into the primary artifact or creating unrequested records?
- If `intake` mode emitted multiple outputs, were derived views labeled explicitly and kept role-distinct?
- If `intake` mode emitted derived views, were they user-requested, user-confirmed, or otherwise clearly justified instead of being treated as an automatic default?
- If `intake` mode did not emit derived views, were any useful next derived views suggested explicitly instead of being silently folded into the current pass?
- If the output was written as a comparison copy, were source-relative terms preserved unless relocation was explicitly requested?
- If the input was PDF or mixed-media, were evidence artifacts and extraction-quality confidence reported when they mattered to trust in the result?
- Did `intake` avoid drifting into PRD, execution planning, repo/docs structure design, or implementation-spec authoring unless explicitly requested?
- Were intentional single-file role boundaries supported without treating file selection alone as permission to mix purposes, while respecting intervention gates and keeping duplicate closeouts or pass reports out of explanation?
- If the real issue turned out to be ownership across files, was that boundary called out clearly and, if `$docs-structuring` was available and relevant, was it suggested as a better fit?

## Final Question
- If this skill runs again on a similar document, is the same composition cleanup unlikely to be needed again without new content drift?
