# Improvement Evidence

This repository-level layer holds public, generalized improvement records for
shared AI assets. Records retain reusable knowledge, improvement questions,
evidence limits and work history. A planned check or synthetic example is not
an observed success. Runtime assets, harness contracts, shared policies, and
skill instructions remain with their owners under `agents/`, `harness/`,
`policies/`, and `skills/`; private originals remain private.

[Select a record](#select-records) by subject or improvement question, or
[review prior decisions](#review-prior-decisions) in the ai-assets checkout.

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
To compare judgments already recorded for two revisions, use the
[benchmark reporter and input format](../scripts/skill-benchmark-format.md).

Create directories only for actual records, without mirroring whole source
trees; the placement patterns do not declare records for every role or skill.
UI/UX evaluation criteria retain their existing policy sections.

Use the shared [record and exchange contract](../harness/policies/improvement-record-contract.md#public-record-placement),
[metadata schema](../harness/schemas/improvement-record.schema.json) and
[template](../harness/templates/harness-improvement-record.md). The four owner
domains use one format, lifecycle and ID space. This catalog is their only
public discovery list and owns no independent work state or rule authority.

## Review Prior Decisions

Run the commands on this page from the **ai-assets Git checkout**. A harness
import brings selected records and their catalog entries. It does not install
these scripts or the source history. In a consuming project, read the selected
records directly and check their applicability to the local task.

The read-only [review command](../scripts/review_evidence.py) validates the
collection before filtering. The first example lists open and active work,
including waiting and blocked items. Omit `--open` to include earlier
resolutions and reference material.

```sh
uv run scripts/review_evidence.py --domain skills --open
uv run scripts/review_evidence.py --subject skills/docs-shaping --details
uv run scripts/review_evidence.py --record ir-refine-skill-comparable-reruns
uv run scripts/review_evidence.py --since HEAD --json
```

- `--domain` selects the current owner. `--subject` searches declared keys
  across owners, including descendants and the package containing a named skill
  file. `--record` and `--details` show the record's Work And Acceptance and
  Outcome And Reuse sections. Read its Evidence And Evaluation for the actual
  test conditions. A record can contain later observations about other versions.
  After a move, search the historical and current subject keys separately
  or browse the [catalog](#select-records). For example, review policies
  appear under both `agents/policies/review/` and `policies/review/`.
- `--since COMMIT` uses the net Git diff to the working tree, with both
  sides of moves and nonignored untracked files. It selects records by
  changes to subject paths, the records themselves and directly
  linked evidence files or directories, including internal symlinks on the
  path and their destinations.
  A broad key such as `skills` leaves changed paths visible among those
  without a specific match in the selection.
  Inspect those paths, indirect consumers, renamed keys and shared graders
  separately. Git filters and line-ending normalization can hide raw byte
  differences. Omit `--since` to compare all selected digests. An empty
  selection cannot establish absence of impact.
- `match` and `different` compare the declared digest with current bytes
  under the encodings below. `unknown` means the record has no digest.
  `unavailable` means a recorded digest lacks a comparable current source.
  JSON includes the recorded identity, the current file or `package-v1`
  digest when compared, the matching encoding and historical pin gaps across
  the collection. A legacy match can differ from the current `package-v1` value.

Start with the last applicable decision and its reopening conditions. Trace
each change to the affected checks, including previously successful cases.
Reuse a result only where the artifact, inputs, grader and relevant conditions
still match. Regrade retained outputs when they settle a question. Keep the
historical results and denominator when new evidence changes acceptance.
Follow the [repeat review rules](../skills/refine-skill/references/method.md#stop-and-report)
for missing evidence and explicit replay requests. A match or recorded
readiness alone grants no authority to run, close or adopt anything.

### Fingerprint A Skill Package

In the ai-assets checkout, the following command prints a `package-v1`
digest for a working-tree package with a root `SKILL.md`.

```sh
uv run scripts/review_evidence.py --fingerprint skills/docs-shaping
```

The command includes regular tracked files still present and nonignored
untracked files. A Git revision covers the regular blobs in that tree.
Symlinks and submodules are unsupported.
Hash each file's exact bytes with SHA-256, map its package-relative POSIX path
to its lowercase hexadecimal digest, then hash the UTF-8 bytes of Python
`json.dumps(mapping, sort_keys=True, separators=(",", ":"), ensure_ascii=True)`
without a trailing newline. Record a source commit only if it identifies the
tested bytes. The fingerprint command is independent of record validation.

Earlier records keep their declared identities. The [comparator](../scripts/evidence_subjects.py)
also recognizes Python's default JSON spacing, sorted path/NUL/digest/newline
entries and two-space indented JSON with package-name-prefixed paths and a
final newline. Individual files use SHA-256 of their bytes.

## Validate Public Records

From the ai-assets checkout root, run `uv run scripts/validate_evidence_records.py`.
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
historical Git blob or [skill package tree](#fingerprint-a-skill-package)
even in a checkout with replacement refs. For valid invocations of either
collection command, exit 1 reports an error. Exit 2 reports an unavailable
declared pin when there are no errors, even if the affected record falls
outside the selection. Subjects without a complete pin are counted separately.
Source truth, disclosure fitness and behavioral judgments still require
review of the evidence described in each record.

Run the evidence tests to exercise malformed records, attachment and catalog
drift, historical hashes, change selection and replay controls.

```sh
uv run --with-requirements scripts/validate_evidence_records.py \
  --with-requirements evidence/skills/refine-skill/regression/replay_notes.py \
  python -B -m unittest discover -s scripts -p 'test_*evidence*.py'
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
wrong grades, incomplete evidence and equivalent output formats. The
[evidence test command](#validate-public-records) includes them.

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
| [ir-refactor-checkpoint-validation](skills/refactor-plan/checkpoint-validation.md) | `skills/refactor-plan`, `skills/clean-code`, evaluation template | Refactor checkpoints, CI effects, execution logs and a replayable review across a challenge and repair |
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
| [ir-workflow-context-handoff-review](skills/workflow-context-sync/handoff-review.md) | `skills/workflow-context-sync`, context freshness, both documentation skills and the sync-context-docs preset | Separating handoff completion from review before an edit, with four version combinations and a checklist removal comparison |
| [ir-context-freshness-independent-maintenance](skills/maintain-context-freshness/context-freshness-independent-maintenance.md) | `skills/maintain-context-freshness` | Independent context maintenance validation |
| [ir-context-freshness-disposal-validation](skills/maintain-context-freshness/context-freshness-disposal-validation.md) | `skills/maintain-context-freshness` | Context archive and deletion validation |
| [ir-pr-review-semantic-corpus](skills/gh-review-pr/pr-review-semantic-corpus.md) | `skills/gh-review-pr` | PR review semantic corpus and comparisons |
| [ir-pr-review-live-validation](skills/gh-review-pr/pr-review-live-validation.md) | `skills/gh-review-pr` | PR review controlled live validation |
| [ir-bounded-runtime-resource-validation](harness/runtime-evaluation/bounded-resource-lifetimes.md) | Contract/Functional Evaluator, queues, process and protocol boundaries | Bounded progress, close/exit ownership, canonical identity and measured-workload evidence |
| [ir-codex-review-challenger-validation](agents/codex/review-challenger-validation.md) | `review_challenger` and `research_worker` Codex role TOMLs, `skills/refactor-plan`, [current code challenge policy](../harness/policies/execution-loop-governance.md#independent-code-challenge) | Codex Sol binding migration, review-challenger frozen inquiry, informed repair and runtime-validation limits |
| [ir-research-sadr-validation](skills/research-sadr/research-validation.md) | `skills/research-sadr`, research flow and governance, optional `research_worker` | Standalone and harness research, matched-image handoffs and paired method checks for decision scope, coverage and resumption |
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
