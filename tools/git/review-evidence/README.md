# Local review evidence

Prepare shared raw material once for independent reviewers of the **same**
change. Use this optional tool when repeated collection or large logs justify
the cost of copying and rechecking. Direct inspection remains available. The
collector reads local Git data and files. It never runs tests, installs tools,
contacts a PR service, grades behavior or grants approval.

Use a trusted copy of [review_packet.py](review_packet.py) and
[unittest_log.py](unittest_log.py) on a trusted POSIX host with Python 3.9+
and Git with `--no-lazy-fetch` support. Tested with Git 2.50.1, Python 3.9 and 3.11.
Run the collector from a trusted location outside an untrusted candidate.
Do not run a PR's tool, environment or repository configuration as trusted code.
The tool assumes a quiescent local checkout, trusted Git configuration and
private storage. File hashes detect changes against an independently held
digest. They cannot authenticate the writer or exclude transient concurrent edits.

## Freeze the inputs

Use an existing private task directory outside all checkouts and Git metadata.
Set `tool` to the trusted script, `repo` to the checkout root and `task` to that
directory. Set `base` and `head` to the exact reviewed revisions. Prepare the
authoritative raw diff, guidance and applicable context first. Include any
required environment, dependency and configuration records. Keep evaluator
answers, author conclusions and out-of-scope private data out of these inputs.

If you plan to index a run, prepare `expected.ids` **before freezing the
packet and running the tests**. List one fully qualified test ID per line,
for example `sample.Tests.test_one`. Check the inventory against the required
scope, including baseline tests and authorized changes. Discovery alone can
miss a removed test. Otherwise omit `--input tests=…` from the command.

```sh
python3 -B "$tool" freeze --repo "$repo" --base "$base" --head "$head" \
  --input diff="$task/change.diff" --input guidance="$task/guidance" \
  --input tests="$task/expected.ids" --out "$task/review"
```

- `--head` records the two resolved commits and complete Git path, mode and
  object inventories. The collector checks local blob availability. Read raw
  blobs from the pinned local objects. Dirty files
  are excluded. A gitlink identifies a commit in another repository, whose
  contents require separate evidence. Recheck live refs and PR state through
  their owner even when supplying fixed SHAs.
- For a local uncommitted review, **replace** `--head "$head"` with `--worktree`.
  This copies the entire on-disk candidate, including nonignored untracked files.
  Inspect scope, sensitivity and disk budget first. Use another method if any
  included material may not be shared. The index supplies tracked paths. The
  working bytes determine the change, so staged-only intermediate versions and
  ignored extras need separate evidence where relevant. The tool checks executable
  mode and reads link text without following the target. When a captured link
  replaces a directory, its former files are absent from the candidate. An
  ignored link blocking a tracked path prevents capture. Copies in `candidate/`
  are regular read-only files. Use the manifest for their original modes.
  Unmerged or hidden index entries, submodules, unsupported path encodings,
  case differences between the index and disk, and non-file inputs can
  prevent capture. Canonically equivalent Unicode spellings use Git's name.
  No clean filters or text conversion are
  applied. Generated, external or ignored dependencies need explicit coverage.
- `--input NAME=FILE` adds a named regular file to `inputs/`. Use unique simple
  names consisting of ASCII letters, digits, underscores and hyphens. Keep
  originals available. Record the emitted `sha256` outside the packet as `pin`.
  `packet.json` binds the repository, refs, collector environment, supplied
  inputs, changed paths and `manifest.json`. A path inventory cannot establish
  that the supplied diff, dependencies or guidance are complete or authoritative.

## Index a test run when useful

Use a [packet with a frozen test inventory](#freeze-the-inputs). An authorized
runner separately captures the exact command, test environment, exit code
and complete combined output from the reviewed state. Set `command`,
`environment` and `status` to those recorded values and save the output in
`run.log`. Use plain UTF-8 `unittest -v` output from a single run. Use LF or
CRLF line endings for both files. The index preserves exact ID spellings and
counts lines by LF, including when a diagnostic contains a Unicode separator.
Set `row_format` to the runner's actual format. Choose `class` for
`test_one (sample.Tests) ... ok` or `id` for
`test_one (sample.Tests.test_one) ... ok`. Verify the format on a known test.
The last component of a class name can coincide with a method name.

```sh
python3 -B "$tool" tests --repo "$repo" --packet "$task/review" --sha256 "$pin" \
  --log "$task/run.log" --row-format "$row_format" --exit-code "$status" --command "$command" \
  --environment "$environment" --out "$task/run"
```

Save the returned `sha256` separately as `run_pin`, even when `tests` exits 1
with [gaps](#recheck-before-sharing-relying-on-results-and-closing).
Start with the counts and gaps on stdout. For gaps, each listed category shows a total and up to five
IDs or raw line numbers. Follow the original lines and inspect the full index
when needed. Avoid copying the full index into every prompt.
`results.json` retains all observed rows with test ID, outcome,
skip reason where applicable and line in `raw.log`. It also lists missing,
unexpected and duplicate identities, other nonempty line numbers, and the runner's
declared inputs. A recognized split header, including one with a test docstring, remains
unclassified because a warning can occupy the same position. A hash binds
supplied bytes. Confirm when and where the run happened from original evidence.

## Recheck before sharing, relying on results and closing

Use the same resolved checkout path as at capture. Matching commits in another
checkout do not suffice. Current verification also rereads each named input
at its recorded original path. A reviewer who can inspect the pinned copies
but cannot reach the originals must leave current verification open or obtain
fresh evidence.

The first command checks the packet against current inputs. Use the second
command to check a recorded test run as well.

```sh
python3 -B "$tool" verify --repo "$repo" --packet "$task/review" --sha256 "$pin"
python3 -B "$tool" verify --repo "$repo" --packet "$task/review" --sha256 "$pin" \
  --results "$task/run" --results-sha256 "$run_pin"
```

| Exit | Meaning for `tests` and `verify` |
| --- | --- |
| 0 | Recorded inputs match. Only `tests` and `verify --results` also check exact observed test membership, passing rows, a successful footer and a declared exit code of zero. |
| 1 | The run has gaps. The index and raw log remain available. Inspect skips, warnings, failures, unexpected rows, truncation, alternate runners or format changes. |
| 2 | Evidence is unavailable or changed, or arguments are invalid. Fix the input or use direct evidence. |

Rebuild affected evidence after changes,
including changes outside the manifest. Recheck live approvals, authority,
guidance, callers and external state separately. No step authorizes publication.
Remove only task-owned artifacts after all reviewers and recovery work finish.

## Compare after a change or at handoff

Freeze the new state into a separate directory. Give the current packet and
the prior packet their own independently saved digests.

```sh
python3 -B "$tool" compare --repo "$repo" --packet "$task/next" --sha256 "$next_pin" \
  --previous "$task/review" --previous-sha256 "$pin"
```

Both packets must name the same resolved checkout. The command verifies the
new state against that checkout. It checks the previous packet as a historical
record, including its stored input copies and the availability of its pinned
commit trees and blobs, without rereading the old input paths. Exit 0 means the comparison ran, including
when differences exist. Inspect `base_paths`, `candidate_paths`, changed named
inputs and metadata. The collector environment is provenance. A different
interpreter can recheck the same bytes. Pin execution conditions explicitly
with `--input environment=FILE` if they matter. A difference in a supplied
path counts even when the file contents match.

Use the comparison to focus follow-up. Check the entire change from its base
as well as the repair since the last review. Account for callers, dependencies
and current instructions or permissions that may have changed independently.
Renew affected checks whenever impact is uncertain. Preserve unresolved
issues at the existing handoff owner. Temporary paths expire with the task.

## Example omission challenge

Adapt the following prompt to the active review contract. Supply only authorized
paths, with the pinned identities and original sources. Keep each fresh review
separate from informed discussion and from the author's history.

```text
Independently look for omitted defects in <scope> under <task constraints
and trusted review rules, revision, digest and limits>. Use <base commit>,
<verified packet path and pin>, <raw diff, source and consumer locations>,
<original validation, results and pins, known gaps>. Check the raw change
and follow affected behavior through callers to its final consumer.
Test each hypothesis against counterevidence, including passing controls.
Return concrete triggers, prior and current behavior, causal lines, impact,
evidence for and against, severity and confidence. Identify inspected paths,
unassessed coverage, context exposure and any bounded validation request.
Use read-only inspection. No execution of reviewed code, edits, delegation,
publication or approval. Return after <assigned scope and stop conditions>.
Report usage and remaining capacity where observable under <actual limits>.
```

For a comparison, give one arm direct access to the same original sources and
the other the verified references and index as well. Keep the semantic task,
reviewer competence and access identical. Include a changed passing ID, a
skipped required check and a behaviorally passing change with a broken ownership
constraint. Independently grade the first returns before considering
[whole-task measurements](../../../scripts/skill-benchmark-format.md#optional-resource-measurements).

## Test the collector

Run the tool's tests from the asset repository root.

```sh
python3 -B -m unittest discover -s tools/git/review-evidence/tests
```
