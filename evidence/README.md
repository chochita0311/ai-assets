# Improvement Evidence

This repository-level layer holds public, generalized improvement records for
shared AI assets. Records retain reusable knowledge, improvement questions,
evidence limits and work history. A planned check or synthetic example is not
an observed success. Runtime assets, harness contracts, shared policies, and
skill instructions remain with their owners under `agents/`, `harness/`,
`policies/`, and `skills/`; private originals remain private.

[Select a record](#select-records) by subject or improvement question.

## Ownership And Placement

| Current responsible asset owner | Record location |
|---|---|
| Portable harness role, flow, operation, workflow policy, profile or template | `evidence/harness/<component>/<record>.md` |
| Runtime adapter, shared instruction or prompt preset | `evidence/agents/<component>/<record>.md` |
| Common baseline, delegation or review policy | `evidence/policies/<component>/<record>.md` |
| Skill, skill resource or shared skill-maintenance concern | `evidence/skills/<component>/<record>.md` |

The domain and component identify the current responsible owner of the
improvement question. Placement does not identify its performer, originating
workflow or cause of an observed result; historical `subjects.kind` and
`subjects.key` do not select its folder. Keep one record per question. A
multi-subject question belongs to its primary responsible owner or a named
shared concern, with every subject retained in the record. Resolve unclear
ownership before placing a new record.

Under `evidence/skills/`, `skill-benchmark`, `skill-discovery` and
`skill-distribution` name maintenance questions shared across skill packages.
The owning record states whether the question has executed evidence, an
illustrative example or open work. When [planning a skill refinement](../skills/refine-skill/references/method.md#establish-the-baseline),
consult the relevant record for prior successes, failures and gaps. Use the
[feedback and revision procedure](../harness/policies/improvement-record-contract.md#feedback-and-revision)
to link new findings, including contrary results, to the revision used.
Distinguish a new judgment on a saved output from a fresh execution of the skill.
The [skill quality guide](../skills/SKILL-QUALITY.md) owns criteria shared
across skills. Each skill package owns its domain requirements.
For a runnable revision comparison, use the
[benchmark reporter and input format](../scripts/skill-benchmark-format.md).

Create directories only for actual records, without mirroring whole source
trees; the placement patterns do not declare records for every role or skill.
UI/UX evaluation criteria retain their existing policy sections.

Use the shared [record and exchange contract](../harness/policies/improvement-record-contract.md#public-record-placement),
[metadata schema](../harness/schemas/improvement-record.schema.json) and
[template](../harness/templates/harness-improvement-record.md). The four owner
domains use one format, lifecycle and ID space. This catalog is their only
public discovery list and owns no independent work state or rule authority.

## Validate Public Records

From the checkout root, run `uv run scripts/validate_evidence_records.py`.
For direct Python execution, install `jsonschema>=4.18,<5`, `markdown-it-py>=3,<5` and `html5lib>=1.1,<2`.
The read-only check validates metadata, required narrative headings in order,
public admission flags, links in the catalog's record table, and relation
identities. A catalog row links its visible record ID to its file. Inline
code or emphasis may style the ID, and a relative link may use dot segments
that resolve to the same file. Each required section needs text or an image
in its rendered Markdown. Empty HTML containers, comments and elements with the
HTML `hidden` attribute supply no visible content or attachment links.
Relative links and images in a record's rendered body must resolve when they
point into `evidence/`, including attachments owned by another component.
A linked directory may identify a collection. The check follows reference-style
links and checks the destination file of a fragment link. The owning grader
checks the contents of an attachment used for a verdict.
When both subject fields are given, it verifies SHA-256 against the original
historical Git blob even in a checkout with replacement refs. Exit 1
reports an error and exit 2 reports an unavailable
declared pin when there are no errors. Subjects without a complete pin are
counted separately. Source truth, disclosure fitness and behavioral judgments
still require review of the evidence described in each record.
This command exercises malformed records, attachment and catalog drift, and incorrect
historical hashes using the validator's declared dependencies.

```sh
uv run --with-requirements scripts/validate_evidence_records.py \
  python -B -m unittest discover -s scripts -p 'test_validate_evidence_records.py'
```

## Replay Recorded Cases

Use the [settlement-note instructions](skills/refine-skill/refine-skill-comparable-reruns.md#replay-the-settlement-notes)
or the [pricing handoff instructions](harness/harness-improvement/harness-improvement-adoption-review.md#replay-the-pricing-handoffs)
to regrade captured deliveries against their inputs. Both replays accept
`--receipt PATH` and `--json`. Exit 0 covers the checks implemented for the
selected receipt. Exit 1 reports a demonstrated disagreement or invalid evidence.
Exit 2 means a required input is missing with no known disagreement.

The harness record also describes how to reproduce the [historical installation](harness/harness-improvement/harness-improvement-adoption-review.md#reproducing-the-recorded-installation)
and the [operations registered in the decision plans](harness/harness-improvement/harness-improvement-adoption-review.md#reproduce-the-operation-revisions).
The shared [replay tests](../scripts/test_evidence_replay.py) exercise known
wrong grades, incomplete evidence and equivalent output formats. Run them from
the repository root.

```sh
uv run --with-requirements scripts/validate_evidence_records.py \
  --with-requirements evidence/skills/refine-skill/regression/replay_notes.py \
  python -B -m unittest discover -s scripts -p 'test_evidence_replay.py'
```

## Select Records

Filter by subjects and cues, then read applicability, readiness, evidence,
exclusions, counterevidence and independent work/knowledge/adoption states.
Finding a record neither assigns work nor adopts a rule. Query all relevant
domains when matching IDs or questions; an absent row does not prove that a
record is missing from the actual collection.

Current records have responsible owners in harness, agents, policies and skills.

| Record | Subjects | Title |
|---|---|---|
| [ir-code-quality-human-readability](policies/code-quality/human-readable-code-validation.md) | Code Quality, generated shared instructions | Human-readable code guidance and validation limits |
| [ir-result-preserving-performance](policies/code-quality/result-preserving-performance.md) | Evidence for Code Quality and `skills/clean-code` across database, filesystem, index and model work | Result-preserving aggregation, batching, cache lifetimes, inference stages and measured-path limits |
| [ir-clean-code-validation](skills/clean-code/validation.md) | `skills/clean-code`, `skills/refactor-plan` | Cleanup scope, independent editing comparisons, replayable cases, discovery boundaries and effectiveness limits |
| [ir-refactor-checkpoint-validation](skills/refactor-plan/checkpoint-validation.md) | `skills/refactor-plan` | Refactor checkpoint decisions, CI effects and carrying a verdict into an execution log |
| [ir-brand-direction-validation](skills/brand-direction/validation.md) | `skills/brand-direction` | First readings of competing layouts, color and typography reviews, reference curation, approved direction transfer and local discovery |
| [ir-design-deslop-validation](skills/design-deslop/validation.md) | `skills/design-deslop` | Inspectable DOM and component/whole-screen HTML review, disclosure inspection, exact or missing selections, partial adoption, retained details and false reports of loss |
| [ir-design-plan-validation](skills/design-plan/validation.md) | `skills/design-plan` | Approved visual work, distinct paths behind shared controls, asset dependencies and unresolved ownership |
| [ir-init-design-validation](skills/init-design/validation.md) | `skills/init-design` | Design-constitution and governance outputs across screenshots, measured HTML, responsive and theme-specific contrast, source/export ownership and recurring artwork |
| [ir-ui-atlas-validation](skills/ui-atlas/validation.md) | `skills/ui-atlas` | Selectable DOM canvas, same-label correspondence, return paths, workspace and feedback repairs, synthetic-response provenance and explicit refresh evidence |
| [ir-harness-improvement-adoption-review](harness/harness-improvement/harness-improvement-adoption-review.md) | Harness Improvement, run/evaluation templates, `skills/refine-skill` | Fixture installation replay, observation, pre-start cancellation, queued and running handoffs, interruptions, regrading and continuity across sessions |
| [ir-ui-choosing-review-conditions](policies/design-evaluation/choosing-review-conditions.md) | Design Evaluation, Interaction Evaluation, both reviewer roles and `skills/screen-alignment` | First inspection choices, region width, value ownership, same-count corrections and blocked input replay |
| [ir-ui-requested-control-rendering](policies/design-evaluation/requested-control-rendering.md) | Design Evaluation, `skills/screen-alignment`, painted glyphs and compact hosts | Requested controls, reference-state meaning, portable glyph coverage, scroll-end insets, rendered hit geometry, list/grid metadata and perceived card depth |
| [ir-change-impact-preservation](harness/execution-loop-governance/change-impact-and-preservation.md) | Delivery governance, Orchestrator, Builder and evaluator handoffs, capability and artifact closure | Actual impact paths, schema/user-state preservation and eligibility handoffs |
| [ir-ui-initialization-recovery-evidence](policies/interaction-evaluation/initialization-and-recovery-evidence.md) | Interaction/Design Evaluation, initialization, style readiness and recovery | Initialization, recovery and sufficient UI observations, including slow deep-link reloads and reduced-motion feedback |
| [ir-ui-state-transition-contracts](policies/interaction-evaluation/state-transition-contracts.md) | Interaction Evaluation, Design Evaluation, `skills/screen-alignment`, history and input ownership | Stateful controls, asynchronous hit targets, sampled states, deferred input, restored views, inline caret entry, query ownership, fresh-tab scope links and copy feedback lifetime |
| [ir-ui-native-host-evidence](policies/interaction-evaluation/native-host-evidence.md) | Interaction Evaluation, `skills/screen-alignment`, delivery and probe conditions | Native host, packaged lifetimes, unavailable-window gates, guarded OS input-method probes, reference-app input and scoped permissions |
| [ir-skill-distribution-contract](skills/skill-distribution/skill-distribution-contract.md) | `skills` | Open design work on skill adoption, synchronization and removal |
| [ir-skill-benchmark-prerequisites](skills/skill-benchmark/skill-benchmark-prerequisites.md) | `skills`, benchmark reporter | Two-family pilot, three paired design-skill tasks, blind grading of no-change decisions, artifact regrading, and evidence on grader validity, access to requirements, meaningful gain, regressions, missing observations, retries, run order and skill loading |
| [ir-refine-skill-discovery-validation](skills/refine-skill/refine-skill-discovery-validation.md) | `skills/refine-skill` | Native explicit and implicit selection, static audits and matched Korean and English handoff requests with an adjacent project skill |
| [ir-refine-skill-comparable-reruns](skills/refine-skill/refine-skill-comparable-reruns.md) | `skills/refine-skill` | Repeated handoff corrections, healthy controls, skill-present and skill-absent maintenance, and first notes from the delivered repairs |
| [ir-documentation-adaptive-review](skills/documentation/documentation-adaptive-review.md) | `skills/docs-structuring`, `skills/docs-shaping` | Documentation skill adaptive-review follow-up |
| [ir-documentation-content-role-validation](skills/documentation/documentation-content-role-validation.md) | `skills/docs-structuring`, `skills/docs-shaping` | Documentation content-role validation |
| [ir-context-freshness-independent-maintenance](skills/maintain-context-freshness/context-freshness-independent-maintenance.md) | `skills/maintain-context-freshness` | Independent context maintenance validation |
| [ir-context-freshness-disposal-validation](skills/maintain-context-freshness/context-freshness-disposal-validation.md) | `skills/maintain-context-freshness` | Context archive and deletion validation |
| [ir-pr-review-semantic-corpus](skills/gh-review-pr/pr-review-semantic-corpus.md) | `skills/gh-review-pr` | PR review semantic corpus and comparisons |
| [ir-pr-review-live-validation](skills/gh-review-pr/pr-review-live-validation.md) | `skills/gh-review-pr` | PR review controlled live validation |
| [ir-bounded-runtime-resource-validation](harness/runtime-evaluation/bounded-resource-lifetimes.md) | Contract/Functional Evaluator, queues, process and protocol boundaries | Bounded progress, close/exit ownership, canonical identity and measured-workload evidence |
| [ir-codex-review-challenger-validation](agents/codex/review-challenger-validation.md) | `review_challenger` and `research_worker` Codex role TOMLs, `skills/refactor-plan`, `agents/policies/harness/execution-loop-governance.md` | Codex Sol binding migration, review-challenger frozen inquiry, informed repair and runtime-validation limits |
| [ir-research-sadr-validation](skills/research-sadr/research-validation.md) | `skills/research-sadr`, research flow and governance, optional `research_worker` | Standalone/harness research, frozen inquiries, discriminating validation and matched-image reviewer handoffs |
| [ir-harness-mapping-v10-validation](harness/adoption/harness-mapping-v10-validation.md) | Harness adoption and record contracts, workflow governance | Mapping v10 preservation and consumer-validation limits |
| [ir-pr-description-concurrency-validation](skills/pr-descriptor/publication-concurrency-validation.md) | `skills/pr-descriptor` and its publication helper/tests | Pre-draft capture and publication concurrency validation |
| [ir-pr-description-draft-snapshot](skills/pr-descriptor/draft-snapshot-validation.md) | `skills/pr-descriptor` | PR draft validation on committed and proposed changes, including staged backfills |
| [hc-skill-trigger-example](skills/skill-discovery/skill-trigger-example.md) | fictional skill | Unexecuted example of explicit, implicit and out-of-scope requests |

## Maintain And Exchange

Use [Maintain Improvement Records](../harness/operations/harness-improvement.md#maintain-improvement-records)
for the owning record's question, evidence, work and outcome, then update its
catalog row. Retain resolved records for knowledge and history. Resolve
scattered notes into the matching record and remove absorbed documents within
authorized scope, without a separate follow-up list or compatibility copies.

Use the same operation's [export](../harness/operations/harness-improvement.md#export-common-experience)
and [import](../harness/operations/harness-improvement.md#import-improvement-records)
procedures. Private originals and private-to-public associations remain private;
public writes require semantic disclosure review. For authorized import/refresh
administration, use the **SOURCE-ONLY**
[adoption contract and current mapping](../harness/ADOPTION-GUIDE.md#export-mapping)
in the actual selected shared-source snapshot. This administrative reference is
not an ordinary runtime dependency or an additional selected payload file.
Import only selected records and their rows from this catalog, retaining
source/rendered provenance. Omit the catalog when no records are selected; a
skill record does not install its skill. Unselected relationships remain IDs
with evidence limits. Local results return as reviewed feedback to a later source
revision; source updates do not establish installation or actual use.
