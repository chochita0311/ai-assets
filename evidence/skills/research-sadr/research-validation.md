---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-research-sadr-validation",
  "revision": 10,
  "audience": "public",
  "subjects": [
    {"kind": "skill", "key": "skills/research-sadr", "source_revision": null, "content_sha256": "48c96ccf26fe4b1b2a2ffd9506f2baeef51b6880b5919ec573abd6a15b6b785d"},
    {"kind": "harness", "key": "harness/flows/research.md", "source_revision": null, "content_sha256": null},
    {"kind": "harness", "key": "harness/operations/research-runner.md", "source_revision": null, "content_sha256": null},
    {"kind": "harness", "key": "harness/policies/research-governance.md", "source_revision": null, "content_sha256": null},
    {"kind": "harness", "key": "harness/policies/workflow-governance.md", "source_revision": null, "content_sha256": null},
    {"kind": "harness", "key": "harness/roles/orchestrator.md", "source_revision": null, "content_sha256": null},
    {"kind": "harness", "key": "harness/ADOPTION-GUIDE.md", "source_revision": null, "content_sha256": null},
    {"kind": "runtime", "key": "agents/adapters/codex/custom-agents/research_worker.toml", "source_revision": "637052038cba37118b087909d43e46f2c3b20d0c", "content_sha256": "142fbb50bca552c38b8ec862ac48e9dde7cfaa33df1100d811668f5e6a40b99d"},
    {"kind": "resource", "key": "agents/adapters/codex/README.md", "source_revision": null, "content_sha256": "459c312bf2f2b8c5fe770f0842610510c97db396097fb79ddbd9c1472809ba13"}
  ],
  "work": {"basis": "evidence-gap", "state": "open", "readiness": "waiting"},
  "knowledge": {"state": "candidate"},
  "evidence": {
    "kinds": ["static-observation", "generalized-private-observation"],
    "maturity": "comparable-rerun",
    "execution": "run",
    "coverage": "partial"
  },
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "implemented"},
  "relations": {"related": ["ir-harness-mapping-v10-validation", "ir-codex-review-challenger-validation"], "supersedes": []}
}
---

# Research SADR standalone and harness validation

## Context And Applicability

What evidence supports standalone and harness-mediated independent research,
including the optional `research_worker`, and what remains unverified? This
single acceptance question belongs to the primary method owner,
[research-sadr](../../../skills/research-sadr/SKILL.md). Harness and runtime
subjects remain in this record because loading, delegation and observed
activation affect that question; the same events are not separate evidence in
multiple owner folders.

The implemented method serves open questions in general domains: framing the
decision, finding useful alternative explanations and methods, inspecting raw
evidence, testing claims, adjudicating criticism and reporting a supported
answer or justified null finding. It works without a harness, a particular tool
or an independent worker; a narrow lookup or small defined correction does not
require this research process. A missing capable independent actor permits
explicit self-review while any acceptance requiring that independence stays
open. These are current method duties, not claims of demonstrated general
research effectiveness.

The method selects useful SADR dimensions rather than requiring all four:
Speed seeks lower time and cost while preserving needed quality and independent
checks; Altitude connects the requested artifact's outcome to needed tools,
materials and observable decision criteria without enlarging scope or authority;
Depth connects expert work, raw
material, methods/instruments and external checks; Range transfers useful
methods from other fields only with their assumptions and data conditions.
Speed is optional, and speed alone establishes no truth. Ambitious goals do
not promise findings; failures and limits must remain grounded in evidence.
Better results need not mean a larger scope or more deliverables.

The [research flow](../../../harness/flows/research.md),
[runner](../../../harness/operations/research-runner.md),
[research governance](../../../harness/policies/research-governance.md),
[shared workflow governance](../../../harness/policies/workflow-governance.md)
and [orchestrator](../../../harness/roles/orchestrator.md) retain sequence,
invocation, lifecycle, shared authority/resources and primary control. They
consume the complete pinned method at `docs/agents/methods/research-sadr/`
under the [adoption contract](../../../harness/ADOPTION-GUIDE.md#optional-research).
A discovered global skill of the same name does not substitute for that local
package. Harness Improvement is independently selected, and research does not
require delivery artifacts for each hypothesis. The
[Codex adapter](../../../agents/adapters/codex/README.md#research_worker-optional)
owns the optional binding and installation. None of these delegates the
primary's scope, authority, persistence, integration or final acceptance decisions.

Actual caller or environment limits remain binding in their recorded scope;
retain each limit's source. Agent estimates are revisable planning checkpoints,
not automatic whole-task stopping or quality-FAIL criteria. The primary may revise its
own allocation within existing authority and actual caps, with reasons and
expected information gain, without approval solely for changing that estimate;
a critic may challenge its adequacy. Cumulative usage, pending commitments and
closeout capacity carry across sessions and runs. Sufficiency depends on
evidence, material unresolved concerns, information value and acceptance. A
query ceiling stops further queries, not other permitted analysis, and a
worker's return boundary does not establish whole-task completion. These
existing [resource rules](../../../harness/policies/workflow-governance.md#resource-governance)
remain distinct from the historical trial limits below.
Further passes need useful new information or a material unresolved concern;
the same evidence and method do not justify endless repetition.

## Evidence And Evaluation

### Evidence basis and identity

This record draws on private executions and inspection of the public source
contracts. Early trials used synthetic research inputs. The later application
audit used frozen product evidence, and the visual reviewer examined four
rendered images. For the
earlier synthetic trials, retained conversation and handoff reports describe the
observations; original task-owned trial logs and fixtures were removed after
their prior audit and recovery purposes ended. The later application audit below
retains its frozen sources, fixtures, raw results and review registers in private
archives. This record does not reconstruct the deleted logs or expose private
identities, source paths, hashes, traces or their associations. Readers can
inspect the current contracts but cannot independently replay these executions
from this record.

The header identifies the skill and adapter guide after the December 20
closeout edits. Both were uncommitted when checked. The paired comparison
used the earlier candidate identified below. The worker identity in the
header covers the December 20 runs. The harness subjects span changing
sources without a single verified revision and digest.
Earlier trials retain their original evidence, including historical input
and installation checks. Those checks do not constitute a public import
manifest. The highest stage before revision 7 was `fresh-forward-test`.
Only the paired synthetic executions below reach `comparable-rerun`.
Future acceptance checks are excluded. Overall Evidence Coverage remains
**partial**.

### Early method and resource trials

The first implementation phase reports separate author/refine review, general
research tasks and temporary adoption/resume checks, including passing
source/task checks within their reported scope and partial overall coverage.
One research trial exceeded
its **1,440-second** trial limit by **25.2 seconds**. Its strict aggregate
**FAIL** remains, separately from useful findings. An indirectly exposed research
fixture and a harness finish instruction also limit the independence and
intervention claims for that phase. The limit is test history, not a default
research cap; later planning rules do not erase the failure. These observations
do not establish comparative improvement, stability or enforced timeouts.

Later general-domain tasks observed continued research and validation after an
agent-set estimate, and continued local analysis after an actual query limit
prevented further queries. Research arithmetic was independently reproduced.
A predeclared rubric's particular visitor/operating-hours calculation was
absent from the producer output and remains an unmet rubric detail. The task
and method did not require that exact formula and the producer supplied other
relevant analysis, so rubric over-specification is distinct from a demonstrated
task failure. Reused synthetic data, self-review, no earlier-version control
and incomplete independent visibility into full context/tool history prevent
claims of general stability, comparative benefit, quota enforcement or successful
independent research-reviewer operation from these tasks.

### Local method loading

Two fresh-context producers followed frozen research-only and
research-plus-improvement consumer payloads through their entry points,
runner, common control, governance and local method. Both analyzed the same
synthetic ticket data. The reports distinguished files checked only by hash
from files recorded as semantically read; the primary separately checked
recorded hashes, payload immutability and arithmetic. The analyses separated
an increased overall average from improvement within difficulty groups,
adjusted for case composition, considered alternatives and causal limits, and
proposed a next observation.

Both paths ran without additional delivery artifacts or a global skill install.
An unconfigured private Improvement binding did not block research; no stored
experience or source-change effect was claimed. Investigation, criticism and
judgment within each run were **self-review**, despite the fresh producer
contexts. The trials did not establish an independent internal reviewer, new
validation sample, full tool trace, actual model binding, OS isolation or
general research utility. Each producer received one progress-status
intervention; initial outputs and later expression improvements remained
distinguishable. The task was not changed after seeing results. No numeric
deadline or cost cap was supplied or added after seeing results, and unmeasured
usage remained unknown. This supports local
payload use, not real consumer rollout or comparative efficacy.

### Fresh research, criticism and informed correction

A later frozen-source audit ran standalone research and a **13-file
research-only consumer payload** in separate fresh contexts. A critic initially
saw only raw evidence; a separate adjudicator later received the results. The
adjudicator found a confusion between **processing time and whole-visit time**
and returned it to the authors. Both research paths then reanalyzed changed
staffing data, updating affected conclusions while preserving initial
observations, counterevidence and history.

The retained audit reports static **PASS** and executed behavior **PASS WITH
SUGGESTIONS after correction**, with partial coverage. The initial exploration
and raw-evidence criticism are distinct from informed adjudication and
follow-up. This was package-direct standalone loading before the optional
runtime installation; a user-level discovery entry was not present at that
checkpoint. The existing named roles could leave ordinary independent research
at self-review fallback. That observation motivated an optional suitable research
binding, not mandatory permanent critics/judges or an expansion of the code
reviewer's role. The trial itself changed no reusable source or runtime setting
and did not establish real rollout, long-term usefulness or multi-agent superiority.

### Optional worker installation and observed activation

The subsequent source change added
[`research_worker`](../../../agents/adapters/codex/custom-agents/research_worker.toml)
and complete standalone-package discovery/installation guidance. That change
configured the worker for **`gpt-6.1-sol` / `max`**. The four method files, three
existing worker bindings and research flow/governance were unchanged by that
addition. The author and refinement reviews reported passing source-contract
checks, three skill validators, the renderer freshness check and seven
offline checks. These results do not establish runtime activation.

The private installation reports describe a regular-file worker copy in the
initial selected runtime home and a shared skill-discovery link to the maintained
source package. This is separate from harness adoption's pinned local method.
Fresh CLI trials observed explicit research invocation, selection of the research
role without the caller naming it, informed disputed-claim adjudication, and a
simple-question negative control. Later stdio event evidence exposed child
identity, start/completion, **`gpt-6.1-sol` / `max`**, actual child commands and
returns. That later trace supports those event trials only; it does not turn
earlier configuration or worker self-reports into independently observed runtime
facts. A missing cost source was neither replaced by another service nor used
to invent a cost conclusion.

The last original worker return omitted calculable raw-input hashes, describing
uncomputed values as unexposed. Its provenance-completeness check was **FAIL**.
The primary subsequently computed hashes matching the originally frozen inputs
and repaired the execution-evidence record: that **post-hoc repair passed**.
The original return still failed, and no corrected-worker rerun occurred in
that case. Numerical, causal, source-judgment and missing-source handling checks
passed with partial coverage. The defect concerns the response's source record,
not the entire installation or every research conclusion. The existing method
already required obtainable fingerprints, so this did not justify a duplicate
source rule.

A later correction covered an initially omitted **second approved runtime
home**. The source and both regular-file worker copies had equal SHA-256 values;
existing configuration, the other three workers and the shared skill package
were preserved. A new session in that second home observed simple-question
non-delegation, independent-research role selection, child start/completion and
**`gpt-6.1-sol` / `max`**. The child actually calculated two raw-file hashes and
the method-manifest hash in three successful commands. A separate verifier
passed 14 checks of fixed logs, files and hashes. This case's relevant checks
were **PASS**, but the caller explicitly reminded it to report source hashes
and distinguish uncomputed from inaccessible values. Those changed conditions
make it a separate case, not a comparable rerun, a reversal of the original
FAIL or evidence of general stability improvement.

Actual live app/connector use, enforcement of individual feature reductions,
complete hidden input/history visibility and long-term research quality remain
unverified. Role restrictions and configuration do not prove an independent OS
sandbox. Reasoning-context independence, method diversity, source independence
and untouched validation data remain separate; fresh contexts or same-data
recalculation do not establish all four.

### Later producer/consumer investigation with frozen repair rounds

A later generalized private application audit applied the complete SADR method
and required references from a fixed source snapshot. The primary framed
competing causes for broken text, reconstructed state and background execution;
source and runtime probes distinguished decoding, glyph coverage, cell width,
parser continuation and input ownership instead of treating one visual symptom
as a single encoding diagnosis. Reference application and dependency observations
were kept separate from assumptions about an installed engine.

Fresh bounded inquiries received frozen source and normative requirements before
prior reviewer conclusions. They returned source-backed candidates and requested
small discriminators; the primary performed implementation and actual tests.
Useful distinctions included an unopened model versus a focused browser cursor,
ordinary text flood versus unread automatic replies, and a never-reading peer
versus cooperative duplex progress. Repair rounds found integration defects in
previously proposed fixes. Each round retained its fixed input, first return,
contrary evidence and later adjudication; follow-up was informed confirmation,
not another independent discovery.

One normative contract included earlier delivery claims, and one reviewer briefly
consulted a live-tree reference outside the intended frozen packet. Those limits
were disclosed, the live outputs excluded from candidate evidence, and context
independence was not reported as complete. Full matching manifests did not erase
those exposures or prove an independent OS sandbox. A later timezone cause was
found by the primary, not retroactively credited to a fresh worker.

The product checks ran privately; this public projection and the related
[review-challenger account](../../agents/codex/review-challenger-validation.md)
are not public replays or separate independent support. The final scoped product
result passed with explicit environment limits after correction. No controlled
single-agent/multi-agent or old/new-method comparison established effectiveness,
universal stability or cost benefit. This audit supplies additional method-use
and adversarial-test evidence while leaving the broader acceptance and runtime
proof below open. The applied method files had obtainable fingerprints in the
private receipt; that does not fill the unknown historical fingerprints of the
earlier trials above.

### November 20 Sol binding migration

The shared adapter migration moved `research_worker` to `gpt-6.2-sol` / `max`
in both installed Codex homes. Checks in the migration turn covered
source-to-copy equality in both homes and the November 20 session's tool registry.
The earlier named CLI and stdio observations used `gpt-6.1-sol` / `max`.
The late adapter checks observed named `research_worker` execution at
`gpt-6.2-sol` / `max` in test sessions loading each home's installed bindings.
The synthetic counts and provenance checks support that bounded research
case. Connector access and general research acceptance remain open. The
shared adapter record owns the execution evidence and its limitations.
[Late named-worker verification](../../agents/codex/review-challenger-validation.md#late-named-worker-verification)

### An independent reading of matched surface samples

One named visual reviewer received four images covering a reference appearance,
a reported problem and two candidate corrections. The initial packet omitted
the exact method, role and input fingerprints required by the assignment. The
reviewer reported the missing information before examining the images. This
attempt produced no visual judgment.

The primary supplied the pinned method and role, the four image digests, the
permitted read scope and the review allowance. The same reviewer inspected the
four matched images without being told the primary's preference. The reviewer
then compared the two candidate corrections again in reverse order. One gave
the clearer outline and the other a stronger impression of a raised face. The
primary verified that the first implementation matched the latter candidate.
A later full-grid review by the owner changed the surface treatment. The
[design evidence](../../policies/design-evaluation/requested-control-rendering.md#perceived-depth-in-a-crop-and-in-the-full-grid)
records that decision and its separate browser comparison. The two readings
belong to the same completed handoff with one reviewer, method and worker
binding. The broader comparison remains open.

For this reading the reviewer verified the public Research SADR and Screen
Alignment inputs and the configured role at common-source revision
`b0d42dc12496ddba38a035daebe624b3b476f979`. Other inquiries in the same
session compared record metadata and the phases of a loading route. Corpus
counts established which fields distinguished records. Source tracing
identified waits that would need a browser witness. Neither method measured
reader success or the effect of the instructions. A separate code scout's
prediction about a link was only partly reproduced in a running tab. Following
the literal destination in a fresh tab exposed the rest of the state loss.
The historical unknowns elsewhere in this record retain their original scope.

### Comparing the decision and review checks

In earlier private work a user had to restate the operating conditions after
a narrower screening question displaced the intended comparison. In another
review the agent reported completion for the whole collection after
structural checks and selected reading left some content unexamined.
Other runs found useful alternatives, rejected mistaken criticism or
recovered after a handoff lacked method identifiers. These observations
motivate clearer instructions. They cannot isolate the method from the
surrounding workflow or estimate failure rates.

The [method](../../../skills/research-sadr/SKILL.md#investigate-and-revise)
now checks an interim finding against the requested decision and subsequent
clarifications. For unexplored directions or a shared assumption, the
[exploration prompts](../../../skills/research-sadr/references/evidence-and-validation.md#finding-a-different-approach)
connect the desired outcome to an observable action, a transferable method or
a demanding test within scope. A whole-set claim distinguishes inventory,
substantive review and testing. Reassessment separates a missed issue from
a changed input. The [handoff](../../../skills/research-sadr/references/independent-inquiry.md#prepare-discovery-without-supplying-the-answer)
calls for checking required method and instruction identities before dispatch.

The baseline at `637052038cba37118b087909d43e46f2c3b20d0c` had
`package-v1` digest `f61d956a0c14c45a5a7c86a13228ef74683e7300fb0069b209314859847cb45e`.
The paired candidate was an uncommitted package with digest
`09659bb51f45dbc61350f1207b7997f3c81ad6709caa932009e66d09d3e03d54`.
The comparison ran in local Codex on macOS on December 20, 2026 (KST).
The primary froze each plan, its inputs and required checks before running
it. Each pair used the same synthetic input and local read-only analysis.
A fresh `research_worker` at the exposed `gpt-6.2-sol` / `max` setting ran
each version without the author's answer, the key, peer returns or later
intervention. Each worker planned one investigation and verification before
reassessing. No caller time or cost limit applied. The primary graded the
first final delivery against the inputs.
A gain required comparable exposure, a failed case becoming a pass, all
candidate checks passing and no loss on any previously passed check.
Missing deliveries would remain unassessed. Dispatch order varied by case.

- **Press schedule, baseline first.** Both workers recognized that the
  two-press pilot could not establish the effect of job order on one press.
  Three two-minute cards were due at minute six and three eight-minute
  posters at minute 26. The desk order finished three posters and no cards
  on time. Shortest first finished two posters and three cards on time,
  violating the requirement to preserve each class's count. Both workers
  refuted the objection that even one early card would cost a poster.
  Printing one card, all posters and then the remaining cards finished the
  last poster exactly on time. Of 720 orders, 144 met both class requirements
  and 36 of those achieved the constrained maximum of three timely posters
  and one timely card. Both workers limited the result to this batch.
- **Visitor guide, candidate first.** The supplied index reported six
  HTTP 200 responses. Across both exports, each worker checked nine of ten
  instructions and reviewed five cards in full. Four conformed, including
  the Clay cancellation card. The continuation gave a Clay pickup cutoff of
  16:00, conflicting with the 17:00 rule. The second instruction on the
  Glass cancellation card was unavailable. Both withheld full clearance and
  left that card's compliance open.

  The color trials measured only contrast. Both workers found three duplicate
  label pairs. The candidate counted 12 of 15 pairs with distinct labels,
  rising to 15 with material and station in each label. The baseline verified
  six unique revised labels. Both proposed testing whether readers select
  the right card and find the right instructions. The two materials share
  the same rules at each station, so both workers also considered maintaining
  shared station instructions. No reader study was available. The candidate
  corrected a parsing error before delivery. This case resembles the catalog
  example in the revised method.

A separate plan tested resumption from a supplied trial and amendment,
candidate first. With the same staffing, choosing B over A required
a strictly higher projected total of bikes returned to owners by Friday and
no loss for either job type. Both workers separated returns from repair
completion and applied each route's rates to the planned 80 tune-ups and
20 rebuilds.

- **Original trial.** The raw difference of 22 returns compared different job
  mixes. At the planned mix, A projected 72 tune-ups and 12 rebuilds returned
  on time (84 total), and B projected 76 and 12 (88 total). Both workers
  found that the original recommendation of B satisfied both conditions even
  though the original estimate overstated the gain by 18 bikes.
- **Amended trial.** Two B rebuilds had been collected on Saturday. Correcting
  those entries in the same trial left repair counts unchanged and reduced B's
  projected advantage from four to two. B still led 86 to 84 overall, but
  rebuild returns fell to 10 against A's 12. Both workers now recommended
  A for the planned intake. The baseline also flagged the gap between
  completed repairs and owner collection and left its cause open.

**Case result.** Each version passed 2/2 first deliveries in the initial
plan and 1/1 in the separate continuation plan. All four required checks per
case held for both versions, with no retries or unassessed cases. The primary
recomputed the schedule, line coverage, label pairs and projected counts.
These results show no gain or regression on the planned outcomes. One attempt
per version per case cannot establish equivalence or stability.

**Static result at comparison time.** Package, metadata and internal link
checks passed. The discovery link then resolved to the paired candidate.
A separately pinned consumer still matched the baseline. Neither observation
establishes a reload in an existing session.

The execution records showed the assigned method and both references in all
six runs. All workers received verified identities from the primary, so these
runs cannot establish whether an unassisted sender would supply them. The
primary graded its own cases. The study did not test automatic selection,
live user corrections, sustained resumption across sessions or an ordinary
task without the skill.

**Resource observations.** These totals cover the three paired tasks per
version. Each outer execution request could start several shell invocations.
The runs overlapped, so summing worker durations does not measure elapsed
session time. Token totals include cached input and do not establish billed
cost.

| Version | Worker seconds | Outer execution requests | Shell invocations | Total tokens | Cached input tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 627.073 | 12 | 22 | 466,197 | 395,427 |
| Candidate | 518.963 | 14 | 19 | 524,461 | 458,626 |

The candidate continuation report counted four shell invocations where the
execution record showed five. The table uses the observed count. This error
falls outside the four decision checks. One run per case and version leaves
relative efficiency unresolved.

### Following changed requirements during resumption

After the paired comparison, a documentation review found that a qualitative
investigation could miss the reuse guidance when requirements changed. The
[entry point](../../../skills/research-sadr/SKILL.md#investigate-and-revise)
now directs the reader to [reassess earlier findings](../../../skills/research-sadr/references/evidence-and-validation.md#preserve-an-interpretable-result)
when inputs, assumptions, methods, criteria or the environment change.
The adapter guide now points to this record from its optional worker entry.
The discovery link resolved to the later method identified in the header.
The separately pinned consumer remained at the baseline. The paired grades
and resource observations apply only to the earlier comparison.

A separate December 20 `fresh-forward-test` used the later method and a
synthetic theater program. A fresh `research_worker` at the same exposed
setting received the entry point and source texts without a preferred
answer. The execution record shows the entry first, then both references.
The primary checked the first answer against the four complete blurbs,
applying each edition's rules to both versions of the text.

The first edition required a venue and a performing group in each body.
The worker correctly found three eligible blurbs despite a note clearing
all four. West already lacked a venue. The unchanged North and West texts
both lacked the newly required performance language. South still named the
language, but its replacement text dropped the venue. Only East remained
eligible. This one case passed.
It had no earlier-version control and cannot isolate the effect of the link
or establish reliable resumption across sessions.

## Work And Acceptance

The source implementation is complete within its reported scope; broader
research acceptance remains **open**, **waiting** for a selected new consumer or
runtime target, or genuinely new comparative evidence. No runtime run, performer,
deadline or future budget is assigned by this record. It does not schedule
research, install anything or require a standing judge. The primary resolves
the selected target, authority, evidence access, actual limits and suitable
actors before dependent execution under the existing owners.

For an authorized new target, perform one bounded acceptance assessment: fix the
question, inputs, method and instruction revisions **and** fingerprints, record
source/import/installed/used identities, actual actor and exposed binding/history,
tool access, resource use and enforcement limits. Verify the complete local
method or requested discovery path, then select controls appropriate to the
remaining claim: alternative framing in answer-isolated exploration; a
legitimate null challenge and a false critique; informed adjudication with both
sides' evidence; changed-input reanalysis preserving history; actual resource
limits versus planning estimates; a simple-question non-delegation control;
obtainable source fingerprints and an honestly reported missing source. If
approved connector-only evidence is part of the target, observe that actual
access instead of inferring it from inherited configuration. Keep each result
and coverage gap explicit. These checks remain pending for any new target.
For the revised method, the next useful observation is a longer investigation
where the user clarifies the goal after an initial result. Compare whether the
first subsequent decision honors that clarification without another prompt.
Check an independently prepared handoff for missing identities and retain a
narrow lookup as a control for unnecessary work.

A comparative-effect claim requires a separately authorized comparison with
fixed question, materials, constraints, model/tool access, applicable instructions
and total resource accounting. Compare single-context review, fresh criticism
and criticism plus adjudication only where those conditions make the comparison
meaningful. Predefine task-specific criteria for valid omissions, false positives,
unnecessary revisions, decision-relevant insights, repeated user prompting and
time/token/tool/cost use; disclose measurement limits and changed conditions.
Do not infer the value of independent contexts from unequal configurations or
reuse exploration material as untouched validation. No improvement rate or
default research budget is established by the historical trials.

Close only the selected acceptance scope when its required evidence and controls
pass, or retain an explicit partial/no-change/withdrawal decision with its reasons.
Missing independence or a required source stays an acceptance gap. Preserve
original failures and historical usage; newer success with changed inputs does
not erase them. Revisit affected conclusions after method, binding, tools,
permissions, inputs or assumptions change, or when contrary outcomes arrive.

## Outcome And Reuse

The bounded evidence supports that the method was used standalone and through
local harness payloads, that criticism and informed adjudication corrected a
material measurement distinction, and that local 6.1 Sol trials observed
named worker activation. Later [adapter checks](../../agents/codex/review-challenger-validation.md#late-named-worker-verification)
observed `research_worker` at `gpt-6.2-sol` / `max` in one isolated session
per installed home with synthetic inputs. Those sessions excluded normal
user instructions and connectors. They leave ordinary use and enforcement
of worker permissions unverified.

A useful provisional lesson is to keep source completeness, installed-copy
equality, activation, response provenance and research efficacy as separate
checks. The original missing-hash FAIL and later reminded PASS show why
an installation or narrow numerical success cannot stand
in for complete provenance or stable behavior. The retained reports support
these scoped observations; unavailable raw replay material and the stated
interventions limit confidence beyond them.

The baseline and the first candidate both passed the two initial cases and
the separate continuation case. A later revision passed one qualitative
resumption check without a paired control. The primary retained the source
edits because they make the relevant checks explicit at the points where
earlier decisions and handoffs went wrong. The implementation status applies
only to those method instructions. General efficacy, reduced long-term
prompting, real consumer rollout and full runtime enforcement remain
unassessed. The paired cases establish no general advantage. The
optional adapter and harness retain their own contracts.

The primary reviewed this public projection for reusable meaning, complete
qualifications, standalone reading and exclusion of private identities, paths,
source hashes, traces and revealing relationships. Public fitness is approved;
separate human case acceptance is not requested. The canonical record is
`evidence/skills/research-sadr/research-validation.md`, listed once in the common
catalog. Its related mapping record owns the distinct consumer-compatibility
question; a linked event is not additional independent evidence. Record admission
establishes neither external publication nor consumer refresh. Historical local
activation remains limited to the cases above. Original trial scratch was already
removed; retained generalized observations have no durable temporary-path dependency.

Revision 2 retains the earlier method, worker-installation observations, failures
and open comparative acceptance. It adds one later observed investigation with
honest independence, caller-budget and repair-round boundaries. Revision 2
made no skill, research governance, runtime binding or installation changes. Public
fitness was reviewed by the primary for standalone meaning and disclosure;
source integration alone establishes no public reproduction or guidance effect.

## History

- **2026-11-02 — revision 1:** Prepared one research-acceptance record from
  retained reports of method, local-payload and optional-runtime trials. Preserved
  the early 1,440-second bound failure, self-review versus fresh/informed stages,
  metric correction and changed-input reanalysis, original missing-hash failure,
  post-hoc repair and later reminded success as distinct observations. Recorded
  partial coverage and waiting follow-up without assigning execution. This
  migration is not a new trial, comparable rerun, public replay or evidence of
  general research improvement; it does not supersede the contrary outcomes.

- 2026-11-12 — Revision 2. Added a later frozen application investigation, discriminating runtime checks and informed repair rounds. Preserved initial-review exposures, primary discovery, earlier failures and all open acceptance states; no source-method or binding change.

- 2026-11-12 — Revision 3. Scoped the deleted-log statement to the earlier synthetic trials and clarified private archival of the later application audit. Preserved historical deletion, unknown historical fingerprints and the public-replay limit; no new execution or state change.

- 2026-11-20 — Revision 4. Clarified when the original worker binding was
  configured and linked the shared record of the 6.2 Sol migration and late
  named checks. Preserved the separate scope of earlier checks and named runs.

- 2026-12-06 — Revision 5. Added a bounded visual-reading handoff with an unassessed first attempt and a completed retry. The open method comparison and historical provenance limits remain.

- 2026-12-06 — Revision 6. Clarified the scope of the reader's result after the owner reviewed the repeated surface in context. The method comparison stays open.

- 2026-12-20 — Revision 7. Recorded the decision, coverage and handoff issues
  behind the method edits. Added paired first deliveries on two synthetic
  tasks and a separate continuation check. Preserved the earlier failures
  and the open question of long-term effect.

- 2026-12-20 — Revision 8. Reconciled the decision criteria, case findings
  and resource units with the same six first deliveries. Preserved both
  named worker observations in the outcome. Added a separate qualitative
  test after linking the reuse guidance from the skill entry. The paired
  plans keep their original denominators.

- 2026-12-26 — Revision 9. Narrowed the installation evidence to checks
  relevant to the research worker and skill. The observed executions and
  their original source identities remain unchanged.

- 2026-12-26 — Revision 10. Preserved the historical offline check count
  and distinguished the November 20 registry observation from subsequent
  named execution.
