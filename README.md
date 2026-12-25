<div align="center">

# AI Assets

**Reusable skills and workflows for coding agents**

[![17 skills](https://img.shields.io/badge/skills-17-2563a6?style=flat-square)](#skill-catalog)
[![2 workflows](https://img.shields.io/badge/workflows-2-0f766e?style=flat-square)](#harness-and-workflows)
[![6 execution profiles](https://img.shields.io/badge/execution_profiles-6-6950a1?style=flat-square)](harness/profiles/README.md)
[![MIT License](https://img.shields.io/badge/license-MIT-238636?style=flat-square)](LICENSE)

[Skills](#skill-catalog) · [Workflows](#harness-and-workflows) · [Agent setup](#agent-instructions-and-adapters) · [Evidence](evidence/README.md) · [Contributing](#contributing-and-license)

</div>

Projects can use individual skills to plan a refactor, review a pull request, or
compare interface changes. The delivery workflow connects planning,
implementation, and evaluation, with human approval of requirements and
feature scope.

The [evidence catalog](evidence/README.md) links to records that describe how
changes were evaluated, what the results showed, and which questions remain open.

## Skill catalog

The [skill packages](skills/) follow the [Agent Skills](https://agentskills.io/home)
format supported by Claude Code, Codex, and other agents. Each entry links to
the skill’s `SKILL.md`, which defines its scope, procedure, and expected output.
Required tools and permissions vary by skill.

### Code and refactoring

- **[clean-code](skills/clean-code/SKILL.md)** · Simplify code and clarify responsibilities within the requested scope while preserving required behavior.
- **[refactor-plan](skills/refactor-plan/SKILL.md)** · Plan a refactor in reviewable steps and identify the behavior to preserve. You can also check an existing change for behavior parity or merge safety without drafting a plan.

### Pull requests

- **[pr-descriptor](skills/pr-descriptor/SKILL.md)** · Draft and evaluate titles and descriptions from the diff and validation results. Update the PR description on GitHub only when the user explicitly requests it in the current turn.
- **[gh-review-pr](skills/gh-review-pr/SKILL.md)** · Draft, audit, or refresh a GitHub PR review against fixed base and head commits. With an explicit request in the current turn, publish a review, correct the wording of a finding the skill posted, or reply in that finding’s verified inline thread.

### Design and UI

- **[brand-direction](skills/brand-direction/SKILL.md)** · Develop and compare original product identities on working screens. Saved studies default to `.artifacts/brand-direction/` in the target project.
- **[init-design](skills/init-design/SKILL.md)** · Establish lasting design rules for a product from existing screens, mockups, or visual references.
- **[design-plan](skills/design-plan/SKILL.md)** · Scope changes to an existing product, check design consistency, and plan a phased rollout.
- **[screen-alignment](skills/screen-alignment/SKILL.md)** · Match a reference screen, adapt a layout to product constraints, or extend an existing screen family.
- **[design-deslop](skills/design-deslop/SKILL.md)** · Compare the current and proposed UI in an interactive HTML preview. Apply only the combination you reviewed and approved. Choosing part of a single change requests a revised preview.
- **[ui-atlas](skills/ui-atlas/SKILL.md)** · Inspect screens, selectable DOM elements, and payload-driven states on a local pan-and-zoom canvas. Output defaults to `.artifacts/ui-atlas/` in the target project.

### Documentation and context

- **[docs-structuring](skills/docs-structuring/SKILL.md)** · Organize a repository’s documentation, identify which file owns each topic, and connect related guides.
- **[docs-shaping](skills/docs-shaping/SKILL.md)** · Improve a document’s structure and flow while preserving its meaning and constraints.
- **[maintain-context-freshness](skills/maintain-context-freshness/SKILL.md)** · Audit selected context documents for outdated claims without editing them by default. After review, apply only approved updates and preserve unique evidence.
- **[workflow-context-sync](skills/workflow-context-sync/SKILL.md)** · Reconcile context across repositories, issues, and notes. Summarize it in the current session, prepare a handoff, or update the agreed destination when authorized.

### Research and visualization

- **[research-sadr](skills/research-sadr/SKILL.md)** · Investigate open questions by testing competing explanations against evidence. Distinguish independent review from self-review and flag conclusions that still need an independent check.
- **[graph-atlas](skills/graph-atlas/SKILL.md)** · Trace code changes and source relationships, explore local graphs, or produce diagrams and quantitative charts for Markdown and Confluence. Open the [diagram catalog](skills/graph-atlas/assets/catalog.html) locally to browse offline. Install the [whole skill directory](skills/graph-atlas/) to use its prompts.

### Skill development

- **[refine-skill](skills/refine-skill/SKILL.md)** · Audit or improve an existing skill, diagnose failures from observed outputs, and compare revisions on equivalent tasks.

## Harness and workflows

The [harness](harness/README.md) defines roles, handoffs, and review criteria
independently of the agent runtime. Projects can adopt the parts they need.

| Workflow | How it works |
| --- | --- |
| [Delivery](harness/flows/delivery.md) | Turn a request into a plan, agree on the scope of a feature, then implement and evaluate it against that scope. |
| [Research](harness/flows/research.md) | Start or resume a focused investigation using prior evidence and open questions. The project must [enable research](harness/ADOPTION-GUIDE.md#optional-research) and include the complete, pinned `research-sadr` package locally. |

[Execution profiles](harness/profiles/README.md) group roles and checks by type
of work. The [adoption guide](harness/ADOPTION-GUIDE.md) covers
exporting the harness to a project and refreshing an existing installation.
Personal runtime settings are managed separately.

## Agent instructions and adapters

The [agent packages](agents/README.md) can be used independently.

- **[Shared instructions](agents/instructions/README.md)** · Generate the shared bundle from its policy sources. Separately, an agent can review and import applicable personal, environment-specific, and machine-specific guidance. The runtime adapter handles installation.
- **[Codex adapter](agents/adapters/codex/README.md)** · Install shared instructions and configure named agents and profiles in Codex.
- **[Codex prompt presets](agents/presets/codex/README.md)** · Browse the numbered catalog and import all or selected presets independently of the adapter. Importing updates local configuration without running the prompts.

[Response clarity](policies/baseline/response-clarity.md) covers how to preserve
meaning and check an answer against its sources. [Code quality](policies/baseline/code-quality.md)
covers project rules, simplicity, version-specific official documentation, and
verification within scope. The Codex adapter can install either set of rules
for use across sessions without a harness or skill invocation.

## Tools and other assets

- [Standalone tools](tools/README.md) include a macOS utility for Codex reset signals and a local Git [review evidence collector](tools/git/review-evidence/README.md).
- Read the [pet package guide](pets/README.md) before adding or changing a Codex-compatible pet package, including its metadata and spritesheets.
- The [link library](links/README.md) collects AI development references and bookmarks.

## Repository structure

<details>
<summary>Directory guide and maintenance references</summary>

### What lives here

| Directory | Contents |
| --- | --- |
| [skills/](skills/) | Skill instructions, references, templates, scripts, and package metadata |
| [harness/](harness/README.md) | Roles, workflows, operations, execution profiles, governance, and templates |
| [agents/](agents/README.md) | Shared instructions, prompt presets, and runtime adapters |
| [policies/](policies/README.md) | Session defaults in `baseline/`, delegation rules, and evaluation criteria in `review/` |
| [evidence/](evidence/README.md) | Public improvement records, reusable findings, and pending work by domain and component |
| [tools/](tools/README.md) | Standalone utilities by provider and tool |
| [pets/](pets/README.md) | Pet metadata and spritesheets |
| [links/](links/README.md) | Reference links and bookmarks |
| [scripts/](scripts/) | Repository validation and maintenance tools |

### How to navigate

- Start with [AGENTS.md](AGENTS.md) for the repository map and working rules.
- Use the [Skill Quality Guide](skills/SKILL-QUALITY.md) for package requirements, maintenance, and distribution.
- [Review prior decisions](evidence/README.md#review-prior-decisions) to find pending work and records related to changed assets. The [record and exchange contract](harness/policies/improvement-record-contract.md) defines record format, placement, import, export, and feedback.

### Repository intent

Keep assets portable across projects. Prefer one clear owner for each durable
rule and strengthen existing guidance before adding another source for the same rule.

</details>

## Maintenance and validation

<details>
<summary>Validate skill packages, compare revisions, run repository tests, and check shared instructions</summary>

### Validate skill packages

After changing a skill package, run the [standard-library validator](scripts/validate_skill_packages.py)
from the repository root. Omit package names to check every package, or name
one or more packages to check individually.

```bash
python3 scripts/validate_skill_packages.py
python3 scripts/validate_skill_packages.py gh-review-pr pr-descriptor
```

The validator checks that each frontmatter `name` matches its package directory
and scans readable UTF-8 text files for `$<skill-name>` references. It skips
`.git/`, `__pycache__/`, and files containing NUL bytes.

Self-references pass. A reference to another skill passes only when
the same line makes runtime availability explicit or both packages share an
explicit bundle in the optional `skills/skill-bundles.json` contract. Every
allowed external reference still appears as a `REVIEW` item for human confirmation.

Use a bundle only when the named skills are actually distributed together.

```json
{
  "schema_version": 1,
  "bundles": {
    "example-bundle": ["first-skill", "second-skill"]
  }
}
```

### Compare skill revisions

For an optional comparison, use the
[benchmark criteria](skills/SKILL-QUALITY.md#optional-benchmarks-across-revisions)
to choose an outcome. The [worked comparisons](evidence/skills/skill-benchmark/skill-benchmark-prerequisites.md)
include reusable cases and their observed limits. Follow the
[reporter guide](scripts/skill-benchmark-format.md) to summarize recorded
judgments and, if relevant, compare [whole-task resource measurements](scripts/skill-benchmark-format.md#optional-resource-measurements).

### Run the repository script tests

From the repository root, load the dependencies declared by the public-record
validator and the settlement-note replay to run the full `scripts/` test suite.

```sh
uv run --with-requirements scripts/validate_evidence_records.py \
  --with-requirements evidence/skills/refine-skill/regression/replay_notes.py \
  python -B -m unittest discover -s scripts -p 'test_*.py'
```

With plain `python3 -m unittest discover -s scripts -p 'test_*.py'`, missing
schema, Markdown or HTML dependencies cause the affected evidence tests to be
skipped. An `OK (skipped=…)` result covers only the tests that ran.

### Validate shared agent instructions

Edit the marked rules in their policy owners, then regenerate and check the
shared bundle before distributing it.

```sh
python3 scripts/render_global_agent_instructions.py
python3 scripts/render_global_agent_instructions.py --check
python3 -m unittest discover -s scripts -p 'test_render_global_agent_instructions.py'
```

Generation updates only the repository’s shared bundle. The
[shared instruction guide](agents/instructions/README.md) explains how to
merge it separately into a local runtime while preserving existing instructions
and settings.

</details>

## Contributing and license

Follow the [working rules](AGENTS.md). Run the checks documented by each
affected package and the applicable [repository checks](#maintenance-and-validation).
For changes to improvement records, follow the [public record validation guide](evidence/README.md#validate-public-records).

Keep personal paths, internal hosts, and credentials out of the repository.
Use placeholders or synthetic data in examples and tests.

AI Assets is licensed under the [MIT License](LICENSE). Third-party resources
linked from the documentation remain subject to their own terms.
