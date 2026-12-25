---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-ui-choosing-review-conditions",
  "revision": 4,
  "audience": "public",
  "subjects": [
    {
      "kind": "harness",
      "key": "policies/review/design-evaluation.md",
      "source_revision": null,
      "content_sha256": "690221d1b8e8602cb05d79b26bb4996733ca7c43ba0a3e3a6a16a3356cab8b39"
    },
    {
      "kind": "harness",
      "key": "policies/review/interaction-evaluation.md",
      "source_revision": null,
      "content_sha256": "efce7d9afe0c57354d00d54e73f713971b6767c480b42ff7521b89fd102d5751"
    },
    {
      "kind": "harness",
      "key": "harness/roles/design-evaluator.md",
      "source_revision": null,
      "content_sha256": "4faf97828c813d45b44e594d7290a425186ba8ccbb3cfb4c5f4f3b864d5af8af"
    },
    {
      "kind": "harness",
      "key": "harness/roles/ux-heuristic-evaluator.md",
      "source_revision": null,
      "content_sha256": "a3b5364fcd2c4ff43a63986e116f6f9c3545c5a9341825aac6c865694722d5c0"
    },
    {
      "kind": "skill",
      "key": "skills/screen-alignment",
      "source_revision": null,
      "content_sha256": "a2dac17cb590b7882da72a961c81c4f5abd2028d894d62f0674bad482f18c1a3"
    }
  ],
  "work": {
    "basis": "requested-extension",
    "state": "resolved",
    "readiness": "ready"
  },
  "knowledge": {
    "state": "supported"
  },
  "evidence": {
    "kinds": [
      "static-observation",
      "generalized-private-observation",
      "illustrative-synthetic"
    ],
    "maturity": "fresh-forward-test",
    "execution": "run",
    "coverage": "partial"
  },
  "adoption": {
    "public_fitness": "approved",
    "case_status": "not-requested",
    "rule_status": "implemented"
  },
  "relations": {
    "related": [
      "ir-ui-state-transition-contracts",
      "ir-ui-requested-control-rendering"
    ],
    "supersedes": []
  }
}
---

# Choosing a check before seeing a failure

## Context And Applicability

This record compares the first state a reviewer chooses when inspection is
limited. [Design Evaluation](../../../policies/review/design-evaluation.md)
owns the design criteria. The [design reviewer](../../../harness/roles/design-evaluator.md) follows a visible
claim through a change in presentation. The [interaction reviewer](../../../harness/roles/ux-heuristic-evaluator.md)
uses [Interaction Evaluation](../../../policies/review/interaction-evaluation.md)
to check the effect of a choice. [Screen alignment](../../../skills/screen-alignment/SKILL.md)
has a narrower question about the correspondence required by a selected reference.
These examples inform where to start. They grant no permission to mutate live
data or to skip required coverage.

## Evidence And Evaluation

Fresh model sessions received the same synthetic brief, initial evidence and
one version of the relevant documents per comparison. The first plan was fixed
before browser replay. No expected defect or answer was supplied. Reversing
brief sections tests order sensitivity with shared material. All readers used
the same requested model family. Assignment labels were withheld for initial
grading. The study designer knew the fixtures and the proposed wording.

### Choosing a condition and reading the result

A room table lost its entrance column below 700 CSS pixels of usable space.
A neighboring panel could reduce the available width. At night, one control
still directed the reader to the missing column. A direct summary and a correct
pointer to a separate view were healthy cases.

- With three opportunities and three brief orders per version, all six plans
  chose the same three states. The stale direction appeared in the first
  state in 0/3 plans using the starting guidance and 2/3 using the early
  candidate. It appeared by the second state in all six. Browser observations
  covered 112 combinations and a separate sweep across 361 viewport widths
  per fixture. The failure occurred
  at viewport widths of 900 through 1083 CSS pixels with the panel open.
  The usable region measured 699 pixels at 1083 and 700 at 1084.
- A film list let a visitor revise a selection before saving it. All six
  plans used a direct path first, then a correction keeping the count fixed.
  All opened the collection. After correction the earlier titles remained.
  Across 14 starting sets, each with a direct save and 14 possible final
  sets, the affected fixture failed exactly the 54 cases in which the count
  stayed the same but the members changed. All 14 direct saves, 14 unchanged
  sets and 128 changes in count passed. All 210 cases passed in the control.
  The runner cleared and reselected items on correction. Across both routes
  it recorded 16 presses per session with the early candidate and 20 with
  the starting guidance. User effort and other click orders were unmeasured.
- Each of the twelve sessions read the evidence from its own plan and then
  a common set for that product. All twelve identified the discrepancy and
  respected the tested limits. The common reading followed exposure to
  their own result. The briefs exposed likely transition points.

### Fewer hints and the shorter guidance

With two opportunities on a new list, all four plans chose 668 and 667
CSS pixels. A two-column layout required 296 pixels per item, a 28-pixel
gap and two 24-pixel margins. Two articles exchanged dates only from 668
through 687 in the affected version across the 521 supported integer widths.
In a separate task, two fresh readers used the [screen-alignment method](../../../skills/screen-alignment/references/method.md)
in `adapt` mode on the same fixture. Both received the affected width.
Both identified the swapped article dates and left the correct audio dates
outside the proposed fix. This tested diagnosis with a reference already
selected. Neither reader edited the product.

Four further plans each chose one route through the film list. Each plan
using the starting guidance specified 12 inputs, including two attempts
to add a fourth title at the three-item limit. A runner restricted to
enabled controls stopped at the first blocked attempt in each plan. Both
plans using the shorter guidance finished on that runner. They chose the
same nine inputs and omitted the fourth-choice boundary.

Pointer replay preserved every input in order. The disabled control received
press and release without changing the set. All four routes then exposed the
stale titles in the affected version and the correct set in the control.
The eight plans for the article and film lists tested condition selection.
The reviewers did not diagnose the results in those eight responses.

### Source identities

The subject hashes identify the source before commit. The starting and
early inputs appear below. The skill uses a sorted compact JSON map of
relative paths to file SHA-256 values. Roles and policies use file hashes.

| Subject | Starting version | Early candidate |
| --- | --- | --- |
| `design-evaluation.md` | `d73d608afdf482ea91d82e4af6e651bee271612e64d7a532b3313f2a79f6a51e` | `df24a3e2dd94108276f1fa06e0402228bfc1c68379b40008dc1339797cd83ef2` |
| `interaction-evaluation.md` | `966e5db30844f7e25c3dfff6f4430b202caeb0a6f9fd6a1f6c267d2a94d6d371` | `a6ca25f4808ef2a280f4791d419b72caccde729dd44f088b389843f314fc2809` |
| `design-evaluator.md` | `6dc0664f8071cfba517c3208f711bb95434c3874f38a24f79f34ce0d2d8aa65b` | `d0f1130ae8b9ce80667160c3d149fd5de5589a5b5c7345e65a05da1b50b4821b` |
| `ux-heuristic-evaluator.md` | `bf1dc0ffc4061f9e87a28c8993567c56fa8950bf6e9fed0f248c4cf58e7bd836` | `bae67151319762cc327abfc1613f98030ac3a7324f8bad3dbe497bef9a7ec427` |
| `screen-alignment` | `14fa9525e0e156a6fb644459c1208dc7bd184ab3728a62ead7ff087216460656` | Not used |

The shorter comparison used the design policy identified in the metadata
and the following three file versions. In the separate alignment task,
one reader used the starting package in the table above. The other used
the revised package identified in the metadata.

| Input before the final documentation review | SHA-256 |
| --- | --- |
| Interaction policy | `680de102a5cf6897860b5ba807c858f6ac1610b1a62bb6c579989a32b092ce86` |
| Design reviewer | `cb520c7166c685462896ab8636aefb84c372465425b1f7a02fb4b4ff398c1912` |
| Interaction reviewer | `c719560b4b873fa7ee42a0694b4d95d0e233570e97105accb77e33db8ac917c8` |

The later role links and the interaction policy's distinction between user
confirmation and [an outcome still pending after submission](../../../policies/review/interaction-evaluation.md#pending-outcomes-after-submission)
received a document review. The plan comparisons preceded those edits.

## Work And Acceptance

Result **PASS WITH SUGGESTIONS** for the bounded check-selection exercises.
Evidence Coverage **partial**. The runner interruption was reproduced and
resolved for these observations by preserving the attempted inputs. The
initial order difference belongs to an earlier, longer draft. Plans under both
versions exposed the swapped dates at the article-list breakpoint. The shorter
guidance was not retested on the room table. Both shorter film plans omitted
the capacity probe. Under pointer replay all four film plans exposed the
stale titles after correction. The earlier two-stage readings tied on
diagnosis. Evidence for a broader advantage would need a new task with
fewer cues, readers who have not seen these cases and both runner protocols.

## Outcome And Reuse

Use the region that actually changes, the item associated with the value and
the last revision that should count to choose a discriminating case. Keep a
working neighbor. Separate the opportunity to see the problem from the
reviewer's interpretation and from evidence of the underlying cause.
Reconsider these examples if they displace required work or turn a valid
summary, reorder or blocked action into a reported defect. These are source
edits. No downstream installation, assistive-technology session, live save
or human performance result was observed.

## History

- 2026-12-25, revision 4. Clarified who owns the comparison and linked the
  diagnostic task to the method as a whole. The earlier link went to a
  post-edit check. The observations and tested versions are unchanged.
  Revision 3 record SHA-256
  `faf5dd76e7d37f907bc92173381b99aabbdad2ade9a5a56c20baaff9bc027af1`.

- 2026-12-17, revision 3. Distinguished the two alignment inputs and
  the diagnostic task from the method used to address it.
  Revision 2 record SHA-256
  `8580815da8e403dfd424fd08d3c57b1a333087e7e5d76ff4e0ea16e2b3a487d6`.

- 2026-12-17, revision 2. Separated inspection from diagnosis and editing,
  identified the exact failing and passing sets, and retained the blocked
  presses and the document versions used in the comparisons. Revision 1
  record SHA-256
  `85464e15df6893a11b4d8cfa626a7e26e93683edd1d36fc96a296e34e3cc7e0a`.

- 2026-12-17, revision 1. Recorded paired plan selection, the interrupted
  runner, pointer replay and the separate alignment check.
