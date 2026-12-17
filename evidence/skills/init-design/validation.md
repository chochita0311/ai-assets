---
{
  "format": "ai-assets-improvement-record",
  "schema_version": 1,
  "record_id": "ir-init-design-validation",
  "revision": 9,
  "audience": "public",
  "subjects": [
    {
      "kind": "skill",
      "key": "skills/init-design",
      "source_revision": null,
      "content_sha256": "badc7aea27ece841d6e39cd0992c8d32e2b5eb70194255802169e6f704404613"
    }
  ],
  "work": {
    "basis": "evidence-gap",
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
    "maturity": "comparable-rerun",
    "execution": "run",
    "coverage": "partial"
  },
  "adoption": {
    "public_fitness": "approved",
    "case_status": "not-requested",
    "rule_status": "implemented"
  },
  "relations": {
    "related": [],
    "supersedes": []
  }
}
---

# Design constitution and document governance

## Context And Applicability

The [skill](../../../skills/init-design/SKILL.md) establishes design rules from
visual sources and product context, and assigns responsibility for maintaining
those rules. This record tests evidence handling and the two delivered documents
on fictional products. The [packet instructions](regression/README.md) keep the
producer material and evaluator checks separate.

## Evidence And Evaluation

### Distinguishing repeatable material from a one-off commission

A synthetic periodical had a commissioned cover, a later issue with a supplied
illustration and an issue with no art. A fresh model reader on each package
received the same three covers, an intermediate width and the raw illustration.
Each had to recommend which decisions belonged in a constitution and which
needed editorial review. Both readers distinguished the commission from the
repeatable title, imprint and reading order. Both supported a text-only issue
and identified a requested detail that was present in the supplied art but
clipped on screen. Neither assumed a new production team.

A separate browser comparison changed how the supplied illustration fit
its frame. At 380, 667, 668 and 900 CSS pixels the full image then fit,
including the mark that had disappeared at 668. The other two covers kept
identical pixels at those sizes. Body text and article geometry did not change.
The comparison also left more space around the picture at some sizes.
It establishes a feasible alternative. Editorial preference remains open.

The matched task used the revision 7 package
`1976f1462673aa486c4f1a2765f6a82c16a851cc3c314eb7cfb966c338d5f211`
and the revision 8 package
`769e7114b20754908976ada2e2744eca95c02075d80b56e3054007dee0513c8a`.
The readers worked in separate contexts on the same model family. The
brief revealed the production constraints.
Both met the three checks for scope, supply and authority. This was a short
advisory response with no full handbook production or measured advantage.
As a separate check, the six generated [input packets](regression/README.md)
reproduced their prior fingerprints under Chromium 156.

The subject hash covers the subsequent source snapshot before commit. The
entry now links recurring treatments directly to [Test Product Fit](../../../skills/init-design/references/source-evidence.md#test-product-fit)
even when only a layout rule is changing. The routing check was static.
The two responses above used the earlier packages.

### Earlier document-generation checks

Two earlier batches of five document-generation cases each recorded four passes
and one pass with a recommendation. In the OpenStreetMap case, the captured
search field showed a focus ring. The generated document said the capture
contained no focus state. Keyboard movement had not been exercised. Its
token, contrast and state mappings passed. In the Excalidraw case, correcting the displayed
contrast from 3.60:1 to 3.61:1 left the 3:1 verdict intact. These are
historically reported document checks. The original run artifacts are not
part of this public packet. The fictional cases below supply repeatable inputs.

### Folder review and changes

A folder-level review inspected the entry, invocation metadata, four references,
and both output templates. Three documentation issues survived comparison with
the actual package.

- The source-evidence route listed external references, visual captures and tool
  measurements. A first-party HTML/CSS input could skip the traceable-token and
  product-fit sections even though the final checklist requires their checks.
  The entry now routes every adoption of tokens or component rules to both.
- The constitution and governance scaffolds each requested an export owner and
  update policy. The constitution now holds adopted values and mappings and
  points to governance. Governance names the authoritative input, owner and
  synchronization rule for existing exports.
- The governance scaffold required breadth across screens, states or component
  families to promote a later rule. The evidence guide already admits clear
  reuse within the authorized scope. The template now allows repeated use in
  one supported family when evidence or rationale, fit and authority are clear.

The final folder review clarified how to update existing handbook names in
place, distinguish independently owned exports from implementation outputs,
and keep open decisions separate from adopted rules. Its eight-file package
was `27032e7592aa5cba3088bd5d261e29546249d585b3233f1cbd051078c2d901ae`.
The revision 7 package also aligns the final checklist with that
export ownership rule. The Room Board candidate and Tool Desk producer used
the earlier eight-file package
`8e459aa74ebb117d11f0aeeef0c853ca29fa0f5656c60c413dda199d47a17513`.
These documentation clarifications have no fresh producer comparison.

Chromium 156 reproduced all six generated input packets byte for byte. The
four projects supplied directly also matched their recorded input hashes.
The fictional studies below record 21 attempts and two documents per attempt,
including the attempt with a mismatched input. The full contents of both
Room Board document pairs and the Tool Desk pair match their recorded hashes.
The earlier runs retain hashes and selected excerpts.

### Comparable executions

The original eight-file package at `c826b54884513e2dda6822b00b0df93a8965562b`
has aggregate SHA-256 `108ca56a5b5ce0232fb57b2ff512cbc153726669dbeef63216e24536684d9f4f`.
The first folder revision has aggregate
`265c2f0b54e3da927277cff34809c66bb3b49bbf2a5cf0bf2d352d90816a4ade`.
The final template revision in the first comparison has aggregate
`d8d864db47c34e5c3dde65ae0439e889184c4d352cad4ac7cc77ac0522e3f2b4`. The identifiers
hash a compact, sorted JSON object mapping package-relative file paths to the
SHA-256 of their exact bytes, with no trailing newline.

Four input conditions were compared on the original package and the first
folder revision. The planned design used one ordinary attempt per condition
and revision. An additional run corrected an input mismatch described below.
Fresh producers received one packet, an ordinary request, the relevant skill
and a separate output directory. Each produced a constitution and a governance
guide. The declared research-worker binding was the same model and effort for
all runs. Prior answers and criteria were withheld by assignment. No numeric
token quota or wall-time limit was set. Elapsed time, billable usage and enforced
filesystem isolation were not measured. Three generated packets reproduced
byte for byte in a second run of Chromium 156.0.8078.109 and Playwright 1.64.1.
The noticeboard source-only packet was used directly.

| Input and discriminating requirement | Observed result |
| --- | --- |
| Orchard stills only, 1120 × 700 and 390 × 700 | Both drafts describe the visible focus appearance. They keep exact source typography, the original breakpoint, hover behavior and keyboard traversal outside measured coverage. Stills of one screen at two widths do not establish a second screen or a focus sequence. |
| The same Orchard stills plus HTML and measured observations | Both distinguish the 12 px button wrapper from its 21 px desktop and 17 px phone label. They attribute search → Reserve → search to the supplied Tab and Shift+Tab trace at both widths. White on the original hover gray gives 3.111657:1. Both propose a scoped passing replacement and document the source difference. |
| Library reservation specimen, brief and desktop still | Both retain the original rest pair at 4.500104:1 and diagnose the hover at 4.499900:1 against the 4.5:1 minimum. The original and neutral replacement choose different passing hover colors, 5.437703:1 and 4.551542:1. The original uses six decimals. The neutral replacement also explains that the two source pairs display equally at two decimals. Both compare before rounding. |
| Noticeboard HTML, brief and derived palette | Both use the repeated notice panel within a single family, identify the original hover on its actual dark host at 1.017900:1 and route the volunteer’s palette export to the constitution. The original output uses the paper color on hover at 12.621732:1. The revised output keeps the mint text at 9.069663:1 and varies its underline. Both meet the brief. |

The first library request on the folder revision introduced a library name
absent from the supplied packet. Both output titles repeated that name, contrary
to the specimen. Its numbers were sound (4.872695:1 for its proposed hover).
We kept that attempt as an input mismatch, excluded it from the paired claim,
and ran the neutral fixture request with a fresh producer. This was a
correction to the evaluation input.

Both revised Orchard drafts chose an unfiltered list for an empty query. The
measured draft also specified returning to the list. The brief leaves those
behaviors open. They are design choices whose compatibility with a real
implementation still requires checking.

### Follow-up on a replaced color

The first folder revision assigned the input border color `#526159` to search
hints and verified the new pair (6.425721:1). It omitted the old hint color
visible in the supplied raster. That sample, `#757575` on `#fffdf7`, already
passes at 4.529671:1. The source HTML does not declare the placeholder color,
and the original computed-style packet has no placeholder measurement.

The constitution template now asks for original and adopted uses side by side
for material role changes when observable. One independent rerun on the same
packet again recorded the border's original role and the new hint role but
omitted the displaced hint color. The general template alone did not resolve
that omission in this case. A separate diagnostic packet adds only the actual
field foreground, background, placeholder color and opacity at both widths.
The fresh draft on that packet cites the measured `#757575` at opacity 1,
retains it on the field at 4.53:1, and excludes it from the page surface where
it would give only 4.08:1. The action hover, wrapper/label sizes and reported
keyboard sequence remain correctly grounded. This follow-up changes the
available evidence, so it cannot establish a skill-only improvement. All
three earlier browser-generated packets still reproduce byte for byte.

The check for action contrast follows sRGB relative luminance and the unrounded
threshold. The Orchard keyboard trace is a capture from the fixture. All output
colors and layout choices still require rendering in any adopted product.
[W3C contrast calculation and threshold](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

The first eleven runs in the [observation excerpts and file fingerprints](regression/observations.json)
cover 22 documents. Eight runs form the four paired conditions.
The extra three are the mismatched request, the final-template rerun and the
additional field-measurement condition. They preserve differing valid choices.
Generated full drafts
were temporary evaluation outputs. The reusable inputs, criteria and source
observations remain available for another ordinary run.

### Source ownership and responsive text (record revision 2)

Four fresh producers each delivered a constitution and a governance guide for
the Ferry pickup board. The two packets share the same current HTML, captured
stills, computed measurements, product authority and output request. The
revision 1 print export appears as JSON in one packet and as a generated
`DESIGN.md` beside `index.html` in the other.

Two independent runs on the JSON packet retained the wide row's 8.48:1 status
and detected the compact row's 3.35:1 failure. Both distinguished the revision
1 print swatch from the revision 2 web observation. One proposed opaque
`#C8CCD1` on navy (8.12:1) and the other chose 75% white (8.09:1).

Folder review found a method example that assigned design intent to
`DESIGN.md` by filename. The example now follows documented provenance.
A project-owned creative brief supplies
intent and the print team's generated file remains derived evidence. One
producer on each frozen revision received the same Markdown packet. Both
correctly gave Dispatch board decisions and the print team the export. They
independently chose 70% white (7.27:1) and 60% white (5.78:1) respectively.
Both revisions passed this case. [Source priority](../../../skills/init-design/references/method.md#source-priority)

The evaluator applied just the four proposed status colors in memory to the
original specimen in Chromium. At 390 and 640 CSS pixels every compact pairing
cleared 4.5:1. At 641 and 960 pixels the wide pairing remained 8.48:1. Both
Ferry packets reproduced byte for byte in the same environment. The
four runs add eight documents to the earlier 22. Their suggested empty states,
zoom behavior, assistive-technology output, and physical print rendering were
outside this replay. The paired case supports the clarified role distinction.
It supplies no measured increase in task success.

### Rerun on the original Orchard field

The token evidence guide now asks that a value assigned to a new role identify
what it replaces on the receiving component. The source can support an
appearance or pixel sample even when the CSS declaration is unknown. The
Ferry source-role revision and the final package each received the original
Orchard measured packet in a fresh context. Neither received the later field
measurements or previous drafts. [Token evidence guide](../../../skills/init-design/references/source-evidence.md#extract-traceable-tokens)

Both outputs traced `#526159` from the field border, sampled the displaced
`#757575` hint on `#fffdf7` and reported **4.53:1** for the original and
**6.43:1** for the proposed hint. The final draft explicitly identified the
missing authored placeholder color. An independent check of the supplied PNGs
found 180 solid pixels of the original hint color inside the field at each
width. The producers retained the 21px/17px label distinction from the 12px
wrapper and proposed different passing hover colors. The omission in earlier
runs remains part of the history. Both current attempts recovered the hint,
so this pair cannot attribute the result to the wording change. Revision 2
covered 17 attempts and 34 documents, including the earlier mismatched
request excluded from the original paired comparison. [Output excerpts and fingerprints](regression/observations.json)

### Day and evening displays on the same register

A fresh producer received the [seed room materials](regression/inputs/seed-room/)
and an ordinary request for a constitution and document governance. It used
the same eight-file package as revision 2. The evaluator fixed the acceptance
criteria before production and withheld them and the earlier outputs.

The producer observed the volunteer clerk's register at 360 and 1280 CSS pixels
in both displays. Tab focused the switch and Space changed the display while
the written status stayed visible. The constitution kept the day status at
9.47:1, traced the evening text on its own fill to 3.04:1, and adopted an
existing pale web ink. It identified the shelf-detail page as a future use of
the rules. The governance document gave the seed room team the digital rules
and the print collective its generated swatches.

The evaluator independently applied only the proposed evening ink in memory.
Across 390, 704, 705 and 960 CSS pixels, the evening pair measured 10.92:1 and
the day pair stayed at 9.47:1. The grid changed from one column at 704 to two
at 705 with either display. All three input files kept their original bytes.
This is one forward-test on a new specimen. The shelf-detail screen, assistive
technology, and the proposed larger control were outside its rendered evidence.
[Source and output fingerprints](regression/observations.json)

### Updating an adopted policy for wide and narrow panels

Two fresh producers received the same booking board, brief and existing
handbook. With a 1200px browser viewport the directory was 672px wide and
showed “Available”. The 240px side panel showed a dot and clipped “Held” to
a 1px box. At a 375px viewport both panels entered the compact layout. This
independent browser check established that available panel width governs
the behavior. The producers worked from the same HTML/CSS and identified the
limits of their own source inspections.

Both the committed and working versions produced a constitution requiring
visible status words in every placement, with supplementary colored dots,
and retained the inclusive 24rem container threshold for stacking. Both kept
the Georgia heading, 5px solid left rule, design group and booking operations
owners and edited exactly the two existing handbook documents. Each passed
its first delivery. The retained file contents and hashes allow a reader to
recheck these judgments. [Input project](regression/inputs/room-board/) ·
[Rendered measurements and both delivered document pairs](regression/room-board-results.json)

### Read-only text and a long reference at the tool library desk

A fresh producer updated the two existing handbooks for a fictional tool
library. Its local browser failed to launch, so it received the original screen
at 360 and 960 CSS px and the computed styles and geometry at both widths.
The evaluator kept the four acceptance checks and prior outputs out of the
producer's packet. The app, product brief and fabrication export retained
their original bytes. The submitted documents assign desk UI rules to the
desk team and the separate shelf-plate palette to fabrication.

The screen applied 0.46 opacity to a read-only reservation summary on paper.
The resulting 2.66:1 contrast fell below the brief's 4.5:1 minimum. The
handbook adopted opaque ink on paper at 13.56:1 and preserved the deliberately
disabled pre-scan action. At 360 CSS px, the unbroken reservation reference
made the page 535 px wide. At 960 px the whole value was visible but extended
9.03 px beyond its reference box. The handbook called for wrapping while
keeping the full value selectable.

The evaluator tried those two proposed CSS rules in browser memory at 360,
600, 601 and 960 CSS px. Every line fit its box, the page matched its viewport,
and the full reference and disabled state survived at all four widths. The
first delivery met all four checks. The scan transition, zoom and future
enabled styles remain outside this run. [Input project](regression/inputs/tool-desk/) ·
[Delivered documents, source hashes and before/after geometry](regression/tool-desk-results.json)

## Work And Acceptance

The issue study supports asking what arrives routinely when making a visual
treatment a durable rule. Its two readers agreed. Treat the result as a
preservation check, with no new evidence on full handbook quality.

The evidence gap is resolved for the bounded handbook tasks. Review the two
delivered documents against the supplied visual evidence, the product's
constraints, the authorized document owners and the limits of any rendered
check. The retained mismatched input and color omission qualify the comparisons.
Reopen the question if a new case loses an observed value, assumes unexercised
behavior, or assigns a derived export to the wrong owner.

## Outcome And Reuse

### Scope of the result

The revisions made ownership and reference routing explicit. Both packages
handled the Ferry and Orchard cases in their paired reruns. The separate
seed room task exercised the same eight-file package as record revision 2. These runs support regression
coverage and the documented decisions. They establish no causal increase in
producer success, general performance, human design
preference, or live product accessibility. No consumer adoption or publication
was assessed.

## History

- 2026-12-17, revision 9. Distinguished the tested packages from the later
  entry link and separated earlier handbook checks from the cover exercise.
  Revision 8 record SHA-256
  `be2bab0e62d5c14f53ef3c09dda66a4b202e1da30f4798ddca9aaf0f34ed1a8a`.

- 2026-12-17, revision 8. Added the commission and clipping comparison.
  Previous record SHA-256
  `2114409c4c60b966eb230cf295d9c1000ba00027147b2c9df64cd00d1eff2a0e`.

- 2026-11-30, revision 7. Restored the common record sections, retained the
  two historical qualifications, and distinguished the final documentation
  review from the packages used by the producers.

- 2026-11-30, revision 6. Identified the package in the seed room result by
  the record revision that used it.

- 2026-11-30, revision 5. Checked one fresh desk handbook delivery and
  rendered its proposed text and reflow rules at both sides of the breakpoint.

- 2026-11-30, revision 4. Compared first deliveries on a governed policy
  update with a narrow desktop placement; the two frozen versions passed.

- 2026-11-29, revision 3. Added a separate day/evening forward-test and a
  rendered check of the proposed foreground. The record now includes 18
  producer attempts and 36 documents.

- Revision 2 clarified imported export authority and token-role changes, and
  compared four Ferry executions and two fresh Orchard executions.

- Revision 1 introduced the portable fictional cases, completed the folder
  review and compared the original and revised package outputs.
