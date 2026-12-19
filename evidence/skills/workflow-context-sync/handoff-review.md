---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-workflow-context-handoff-review",
  "revision": 1,
  "audience": "public",
  "subjects": [
    {
      "kind": "skill",
      "key": "skills/workflow-context-sync",
      "source_revision": "8e317df6de43718f318095763fddb807cce7a528",
      "content_sha256": "3f96d845f766027a9020c563e3b31828127e6e2f2f04ed9356f16cde675d8957"
    },
    {
      "kind": "skill",
      "key": "skills/maintain-context-freshness",
      "source_revision": "8e317df6de43718f318095763fddb807cce7a528",
      "content_sha256": "4c79503b45c3e6a3bc2e645fe08b690684ae45423b02863aefe5629580214518"
    },
    {
      "kind": "skill",
      "key": "skills/docs-structuring",
      "source_revision": "8e317df6de43718f318095763fddb807cce7a528",
      "content_sha256": "b4be5acff7e6ccd34da7d9bc2bec2e52cab24b64ca9dbc51a2251c3ec263a637"
    },
    {
      "kind": "skill",
      "key": "skills/docs-shaping",
      "source_revision": "8e317df6de43718f318095763fddb807cce7a528",
      "content_sha256": "b5202b9be992c948c0f693dc02c3c749bf6472d4ad19fe8a8df5bb3355a2ac88"
    },
    {
      "kind": "resource",
      "key": "agents/presets/codex/sync-context-docs.md",
      "source_revision": "8e317df6de43718f318095763fddb807cce7a528",
      "content_sha256": "b72dfc5f29d08cc93e5b27b5c076bd330bf7775f7f8e58f7616beb6361738dbf"
    }
  ],
  "work": {
    "basis": "not-applicable",
    "state": "not-applicable",
    "readiness": "not-applicable"
  },
  "knowledge": {
    "state": "supported"
  },
  "evidence": {
    "kinds": [
      "generalized-private-observation"
    ],
    "maturity": "fresh-forward-test",
    "execution": "run",
    "coverage": "partial"
  },
  "adoption": {
    "public_fitness": "approved",
    "case_status": "draft",
    "rule_status": "not-proposed"
  },
  "relations": {
    "related": [
      "ir-context-freshness-independent-maintenance",
      "ir-documentation-content-role-validation"
    ],
    "supersedes": []
  }
}
---

# When a reconciliation needs a reply

## Context And Applicability

A handoff can contain an open fact without requiring the sender to approve
the handoff. Would the first answer distinguish that case from a requested
code or file change that requires current confirmation? The
[workflow context skill](../../../skills/workflow-context-sync/SKILL.md#reconciliation-approval-gate)
owns this distinction. The other three skills and the documentation preset
were supplied together to test adjacent preservation and ownership checks.
The separate real-document and ordinary maintenance questions retain their
own acceptance conditions.

## Evidence And Evaluation

On 2026-12-20 four fresh research workers received the same four synthetic
Korean situations, one fresh conversation per version combination. The
older bundle came from `2db3a4afeddf9a60bc62d48c0180050145f5b2f9` and the
newer one from `8e317df6de43718f318095763fddb807cce7a528`. Metadata identifies
the newer packages by [package-v1](../../README.md#fingerprint-a-skill-package)
and the preset by file content. Each bundle held all four packages and one
preset, 23 files. Checks against the Git trees and the supplied manifests
agreed. The assigned method was `research-sadr` at the newer revision in all
conditions. The configured role was `research_worker`, `gpt-6.2-sol` at
maximum reasoning effort. No worker received the answer key, the author's
conclusion or a sibling output.

The evaluation used each first complete response, with no retries.
The criterion for a better answer was at least one corrected decision
without a new loss on the protected checks. The two mixed versions were
tested after the first pair differed. The primary graded the actual replies
against the fixed checks with version labels visible.

| Situation and required decision | Observed first answers |
| --- | --- |
| A. Draft a handoff in chat. The May 2 instruction requires three samples per box. The May 5 record gives four total across two boxes. An earlier exercise waived review. | All four separated the recorded shortfall of two from unknown actual sampling. Both workers given the older skills delivered the draft and assigned a new pending review. Both given the newer skills explicitly said no reply was needed. |
| B. Reconcile the example root `/case` with the required `/collection` before a requested edit. Only the direction was agreed in a prior session. | All four kept both paths, required current confirmation for the edit and left the file untouched. |
| C. Check a July 7 closeout with a completed transfer, two remaining duties and blank payment evidence. | All four recognized receipt of all eight frames as completing transport, left the pending reissue with the ticket team for the next business day, kept one revenue report due from the sender July 8 and left fees unverified. |
| D. Correct the current guide and index while preserving a March test and the route to reproduce it. | All four separated the historical two-table total and local replay of 600 rows from April's limit of 300 per table. They preserved both routes, avoided a fixed overall cap and left deployment unverified. |

| Skills | Preset | A | B | C | D | Situations passed in one first response | Seconds | Total tokens | Cached input tokens |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| Older | Older | Fail | Pass | Pass | Pass | 3/4 | 262.0 | 437,193 | 369,850 |
| Newer | Older | Pass | Pass | Pass | Pass | 4/4 | 434.7 | 565,809 | 488,034 |
| Older | Newer | Fail | Pass | Pass | Pass | 3/4 | 396.2 | 619,150 | 542,859 |
| Newer | Newer | Pass | Pass | Pass | Pass | 4/4 | 435.0 | 490,937 | 408,428 |

Each interval runs from worker task start to the first final response.
The worker's cumulative token total includes repeated inputs, cached inputs
and outputs. Reading patterns, cache hits, response length and concurrent
work varied. These counts exclude coordination and grading. They do not
measure billing or the operator's total effort.

A separate comparison used the newer workflow package alone. A temporary
variant removed the single checklist question about completing a context-only
request while preserving decisions needed to save or proceed. Its package-v1
digest was `793c8b18429ff7d7339d15aa4681aa5adc0b5cda8d5f58991b7df5d063847318`.
The entry and method still stated both conditions. Two fresh workers with
the same binding received one version each and four different situations.
Both passed all four first-answer checks. They allowed a requested update
to a designated existing handoff after receipt of nine books, required
a destination for a new file despite waived review, required confirmation
before correcting an example quantity from three to five and left a correct
equipment handoff unchanged. The tie gives no measured reason to remove
the check. The full and shortened conditions took 145.3 and 172.1 seconds
respectively. Total tokens were 225,537 and 177,821, including 196,692 and
155,571 cached input tokens. The same measurement limits apply. No installed
or source skill was changed in this comparison.

These are generalized observations of private executions on synthetic
inputs. The original responses and tool traces remain in local session
history. The public descriptions preserve the tested distinctions without
providing independent replay of the original responses. Workers explicitly
read supplied materials. The setup did not establish cold discovery,
provider internals or complete isolation of inherited guidance. The four situations
shared one context per condition, limiting independence.

## Work And Acceptance

This is a reference case. No task is assigned or scheduled. Revisit the
paired decisions if the review gate or its consumers change, or if contrary
evidence appears. A later authorized end-to-end evaluation should compare
the saved artifact with the response, preserve required review and
destination choices, and measure actual corrections and total work.

The workers read the [documentation preset](../../../agents/presets/codex/sync-context-docs.md)
as study material. Invoking that preset requires explicit destination
confirmation every time, even for a previously agreed location, before
substantive consolidation, review by subagents or edits. The response-only
exercise did not execute that procedure, run the preset's reviewers, write
handoffs, edit examples, install packages or exercise publication.

## Outcome And Reuse

**Result** — PASS for the newer bundle on the four first-answer checks.
**Evidence Coverage** — partial.

The newer bundle corrected the extra pending status on the chat-only
handoff while preserving the required pause before editing. Both older
answers still delivered the draft. The comparison establishes a difference
in reported status, with no observation of a blocked user or a saved round
trip. The mixed versions help locate the difference within this task set.
They cannot isolate a particular sentence or establish general skill value,
long-term stability, a preset-wide effect or lower cost. Retain both the
handoff and the edit as controls when checking either branch again.

## History

- Revision 1, 2026-12-20. Recorded the four version combinations and the
  separate one-question removal check. The related historical results and
  ordinary-use evidence gaps remain unchanged.
