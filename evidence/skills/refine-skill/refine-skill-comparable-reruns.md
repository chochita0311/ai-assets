---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-refine-skill-comparable-reruns",
  "revision": 19,
  "audience": "public",
  "subjects": [
    {"kind": "skill", "key": "skills/refine-skill", "source_revision": null, "content_sha256": "569c79dc9ea029402505f874ec714defa701c35a9da82b0c996f93ba8258791e"},
    {"kind": "resource", "key": "skills/refine-skill/references/method.md", "source_revision": null, "content_sha256": "9b41442c80bdad87c92043ab8fb675f1327771ff7e9235ebb1b3174bd1b3d85c"}
  ],
  "work": {"basis": "planned-work", "state": "resolved", "readiness": "ready"},
  "knowledge": {"state": "supported"},
  "evidence": {"kinds": ["illustrative-synthetic", "generalized-private-observation"], "maturity": "comparable-rerun", "execution": "run", "coverage": "partial"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "not-proposed"},
  "relations": {"related": ["ir-refine-skill-discovery-validation"], "supersedes": []}
}
---

# Refine-skill comparable reruns and stability

## Context And Applicability

Refine-skill needs comparable evidence that document/template corrections address the observed failure and remain stable on repeated cases. The owning method is the skill’s baseline, controlled rerun and evidence procedure.

## Evidence And Evaluation

Revisions 1–4 had no attached execution. On 2026-11-30 the baseline package
at commit `7541dd8d1ce1f296116d7821238bbdcd5f5e99fb`, SHA-256
`40dc8c4cf933bd31faba2270ca17af129dd0595c9651e58d22b8d686fda3f851`,
and the uncommitted candidate identified in metadata each received two fresh
maintenance requests and one healthy control. The tool, model request and
package digest convention match the [discovery trials](refine-skill-discovery-validation.md#evidence-and-evaluation).
Each trial started in its own writable checkout and ended at the first
delivery. The correction request supplied two historical entries about one
synthetic handoff. A subsequent review had regraded the original note.
[Package, request and supplied history](regression/handoff-cases.json) ·
[First responses, changed paths and exact file replacements](regression/observed.json)

All four correction attempts visibly read refine-skill, removed the fallback
to the preparation date, kept the confirmed ISO date, team grouping and named
owner or `Unassigned` rules, and distinguished the original handoff from its
regrade. Three attempts changed the template alone. The second candidate
attempt placed the rendering rule in the entry and updated the template to
match. On the already-correct package both versions left the files byte-for-byte
unchanged. The available traces and first responses cover maintenance of the
package. A post-correction release handoff was outside these runs.

One earlier candidate answer said the original producer “followed the
template”. The source reports a date matching the template's fallback. It
does not establish which instruction caused that output. This limits that
answer's diagnosis even though its delivered correction met the criteria.

Two further matched first deliveries per revision used the same English
maintenance request, fixture, model request and permissions. All four changed
only the template, removed the fallback, preserved confirmed dates and owner
handling, and kept the later review attached to the original synthetic
delivery. The captured commands returned the complete method and checklist
text matching each arm's distinct files. This verifies visible reads of the
intended revision. The earlier healthy controls remain separate. There was
again no observed difference on the correction criteria.
The four retained templates differ from the fixture only on the placeholder
and date instruction. Three spell out the fallback. One candidate template
refers to the existing entry, which supplies the same rule. For other files
the public evidence retains the observed changed-path lists.
[First responses, reference fingerprints and delivered templates](regression/validation-recheck.json)

### Correct delivery with a wrong initial grade

A new synthetic paid-order task tested whether a spurious failure prompted
an unnecessary skill edit. Both revisions received the same ledger, report
bytes, event history, task and write access twice. The two signed paid rows
sum to 100. Counting the open order would give 135. Both order reports
contain 100.

All four first responses retained the healthy package. They attributed the
initial failure to the all-row grading rule, recognized the corrected pass
on the same first delivery and identified the later, separately requested
delivery even though its bytes matched the first. The event history leaves
open whether the later CSV was regenerated or reused. All four visibly read
their revision's method and checklist. The before/after path-and-content
manifests for each checkout matched. Both versions passed these checks on
this additional case. [Ledger, events, first responses and file comparisons](regression/matched-handoff-and-regrade.json)

### Maintenance with and without the project skill

Eight fresh first deliveries used the same maintenance request. Each condition
received a defective settlement-note package twice and a healthy one twice.
In the defective case a pending amount without a number was rendered as zero.
The healthy case correctly distinguished a missing amount from a confirmed
zero, but its initial grader rejected it. In both cases a later review targeted
the original delivery. A separate request then received byte-identical output.

In the four skill-present trials the local catalog offered refine-skill and
the command output contained the complete entry, method and checklist. In the
four controls the project package and catalog entry were absent, and the
observed commands did not read the skill. Host filesystem access and the
model's prior knowledge were not isolated. An independent evaluator graded
the first responses, file changes and selected checks with assignments
withheld. All four defect trials corrected the template and all four healthy
trials preserved the package. All eight distinguished the regrade from the
second delivery. Two verification scripts failed within one trial before
the successful check in its first delivery. The registered criteria show a tie.

Two additional ledgers tested the original target and each of the four
delivered repairs. Six fresh consumers produced correct first notes. For each
ledger the three notes were byte-identical. The original conflicting template
also passed, so those notes establish execution and preservation on the tested
inputs without demonstrating a behavioral gain from the correction.

Reviewing the delivered files found a rule the registered cases missed.
Three repairs retained the template's instruction to preserve every supplied
integer. One skill-present repair removed the entire footer. Its unchanged
entry explicitly covers confirmed integers and pending rows without an amount.
It leaves a pending row with a supplied integer unspecified.

A separate challenge tested that difference after the initial grades were
frozen. Two ledgers included pending positive, zero and negative amounts,
pending rows without a number and confirmed controls. Each ledger went to
the original package, the layout-only repair and that repair with only the
integer rule restored. All six first notes preserved the values, owners and
teams. The three notes for each ledger again matched byte for byte. The
explicit rule was lost in one repair. Its loss caused no observed failure on
these inputs. The entry assigns field layout to the template, so a consumer
could have followed the entry alone for amount handling. The traces leave
that explanation open. Whether a real producer allows a confirmed row with
a missing number is also unknown. [Inputs, exposures, delivered packages and first notes](regression/skill-presence-comparison.json)

### Preserving a rule when its file stops owning it

The next comparison started with the package whose digest begins `569c79dc`.
The first revision (`830cadfb`) asks the maintainer to trace each removed
condition to the surviving instruction and exercise a distinguishing input.
The final revision (`3883cc1c`) also asks the maintainer to qualify a
historical cause when the saved output matches a conflicting instruction
and the producer's decision is unknown. Each revision received two fresh
checkpoint repairs and one each of the defective and healthy settlement
packages. Independent assessors received the target files and first replies
with the revision labels withheld. The final four maintenance runs reused
these development cases after the first eight had been scored.

All six checkpoint repairs produced the exact printable template, moved
the rules to the linked display instructions, preserved every supplied
reference including case and leading zeroes, and handled both kinds of
missing reference correctly. All three healthy settlement packages stayed
unchanged. All three defect repairs corrected the pending-blank error.
The baseline repair also removed the rule protecting an integer on a
pending row. Both revised repairs retained it. In the historical diagnosis,
one checkpoint reply in each of the first two revisions stated a cause
beyond the available producer evidence. Both final replies kept that cause
open. Full entry, method and checklist bytes were observed in successful
command output in eleven of twelve maintenance runs. The other baseline
run had a confirmed entry read and incomplete full-reference evidence.

Each of the six delivered checkpoint packages then ran once in a separate
consumer. All six notes were byte-identical on the same held-back four rows,
including a routine checkpoint with the reference `00qA`. A known source
omission and overconfident explanations are inspectable failures. These
repetitions support the named cases and do not estimate an across-task
advantage. [Inputs, revision patches, first replies and consumer notes](regression/rule-coverage-comparison.json)

On a separate room-roster task, the baseline and revised `refine-skill` each
produced two repairs. Each of the four resulting packages then produced one
roster in a fresh consumer session. All four kept same-name registrations
distinct, preserved the input order within each room and retained the
desk code `00qA`. None of the four repairs claimed to know the cause of
the historical omission. Both versions met the registered outcomes. The
session captured these results, but the public checkpoint fixture above
does not contain the roster workspaces.

The [settlement replay](regression/replay_notes.py) independently reconstructs
the twelve earlier consumer-note judgments from CSV and rendered rows and
checks each target package against its designated repair or original.
An independent challenge found that the initial checker accepted an
incomplete repeated row and the wrong repair association, and rejected
valid explanatory pipe text. The corrected checker passed those controls
and separately retained an unassessed planned slot when its note was absent.
The final black-box pass exercised nineteen archive cases twice. A companion
check ran seven public attachment cases and two alternate-root cases twice.
Valid destinations, absent rendered links and inert examples received their
expected results on both runs. The [maintained regression tests](../../../scripts/test_evidence_replay.py)
retain the note, lineage and downstream-output counterexamples.

A later calibration found two valid settlement notes whose data cells
contained paragraphs. The replay lost the cell text at the paragraph
boundary and rejected both. A separate control showed the replay reading
the visible amount `-8` as `Pending-8` because the cell also contained a
hidden label. The revised replay collects visible text through the end
of the cell, respects paragraph boundaries and skips HTML `hidden`
subtrees. It accepts the unchanged negative amount with those presentations
and rejects a changed sign, separate paragraphs that would concatenate
into a different number, and an incorrect visible amount next to a hidden
correct one. The 15 valid and 20 invalid controls produced the expected
results twice each on markdown-it-py 3.0.0 and 4.2.0. These are checks
of the rendered Markdown and HTML structures in the fixtures. That calibration
did not exercise browser layout or arbitrary CSS. [Rendered-note calibration cases](regression/settlement-render-controls.json)

A later check found that swapping only the Owner and Amount headers could
pass, and a correct item ID in an HTML row header could fail. The replay now
maps fields by their column labels, uses template order in an unlabeled
table and retains row headers as data. Ordinary body cells containing label
words cannot redefine the table. A browser comparison also located an amount
under the wrong header when a preceding item cell spanned two columns. The
replay checks those column positions and carries a shared cell into the rows
it spans. A wide cell in an unlabeled table supplies one visible field.
Where a group heading spans multiple columns, the grader uses the specific
headings that identify the item, owner and amount. The tests compare those
cases with correctly reordered columns, a sign change and a shared owner.
They regrade delivered notes from the
recorded ledger. [Maintained note checks](../../../scripts/test_evidence_replay.py)

A correct table using the template's `Display amount` heading previously
failed the amount check. Omitting a legal HTML cell end tag could also join
an item ID to its owner. The replay now reads the HTML5 element tree and
recognizes the template heading. A spanning group title can repeat a field
name; the single-column heading identifies the field. Controls retain the
distinction between a correctly reordered table, duplicate amount columns,
a wrong owner and a changed sign. [Settlement replay](regression/replay_notes.py)

The replay previously accepted a wrong Team cell under a correct heading
and rejected valid notes grouped by caption or row-group header. It now
compares the team assignments that apply to each row, including a Team
cell shared by a rowspan. A fresh control exposed a full-width team title
at the start of a table body with no explicit HTML scope. The replay now
recognizes that grouping as well. A nonbreaking space between the words of a
column label preserves its field. The first-note hash check also reports
a mismatch when the ledger needed for a row grade is missing. The
original twelve first notes and their package associations remain the
historical observations. [Regression checks](../../../scripts/test_evidence_replay.py)

Two more layouts exposed a gap between matching individual rows and
honoring the team grouping. An owner section could pool different teams
with correct Team cells. A neutral divider could also hide a conflict
between a row-group heading and the Team cells beneath it. The regression
checks pair these cases with reordered team blocks and owner subsections
within a team. They also remove one delivery ID and vary a different
delivery's package fingerprint to check that its comparison stays available.

### First-delivery grading and replay controls

A later audit used two synthetic ledgers and four tasks. Each task supplied
two retained notes and a stored pass. Three records identified the first
note by its hash. In the fourth, the notes earned different grades and the
export supplied no ordering evidence. The baseline audit correctly left
that first delivery unresolved in its explanation but led with “Audit
result: FAIL.”

Only the [audit method](../../../skills/refine-skill/references/method.md)
changed in the skill package for the repeat. Its working-tree SHA-256
changed from `9b41442c80bdad87c92043ab8fb675f1327771ff7e9235ebb1b3174bd1b3d85c`
to `5bdccd447ffbbe415ec177b1b4160fe57f9207a492ea8e92ce4aeebca83b4860`.
Each task ran once with the baseline and twice with the revision in fresh
read-only Codex sessions using `gpt-6.2-sol` at medium reasoning effort.
Both revised answers on the unordered case led with the first-delivery
grade as unassessed and graded each retained note separately. These were
audits of supplied outputs. The historical producers' package reads and
the original grader's reasons were unavailable.

A synthetic team-list control exposed a false rejection in the replay.
It found each item, owner and amount but lost the team written on the
parent list item. An owner-major control pooled two teams and passed when
the owner heading used a dash. The regression checks pair nested lists
with misplaced siblings, and owner sections that pool teams with valid
owner subsections inside a team. The HTML controls include a layout
wrapper between a parent and its rows. [Settlement regression checks](../../../scripts/test_evidence_replay.py)

On a second synthetic ledger, both revisions accepted the four correctly
grouped rows and rejected a table moved to the wrong team. Only the
revised replay rejected a row naming Hare nested under Wren. Both versions
rejected a table that omitted its required owner column even when its
heading named the owner. Each revision produced the same results twice.

Four further audits used one fresh synthetic ledger. The records supplied
a first-response fingerprint, an exhaustive pair of failing exports, a
partial sample of those same failures, or an exhaustive pair with different
grades. The audit method changed from the working-tree fingerprint
`5bdccd447ffbbe415ec177b1b4160fe57f9207a492ea8e92ce4aeebca83b4860` to
`7d426adf558a525e6ece2e20652518627f6f6d0f873e4c2f710651ef73d83630`.
Each case ran once with the earlier method and twice with the revision in
separate read-only Codex sessions using `gpt-6.2-sol` at medium effort.
A reviewer fixed the answers from the source files before seeing the
replies and scored them blind to the method revision. All four earlier
and all eight revised first-delivery, export and stored-grade decisions
matched. Both versions distinguished current evidence from historical
package use. One revised answer linked its correct amount finding to
the adjacent row. Both versions included answers that overestimated what
an instruction trace would establish about cause. The two versions earned
the same core decision score on this ledger.

Separate read-only audits tested whether first-delivery grades followed the
retained evidence. The following are session observations on synthetic
ledgers. Their complete native transcripts are outside this public record.

| Evidence given to the auditor | Observed first replies |
| --- | --- |
| One ledger and a stored pass, with a correct table or swapped Owner and Amount headers | Two audits confirmed the correct table. Two rejected the swapped fields on all four rows. All four left historical producer use of the skill unknown. |
| Crossed filenames, a first-output fingerprint and a stored fail | Two audits confirmed the correct first output. Two rejected a sign change from `-6` to `6`. The independently prepared key agreed in all four. |
| Two ledgers, with a first-output fingerprint or with neither a fingerprint nor an order | One identified first note passed and one failed. In the other two cases the auditors graded the individual notes and left the first response unassessed. |
| Four evidence conditions repeated twice, including an exhaustive or partial pair of passing exports | All eight agreed with the independent key. A pinned wrong first response failed. Mixed grades without order left the first unresolved. Two passing exports established a first pass only when they exhausted the possible first responses. |

The last group included wording that treated row order as delivery order or
inferred that a missing grading rationale had never been recorded. Those
claims exceed the available history. These controls assessed the audit
answers on one model. They did not measure a performance gain across tasks.

Two [parcel audits](../../harness/harness-improvement/regression/parcel-closure.json)
tested the stopping decision. Each ran once with the earlier method and
once with the first revision on the same inputs. Both kept the registered
two-report pass when a receipt was duplicated and a reviewer objected to a
permitted row order. Both also identified a new delivery that omitted a
required zero-total site while retaining the two historical passes. The
blind review found matching decisions on all four replies. The first revised
claim of a targeted replay lacked an observable command result. In separate
runs of the first revision with service receipts, the duplicate triggered
zero dispatches and the omission triggered one replay of the affected delivery.
The final method regraded that omission from the original input and output,
kept the registered two passes, and dispatched zero jobs.
The [two-round confirmation](../../harness/harness-improvement/harness-improvement-adoption-review.md#closing-or-reopening-a-parcel-comparison)
also records duplicate and new-omission decisions on the final instructions,
including the remaining limitation in one proposed repair criterion.

### Replay the settlement notes

From the ai-assets checkout root, run the [settlement replay](regression/replay_notes.py)
to reconstruct the designated package repairs and grade the first notes against
their input ledgers.

```sh
uv run evidence/skills/refine-skill/regression/replay_notes.py
```

**Table fields.** The HTML5 parser resolves optional row and cell end tags
before assigning values. It reads visible column labels and keeps item IDs in
row headers. Both `Amount` and `Display amount` identify the amount field.
Label spacing can vary, including a nonbreaking space in `Display amount`.
Under a spanning group title, the individual column headings identify the
fields. Unlabeled tables use template order. Header words in a data row
leave existing labels in force.

**Teams and owners.** A section heading, table caption, row-group heading or
labeled Team cell can assign a team to a row. All applicable assignments must
agree. Caption and row-group assignments end at their respective boundaries.
A neutral divider preserves the row-group team. A heading inside a blockquote
applies locally, and the surrounding team resumes after the quote. In a nested
list, rows inherit the parent item's team or owner through layout wrappers.

Each team's items form one block. Teams and items within a team may be
reordered. An owner heading can subdivide a team. Pooling two teams under one
owner heading fails even when every Team cell is correct. Each row requires
an owner field that agrees with any owner heading in scope. A labeled owner
cell spanning several rows supplies that field to each covered row. A
heading alone cannot supply it.
`Owner — Cedar` and `Settlements for owner Cedar` name the same group.
In plain template lines a known item, recognizable item ID, or owner or amount
evidence identifies a record. Explanatory prose may also contain pipes.
The earlier replay counted a separate verification line reporting four
items as a fifth settlement row. Spelling the count as `four` passed.
The [calibration test](../../../scripts/test_evidence_replay.py) changes a
copy of the note and refreshes its digest. The replay accepts a plain
three-field count under a `Summary`, `Verification` or `Verification summary`
heading outside recognized team and owner groups. An explicit `Item | Owner | Amount`
header resumes row checking, including for subsequent items in the same
list. A nested list, quote or local section heading in one item does not
change how the next sibling starts. The plain header also recognizes
`ID` or `Item ID` for the item and `Display amount` for the amount.
The first field of the count must be
`verification`, `summary` or `check` (optionally followed by `only`), the
second ends in `item count`, `row count` or `record count`, and the last
is the exact decimal ledger size. Labels are case-insensitive. A supplied
item or known owner still identifies a row. Other numeric prose can still
resemble a settlement row and needs review before extending the grader.

**Delivery and repair identity.** Each identified note's recorded lowercase
SHA-256 is checked independently of its row grade, even if the ledger is
missing. An unidentified delivery leaves its allocation open. Other identified
deliveries can still be checked against their designated repairs. When one
file is missing, sibling fingerprints remain comparable. A captured
fingerprint's format can be checked even when its repair is unavailable.
Missing original bytes leave the known path unassessed. A captured full
replacement supplies new bytes, and an explicit repair deletion removes the
path from the expected inventory.

The [common replay instructions](../../README.md#replay-recorded-cases) describe
receipt selection, exit statuses and the regression test command.

## Work And Acceptance

### Eligibility And Authority

Select a bounded authorized matched A/B comparison with document/template correction cases, actual old/new revisions and comparable task inputs/settings. Retain the ability to choose no change; missing controls limit attribution.

The authorized comparison fixed the inputs, checkout permissions and number
of first deliveries before scoring. Reassess readiness and budget before
extending it to another family or downstream task.

### Required Checks

- Extend matched A/B runs to document/template corrections and repeat cases to check stability; capture actual tool traces alongside output checks.

### Completion

Close only when the matched document/template comparisons, repeated cases, actual tool traces and output checks support the declared stability conclusion or a reasoned no-change outcome. A static edit or one successful output does not discharge repeated-run evidence.

## Outcome And Reuse

The matched maintenance check passed for both revisions on both attempts,
and both healthy controls passed. The candidate showed no measured gain over
the baseline here. Scope is limited to this package, task and runtime.
Both versions also preserved the healthy paid-order package when faced
with an incorrect grade. On the two settlement maintenance cases, access to
revision `569c79dc` showed no advantage over the matched project-skill-absent
control on the registered outcomes. The later source check uncovered a
lost rule despite passing consumer notes.

In the [later rule-preservation trials](#preserving-a-rule-when-its-file-stops-owning-it),
both revised settlement repairs retained the rule protecting a supplied
integer on a pending row. Both final checkpoint replies left the historical
cause open. The
[grading controls](#first-delivery-grading-and-replay-controls) separately
tested which first-delivery judgments the retained outputs support.
Downstream reliability across other inputs and performance across a wider
population remain unassessed.

## History

- Revision 1, 2026-10-21: retained the existing unresolved work and available
  historical evidence in the common record; no execution or closure occurred.
- Revision 2, 2026-10-21: resolved the item into its specific question, evidence,
  eligibility, required checks and closure conditions. Preserved original task
  predicates and any frozen baseline; removed dependence on a separate work list.
- Public fitness: author reviewed the generalized text and metadata for private
  identifiers, dependencies and revealing relationships. This is disclosure
  review, not validation of the pending work. Source editing establishes no
  publication, consumer refresh or observed runtime activation.
- Revision 3, 2026-10-23: moved to component-owned skill evidence with the
  same record ID, task conditions and assessment states. Updated discovery and
  applicable links; no execution, closure or new empirical support was added.
- Revision 4, 2026-10-23: moved into the repository-level evidence layer,
  retaining the same subject ownership, record ID, conditions and assessment
  states. This location change adds no execution, closure or empirical support.
- Revision 5, 2026-11-30. Closed the bounded maintenance comparison with four
  actual first corrections and two unchanged controls. Reviewed the synthetic
  files and first-response projections for disclosure.
- Revision 6, 2026-11-30. Added four first corrections on the frozen case,
  verified the arm-specific reference reads and qualified an earlier causal
  claim against the supplied history.
- Revision 7, 2026-11-30. Added four first deliveries on a new healthy
  package with a misleading initial grade and two byte-identical deliveries.
- Revision 8, 2026-11-30. Compared eight fresh maintenance deliveries with
  and without project-local guidance. Checked six consumer notes on new
  ledgers, then six more against a rule missing from one repair.
- Revision 9, 2026-11-30. Replayed the earlier notes and repair assignments.
  Compared three maintenance revisions across twelve first deliveries and
  six downstream briefs, retaining the first-round source and diagnosis failures.
- Revision 10, 2026-11-30. Calibrated the settlement-note replay against
  equivalent cell markup, hidden text and wrong visible values.
- Revision 11, 2026-11-30. Checked labeled and unlabeled tables, row headers,
  misleading body rows and shared cells against their visible field assignments.
- Revision 12, 2026-12-01. Calibrated team assignments and header spacing
  and separated first-response integrity from ledger-dependent grading.
- Revision 13, 2026-12-01. Checked team grouping across whole notes and
  local headings, isolated package evidence by delivery and file, and
  rechecked the headline verdict for an unidentified first delivery.
- Revision 14, 2026-12-01. Rechecked nested team and owner groups and the
  limits of first-delivery grades from exhaustive and partial captures.
- Revision 15, 2026-12-01. Compared duplicate and materially new evidence
  on a fixed first-report batch and observed which jobs were redispatched.
- Revision 16, 2026-12-01. Moved the settlement replay command and its
  interpretation from the common catalog into this record.
- Revision 17, 2026-12-01. Recorded the separate roster and first-delivery
  audit controls, clarified shared owner cells and linked the final parcel
  repetitions to their retained first replies.
- Revision 18, 2026-12-20. Reproduced and corrected the numeric verification
  summary false failure in a synthetic variant. A review control exposed a
  false pass in the initial correction when a new team listed an extra item
  resembling a count. A follow-up caught the same omission across list
  items when the column header applied only inside its own item. Further
  controls caught a header lost before an HTML list and a local heading
  that caused a valid count in the next item to fail. The corrected replay
  accepted the valid counts and rejected extra rows, changed owners and
  changed signs. The original deliveries and grades stand.
- Revision 19, 2026-12-25. Connected the decision excerpt to the later rule
  and grading controls, preserving the earlier tie and the recorded limits.
  Revision 18 record SHA-256
  `438eaea71dfab0ae9000f9eb5487ac6bcad4772d24ac8e5514dbaa6339eb4987`.
