---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-pr-description-concurrency-validation",
  "revision": 6,
  "audience": "public",
  "subjects": [
    {"kind": "skill", "key": "skills/pr-descriptor/SKILL.md", "source_revision": null, "content_sha256": "6f1b4d712c37656ea9afefc6b1a4ab02281efce6413ecc2e33d3ece3c4420275"},
    {"kind": "resource", "key": "skills/pr-descriptor/scripts/pr_description_transaction.py", "source_revision": null, "content_sha256": "1430ac9f8a0ffedb672c9e191c30a53d4fcbd5cff7ac1695bf5ec6f22a5b8600"},
    {"kind": "resource", "key": "skills/pr-descriptor/scripts/test_pr_description_transaction.py", "source_revision": null, "content_sha256": "86497815af9c23d9b32f9e7537f59eca934cca960cf1bd5957f5bcc58117f6f9"}
  ],
  "work": {"basis": "evidence-gap", "state": "open", "readiness": "waiting"},
  "knowledge": {"state": "supported"},
  "evidence": {"kinds": ["static-observation", "generalized-private-observation", "public-execution"], "maturity": "observed-stage-execution", "execution": "run", "coverage": "partial"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "not-proposed"},
  "relations": {"related": ["ir-documentation-content-role-validation", "ir-pr-description-draft-snapshot"], "supersedes": []}
}
---

# PR-description publication concurrency validation

## Context And Applicability

The improvement question is whether PR-description publication checks the body
and concurrency marker captured **before drafting**, rather than accepting a
new baseline after the candidate already exists. The [PR Descriptor skill](../../../skills/pr-descriptor/SKILL.md#separate-composition-from-publication)
owns the workflow, and its [transaction helper](../../../skills/pr-descriptor/scripts/pr_description_transaction.py)
owns deterministic final checks, one file-based write and post-write
verification. The [draft validation record](draft-snapshot-validation.md)
covers how a writer selects and describes the tree being proposed.
Review and comment publication have their [own transaction record](../gh-review-pr/pr-review-live-validation.md).

The prior helper read an already-written candidate, fetched the then-current
remote body, created its backup from that fetch, and compared the marker only
across its own subsequent fetches. A concurrent edit between the user's original
capture and helper entry could therefore become the helper's fresh baseline,
allowing a candidate drafted against older text to overwrite that edit. The
problem was the capture boundary, even though later pre-write checks existed.

The corrected workflow resolves the exact PR, captures its body and `updatedAt`
into a separate backup and marker, and then drafts the complete candidate in a
different file. The helper requires that **pre-existing** backup and mandatory
`expected_updated_at` / `--expected-updated-at`; it never creates or overwrites
the backup. It compares both body and marker to that capture on entry and again
immediately before publication, stopping on either mismatch. The old standalone
call interface intentionally fails without the new inputs; callers must
complete capture before drafting and pass the captured values.

## Evidence And Evaluation

### Source And Execution Boundary

Revision 1 assessed the uncommitted November 2 skill entry, helper and test
file. Its three original fingerprints are preserved in revision 1 of this file
at `fedf8d79a2874283c64a560436b4477511428226`. That commit also supplies
the baseline for the November 28 comparison. The final November 28 entry had SHA-256
`64d1ef2bb80e7965294b675a8f492ed0819f4c4c203ca46c6704b71518f0f69d`. The first
November 29 input checks used entry `d058cc559f0e5ece61208b6ca7c769b15588c14745bcc25f99c55eef0a74bd3d`.
Both used helper `974c3f5e35274735f6468f321e16edf13daae8a0e95df9bf3b5f204fefd10e2a`
and tests `317544701e8b12ecb430818ac63f9b44c09a9befd1821bd10a08dd216361233e`.
The separate-file check below used entry
`0b0914e9f03f0b282376d843275c113a31b147a5eff16f2f4bafaf8ec88f76bc`.
The entry in the metadata also restores the Korean summary length rule. Both
entries use the helper and tests identified in the metadata. The earlier
whitespace-only correction also ran on uncommitted files. Its individual
SHA-256 fingerprints were:

| Earlier November 28 subject | SHA-256 |
|---|---|
| `skills/pr-descriptor/SKILL.md` | `285ceb98e89d8110f3a394b18c64fb993f9ea8f99d5984e6875ef63751ac4968` |
| `skills/pr-descriptor/scripts/pr_description_transaction.py` | `d7f70cfcda94924197fd9fbeadb1af296bfe2d9a03cd08bcead32f683da2e947` |
| `skills/pr-descriptor/scripts/test_pr_description_transaction.py` | `275d3d1bcbb1aa4640735d8957385737e411fcd74fd274f954d1333ba1dce2c1` |

Both November 28 candidates have a null `source_revision`.
The public [offline test suite](../../../skills/pr-descriptor/scripts/test_pr_description_transaction.py)
uses a fake remote and fake command runner, so it is executable public evidence
without external writes. Completed-run observations and the author-separated
review are reported from the originating private conversation. Its diagnostic
scratch was removed after review, and no surviving raw log or hidden actor trace
is asserted. A separate closeout resource recheck is distinguished below.

The reported author execution on Python 3.14 passed all **14 offline tests** in
0.010 seconds. The subsequent closeout log recorded the same 14 tests passing
in 0.012 seconds; this is a resource recheck, not another independent workflow
trial. These are deterministic resource tests, not a fresh agent task using the
full skill. To reproduce the 14 tests, run
`python3.14 -B skills/pr-descriptor/scripts/test_pr_description_transaction.py -v`
at the root of a checkout of `fedf8d79a2874283c64a560436b4477511428226`.
The November 2 tests covered:

| Control | Observed assertion |
|---|---|
| Matching capture | Exactly one candidate write and exact post-read body; original backup bytes retained, including CRLF and an empty original body. |
| Empty candidate | Zero remote reads/writes without a current-turn clear flag; the explicitly allowed clear publishes an empty body and preserves the backup. |
| Remote update during drafting | Entry mismatch stops on the first fetch with zero writes, preserving the other actor's body and original backup. |
| Wrong marker or backup body | Either entry mismatch stops with zero writes. |
| Marker change at recheck | Two fetches, then zero writes. |
| Body change with the same marker | The body comparison stops at recheck with zero writes. |
| Missing or non-file backup | Refusal before remote access; no backup is created. |
| Missing, empty, whitespace-only or `None` marker | Required API argument or validation rejects it before remote access. |
| CLI marker requirement | Missing or empty `--expected-updated-at` fails before remote access. |
| Missing candidate or shared candidate/backup path | Refusal before remote access, preserving the backup. |
| Candidate mutation detected after validation | Refusal after the first fetch and before publication. |
| Post-write body mismatch | Exactly one write, then verification failure with no retry or restore. |
| Authorization and exact full URL | Missing current-turn publication authorization and a shorthand PR target fail before remote access. |
| `gh` adapter | Full PR URL, target-derived `GH_HOST`, `shell=False` and `--body-file` with the candidate path; no inline body or stdin publication. |

The November 2 helper read UTF-8 files with `newline=""`, retaining exact line endings for
body comparison, and treated the backup as read-only. It validated a non-empty
marker, distinct resolved file paths, actual files and a non-empty candidate
unless clearing was explicitly allowed. It re-read the candidate before the
last remote check, then verified the observed published body against the
originally validated candidate text.

An independent named code challenger statically reviewed the frozen skill,
helper and tests and returned no actionable issue in the current delta. It did
not execute the reviewed code. It retained two pre-existing limits: a remote
edit can occur between the last fetch and the write, and the candidate file can
change between its final read and the command's publication read. A later
post-write mismatch can report failure after a write has occurred; it cannot
undo an overwritten concurrent edit. The implementation supplies **no atomic
compare-and-swap guarantee**. The November 2 assessment established no live
provider trial, fresh agent publication workflow or general concurrency guarantee.

The original safeguards required explicit current-turn authorization, an exact
full PR URL and a separate candidate file. A zero-length file required an
explicit clear request. Publication was file-only, never stdin, inline body
or command substitution. The captured backup is retained until exact post-publication
verification succeeds. Failures and mismatches do not permit a success claim or
blind follow-up write. Restoration requires evidence that the just-completed
write caused the problem and that no concurrent update occurred; otherwise the
state is reported for direction. The helper itself performs no automatic retry
or restore.

Result is **PASS** for the reported 14 offline resource tests and no actionable
delta from the bounded static challenge; Evidence Coverage is **partial**.
Static source and resource execution support the capture-boundary correction.
They do not demonstrate that an agent always captures before drafting, that a
caller supplied a genuinely prior capture, or that a live provider prevents
races. General workflow improvement and comparative effect were **not assessed**
in that November 2 run.

### Historical usage reviewed in November

On August 13, a document cleanup request led to an unrequested PR edit.
The command read an empty standard input, exited successfully, and the remote
read-back showed a zero-length body. A later file-based edit published a
7,644-character description. The read-back confirmed that updated text, without
establishing an exact restoration of the original. This incident concerns
authority and transport. The subsequent November capture correction addresses
edits by another writer during drafting.

From November 5–27, nine requests accounted for ten verified description
writes across eight distinct enterprise PRs. One request covered two PRs.
Two PRs each received a second user-requested revision. Sampled full traces
on November 13 and 27 showed capture of body and marker before drafting,
file-based publication, and read-back against the candidate. A separate
November 2 run used a wrapper around the older interface and is excluded from
the ten. These are ordinary workflow observations. Exact installed revisions,
live conflicting writes and provider atomicity were not established. After
successful writes, one user revision requested the original routine body and
the role of each operation. Another requested the routine's full name. A
separate September request needed evidence for index use and expected load
without a query listing. The
[Korean database examples](../../../skills/pr-descriptor/references/examples-ko.md#databasemigration)
illustrate these content choices with synthetic inputs.

### Blank-body regression checked on November 28

The baseline rejected a zero-length candidate but accepted whitespace alone.
On the same fake remote, both an ASCII space/tab/CRLF candidate and an
ideographic space produced three reads, one write and a verified result.
The revised CLI rejected both before the first remote read or write. It uses
the whitespace check only to decide eligibility. Padded, nonblank UTF-8
Markdown including CRLF was published and verified exactly. Explicitly
authorized clearing still wrote the empty file once. A clear flag alone
supplied no publication authority. Each control preserved the original backup.

The baseline suite passed 14 tests on Python 3.14. Its test fixture used a
`Path.write_text` keyword unavailable on Python 3.9. Writing the fixture's
exact UTF-8 bytes let both interpreters exercise the same assertions. Before
the helper change both whitespace regression cases failed. After the change
all 15 tests passed on Python 3.9 and 3.14. Result is **PASS** for this matched
resource comparison, with **partial** workflow coverage. The August incident
used empty stdin. The whitespace-only candidate was reproduced offline.

### Leading UTF-8 byte-order mark checked on November 28

A candidate containing only the UTF-8 byte-order mark (BOM), or that mark
followed by whitespace, passed the earlier CLI check. With publication
authorized and clearing unauthorized, each made three simulated remote
reads and one write. The final CLI rejected both before any remote access.
It ignores one optional leading BOM only when deciding whether the body is
blank. A nonblank Korean body with an initial BOM, an internal U+FEFF and
CRLF survived publication and read-back byte for byte. With explicit authority
both to publish and to clear, the blank candidate was written exactly as
supplied. Clear authority alone produced zero reads and writes. The backup
retained its original bytes throughout.

The historical command above passed 14 tests at its named commit and 15 on
the earlier November 28 candidate. The final suite passed 16 tests on both
Python 3.9.6 and 3.14.6. These are CLI and helper checks with a simulated
remote. They leave the two previously recorded race windows open.

### Publication input checks on November 29

The entry now gives the canonical PR URL shape and specifies UTF-8 for both
the candidate and original-body backup. On Python 3.9 and 3.14 the existing
helper accepted two UTF-8 files for a canonical URL, made three simulated
reads and one write, and verified the body. A UTF-16 candidate or backup,
a files-tab URL, and a query-bearing URL each stopped before remote access.
These checks exercised invocation and local input handling.

Two filenames for the same file also passed the earlier helper's path
comparison. With a hard-linked candidate and backup containing the original
body, the simulated provider observed three reads and one write. The revised
helper rejected the same pair before any remote access. Two independent files
containing identical bytes still produced one verified write and preserved
the backup. This check establishes file identity at entry. The remaining
intervals between the last checks and the write are described in the
[recovery rules](../../../skills/pr-descriptor/SKILL.md#failure-and-recovery).
The resulting offline suite passed all 17 tests on Python 3.9.6 and 3.14.6.

## Work And Acceptance

The source defect is corrected and its offline controls passed. Broader
validation remains open, waiting for an explicitly authorized PR target and a
bounded question that needs live or fresh-agent evidence. This record assigns
no performer, authorizes no external write and sets no automatic live trial.
Establish the relevant current-turn publication authority, safe target, current
source identity, expected observations and task-specific resource limits before
selecting such work.

For a selected workflow trial, observe capture before candidate creation and
passing of the unchanged backup and marker. Retain successful publication and
zero-write controls for an edit during drafting, wrong capture, changed body or
marker, missing files, unauthorized publication and unauthorized clearing, plus
post-write mismatch handling. Only an explicitly authorized safe live write can
add live provider evidence; simulated remote behavior cannot be relabeled live.

Any claim that the remaining race windows are closed requires a separately
reviewed mechanism and tests for remote atomicity and candidate immutability.
The current correction does not promise either. A future trial may retain these
limits deliberately rather than change architecture; record its scoped outcome
and leave unsupported guarantees unclaimed. Revisit on helper/caller changes,
provider behavior changes, a contrary observation or a requested broader
guarantee. Do not rerun identical checks without a new evidence need.

## Outcome And Reuse

The supported lesson is that an overwrite guard must compare against the
capture used to draft the candidate. Re-fetching and backing up a newer body
after drafting cannot protect changes that happened during drafting. Requiring
the caller's original backup and marker closes that tested boundary while
preserving the existing publication, verification and recovery rules.

The canonical record is
`evidence/skills/pr-descriptor/publication-concurrency-validation.md`, listed once
in the common catalog. The primary approved public fitness after checking the
problem, controls and limits against source/tests and excluding private paths,
identities, traces and associations. Separate human case acceptance is not
requested. Source correction, record admission, external publication, installed
skill refresh and observed agent use remain separate facts. No external PR
description was written by these offline tests or this record.

## History

- Revision 1, 2026-11-02: recorded the actual after-drafting baseline defect,
  required pre-drafting capture, read-only exact backup, intentionally changed
  caller interface, 14 reported passing offline controls and bounded static
  challenge. Retained both pre-existing race windows and the absence of live
  or fresh-agent workflow evidence. Consolidation adds no new trial or
  publication authority.
- Revision 2, 2026-11-28: added generalized authority and publication
  observations, the matched blank-body regression and its authorized controls.
  The remaining live concurrency checks and both race windows stay open.
- Revision 3, 2026-11-28. Pinned the historical 14-test command to its commit
  and recorded the leading-BOM regression, the byte-preservation controls
  and the 16-test suite with the individual source fingerprints.
- Revision 4, 2026-11-29. Clarified the two body files and URL accepted by the
  helper and verified those inputs offline. The live concurrency work remains open.
- Revision 5, 2026-11-29. Recorded the hard-link regression and its
  equal-content control with a simulated provider.
- Revision 6, 2026-11-29. Identified the suite run after the hard-link fix
  and the entry used for it, dated the field observations, and linked the
  separate evidence for drafting against the selected tree.
