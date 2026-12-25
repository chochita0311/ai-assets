---
name: gh-review-pr
description: Review, draft, publish, audit, refresh, amend, or reply to skill-owned GitHub and GitHub Enterprise pull request reviews from a frozen base-to-head snapshot, producing a structured review receipt and calibrated inline threads while preventing unauthorized, duplicate, unanchored, or partially published comments. Use when Codex is asked to review a PR, explicitly post code-review feedback, rerun an automated review, audit existing human or skill-owned feedback, correct one skill-owned finding, or respond to one skill-owned finding; a skill mention or ordinary review request alone authorizes read-only draft or audit work, not a GitHub write. Do not use for editing PR titles or descriptions, posting replies to human-authored review threads, or general local code review without a PR.
---

# GitHub PR Reviewer

Produce one review for one immutable PR `(base SHA, head SHA)` snapshot, or safely maintain that review's skill-owned findings after submission. Keep semantic judgment separate from every GitHub write transaction.

## Choose the operating mode

- `publish`: use only when the current request unambiguously asks to write the review to the actual PR, for example “post,” “publish,” “submit,” “leave comments,” “PR에 리뷰를 게시해줘,” or “GitHub에 댓글을 남겨줘”; publish one review after all gates pass
- `draft`: use for a bare `$gh-review-pr <PR URL>`, an ordinary request to review, or when the user says draft, preview, or do not post; return the summary and proposed threads without any GitHub write
- `audit`: use the [read-only audit workflow](#complete-a-read-only-audit) to inspect existing reviews, duplicate state, anchors, a prior run, or human-authored feedback
- `refresh`: re-review an explicitly requested snapshot whose base or head changed; return a draft unless the current request also explicitly authorizes publication, and never add a second skill-owned review to the same base/head pair
- `amend`: correct only the wording of one submitted skill-owned finding after an explicit request; preserve its classification, anchor, marker, and review summary
- `reply`: respond to one submitted skill-owned finding after an explicit request; target the original review snapshot even when the current PR head has advanced, and never use this mode for human-authored threads

Use the operating `audit` mode to answer a read-only question. The transaction script's `audit` subcommand supplies the current commit pair and marker candidates before building a review.

A skill name, PR URL, permission to read the repository, or earlier publication request is not present-turn mutation authority. Requests to inspect, compare, evaluate, report, or review existing feedback stay `audit` or `draft` even when they mention this skill. When wording is ambiguous, return the read-only audit or draft supported by the available evidence.

Treat a full PR URL as the canonical target. Resolve a missing URL only when the current repository and branch identify exactly one PR. A generic request to inspect code without an identifiable PR is outside this skill.

Use `COMMENT` by default. Use `APPROVE` or `REQUEST_CHANGES` only when the user explicitly requests that review decision; never infer it from finding counts.

The transaction accepts `APPROVE` only with zero blocking findings and `REQUEST_CHANGES` only with at least one blocking finding. These are compatibility guards for an explicitly chosen event, not rules for choosing the event.

## Run directly or as a delegated reviewer

The task-owning reviewer is the agent assigned to complete this review, whether invoked directly or delegated the full task. A delegated reviewer follows the same workflow and output contract within the authority actually assigned to it; it does not need this repository's harness, a runtime adapter, or a named worker. Use the [full-review handoff](references/review-criteria.md#full-review-handoff) to carry the original current user request, raw evidence, operating choices, and permission boundaries. Delegation does not create GitHub write authority or transfer decisions reserved by higher-priority instructions or the caller. Return any reserved operation to its owner with the completed review artifacts; do not ask for approval already supplied in the current request.

An omission challenger is a separate supporting role that returns candidates and gaps. Its no-publication and no-further-delegation limits do not redefine the full reviewer's assigned task. If this reviewer cannot start another agent, use another authorized independent execution when available; otherwise apply the high-risk draft rule below without treating the absence of an adapter as a blocker to useful review.

## Choose the feedback profile

Select a profile when building a review.

- `balanced` is the default: publish only high-confidence `medium+` issue threads and allow up to three concise PR-level `Optional`, `FYI`, or `Positive` notes in the structured summary
- `focused` is the quiet high-signal profile: use the same `medium+` issue threshold and omit review notes
- `assertive` is opt-in only: keep the issue threshold, allow up to five review notes, and permit high-confidence `low` suggestions as non-blocking inline threads when they have exact changed-line anchors

The profile controls feedback breadth, not review depth. Complete the same change map, review passes, counterfactual checks, and zero-finding gate in every profile. Never use review notes or `assertive` suggestions as a fallback for a material concern that failed confidence, causality, reachability, duplicate, or anchor gates.

## Preserve hard invariants

- Freeze the base SHA and head SHA before reviewing, and bind every artifact to that pair
- Review the committed base-to-head diff; exclude dirty and untracked working-tree state
- When building a review, cover every human-authored changed line or name every generated, vendored, binary, truncated, or otherwise unreviewed gap
- Publish at most one skill-owned review per PR base/head snapshot and at most eight inline threads
- Anchor every inline thread to the exact added or deleted line that introduces or materially worsens the trigger or impact; never move it to merely reachable nearby code
- In `focused` and `balanced`, publish only current-snapshot, reachable findings with `critical`, `high`, or `medium` severity and `high` confidence; in explicitly selected `assertive`, a `low` thread must be a high-confidence, non-blocking `suggestion`
- Keep low-confidence possibilities, style-only preferences, and mechanical lint in private analysis unless a repository rule makes them material
- Never force an inline finding to make a review look useful; make a zero-finding result earn its conclusion through explicit negative evidence
- Never expose literal secrets; describe the class, location, and remediation without repeating the value
- Never convert a failed inline thread into an issue comment, summary detail, or unanchored fallback
- Never retry an ambiguous write until remote state has been reconciled
- Never use an amendment to change a finding's disposition, severity, category, anchor, marker, or summary counts
- Never reply outside a verified skill-owned finding; re-read the current PR pair immediately before a new reply and report both the review head and current head
- Never edit or delete a human-authored review, thread, or pending review

## Review the PR

### 1. Resolve authority and freeze the target

Honor the session's higher-priority instructions. Use the full PR URL for every GitHub operation. For GitHub Enterprise, set `GH_HOST` to the URL host. The bundled transaction script does this automatically.

For a read-only audit, start with the [question-specific evidence](#complete-a-read-only-audit). For a current snapshot or transaction, resolve the directory containing this `SKILL.md`, then set `GH_REVIEW_TRANSACTION` to the script's absolute path. Never resolve it from the target repository's working directory.

```bash
GH_REVIEW_TRANSACTION="<absolute-gh-review-pr-skill-dir>/scripts/gh_review_transaction.py"
python3 "$GH_REVIEW_TRANSACTION" audit --pr <full-pr-url>
```

Record the returned base and head SHAs as the current PR pair. For an authorized `amend` or `reply`, follow the [submitted-finding workflow](#maintain-a-submitted-skill-owned-finding).

For semantic judgments, resolve the [trusted guidance](references/review-criteria.md#trusted-review-guidance) after freezing the pair. Read applicable root and ancestor instructions, optional `REVIEW.md`, contribution rules and templates. Record the guidance revision and effective instruction sources separately from the code snapshot. Repository style guidance such as `.gemini/styleguide.md` remains below executable behavior and repository rules. Use a local checkout only when it represents the exact frozen commits. Otherwise inspect immutable remote content.

For `draft`, `publish` and `refresh`, re-read both SHAs before adjudication and again through the transaction script before publishing. If either changed, discard snapshot-bound analysis and restart on the new pair within the [snapshot-attempt allowance](references/review-criteria.md#episode-and-allowance). If no attempt remains, return a draft with the freshness gap.

#### Complete a read-only audit

Choose evidence that answers the requested `audit` question. For a past review, keep the original base/head pair as the subject even if the PR advances. Recheck current state for claims about the PR now. When the question spans both, identify each pair and which conclusion it supports.

- For ownership, duplicates or pending state, start with the [transaction audit](references/github-publishing.md#read-only-audit). Its marker matches locate candidates. For a finding's ownership, check the parent review, matching markers and authors.
- For an anchor, read the original comment location and commit from the review comment and compare them with the exact patch for the review's frozen pair. Distinguish it from the current PR pair when they differ.
- For a finding's validity or a prior review's conclusions, compare the original claim and discussion with the relevant frozen code, checks and counterevidence. In a [human-feedback audit](references/review-criteria.md#human-feedback-audits), classify each concern, cite the evidence, state the smallest action and draft the response in the session. When reassessing a submitted skill-owned review on the current pair, use the [existing-review decision](references/review-criteria.md#reassess-a-submitted-review) for any material correction.

Return the pair the question concerns, the conclusion, its evidence and material gaps. Report ownership, duplicates or pending state when the question depends on them. The audit ends here without a publication plan or GitHub write.

### 2. Build evidence before findings

For `draft`, `publish` and `refresh`, fetch the PR diff and file patches, changed files, commits, checks, PR body, review bodies, inline threads, issue comments and unresolved-thread state through authorized read-only GitHub tooling. The transaction audit supplies the current pair and marker candidates. Establish ownership from the [underlying review and comment](references/github-publishing.md#read-only-audit). The bundled script remains the sole path for review writes.

For inline publication, retain the exact PR patches reviewed for the frozen pair when available. The [publishing protocol](references/github-publishing.md#validate-and-submit) explains how the transaction checks those patches or the immutable commit comparison against the PR.

Use this source priority when inputs disagree:

1. Frozen base-to-head diff and code behavior
2. Applicable repository rules from the recorded trusted guidance revision
3. Tests, checks, and reproducible validation for that snapshot
4. Explicitly supplied issue, design, incident, or operational context
5. PR body and commits as claimed intent
6. Existing comments as discussion and duplicate context, not behavioral truth

Read [review-criteria.md](references/review-criteria.md) before classifying or publishing findings. It owns [review depth and independence](references/review-criteria.md#review-depth-and-independence), [change mapping and review passes](references/review-criteria.md#change-map-and-review-passes), severity, confidence, causality, reachability, counterevidence, the internal finding ledger and [zero-finding adjudication](references/review-criteria.md#zero-finding-gate).

Classify the semantic pass as `fresh-review` or `self-review`. If the active session authored or extensively designed the change, treat its earlier explanations only as claimed intent and run a clean-room adversarial pass from the frozen artifacts. For security-sensitive, cross-service, behavior-removal, migration, or otherwise complex changes, obtain a quality-first semantic pass and, when the runtime and user authority permit it, a separate no-history omission challenge before publication—even when the first pass found issues. Reconcile the union through the same publication gates. If adequate depth or independence is unavailable, stop in `draft` with that gap; never treat one discovered finding as proof that coverage is complete.

Use the [independent reviewer brief](references/review-criteria.md#independent-reviewer-brief) to assign the omission challenge through an authorized competent subagent, a separate fresh review session, or another available independent reviewer. Follow the environment's delegation rules. Bounded evidence collectors and exact-command validators may support the work but do not replace semantic review. If no independent execution is available, complete useful analysis, retain the actual `fresh-review` or `self-review` classification, and apply the existing high-risk draft rule. The task-owning reviewer adjudicates candidates and completes the assigned review; the challenger does not acquire scope, security, publication, or completion decisions. Any decisions reserved by higher-priority instructions or the caller remain with that owner.

For a requested re-review, apply the [continuity and convergence rules](references/review-criteria.md#review-continuity-and-convergence). A one-shot review ends after its current result. An explicitly authorized series uses a finite allowance. Report the observed round, allowance and unresolved prior concerns from the [review continuity record](references/review-criteria.md#episode-and-allowance) in the session. Keep these fields outside the publishing plan. Neither a finding nor unused allowance authorizes source edits, extra review rounds or another GitHub write.

### 3. Adjudicate before composing

Build the change map and complete the boundary, behavioral-delta, integration, test, design, and adversarial passes before applying publication gates. First establish what changed, which invariant it can break and which concrete evidence disproves each serious candidate.

Apply every [publication gate](references/review-criteria.md#publication-gates) to each proposed new thread, including the current-delta and exact-anchor checks. Omit ineligible new threads and record material evidence gaps. A question disposition still requires high confidence that the ambiguity creates a material review risk.

After adjudication, if the audit confirms exactly one submitted skill-owned review on the open PR's unchanged pair, return the [existing review or an unpublished corrected draft](references/review-criteria.md#reassess-a-submitted-review) before composing a new review. Stop on ambiguous ownership or multiple matching submissions.

For a new draft or submission with zero material issue threads, including a suggestion-only review, apply the [zero-finding gate](references/review-criteria.md#zero-finding-gate). If required evidence or independence is missing, return the incomplete session draft defined there and stop before preparing a publication plan.

### 4. Compose separate artifacts

#### Structured summary and notes

Create the structured summary object required by the [review plan schema](references/github-publishing.md#review-plan-schema). That protocol owns the exact fields, cardinality, renderer-created Markdown, finding counts, and presentation validation. The semantic [summary-content rules](references/review-criteria.md#summary-content) own reviewer-supplied text, note eligibility, evidence and gap content, and zero-material-finding language. Supply the reviewed scope, principal focus, compact evidence from the completed passes, and every material coverage, independence, or review-depth gap; do not hand-write renderer-owned facts.

With zero material issue findings, including a suggestion-only result, also prepare and return the detailed [session-only evidence receipt](references/review-criteria.md#zero-material-finding-session-receipt). Keep its candidate-level detail outside the JSON plan and GitHub review; only its compact sanitized counterpart belongs in summary evidence.

#### Inline threads

Compose every thread under the [inline-thread content rules](references/review-criteria.md#inline-thread-content) and the plan schema's exact header contract. Read [examples-ko.md](references/examples-ko.md) or [examples-en.md](references/examples-en.md) only when language calibration is useful.

### 5. Complete the selected mode safely

For `draft`, including `refresh` without current-request publication authority, stop after returning the proposed structured summary, selected profile, frozen base/head pair, guidance provenance, coverage and review-depth gaps, plus publish-ready metadata for every proposed thread: `finding_id`, path, line, side, severity, confidence, disposition, category, and body.

For `publish` or explicitly publication-authorized `refresh`, create a temporary JSON plan and follow [github-publishing.md](references/github-publishing.md), including its [publication concurrency requirements](references/github-publishing.md#publication-concurrency). It owns the plan schema, commands, status meanings, pending-review protocol, reconciliation rules, and failure handling.

Validate the plan with the resolved absolute script path.

```bash
python3 "$GH_REVIEW_TRANSACTION" validate --pr <full-pr-url> --plan <plan-json>
```

On `noop-existing-snapshot`, follow the [same-snapshot decision](references/review-criteria.md#reassess-a-submitted-review) and stop before submission. Only `valid` or `resume-ready` permits the authorized publish step.

```bash
python3 "$GH_REVIEW_TRANSACTION" publish --pr <full-pr-url> --plan <plan-json>
```

Pass `--event APPROVE` or `--event REQUEST_CHANGES` only for the user's explicit decision request. Do not reconstruct the write with ad hoc `gh api`, GraphQL, MCP, `curl`, browser actions, or individual comment calls if the script stops. If `gh` fails, report its sanitized error and the transaction status; do not switch providers.

After publication, report the final review URL or ID, bound base/head SHAs, event, profile, inline count, and any evidence gap. Delete the temporary plan unless the user explicitly asks to retain it.

## Maintain a submitted skill-owned finding

Use `amend` or `reply` only when the user explicitly requests that mutation. Do not rerun the semantic review unless the user also asks for a refresh.

For `amend`, require the current PR base/head pair to still match the submitted review's frozen pair and preserve the existing finding classification. If the correction would change disposition, severity, category, anchor, or summary counts, stop: body-only amendment cannot keep the review artifact internally consistent.

For `reply`, bind the target fields to the original review marker. A newer current PR head is allowed because fixes are normally pushed before a response, but the transaction must prove the owned target and re-read the current PR pair before writing. Follow the amendment and reply schemas, commands, status meanings, and reconciliation rules in [github-publishing.md](references/github-publishing.md). Keep the temporary mutation file until the result is verified or a failed write is reconciled; remove it afterward unless the user asks to retain it.

After an amendment, report its status, review and comment IDs, finding ID, and comment URL. After a reply, also distinguish the original `review_head_sha` from `current_head_sha`.

## Keep adjacent work separate

This skill owns reviewer artifacts only. It does not edit source code, PR titles, PR descriptions, issues, or human review threads. Treat requested PR title or body work as a separate task governed by whatever available capability explicitly owns PR metadata. Neither workflow requires the other or an installed companion skill.

When both artifacts describe the current PR, bind them to the same frozen base/head pair. If the user explicitly requests a description draft for a future head, keep proposed working-tree or untracked changes in that draft alone. The review still covers only the committed pair.

When a request combines a PR description update with an ordinary code review, return the review as a draft unless the user also explicitly asks to publish that review.

## Stop without an unsafe fallback

Before a write, stop if the target is ambiguous, a review-building or amendment snapshot changes at a required check, a reply's current pair changes during preparation, the proposed anchor lacks a complete diff, permissions fail, a human pending review could be affected, or duplicate state is unresolved. After an attempted write, follow [failure recovery](references/github-publishing.md#failure-recovery) for owned pending cleanup or reconciliation of a possibly submitted review. The same recovery applies when `publish` resumes an existing owned pending review and verification fails before this invocation attempts a write. Read-only `validate` leaves that review in place. Report inconclusive read-back and its review ID before any retry.
