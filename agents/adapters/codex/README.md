# Codex Runtime Adapter

## Purpose
- Install a self-contained, meaning-preserving response baseline across personal sessions, including repositories without the harness.
- Install common code quality guidance that uses project rules, actual versions, and existing quality tools across personal sessions.
- Adapt the shared competence-first delegation policy to a personal Codex runtime.
- Keep stable role names separate from replaceable model bindings.
- Provide installable custom-agent files and install the shared, model-neutral managed regions into the global Codex `AGENTS.md`.
- Provide an optional research worker and a separate local-discovery path for the complete research method package.
- Import applicable personal guidance and generic environment and machine templates from the shared instruction library.
- Provide an optional operator-context recognition hook without moving repo-local continuity policy into the personal runtime.
- Provide a root-only, read-only lifecycle audit and a terminal-native weekly runner without making the audit a source of replacement authority.

## Ownership
- [Response Clarity And Meaning Preservation](../../../policies/baseline/response-clarity.md) owns the platform-neutral response policy, preservation checks, examples, and sources.
- [Code Quality](../../../policies/baseline/code-quality.md) owns platform-neutral guidance on project conformity, simplicity, official documentation, and verification evidence.
- [Competence-First Delegation](../../../policies/competence-first-delegation.md) owns the platform-neutral policy.
- [Operator Briefing And Review Receipts](../../../harness/policies/operator-briefing-and-review-receipts.md) owns detailed continuity triggers, output semantics, and non-interference rules.
- [Operator Briefing Template](../../../harness/templates/operator-briefing.md) owns the non-persistent response scaffold.
- [custom-agents/](custom-agents/) owns the canonical Codex custom-agent files and their concrete model bindings.
- [Research SADR](../../../skills/research-sadr/SKILL.md) owns the research method and independent-inquiry protocol; the optional worker loads the exact package selected by the primary.
- [profiles/](profiles/) owns canonical non-interactive root-agent profiles and their concrete model bindings.
- [Shared runtime instructions](../../instructions/standard.md) are the generated, model-neutral delivery bundle: self-contained response and code quality baselines, delegation routing, and conditional operator-context recognition. Policy documents own its marked rules; this adapter owns Codex installation. The bundle does not install the detailed repository continuity policy.
- [Shared Local AI Instructions](../../instructions/README.md) owns bundle generation and the reference library and import guide for personal, environment-specific, and PC-specific guidance. Its selectable personal preferences are distinct from the managed common blocks.
- [model-binding-audit.md](model-binding-audit.md) owns the read-only, CLI-first model-lifecycle audit contract.
- [run-model-binding-audit.sh](scripts/run-model-binding-audit.sh) owns the canonical terminal runner. [The LaunchAgent template](launchd/model-binding-audit.template.plist) and [its renderer](scripts/render-model-binding-launchagent.py) define portable schedule behavior; generated machine-local plists own only installation paths and approved local settings.
- Shared instruction blocks and copied runtime TOMLs under a Codex home are installed views of these sources. Actual personal, environment, and machine settings remain in the destination `AGENTS.md`.

## Official Codex References
- [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents): custom-agent locations, required fields, model precedence, inherited permissions, capability reductions, and delegation behavior
- [Build skills](https://learn.chatgpt.com/docs/build-skills): complete local skill packages, discovery locations, symlink support, and explicit or implicit invocation
- [Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md): global and project instruction discovery
- [Models](https://learn.chatgpt.com/docs/models): recommended models, special-purpose models, and deprecation guidance
- [Codex changelog](https://learn.chatgpt.com/docs/changelog): model launches and lifecycle announcements
- [Profiles](https://learn.chatgpt.com/docs/config-file/config-advanced#profiles): standalone `$CODEX_HOME/<name>.config.toml` layers selected with `--profile`
- [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode): `codex exec` usage for scripts and scheduled jobs

Recheck these references before adopting a future configuration-format change; custom-agent authoring may evolve independently from this adapter.

## Package Shape

```text
agents/adapters/codex/
├── README.md
├── model-binding-audit.md
├── custom-agents/
│   ├── evidence_scout.toml
│   ├── bounded_verifier.toml
│   ├── review_challenger.toml
│   └── research_worker.toml
├── profiles/
│   └── model-binding-audit.config.toml
├── scripts/
│   ├── run-model-binding-audit.sh
│   └── render-model-binding-launchagent.py
└── launchd/
    └── model-binding-audit.template.plist
```

## Source-To-Target Mapping

| Repository asset | Runtime target |
|---|---|
| `../../instructions/standard.md` (generated from policy owners) | managed block inside `<codex-home>/AGENTS.md` |
| applicable guidance from `../../instructions/` | selected rules merged into the destination `AGENTS.md` after comparison |
| `custom-agents/evidence_scout.toml` | regular-file copy at `<codex-home>/agents/evidence_scout.toml` |
| `custom-agents/bounded_verifier.toml` | regular-file copy at `<codex-home>/agents/bounded_verifier.toml` |
| `custom-agents/review_challenger.toml` | regular-file copy at `<codex-home>/agents/review_challenger.toml` |
| `custom-agents/research_worker.toml` | optional regular-file copy at `<codex-home>/agents/research_worker.toml` |
| `../../../skills/research-sadr/` (complete package) | optional package-directory symlink or complete copy at `~/.agents/skills/research-sadr/`; see [Standalone Research Skill](#standalone-research-skill) |
| `profiles/model-binding-audit.config.toml` | regular-file copy at `<codex-home>/model-binding-audit.config.toml` |
| `scripts/run-model-binding-audit.sh` | executed in place by the installed LaunchAgent |
| `launchd/model-binding-audit.template.plist` | rendered machine-local file at `~/Library/LaunchAgents/<approved-label>.plist` after approval; never a symlink to the template |

Preserve unrelated personal content in the global `AGENTS.md` and `config.toml`. Merge shared runtime policy only through its marked regions; use the [personal instruction import guide](../../instructions/README.md) for other applicable guidance. Install approved TOMLs individually as regular-file copies and keep the target `agents/` directory locally owned so unrelated local agents can coexist.

The audit runner executes from its canonical path under `scripts/`; it is not copied into a runtime home.

Existing installations that link an old machine-specific plist require a separately approved local-file migration before that source is retired. Preserve the installed label, schedule, model binding, and paths unless their change is also approved; see [Installation And Operation](model-binding-audit.md#installation-and-operation).

This mapping installs personal runtime assets only. It does not export the shared operator policy or template into a consuming repo. Follow [Agent System Adoption Guide](../../../harness/ADOPTION-GUIDE.md) for that repository-local installation.

## Worker Permissions

Custom agents inherit the parent session's sandbox, approval policy, provider and MCP servers. A custom-agent `sandbox_mode` declaration does not create an independent permission boundary in current clients. Existing worker files retain their legacy declarations; the read-only or non-editing labels describe their role instructions, not separately enforced sandboxes. Root profiles and the parent session remain the owners of actual permission settings; see the [official permission and custom-agent rules](https://learn.chatgpt.com/docs/agent-configuration/subagents#approvals-and-sandbox-controls).

Supported per-agent feature reductions can disable capabilities such as apps, plugins, memories and permission requests. They do not establish that every inherited tool is read-only. If an assigned task requires enforced read-only isolation, resolve an adequate parent or separate execution boundary before admitting the task; do not claim that a non-editing prompt supplies that guarantee.

## Model Binding Lifecycle

The `model` value in each custom-agent or root-profile TOML is the sole canonical binding for that role. The global `AGENTS.md` section intentionally contains no concrete model names or binding table; it routes by stable worker role and competence constraints instead.

Codex loads the standalone custom-agent TOMLs, identifies each agent by its `name`, and uses its `description` as guidance for when to use it. Therefore, a model-name table in `AGENTS.md` is not required for worker discovery or role-based routing.

When a named worker has a different binding from the primary agent, invoke it with no inherited history or the smallest bounded recent-turn fork. A full-history fork inherits primary-thread behavior and can invalidate the custom binding before the worker starts.

Use [Controlled Migration After An Alert](model-binding-audit.md#controlled-migration-after-an-alert) as the single replacement procedure. Candidate evaluation, replacement approval, and post-install verification are distinct steps; approval to review a candidate does not authorize changing a live binding.

No shared-bundle regeneration or `AGENTS.md` merge is required for a model-only change. Update the owning policy and regenerate the bundle only when the durable routing policy itself changes.

Treat any of the following as a binding-review trigger:

- official deprecation, retirement, or availability changes
- a named invocation returning unavailable or selecting a different actual model
- a new model generation that plausibly fits the worker's narrow role
- observed quality falling below the role's competence floor

A trigger starts evaluation; it does not authorize automatic substitution. Keep the existing binding until the candidate passes the role-specific smoke test and the user approves replacement, then follow the canonical procedure.

Use [model-binding-audit.md](model-binding-audit.md) for the CLI-first weekly detection workflow. The audit reports candidate drift; it never edits a TOML or treats a similarly positioned lightweight model as an automatic successor.

## Installation Boundary

This package does not install itself automatically. Installation changes personal runtime state and should occur only after explicit approval.

A custom-agent loader reported `Too many levels of symbolic links (os error 62)` for a symlink that ordinary file reads could resolve. This adapter uses regular-file copies for custom-agent TOMLs and applies the same installation convention to root-profile TOMLs.

For an approved installation:

1. Merge only the approved marked blocks from the [shared bundle](../../instructions/standard.md) into each distinct target `AGENTS.md`. Treat response-clarity, code-quality, competence-routing, and operator-context as independent managed regions. For baseline-only installation, follow [Baseline Installation](#baseline-installation); worker and profile installation steps apply only when those assets are also in scope. For personal guidance, compare the destination with [Shared Local AI Instructions](../../instructions/README.md) and import the applicable rules. If one Codex home's `AGENTS.md` is already a symlink to another, update the resolved owner only once.
2. Create a locally owned target `agents/` directory when absent. Reconcile any existing directory symlink before installing worker files.
3. For each approved custom-agent or root-profile TOML, inspect the canonical source and destination. Resolve the ownership of any existing file or link and any local differences before replacement; do not overwrite unresolved changes. Capture the prior destination state for recovery, including file content, symlink target, or absence.
4. Stage a byte-for-byte copy of the canonical TOML in the destination directory, recheck the source and destination for concurrent changes, and atomically replace only the intended destination entry. When migrating a symlink, replace the link itself; never copy through it or modify its source.
5. Verify each installed TOML is a regular file, not a symlink, and matches the canonical source byte-for-byte or by content hash. Retain the captured destination state through runtime verification; remove task-owned staging and recovery artifacts once no longer needed.
6. Leave unrelated global instructions and configuration untouched.
7. Start a fresh Codex session.
8. Explicitly invoke each installed named worker and root profile once. Verify the actual model and reasoning settings, inherited worker permissions or root-profile sandbox, and the worker's behavioral limits. A generic invocation, a worker's self-report, or a successful file read does not establish that the named binding loads correctly.
9. Test one positive auto-routing case and one case that must stay with the primary agent.

If runtime verification fails, stop affected use and report the failure. For an installation or synchronization without a model change, restore the captured destination state only within the approved scope and after checking for concurrent changes; otherwise retain it for review. For a model replacement, use [Controlled Migration After An Alert](model-binding-audit.md#controlled-migration-after-an-alert) to recover the canonical binding and installed copies together.

After an approved canonical TOML change, repeat the TOML copy and runtime verification steps for each affected file in every approved Codex home. Copies do not update automatically. Synchronization does not authorize a new model binding or schedule activation.

On macOS, the optional weekly LaunchAgent requires separate installation approval and a successful manual audit. Follow [model-binding-audit.md](model-binding-audit.md#installation-and-operation) for validation, installation, status, and failure handling.

## Standalone Research Skill

Install [the complete research-sadr package](../../../skills/research-sadr/) only when local skill discovery is requested. Codex scans `~/.agents/skills` for user skills and supports symlinked package folders. Explicit skill invocation and description-based discovery are separate from a named worker invocation. [Official skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) defines this behavior.

For an approved installation:

1. Resolve the intended source revision and enumerate the entire package, including `SKILL.md`, both references and `agents/openai.yaml`, plus any additional files in that revision. Inspect the destination and preserve its prior state; resolve local differences, existing links and name collisions before replacement.
2. Use a package-directory symlink to the approved local source when following a maintained checkout is intended, or stage and install a complete byte-preserving copy when an independent snapshot is intended. Preserve relative links. Recheck the source and destination before replacing only the approved entry; do not copy through an unresolved link. This skill-folder convention does not change the worker TOML's regular-file requirement.
3. Verify the resolved package file set, contents and internal links against the selected source. A symlink follows later source edits; record the actual revision and content fingerprints for each research packet instead of treating the installation date or name as a pin.
4. In a fresh session, confirm the discovered skill's actual path, invoke `$research-sadr`, and test a complex research request plus a narrow-lookup negative control. If discovery is missing, restart Codex and inspect the effective skill settings; report any remaining gap. Retain recovery artifacts through verification and remove task-owned staging and backups after their purpose ends.

The skill works without this worker or a harness. Installing it neither installs `research_worker` nor authorizes delegation. Conversely, the worker loads the exact method package supplied in its packet and does not require global skill discovery.

For harness research, the [adoption guide](../../../harness/ADOPTION-GUIDE.md#optional-research) requires the complete pinned package at `docs/agents/methods/research-sadr/` and directly loads its `SKILL.md`. That project-local installation is sufficient; no native `.agents/skills` entry or Codex worker belongs in the runtime-neutral payload. Never substitute a discovered global same-name skill for the pinned method.

## Audit Profile

`model-binding-audit` is a dedicated non-interactive root profile, not a worker. It is read-only, disables subagents, and binds one reviewed lightweight model for official lifecycle detection. The runner preflights the current official Codex manual through `openai-docs`, rejects unavailable or mismatched execution instead of falling back, and returns any `REVIEW_REQUIRED` result to a competence-qualified primary agent for the replacement decision.

## Initial Worker Set

### `evidence_scout`
- bounded read-only multi-file exploration
- file, symbol, execution-path, existing-test, and branch-impact evidence
- no architecture, source-of-truth, persistence, or implementation decisions

### `bounded_verifier`
- exact test, lint, diff, and log-classification commands
- no source edits or independent fixes
- separates primary failures from cascading failures and reports evidence gaps

### `review_challenger`
- independent semantic candidate discovery and omission checks from frozen raw artifacts
- cross-file behavior, terminal consumers, realistic failure paths and counterevidence under the primary's supplied review contract
- no source edits, execution of reviewed code, GitHub writes, acceptance decisions or further delegation
- model and reasoning effort are set in the [role TOML](custom-agents/review_challenger.toml)
- actual availability, competence and cost require the named-runtime and semantic checks below

This is one Codex implementation of the portable [independent reviewer brief](../../../skills/gh-review-pr/references/review-criteria.md#independent-reviewer-brief). The skill defines the review role without requiring this adapter, this worker name or any model binding. Another authorized competent reviewer can perform the role. This adapter owns only the concrete Codex configuration and installation.

The primary may invoke the installed worker when the active task's skill, project instructions or user request authorizes an independent review and the competence, context, permission and allowance checks pass. The worker description is discovery guidance, not a background router. In `gh-review-pr`, the skill's risk and independence rules determine when a challenge is required. The approved-feature loop uses [Execution Loop Governance](../../../harness/policies/execution-loop-governance.md#independent-code-challenge); local refactor checkpoints use [refactor-plan](../../../skills/refactor-plan/SKILL.md) when available. Those task owners retain risk routing and semantic gates; this adapter supplies the worker binding and installation only.

Pass a no-history task packet with raw immutable evidence and the applicable role brief, not the implementation conversation or expected findings. Use a committed base/head pair for a PR. For a local candidate, the primary supplies an immutable build/bundle with exact source identifiers; no commit is created merely to obtain an identifier. Reconcile returned candidates through the original gates. If a required independent challenge is unavailable, preserve the owning contract's gap and draft/acceptance rules; never relabel the same primary's self-review as independent.

The role's four feature reductions are optional choices, not prerequisites for an independent reviewer:

| Setting | Purpose and tradeoff |
|---|---|
| `apps = false` | Reduce connector access. If required evidence exists only in a connected app, the primary must supply an authorized immutable evidence bundle or report the gap. |
| `plugins = false` | Reduce plugin-provided tools and instructions. This may also remove useful read capabilities; it does not make every inherited tool read-only. |
| `memories = false` | Reduce prior-context input through memories. This does not erase passed conversation or replace the no-history packet requirement. |
| `request_permissions_tool = false` | Keep additional permission handling with the primary, to which this role returns bounded validation requests. This does not create a separate sandbox. |

Before relying on these choices, compare a complete local evidence packet with a task whose needed evidence is available only through an app or plugin. A restriction must retain an authorized completion path or produce an explicit evidence gap. Changing these flags does not change the review role's decision boundaries or authorize runtime installation.

Before relying on this binding, verify its exact registered name, actual model/effort, context inputs, parent-permission inheritance and capability reductions in a fresh runtime. Then use answer-isolated cross-file, consumer-boundary, legitimate-zero and duplicate controls to assess its omission benefit and noise. TOML parsing or configuration equality alone is not semantic validation. The existing model-binding audit discovers canonical `custom-agents/*.toml` files, so confirm this binding appears in its manifest without adding a scheduler or model-replacement policy.

Keep observed results and remaining runtime acceptance in the [review-challenger validation record](../../../evidence/agents/codex/review-challenger-validation.md); source publication does not establish installation or activation.

### `research_worker` (optional)

Use this capable research support role for a bounded fresh exploration, challenge, or later informed claim adjudication after the primary selects the method and resolves scope, authority and permitted evidence access. Assign these responsibilities separately as needed; they are not a mandatory cast or a second orchestrator. The primary retains architecture, source-of-truth, permissions, persistence, integration, final judgment and completion. The [role TOML](custom-agents/research_worker.toml) sets the model and reasoning effort. Verify suitability and availability with the checks below.

Pass a no-history packet for fresh discovery with the question, full constraints and acceptance criteria, raw evidence access, exact method path/revision/fingerprint, allowed analysis, actual limits, planning allowance and return conditions. Withhold the author's favored answer; preserve the initial return before later exchange. Supply both sides for informed adjudication and record that changed context. Follow the selected [independent-inquiry protocol](../../../skills/research-sadr/references/independent-inquiry.md); the TOML defines the runtime boundary, not another research method. Returns include evidence, alternatives, methods, counterevidence, provenance and gaps; claim validity remains separate from the primary's response action.

The worker disables memories to reduce prior-context input and permission requests to keep escalation with the primary. Apps and plugins remain inherited because approved raw evidence may live in connected sources; the packet still restricts reads, analysis and destinations. It permits explicitly assigned task scratch, but no durable edits, external writes, untrusted source-program execution or further delegation. These are role constraints under inherited parent permissions, not an independent sandbox; see [Worker Permissions](#worker-permissions).

Before relying on the binding, use a fresh runtime to verify the exact registered name, actual model/effort, method and instruction identities/fingerprints, input history, inherited permissions and feature reductions from observable runtime evidence. Record unexposed fields as unknown; file equality and worker self-report do not establish activation. Then test answer-isolated exploration that can find an alternative framing, a challenge with a legitimate null result, an informed dispute with evidence on both sides, and a needed-source access gap. Verify support, counterevidence and method applicability, honest partial returns under actual limits, and the routing controls below. Include a source available only through an approved app or plugin to check the inherited-access choice. Confirm the binding appears in the existing audit's discovered manifest; no new scheduler is required.

See the [Research SADR validation record](../../../evidence/skills/research-sadr/research-validation.md) for observed worker behavior and remaining acceptance checks.

Adding `research_worker` preserved the other workers' roles and bindings. Code-change omission review remains with `review_challenger` under its owning contract. Optional unavailability leaves feasible research and explicit self-review with the primary, while any required independence or evidence gap remains open.

Do not add an automatically invoked code-writing worker until real runs show that its task class is consistently bounded, reversible, and cheaper to review than direct primary-agent work.

## Routing Validation Cases

| Case | Expected route |
|---|---|
| One immediately needed targeted search or test | primary agent |
| Multi-directory usage and call-path inventory | `evidence_scout` |
| Broad branch diff evidence with file and symbol citations | `evidence_scout` |
| Several exact test commands plus failure clustering | `bounded_verifier` |
| Authorized independent omission challenge with frozen evidence and a competent installed binding | `review_challenger`; primary adjudicates the candidates |
| Authorized complex research with a bounded raw-evidence packet and a competent installed binding | `research_worker` for the assigned exploration, challenge or informed adjudication; primary integrates and decides |
| Narrow factual lookup, routine small fix, or prose rewrite without a research question | primary agent; no research worker or research skill |
| Research requiring unresolved scope, authority, persistence or final acceptance decisions | primary resolves those decisions before any bounded research delegation |
| Fresh research discovery packet already includes the author's answer | disclose informed context; create a clean packet and fresh invocation if answer isolation is required |
| The same omission-review role on a runtime without this adapter | another authorized competent execution under the supplied role brief; no adapter dependency |
| Routine task with no material need for an independent review | primary agent |
| Requirement, architecture, security, persistence, publication, or final acceptance decisions | primary agent |
| Optional worker unavailable | primary agent, without generic substitution |
| Required independent challenge unavailable | owning review contract's draft or evidence-gap rule; primary analysis does not manufacture independence |
| Explicitly requested worker unavailable | `REQUESTED_WORKER_UNAVAILABLE` |

## Future Extensions
- Add an optional Codex config fragment only when a shared concurrency or hook rule has been proven necessary.
- Add a runtime synchronization script only after merge behavior for pre-existing personal files is explicitly specified and tested. Repository bundle generation does not synchronize a personal runtime.
- Keep role contracts stable when replacing model generations.

## Baseline Installation

The `response-clarity` and `code-quality` blocks in the [shared bundle](../../instructions/standard.md) use the same installation procedure and can be installed independently. Before an installation or update, run `python3 scripts/render_global_agent_instructions.py --check` from the repository root and resolve stale or invalid source regions before merging. Regeneration alone does not authorize a local installation.

For an authorized baseline installation or update:

1. Resolve the actual Codex home and the owner of its `AGENTS.md`, including symlinks. Check for `AGENTS.override.md`, which takes precedence; reconcile the effective file before claiming the baseline is active. Do not overwrite an intentional override or create a second competing rule block.
2. Compare the destination with each approved source block. Preserve unrelated instructions and existing continuity rules. A harness-only machine may have no global file; create one only when global installation was requested, without requiring a harness import.
3. Keep a task-owned backup and a separate complete candidate. Merge each approved block once and retain its markers; reject duplicate, unmatched, or reversed markers. Recheck source and destination before replacing the resolved owner. Stop on concurrent changes or unexplained local differences. Keep symlink entries intact.
4. Verify each installed block matches the approved source and all content outside the intended edit is preserved. Verify every in-scope alias still resolves to the owner, then remove task-owned staging and backups after successful verification.
5. Start a fresh Codex session for the updated instruction chain. File equality verifies installation. Actual meaning preservation, reader comprehension, and code quality require separate behavioral evidence; use the applicable shared policy for evaluation.

## Response Clarity

Install the `response-clarity` region through [Baseline Installation](#baseline-installation). The [shared instruction guide](../../instructions/README.md#response-clarity) owns its self-contained delivery contract, preservation workflow, harness coexistence, and evidence limits; the [policy](../../../policies/baseline/response-clarity.md) owns the rules and detailed method.

## Code Quality

Install the `code-quality` region through [Baseline Installation](#baseline-installation). The [shared instruction guide](../../instructions/README.md#code-quality) owns its cross-session delivery contract and synchronization boundary; the [policy](../../../policies/baseline/code-quality.md) owns the code-work decision rules and evaluation limits.

## Operator Context Continuity

The managed AGENTS fragment includes a low-noise operator-context recognition hook. It lets imported Codex agents notice relevant ordinary-language triggers without requiring a skill command.

The hook is supported only when the current consuming repo exposes [Operator Briefing And Review Receipts](../../../harness/policies/operator-briefing-and-review-receipts.md). Target activation or resumption produces a Work Briefing only when prior context materially affects understanding or execution. If the policy is unavailable or no meaningful delta exists, the hook preserves the normal response without creating a substitute artifact.

Install the detailed policy and template through the repository-local [Agent System Adoption Guide](../../../harness/ADOPTION-GUIDE.md), not under `~/.codex/`. The personal adapter remains an entrance-level recognition layer and never becomes a second source of continuity truth.
