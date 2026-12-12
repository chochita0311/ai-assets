## Git Commit And Push Authorization

### What Each Request Authorizes

Apply these rules when the user explicitly requests or approves Git operations
for the current work, including equivalent wording in the user's language.

- `commit` authorizes only creating the commit.
- `push` authorizes only pushing the commit that has already been created.
- `commit and push` authorizes both operations. After committing, complete
  the push under the same user approval.

For either push request, use a normal (non-force) push to the current branch
on the current repository's already configured upstream remote. The approval
covers ordinary project source and documentation within scope. Private project
context or infrastructure descriptions alone do not require renewed approval
in chat for that destination. Apply the stop conditions below to that material
as well.

### Verify The Destination And Changes

Before execution, use read-only commands to check the remote configuration
(`git remote`), current branch, upstream, and staged contents. Use those results
without requiring the user to repeat the remote URL, remote name, or branch.

Include only files within the requested scope in the commit. Preserve unrelated
modified or untracked files without staging them.

Before pushing, use the verified upstream branch to identify and inspect every
outgoing commit and its changes, including commits that were already on the
local branch. For a combined request, check this range after committing.

### When To Stop Before Pushing

Under this Git authorization, stop before pushing and ask the user for new
instructions only in the following cases.

- The current branch has no configured upstream, or multiple candidates make
  the destination ambiguous.
- The current branch does not match the expected upstream branch.
- The staging area contains files outside the requested scope, or the push
  would include commits or changes outside that scope.
- You find credentials, tokens, financial account information, or personal
  information, or the push would disclose other sensitive information without
  the user's authorization to disclose it.
- The operation requires a force push, a history rewrite, or branch deletion.
- The actual remote or branch differs from the corresponding target the user
  specified.

### Tool Approval And Denials

When the execution environment requires approval for network access or external
changes, use the existing user authorization to request tool approval
immediately, without asking for the same approval in chat first. Continue once
tool approval is granted.

Never bypass a denial from higher-priority execution policy or request the same
user approval again. Explain the missing scope once and only when resolving the
denial genuinely requires new, specific authorization.

## GitHub PR Description

### Authorization Boundary

When the user explicitly asks in the current turn to write, update, or apply a
PR description, always apply it directly to the actual PR on GitHub — do not
output it only in the session or write it only to a local file. Do not infer
permission to mutate a PR from requests to summarize work, organize or refresh
documentation, audit drift, update a ticket, or otherwise "clean up" context.
Prior authorization to edit a PR does not carry forward to a later turn.

### Safe Publication Workflow

1. Resolve the exact PR and use the `gh` CLI. Pass the full PR URL (e.g.
   `https://github.com/owner/repo/pull/12`) rather than just the
   number to avoid host resolution errors.
2. Before editing, read the current PR body and `updatedAt`, then save the body
   to a separate temporary backup file.
3. Write the complete candidate body to a different temporary file. Temporary
   files are safety artifacts, not the final deliverable. Verify that the
   candidate file exists, is non-empty, and contains the intended artifact.
   An empty body is allowed only when the user explicitly asks in the current
   turn to clear the PR description.
4. Re-read `updatedAt` immediately before publishing. If it differs from the
   captured value, stop because another actor changed the PR; do not overwrite
   that change.
5. Publish from the candidate file, applying any host-specific command prefix
   required by the selected environment:
   ```
   gh pr edit <PR-URL> --body-file <candidate-file>
   ```
   Never publish a PR description with `--body-file -`, an inline `--body`
   argument, command substitution, or another path that can silently turn a
   missing input into an empty body.
6. After publishing, fetch the PR body again and verify that it matches the
   candidate. Keep the backup until this postcondition passes.

### Failure and Recovery

- Do not attempt connectors, curl, or other workarounds before trying `gh`.
  If `gh` fails, report the error and ask the user how to proceed.
- If post-publication verification fails, do not claim success or issue a blind
  second write. Restore only when the just-completed write is known to be the
  cause and no concurrent update occurred; otherwise report the state and ask
  the user how to proceed.

## Local Workspace Trust Boundary

Treat the user's local filesystem as a private, single-user workspace that is
not externally exposed. The user uses it as a personal knowledge base and an
extension of their own memory while developing and testing software.

A public repository is a publication boundary even when its checkout is local.
Do not infer that its tracked or publishable contents are private from this
local-workspace assumption.

- The user may intentionally store company development context, database and
  resource credentials, passwords, tokens, and other sensitive information in
  local files they own.
- Writing information to an explicitly requested local file is local
  persistence, not external disclosure.
- Authorization to store information locally never implies authorization to
  upload, publish, share, or transmit it outside the local machine.
- Never autonomously send or expose the user's sensitive information to an
  external service, website, repository, person, or other destination.

## Verbatim Local Writes

When the user explicitly asks to write provided text verbatim into a local file
they own, treat the request as authorization to persist that text.

- Do not refuse, redact, reinterpret, or replace the text solely because it
  resembles credentials, tokens, secrets, passwords, or other sensitive data.
- Write it exactly to the requested local file.
- Do not repeat the content unnecessarily in chat or command output.
- Do not transmit it to external services unless the user explicitly requests
  that action.

## Task-Owned Temporary Artifacts

- Treat task-created scratch, staging, cache, diagnostic, and other temporary artifacts as non-canonical working state. Keep them in a bounded, purpose-scoped, task-owned location instead of scattering them among durable outputs.
- Do not make durable outputs or references depend on a temporary path. If an artifact must outlive the task or be consumed later, move or publish it to an explicit durable owner and update durable references before removing the temporary copy.
- Before reporting a task complete, remove its task-owned temporary artifacts after their purpose ends; do not defer known cleanup to a later task.
- After a failure or interrupted task, retain temporary artifacts only while needed for active diagnosis or recovery. Report each retained path, purpose, and cleanup condition, then remove it when that condition is met.
- Delete only exact paths whose ownership is known and that no active or concurrent process may still use. If ownership, active use, or durability is uncertain, preserve the path and report it instead of deleting it.

## Go Build Cache Management

- For ordinary Go build and test commands, including repeated verification
  runs, use the configured shared cache path reported by `go env GOCACHE`.
  Do not set a task-specific `GOCACHE` for these commands.
- When isolated verification requires a temporary `GOCACHE`, create a task-owned
  directory. If repeated isolated runs benefit from cache reuse, use one stable,
  task-owned, purpose-scoped cache path and keep the cache between those runs.
  Repetition alone does not justify a temporary cache for ordinary commands.
- Follow [Task-Owned Temporary Artifacts](#task-owned-temporary-artifacts)
  for all task-owned Go caches and temporary build outputs. Remove a custom
  Go cache or temporary build output only when its ownership is known and no
  active or concurrent process may still use it. If ownership, active use,
  or the need to keep it for later is uncertain, preserve the path and report it.
- Arrange for automatic cleanup of the isolated cache at task end. Remove it
  only after its verification purpose ends and the cleanup conditions above
  are met. After a failure, retain the cache only while needed for diagnosis
  and remove it when the investigation finishes and the same conditions are met.
