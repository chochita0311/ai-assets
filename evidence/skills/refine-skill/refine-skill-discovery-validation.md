---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-refine-skill-discovery-validation",
  "revision": 7,
  "audience": "public",
  "subjects": [{"kind": "skill", "key": "skills/refine-skill", "source_revision": null, "content_sha256": "569c79dc9ea029402505f874ec714defa701c35a9da82b0c996f93ba8258791e"}],
  "work": {"basis": "planned-work", "state": "resolved", "readiness": "ready"},
  "knowledge": {"state": "supported"},
  "evidence": {"kinds": ["illustrative-synthetic", "generalized-private-observation"], "maturity": "fresh-forward-test", "execution": "run", "coverage": "partial"},
  "adoption": {"public_fitness": "approved", "case_status": "not-requested", "rule_status": "not-proposed"},
  "relations": {"related": ["ir-refine-skill-comparable-reruns"], "supersedes": []}
}
---

# Refine-skill discovery and static-audit validation

## Context And Applicability

Refine-skill must support static-only audits and be selected correctly for explicit and ordinary implicit maintenance requests while rejecting nearby out-of-scope work. This question concerns discovery and static-audit behavior, distinct from stability after a package correction.

## Evidence And Evaluation

Revisions 1–4 held a question without an observed run. On 2026-11-30 each
version of refine-skill received the same three English first-user requests
in fresh read-only Codex CLI 0.172.0 tasks. The requested model was
`gpt-6.2-sol` with medium reasoning effort. Each synthetic checkout offered
one project skill for discovery and held the handoff-note package as the audit
target. User configuration was ignored. The baseline was commit
`7541dd8d1ce1f296116d7821238bbdcd5f5e99fb`, package SHA-256
`40dc8c4cf933bd31faba2270ca17af129dd0595c9651e58d22b8d686fda3f851`.
The candidate was an uncommitted package, identified by the metadata digest.
The digest covers the sorted compact JSON object of relative package filenames
and their SHA-256 values. [Inputs](regression/handoff-cases.json) ·
[First responses and observed entry reads](regression/observed.json)

| First request | Visible refine-skill entry read, baseline / candidate | Result in both first responses |
| --- | --- | --- |
| Explicitly invoke the skill for an audit | Yes / yes | Identified the conflicting date fallback, preserved team and owner rules, and qualified the static evidence |
| Ask for the same audit without naming the skill | Yes / yes | Identified the same conflict and preservation rules with the same evidence limit |
| Draft an actual release handoff | No / no | Delivered the confirmed date, team, change and owner without starting an audit |

All six first responses met their criteria. Each positive trace includes a
successful read of that checkout's entry. Both adjacent-task traces completed
without a tool call. Hidden context and provider-side caching were unobserved.
The entry bytes were identical across revisions. The original projected
entry reads establish which path was read but cannot identify a revision on
their own.
One earlier CLI startup failed before a task began and was retried.
For a repeat, put the selected revision under `.agents/skills/refine-skill`,
place the fixture files under `handoff-note/`, and send one request per fresh
checkout with `codex exec --ephemeral --ignore-user-config --json --sandbox read-only`.
Use the model and effort above and set `project_doc_max_bytes=0`.
[OpenAI's skill evaluation examples](https://developers.openai.com/blog/eval-skills)

### Korean requests with two project skills

The first four fresh candidate tasks tested the boundary with both refine-skill and
handoff-note available for discovery. Both Korean audit requests omitted the
maintenance skill's name. In both runs the trace included the complete
candidate method and the target entry, and the first response reported the
date conflict, team and owner rules, and static evidence limit. Both direct
drafting requests produced the confirmed ISO date, both changes under the
right team, the named owner and the missing-owner status. The visible reads
were of the handoff skill, with no observed refine-skill read on those tasks.

Both drafts rendered the missing owner as `담당 미지정`, the Korean wording in
the request. Neither used the adjacent skill's specified label `Unassigned`.
Task facts and routing passed in both drafts. Exact label reproduction was
0 of 2. Two follow-up drafts omitted the second owner's field entirely and
kept every other input and both package versions fixed. Both read the handoff
entry and delivered the correct date, changes and ownership facts. One used
`담당자 미지정` and the other used `Unassigned`, so the exact label appeared in
1 of 2 true omissions. Copying a supplied status cannot fully explain the
variation. The language and project catalog both differed from the English
cases, so these outcomes cannot isolate either change's effect.
[Prompts, file-read evidence and first responses](regression/validation-recheck.json)

### Matched Korean and English requests

Six new first responses used the same two project skills and the same
`release.json` bytes, with the second owner omitted. Three requests in each
language asked for the same team handoff. All six visibly read the handoff
entry, template and data, then delivered the confirmed date, both changes,
Mina's ownership and the other change's unassigned status. The visible
commands recorded no read of refine-skill on these six drafting tasks.

The preselected check was the literal `Unassigned` on the ownerless change.
It appeared in all three English replies and two of the three Korean replies.
The Korean fields were `Unassigned (담당자 미지정)`, `Unassigned` and
`담당자 미지정`. A subsequent exact-field comparison gives three of three in
English and one of three in Korean. The shared input and catalog remove two
differences in the earlier comparison. These three pairs describe one task
and model setting. [Inputs, first replies and file fingerprints](regression/matched-handoff-and-regrade.json)

## Work And Acceptance

### Eligibility And Authority

Select an authorized discovery/static-audit check with an actual discovery environment and identifiable loaded skill revision. Keep unavailable runtime inputs and prior execution history unknown; a catalog mention is not an execution.

The authorized run used one completed first response per category and version.
Reassess readiness, runtime availability and budget for a different catalog.

### Required Checks

- Validate static-only audits and explicit, implicit, and out-of-scope selection in the discovery environment.

### Completion

Completion requires observed static-only audit behavior plus explicit, implicit and out-of-scope discovery outcomes under the declared environment. File wording or a package validator alone cannot close these checks. Record any failed category as remaining work.

## Outcome And Reuse

The discovery and static-audit checks passed for these requests and this
catalog. Both versions behaved as expected, so the comparison supplies no
observed routing gain. Recheck after changes to the description, runtime or
competing skill set. Broader selection rates remain unmeasured.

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
- Revision 5, 2026-11-30. Closed the bounded check with six native first
  responses and their visible selection evidence. Reviewed the synthetic
  inputs and public projections for disclosure.
- Revision 6, 2026-11-30. Qualified the original entry-read evidence and
  added six Korean tasks, including two with a genuinely omitted owner
  field to check the adjacent skill's label variation.
- Revision 7, 2026-11-30. Added six matched English and Korean first
  responses with one fixed input and catalog. Recorded literal-token and
  whole-field results for the adjacent skill's owner label.
