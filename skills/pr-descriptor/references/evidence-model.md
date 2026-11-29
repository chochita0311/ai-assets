# Evidence Model

Use this reference to decide what can be stated as fact, how validation should be collected, and how operational recommendations must be labeled.

## Contents

- [Artifact snapshot and source priority](#artifact-snapshot-and-source-priority)
- [Evidence states](#evidence-states)
- [Concern ledger](#concern-ledger)
- [Validation acquisition](#validation-acquisition)
- [Validation alignment](#validation-alignment)
- [Manual validation](#manual-validation)
- [Operational provenance](#operational-provenance)
- [Sensitive information](#sensitive-information)

## Artifact snapshot and source priority

Freeze the PR subject before classifying claims:

- For an existing PR, use its committed base and head plus the resulting base-to-head diff
- For a local branch draft, use the committed merge base and `HEAD`
- For an explicitly requested future-head draft, start with the committed snapshot and include only the working-tree or untracked changes within the requested scope. Identify those additions as proposed

Apply source priority in this order:

1. The selected snapshot for claims about its changes
2. Notes explicitly supplied for the current artifact, including scoped manual validation and motivation
3. Committed repository documentation, CI records, logs, and issue context that can be tied to the snapshot
4. Clearly labeled inference or an explicit unknown state

Exclude scratch files, working-tree changes and untracked helpers that fall outside the selected snapshot. Treat earlier session details and discarded approaches as background unless the user supplies them as context for this artifact. Repository files outside the diff may explain a change without being listed as changed.

If ambient context conflicts with the selected snapshot, use the snapshot for `Changes`. Apply the [validation acquisition rules](#validation-acquisition) to results from a different setup.

## Evidence states

Assign each material claim one internal state before drafting:

- `Observed`: directly supported by the frozen snapshot, or by a committed repository file used to interpret that snapshot
- `Provided`: explicitly supplied for the current artifact by the user, an issue, an existing PR, a runbook, or another identified source
- `Verified`: supported by an executed command, CI result, log, screenshot, or observed manual outcome
- `Inferred`: a reasonable consequence, risk, recommendation, or proposed follow-up derived from the evidence
- `Unknown`: not established by the available evidence

Use the state to control wording:

- State `Observed` changes as facts about the selected snapshot. Distinguish proposed work from changes already committed to the PR
- Attribute or faithfully preserve `Provided` evidence without pretending it was independently rerun
- State `Verified` evidence with its scope and observed result
- Mark `Inferred` content with language such as `possible`, `recommended`, `proposed`, `expected`, or `requires confirmation`
- State material `Unknown` validation or operational gaps explicitly

Never strengthen a source while paraphrasing it. A routing diagram proves intended topology, not a successful request. A commit message mentioning tests is not equivalent to an observed passing command or CI job.

Negative and exclusive claims require evidence across the relevant scope. Do not state `no impact`, `unchanged`, `not included`, `only`, or an equivalent absolute merely because no contradiction appeared in the inspected subset. Qualify the scope or mark the claim as unverified.

## Concern ledger

Build the ledger around reviewer concerns rather than files:

```text
Concern | Current-head change | Why | Validation | Impact | Transition | Rollout source | Review entry point
```

- Merge closely related files into one concern such as `Authentication`, `Browser Security`, `Logging and Platform`, or `Database Migration`
- In a future-head draft, identify any proposed change in the `Current-head change` field
- Keep materially different failure modes in separate concerns
- Use the same concise concern label and order in `Changes`, `Validation`, and `Review Guide` when present
- Map validation at concern level, not once per file or atomic bullet
- Do not let validation of one concern imply validation of another

## Validation acquisition

Use evidence in this order:

1. Results explicitly supplied for the current artifact and evidence from the frozen PR snapshot
2. Repository CI records, test reports, logs, screenshots, and documented commands already available locally
3. Fast, bounded, read-only local checks that are relevant and already supported by the environment
4. Explicit unverified status

When local repository inspection is authorized:

- Check the net diff for the [selected snapshot](#artifact-snapshot-and-source-priority). For a committed range, use `git diff --check <base>...<head>` when applicable. For a future-head draft, also cover the selected staged, unstaged, and untracked content. For example, build the intended tree in a temporary index starting at the frozen head, include only the selected changes, then use `git diff --cached --check <merge-base>` against that index. Keep the user's index and working tree intact. If only the committed range or a subset was checked, name that subset and identify the unchecked additions
- Run file and behavior checks against the inputs they will actually read, including source, tests, fixtures and configuration. Use a checkout or temporary tree matching the frozen head or selected future tree. Reuse snapshot-bound CI results when available. A different working tree can supply context but its passing result cannot establish a pass for the selected snapshot
- Run syntax or parse checks for changed shell, JSON, YAML, XML, or similar configuration when the required tool is already installed
- Run focused repository-documented tests only when they are bounded, do not require dependency installation or network access, and are proportionate to the request
- Do not install dependencies, trigger external CI, deploy, mutate environments, or access production merely to improve a PR description unless the user explicitly requests it
- Record the exact command and observed outcome when reproducibility is useful
- If a command is unavailable, incomplete, or fails, report that state without converting it into a pass

Preserve valid manual evidence explicitly supplied for this artifact within its exercised scope, even when it is absent from Git history. Omit a check that depends on a helper, temporary configuration, or other material outside the selected snapshot unless the user explicitly asks to retain that setup difference. In that case, describe the tested setup and its observed result, and identify what remains unverified for the selected snapshot.

## Validation alignment

For each material concern, include one of:

- a completed command, CI job, or manual check with its result
- a provided result with its actual scope
- `Not run` with the reason when the check was intentionally not applicable or not executed
- `Not verified from the available evidence` for an unknown result

Prefer a stable labeled form:

```markdown
- Authentication — Manual: verified callback handling and final landing in the dev environment
- Logging and Platform — Local: `xmllint --noout ...` passed; runtime file creation not verified
- Dependency Security — Not verified from the available evidence: UI regression and security rescan
```

Translate labels and explanatory text to the selected language while preserving commands and job names. Use the same label style throughout one artifact.

## Manual validation

A manual validation statement must contain:

- the exercised environment or action
- the observable outcome
- any material difference between the tested setup and final head

Treat setup instructions, hosts mappings, routing diagrams, and intended flows as context unless an observed outcome is also supplied. If the tested configuration was reverted, use the [validation acquisition rule](#validation-acquisition) to decide whether to include the supplied observation. If retained, describe only the behavior observed in that configuration.

## Operational provenance

Separate established procedure from useful inference:

- `Confirmed`: supported by explicit user evidence, a repository release document, a runbook, or an existing verified operational procedure
- `Recommended`: a reasonable rollout, verification, or recovery step derived from the diff
- `Unknown`: no supported procedure was found

Never present a `Recommended` or `Unknown` step as an established deployment or rollback procedure.

Use only the applicable labels. For Korean output:

```markdown
- 확인된 배포 절차: <supported procedure>
- 권장 배포: <diff-inferred rollout step>
- 권장 확인: <diff-inferred verification>
- 확인된 롤백 절차: <supported recovery procedure>
- 권장 롤백: <diff-inferred recovery step>
- 미확인: <unsupported or unavailable operational procedure>
```

For English output:

```markdown
- Confirmed deployment: <supported procedure>
- Recommended deployment: <diff-inferred rollout step>
- Recommended check: <diff-inferred verification>
- Confirmed rollback: <supported recovery procedure>
- Recommended rollback: <diff-inferred recovery step>
- Not verified: <unsupported or unavailable operational procedure>
```

Keep rollout recommendations in `Deployment and Rollback`. Put the operational consequence in `Impact` and any code-review action in `Review Guide` instead of repeating the same sentence.

## Sensitive information

- Mention the presence, category, and reviewer-relevant location of a sensitive value without reproducing the value
- Do not expose tokens, passwords, private endpoints, credential payloads, or exploit details merely for completeness
- Distinguish an observed secret-management concern from a claim that a credential is compromised
- Keep security review recommendations proportional to the evidence
