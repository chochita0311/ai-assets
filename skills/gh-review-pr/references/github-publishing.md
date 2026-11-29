# GitHub Publishing Protocol

Use this reference for the exact review plan schema, renderer behavior, `audit`, `validate`, `publish`, `refresh`, `amend`, `reply`, and recovery. The bundled script is the sole write path for skill-owned GitHub reviews. Use [review-criteria.md](review-criteria.md) for semantic coverage, adjudication, and reviewer-supplied content quality.

## Contents

- [Requirements](#requirements)
- [Read-only audit](#read-only-audit)
- [Review plan schema](#review-plan-schema)
- [Publish a review](#publish-a-review)
  - [Publication concurrency](#publication-concurrency)
  - [Validate and submit](#validate-and-submit)
- [Statuses and exit behavior](#statuses-and-exit-behavior)
- [Refresh and duplicate handling](#refresh-and-duplicate-handling)
- [Failure recovery](#failure-recovery)
- [Owned finding amendments](#owned-finding-amendments)
- [Owned finding replies](#owned-finding-replies)
- [Safety boundaries](#safety-boundaries)

## Requirements

- Install and authenticate the `gh` CLI for the PR host
- Use Python 3 with standard-library file locking on Unix (`fcntl`) or Windows (`msvcrt`) for `publish` and `reply`
- Use a full `https://<host>/<owner>/<repo>/pull/<number>` URL
- Write each review plan, amendment, or reply as a UTF-8 JSON object. Keep the temporary local file through verification and any failure reconciliation; remove it after a verified result unless the user asks to retain it
- Resolve the directory containing `SKILL.md` and use the transaction script's absolute path; never assume the current working directory is the skill package
- For a review plan, use the current full base/head pair returned by the same `audit`. For an amendment or reply, use the target review marker's full pair from that audit. An amendment also requires the marker pair to match the current PR pair; a reply does not.
- Ensure every plan comment has a stable semantic `finding_id` and an exact changed-line anchor

The script sets `GH_HOST` and passes `--hostname` from the PR URL. It never sends the plan to another provider.

Resolve the script once for all commands:

```bash
GH_REVIEW_TRANSACTION="<absolute-gh-review-pr-skill-dir>/scripts/gh_review_transaction.py"
```

## Read-only audit

To obtain the current pair and candidates before building a review, run the transaction audit.

```bash
python3 "$GH_REVIEW_TRANSACTION" audit --pr https://github.example.com/owner/repo/pull/123
```

The JSON result identifies the current base/head SHAs and authenticated user. `owned_reviews` and `owned_findings` list candidates with a recognized review or finding marker. `human_pending_review_ids` lists the authenticated user's pending reviews for which the audit could not identify a single supported review marker. A human draft and a review with ambiguous markers can both appear here. Plan preflight determines which pending review conflicts with a specific run.

To establish skill ownership, read the underlying review and comment. Match their authors, parent review ID, marker version, base, head and run, and compare the review's recorded commit with the marker head. An amendment or reply requires the original top-level finding with its marker in the final paragraph, both authors matching the authenticated user, and a review in `COMMENTED`, `APPROVED` or `CHANGES_REQUESTED` state. A `DISMISSED` review still counts for same-pair deduplication and is ineligible for either maintenance operation.

For a question about a comment's location, follow the [read-only audit](../SKILL.md#complete-a-read-only-audit) to compare its original location and commit with the patch for that review. This applies to human-authored comments as well. To build a new review, gather the [full review evidence](../SKILL.md#2-build-evidence-before-findings) through authorized read-only GitHub tooling.

## Review plan schema

```json
{
  "schema_version": 2,
  "base_sha": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "head_sha": "0123456789abcdef0123456789abcdef01234567",
  "profile": "balanced",
  "summary": {
    "overview": "이 PR은 빈 권한 목록의 갱신 의미를 변경하며, 권한 회수와 실패 원자성이 주요 위험 표면입니다.",
    "scope": "Human-authored 변경 파일 4개를 검토했고 생성 파일 1개는 generator와 schema 기준으로 확인했습니다.",
    "focus": [
      "빈 목록에서의 권한 회수",
      "갱신 실패 시 상태 원자성"
    ],
    "evidence": [
      {
        "area": "boundary-behavior",
        "detail": "Base와 head의 빈 목록 분기 및 저장 순서를 직접 대조했습니다."
      },
      {
        "area": "integration-consumers",
        "detail": "권한 값이 최종 authorization check에 소비되는 경로를 추적했습니다."
      },
      {
        "area": "tests-validation",
        "detail": "권한 회수 및 갱신 실패 테스트를 확인했습니다."
      }
    ],
    "coverage_gaps": [],
    "review_notes": [
      {
        "label": "positive",
        "text": "생성 client를 schema source와 함께 갱신해 계약 추적성이 유지됩니다."
      }
    ]
  },
  "comments": [
    {
      "finding_id": "retain-permission-on-empty-update",
      "path": "src/permissions.ts",
      "line": 84,
      "side": "RIGHT",
      "severity": "high",
      "confidence": "high",
      "disposition": "blocking",
      "category": "security",
      "body": "issue (blocking, high, security): 빈 권한 목록에서 기존 권한이 유지됩니다\n\n현재 분기는 빈 목록을 갱신 없음으로 처리해 회수 요청을 무시합니다. 빈 목록도 명시적 교체로 적용해 기존 권한이 남지 않게 해주세요."
    }
  ]
}
```

Rules enforced by the script:

- `schema_version` is exactly `2`; marker-aware audit and maintenance continue to recognize submitted version 1 reviews
- `base_sha` and `head_sha` are full SHAs from the same frozen audit
- Optional `reviewed_patch_sha256` maps each distinct inline target path to the lowercase SHA-256 of the exact UTF-8 `patch` string reviewed for that pair, including its original line endings. Set it only from independently retained frozen evidence. It stays local and does not change the review marker or plan's run ID. The [patch check](#validate-and-submit) also accepts existing plans without this field
- `profile` is `focused`, `balanced`, or `assertive`
- `summary` is an object with exactly `overview`, `scope`, `focus`, `evidence`, `coverage_gaps`, and `review_notes`
- summary values are bounded plain one-line content so they cannot inject headings, lists, HTML markers, or a second review structure
- the transaction renders a stable two-column GitHub Markdown `Review receipt`, escapes table separators in reviewer-supplied cells, and owns the surrounding blank-line hierarchy
- the transaction renders the abbreviated head, profile, exact material-finding counts, and a separate assertive-suggestion count; only nonzero counts are bold
- material coverage gaps produce one `WARNING` alert after the receipt with one blockquoted bullet per gap, while an empty gap list produces no alert
- summary content may contain at most one `✅`, only as the trailing status cue on an exact `tests-validation` evidence fact
- `focus` contains one to four items; `evidence` contains two to five objects with unique `area` values and at least three when there is no `medium+` issue thread, including suggestion-only reviews; `coverage_gaps` contains zero to four items
- each evidence object has exactly `area` and `detail`; `area` is one of `boundary-behavior`, `integration-consumers`, `tests-validation`, `design-adversarial`, or `independence`
- `focused` permits no review notes, `balanced` permits up to three, and `assertive` permits up to five; each note is labeled `optional`, `fyi`, or `positive`
- `comments` contains zero to eight items
- `finding_id` values and `(path, line, side)` anchors are unique
- `line` is a positive integer and `side` is `RIGHT` or `LEFT`
- severity is `critical`, `high`, or `medium` with confidence exactly `high`; explicitly selected `assertive` also permits high-confidence `low` comments only as non-blocking `suggestion` threads
- a `medium+` body starts with `issue (<blocking|non-blocking|question>, <critical|high|medium>, <category>): <concise title>` and matches its disposition, severity, and category fields
- an explicitly selected `assertive` low body starts with `suggestion (non-blocking, low, <category>): <concise title>`
- reviewer-written summary text must not repeat a complete inline title, including in evidence, coverage gaps or notes. Renderer-owned labels and headings are excluded from this check
- obvious secret literals and pre-existing skill markers are rejected

Use `RIGHT` only for an added line and `LEFT` only for a deleted line. The script rejects context-only, absent, binary, and truncated anchors.

## Publish a review

### Publication concurrency

The public `publish` entry point takes a nonblocking OS file lock for the canonical PR target before its fresh preflight and holds it through creation, pending verification, submission, final verification and any reconciliation or cleanup. Calls for the same target sharing the same local lock directory cannot publish concurrently. Repository case aliases share a lock; different PRs use different locks. A competing call stops with `safety-stop` before review API access. After the active call finishes, audit before retrying; a completed same-snapshot review becomes a no-op.

The `reply` entry point uses the same locking mechanism, keyed to the canonical PR, original review ID and finding ID. It holds that lock from the first ownership and duplicate checks through the write, reconciliation and read-back. A concurrent reply to that finding stops with `safety-stop` before contacting GitHub, even for a different body. Other findings and review publication have separate locks.

Both commands use `<user-home>/.cache/gh-review-pr/locks` across checkouts, skill copies, Codex homes and review profiles. If the helper cannot acquire a supported lock, it stops. Closing the descriptor or exiting the process releases the OS lock. Leave its empty hash-named file in place so later callers use the same file. Remove the directory only when all callers have stopped and none can start during removal. The read-only `audit` and `validate` commands do not create it.

Callers must coordinate overlapping writers on other hosts, under other OS users or homes, or using older helpers or write paths that do not take the same lock. If such overlap cannot be excluded or serialized, keep the review or reply as a draft in the session.

### Validate and submit

Validate the completed plan immediately before writing:

```bash
python3 "$GH_REVIEW_TRANSACTION" validate \
  --pr https://github.example.com/owner/repo/pull/123 \
  --plan /tmp/gh-review-plan.json
```

`validate` reads current PR state, diff anchors, reviews, and comments. On `noop-existing-snapshot`, use the [existing-review decision](review-criteria.md#reassess-a-submitted-review) and stop before calling `publish`. A later `publish` can also return that status if another writer submitted the review after validation.

Submit the authorized plan only when validation returns `valid` or `resume-ready`.

```bash
python3 "$GH_REVIEW_TRANSACTION" publish \
  --pr https://github.example.com/owner/repo/pull/123 \
  --plan /tmp/gh-review-plan.json
```

For an explicitly requested decision, append `--event APPROVE` or `--event REQUEST_CHANGES`. Otherwise omit the flag and keep `COMMENT`.

`APPROVE` is compatible only with zero blocking findings. `REQUEST_CHANGES` is compatible only with at least one blocking finding. These guards validate the user's explicit event; they never infer or select it.

Inside the publication lock, the script performs this transaction:

1. Read the PR base/head pair before and after fetching the PR's changed-file patches. Stop if the pair changes during that read or differs from the plan. Fetch the reviews, comments and authenticated user
2. Check every file targeted by an inline comment. All hunk ranges must be accounted for and the counted additions and deletions must match the file totals. Save the exact position of each planned added or deleted line. Return `noop-existing-snapshot` for one matching submitted review and stop on multiple matches. For a new or resumable submission, check pending conflicts and the [duplicate predicates](#refresh-and-duplicate-handling). Bind the target patches to the reviewed pair as described below before creating or resuming a pending review
3. Add stable hidden run and finding markers to the payload
4. Create one `PENDING` review with all inline comments in one request, or select the existing pending review for the exact run. Both paths enter the same pending verification and recovery steps
5. Re-fetch the pending review and its comments
6. Verify state, commit, marker ownership, count, path, exact frozen-diff anchor, body, and the unchanged base/head pair. Prefer returned `line` and `side`; use legacy read-back verification only when both are `None` or missing. First use `original_commit_id` with `original_position`; fall back to `commit_id` with `position` only when both original fields are `None` or missing, never combining fields from the two pairs. The selected commit must equal the planned head commit, and the selected integer position must exactly match the position computed for the planned changed-line anchor from the same complete frozen patch.
7. If pre-submit verification fails, delete the pending review only when exclusive skill ownership can be proven, then stop
8. Submit the verified pending review with the requested event and summary. The last pair check is in step 6. GitHub accepts the event and body in a separate request with no expected base/head parameter. A ref can move between those requests. A successful receipt identifies the reviewed pair. [GitHub review submission API](https://docs.github.com/en/rest/pulls/reviews#submit-a-review-for-a-pull-request)
9. Read after write and verify the final state, commit, complete rendered summary, and every planned root comment's body, marker, path and anchor. Compare the bodies including marker placement and Markdown whitespace, allowing transport line endings and trailing newlines after the marker. Verify the root count. For a submitted modern comment whose current line moved or became unavailable, verify its original line and original commit against the planned single-line anchor, with the same path and side. Reject conflicting original evidence. Use the positions saved in step 2 for every legacy read-back, including reconciliation after a lost response. [GitHub review comment fields](https://docs.github.com/en/rest/pulls/comments#get-a-review-comment-for-a-pull-request) Later changes to the PR diff cannot shift the expected positions of the submitted review. A reply on the submitted review may arrive before read-back. Exclude it from the count only when its parent is a returned root in that review. An unknown parent or unexpected root fails verification. Pending verification and cleanup still inspect every comment.

Matching base/head reads alone can miss a branch that moves away and back during file pagination. For a new or resumable inline review, the script compares each PR target patch with `reviewed_patch_sha256` when the plan contains it. Otherwise it reads the repository comparison at the two full commit SHAs and requires a complete, identical patch for each target. A difference, missing target or unavailable comparison stops before any write. If the comparison omits a target or uses a different merge base from the PR, a plan can use independently retained PR patch fingerprints. Derive these from the original review evidence. Copying hashes from a failed preflight would defeat the check. GitHub's comparison requires read access to repository contents and the JSON response lists at most 300 changed files. [GitHub commit comparison](https://docs.github.com/en/rest/commits/commits#compare-two-commits)

The script never posts issue comments and never falls back to individual inline calls.

## Statuses and exit behavior

Successful JSON statuses include:

- `audit`: read-only state returned
- `valid`: the plan can create a new pending review
- `resume-ready`: an exact skill-owned pending transaction can be resumed
- `noop-existing-snapshot`: a submitted skill-owned review already exists for this exact base/head pair
- `published`: a newly created or resumed pending review was submitted and its final state was verified
- `published-reconciled`: a write response was ambiguous, but remote reconciliation proved the intended final review exists
- `amended`: one submitted skill-owned finding was updated and verified
- `amended-reconciled`: the amendment response was ambiguous, but read-after-write verification proved the requested body exists
- `replied`: one reply to a submitted skill-owned finding was created and verified
- `replied-reconciled`: the reply response was ambiguous, but reconciliation proved exactly one requested reply exists
- `noop-existing-reply`: exactly one identical authenticated-user reply exists on that parent. Multiple matches stop for inspection

Command errors, including invalid CLI usage, are emitted as sanitized JSON on stderr with a nonzero exit code. The envelope contains `status: error`, an `error` code such as `safety-stop`, and a `message` describing the cause. An unreadable request file, invalid UTF-8 text or a decoded request containing an unpaired surrogate returns `invalid-plan`.

An `invalid-plan`, publication-lock `safety-stop`, or preflight `safety-stop` occurs before review creation. Resolve the reported input or coordination condition and run `audit`/`validate` again. `validate` itself is read-only. After any nonzero `publish` result that may follow a write, including `github-error`, `verification-failed`, timeout or create/submit uncertainty, run a fresh `audit` before retrying.

## Refresh and duplicate handling

`refresh` is a semantic mode, not a force flag or publication authority. When either base or head changes, audit the new pair, rebuild coverage and the ledger, and retain existing threads as the discussion locations for old findings. An ordinary re-review request returns a draft. Only when the current request explicitly authorizes publication may genuinely new findings be published through the concurrency boundary above. The script permits one skill-owned review on the new snapshot but refuses a second one for the exact same pair.

Apply the [review continuity rules](review-criteria.md#review-continuity-and-convergence) when rebuilding that evidence. A previous-head repair comparison may supplement the current base/head review, but does not change the script's snapshot, duplicate or anchor gates. Guidance provenance, round allowances and finding outcomes stay in the internal/session record; do not add fields to the schema-v2 plan or use the summary as a duplicate-finding fallback.

For a same-pair no-op, the helper requires one supported review marker in its final paragraph, an identified author, a review commit matching the marker head, and a recognized submitted state (including `DISMISSED`). The submitting account may differ from the current account. A same-pair marker with ambiguous placement, conflicting metadata, or multiple matching reviews stops publication for inspection.

For a new or resumable submission the helper checks every existing inline comment. A matching supported `finding_id` or an identical body after marker removal, outer whitespace trimming and line-ending normalization stops the plan. The exact owned pending run being resumed is exempt for its own marked comments and must still pass pending verification. Apply the [semantic duplicate criteria](review-criteria.md#existing-discussions-and-duplicates) to genuinely different concerns and preserve their evidence. Never rename a finding to bypass either check.

On `noop-existing-snapshot`, `validate` distinguishes `planned_inline_count` from `existing_inline_count`. The `inline_count` returned by `publish` counts the existing review's top-level inline comments. Replies carrying `in_reply_to_id` do not add threads. The renderer derives its `Findings` row and evidence minimum from comments in a schema-v2 plan. For the session result use the [submitted-review reassessment criteria](review-criteria.md#reassess-a-submitted-review). No second submission, standalone comment or replacement review is authorized by this status.

For a new or resumable plan, preflight checks pending reviews in two steps:

1. A supported review marker naming the planned base/head pair identifies a candidate. To resume, there must be exactly one pending candidate, its author must be the authenticated user, and its run must match the plan. An ambiguous marker, another author, a different run, or multiple candidates stops the transaction.
2. Any other pending review authored by the authenticated user blocks publication on this PR, regardless of its pair or marker. This includes a human draft. A pending review by another account enters the pending-conflict check only through a supported marker naming the planned pair.

If validation fails on pending state or an advancing pair, audit the review ID in the error. If there is no ID, use the PR-level audit to inspect candidates, including the old pair when the PR advanced. Report an obsolete blocking draft's ID and observed ownership so its owner can inspect and discard it before fresh validation. For successful validation, follow the [publish gate](#validate-and-submit).

## Failure recovery

- If a pre-submit pair check detects a change, stop. During publication, failed verification of a newly created or resumed pending review enters owned-pending cleanup. Read-only `validate` leaves it in place. The final observable freshness boundary is [submission step 6](#validate-and-submit). Count the abandoned snapshot against the [review allowance](review-criteria.md#episode-and-allowance). Restart on the new pair only if an attempt remains. At exhaustion, finish any write reconciliation and return the available result or draft with the freshness gap, unresolved concerns and the next bounded check
- Invalid or missing anchor: correct the plan from the frozen diff; do not move the comment to a nearby context line
- Permission denied: report the `gh` error; do not use another API, browser, issue comment, or summary-only fallback
- Create or submit response ambiguous: run `audit`; the script itself reconciles markers once and never blindly retries
- Amendment or reply result remains ambiguous after the script's reconciliation: keep the mutation file, inspect the target comment or thread through authorized read-only GitHub tooling, and do not retry until the intended remote state is conclusively present or absent
- Amendment read-after-write verification fails: do not blindly restore the prior body or issue another patch; report the target review and finding identifiers and reconcile the current comment first
- Pending verification failed: cleanup requires the authenticated author's pending review, its planned summary, and distinct planned root comments belonging to that review and author. The complete rendered bodies include their trailing markers. Transport line endings and a final newline after the marker are accepted. An edited Markdown body or moved marker leaves the draft in place
- Final verification failed after submission: report the review ID and observed state; do not add a replacement review
- Human pending review present: leave it untouched and ask the user to submit or discard it before publishing

If ownership or deletion cannot be confirmed, report the review ID, the sanitized verification and cleanup errors, and audit before retrying. Never delete a review merely because it is pending.

## Owned finding amendments

When the user explicitly asks to correct the wording of a submitted skill-owned finding, use `amend` rather than an ad hoc API call. The amendment file uses this exact schema; `base_sha` and `head_sha` identify the submitted review snapshot, and `body` omits the hidden marker.

```json
{
  "schema_version": 2,
  "base_sha": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "head_sha": "0123456789abcdef0123456789abcdef01234567",
  "review_id": 456,
  "finding_id": "retain-permission-on-empty-update",
  "body": "issue (blocking, high, security): 빈 권한 목록의 실패 경로를 명확히 합니다\n\n변경된 분기가 기존 권한을 유지하는 조건과 영향, 최소 수정 경로를 정확히 설명합니다."
}
```

```bash
python3 "$GH_REVIEW_TRANSACTION" amend \
  --pr https://github.example.com/owner/repo/pull/123 \
  --amendment /tmp/gh-review-amendment.json
```

The script permits wording-only corrections after proving the review and comment are submitted, authored by the authenticated user, owned by matching review/finding markers, and still bound to the current frozen base/head pair. The replacement header's disposition, severity, and category must exactly match the submitted finding so the review summary counts remain valid. It preserves the original run marker, performs one PATCH, and reads the comment back. It never moves the anchor or changes human-authored material. If classification or summary must change, stop; that requires a separately designed review-level amendment contract.

A successful result reports the status, PR, frozen base/head pair, review ID, comment ID, finding ID, and comment URL. Remove the temporary amendment file after the verified result unless the user asks to retain it.

## Owned finding replies

When the user explicitly asks to respond to a submitted skill-owned finding, use `reply`. The reply file uses this exact schema. Its `base_sha` and `head_sha` identify the original submitted review snapshot, not necessarily the current PR snapshot, and `body` is a plain response without a skill marker.

```json
{
  "schema_version": 2,
  "base_sha": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "head_sha": "0123456789abcdef0123456789abcdef01234567",
  "review_id": 456,
  "finding_id": "retain-permission-on-empty-update",
  "body": "수정 커밋 89abcde에서 빈 목록도 명시적 교체로 처리했습니다."
}
```

```bash
python3 "$GH_REVIEW_TRANSACTION" reply \
  --pr https://github.example.com/owner/repo/pull/123 \
  --reply /tmp/gh-review-reply.json
```

Under the [finding's reply lock](#publication-concurrency), the script verifies the original target's ownership. Exactly one matching reply by the authenticated user on that parent returns `noop-existing-reply`, including on a retry after another call releases the lock. Multiple matches return `safety-stop`. For a new reply, the original review may be historical. The script re-reads the current base/head pair immediately before writing, stops if it changed during preparation, and verifies the single posted reply by reading it back.

A reply result reports the original `review_base_sha` / `review_head_sha`. The `current_base_sha` / `current_head_sha` pair comes from the pre-write read for a new reply or a fresh read before returning a no-op. The legacy `base_sha` / `head_sha` fields also identify the original review snapshot. It also reports the review, target comment, reply comment, and finding IDs plus the comment URL. Remove the temporary reply file after the verified result unless the user asks to retain it.

## Safety boundaries

- Do not hand-build `comments[][line]` fields; use the JSON plan
- Do not accept `line: null`, legacy `position`, file-level comments, or context-only anchors in a plan or write payload. A read-back response may use a legacy pair only under the exact fallback, complete frozen-patch, and planned-head checks in the [submission protocol](#validate-and-submit).
- Do not copy review text into the summary when an inline anchor fails
- Do not retry a timeout by creating another review
- Do not edit, dismiss, resolve, reply to, or delete human review material
- Do not treat a static validation result as evidence that findings are semantically correct
- Do not claim successful publication until the final read verifies the expected state and comment count
