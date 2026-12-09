# Traceability And Link Hygiene

## Purpose
- Keep generated planning and execution docs portable across machines, repos, and adopters.
- Prevent local filesystem paths and stale artifact references from becoming canonical truth.
- Make traceability useful without making consuming repos depend on the author's workstation.

## Ownership
- This document owns portable reference rules for shared harness artifacts.
- The PRD and feature management policy owns PRD and feature traceability rules.
- The execution-loop governance policy owns run, evaluator, fix, and attempt traceability rules.

## Link Rules
- Record file locators relative to the consuming repository root. For a clickable Markdown link to a current file in that repository, write the destination relative to the document that contains the link.
- Use stable document IDs such as `prd-0001`, `feat-0001`, `spec-0001`, and `run-YYYYMMDD-01` alongside paths.
- Avoid absolute local paths such as `/Users/...` in generated planning, spec, run, evaluation, and fix artifacts.
- Use an audience-accessible URL for an outside source when one is available.
- If a local absolute path is unavoidable during investigation, mark it as temporary evidence and replace it before the artifact becomes durable.

## Artifact Reference Rules
- Feature, spec, run, evaluation, and fix artifacts should reference each other by ID and repo-relative path.
- Preserve the identity of references in historical artifacts. Keep an original locator when replacing it would obscure the record. Store restricted IDs and paths at the authorized evidence owner. Use only references permitted for the artifact's audience and state any access or evidence limit.
- When evidence establishes the exact snapshot that was referenced, record its immutable revision or artifact ID and the historical file path at the authorized owner. Add a pinned link when relevant and accessible to the intended readers. When a link is unavailable, retain the identity and path at that owner and state the access limit in the referencing artifact.
- When the referenced snapshot is unknown, retain the recorded locator and any recorded date, and state what could not be verified.
- Use portable paths in all new templates.
- If a file is renamed because its semantic boundary changed, update active references in the same pass.
- Do not leave active docs pointing to stale folder names after package layout changes.

## Source-Of-Truth Rules
- Distinguish source material from generated artifacts.
- Do not reinterpret a source-of-truth request as a generated-output-only change.
- When a request could target source content, source metadata, generated artifacts, or runtime-derived state, clarify the target before approval.
- When a run changes a source-of-truth contract, generated-data contract, identity model, or route contract, check for stale assumptions in runtime code, generators, tests, scripts, and adjacent docs.
- Use `execution-loop-governance.md` for the detailed rules about recording those checks in run artifacts.

## Validation Checklist
- No new durable artifact contains `/Users/` or another machine-local root.
- Active Markdown links resolve from the document containing the link. Check the destination heading when a link includes a fragment.
- Contract-changing runs record stale-assumption checks.
- Templates use placeholder paths that can be safely adapted during export.
