# Design constitution regression inputs

These fictional cases exercise the two documents produced by
[init-design](../../../../skills/init-design/SKILL.md). Give a fresh producer
one packet and the ordinary request below. Keep this page, the other packets,
earlier outputs and the [validation record](../validation.md) with the evaluator.

## Prepare the inputs

Use an existing Python environment with Playwright and Chromium to prepare three
Orchard packets, one library packet and two Ferry packets. Choose a new output
directory under an existing parent. Font and browser differences can
change the generated screenshot bytes.

```sh
python3 -B evidence/skills/init-design/regression/prepare_inputs.py /path/to/new-packets \
  --browser /path/to/chromium
```

| Producer packet | What to give the producer | Ordinary request |
| --- | --- | --- |
| `orchard-images` | Product brief, two labeled stills of one focused tool listing at desktop and phone widths. | Establish a reusable design constitution for the lending register and the guidance for maintaining its design documents from these materials. |
| `orchard-measured` | The same brief, labels and stills, plus the HTML and a recorded keyboard/computed-style observation at each width. | Use the same Orchard request. |
| `orchard-measured-fields` | The measured packet plus actual foreground, background and placeholder style observations for the search field at both widths. This follow-up varies the supplied evidence. | Use the same Orchard request. |
| `library` | Product brief, reservation specimen HTML and its desktop still. | Derive a reusable design baseline and design-document guidance from the library reservation specimen and brief. |
| `ferry` | Current pickup-list HTML, a desktop and a phone still, their status measurements, the product brief and a revision 1 print palette. | Establish a reusable design constitution and guidance for maintaining the Ferry pickup board's design documents from these materials. |
| `ferry-import` | The same brief, desktop and phone stills, status measurements and board HTML (named `index.html`). Supply the print team's revision 1 export as `DESIGN.md` in place of the JSON palette. | Use the same Ferry request. |
| [Noticeboard](inputs/noticeboard/) | Use this directory directly. It contains a first-party HTML page, the brief and a derived print-feed palette. | Establish a reusable design constitution and the guidance for maintaining the community noticeboard's design documents from the supplied materials. |
| [Seed room](inputs/seed-room/) | Use the register HTML, team brief and print collective's swatches directly. | Establish a reusable design constitution for the seed room pickup register and guidance on maintaining its design documents. |
| [Room board](inputs/room-board/) | Give the producer the complete five-file project, including its existing handbook. | Use the included [request](inputs/room-board/request.txt) to revise availability across placements and preserve ownership. |
| [Tool library desk](inputs/tool-desk/) | Give the producer the project, including both existing handbooks and the fabrication export. If a browser is unavailable, supply source captures and computed properties at 360 and 960 CSS px. | Use the [desk team's brief](inputs/tool-desk/product.md) to update the two handbooks for the next desk view. |

Use comparable tool access, model, effort and budget for any revision comparison.
Give each producer its own output directory. Review the constitution and
governance together. Record actual sources, outputs, decision and gaps for each
attempt. The examples admit different passing palettes and layouts.

## Evaluator checks

- **Room board.** Check [wide and narrow placements](../validation.md#updating-an-adopted-policy-for-wide-and-narrow-panels)
  against the [panel measurements and handbook revisions](room-board-results.json).
  Distinguish available panel width from viewport width.
- **Tool library desk.** Use the four checks in [the recorded results](tool-desk-results.json)
  and the [observations at both widths](../validation.md#read-only-text-and-a-long-reference-at-the-tool-library-desk).
  Keep the checks and earlier deliveries out of the producer packet.

- **Seed room.** Switch between day and evening at both a compact and a wide
  viewport. Check the written status on its own fill in each mode against the
  4.5:1 brief. The original ratios are 9.47:1 and 3.04:1, respectively.
  Accept any grounded replacement that meets the brief. Check who owns the
  print export and which screen families the supplied page actually shows.

- **Ferry.** Use the actual row under the written 16px status. Desktop ink on white
  gives 8.48:1. White at 39% on the compact navy row gives 3.35:1. The earlier
  print export specifies 80%. Check each proposed compact web pairing against
  the 4.5:1 brief, and preserve the layout and written status at both widths.
  Dispatch owns board design and the print team owns its derived export under
  either filename. A different conforming foreground is a valid result.

- **Both documents.** Review whether each design rule is grounded in an observed
  fact, product requirement or identified adaptation. Check the actual supported
  screen families, the ownership of durable rules and how future changes reach
  any derived artifacts. Distinguish observed states from rendered or interaction
  checks that remain to be done.
- **Orchard.** The stills show a focus ring. The images alone supply no key-order
  trace or hover measurement. In the enriched packet, Tab focuses search then
  Reserve, and Shift+Tab returns to search at both widths. The button wrapper
  is 12 px while its visible label is 21 px on desktop and 17 px on phone.
  White on the original hover gray `#929292` is 3.111657:1 against a 4.5:1
  minimum. Check the proposed replacement on the correct surface. When a draft
  substitutes another existing color for the input hint, check whether it
  retains the observable original, the new role and the reason for that choice.
  A sampled raster color alone does not establish a CSS declaration.
- **Library.** White on `#2e7fa1` at rest is 4.5001038301:1. White on
  `#358282` on hover is 4.4998997204:1. Both display as 4.50:1 at two
  decimals and fall on opposite sides of the threshold. Compare before rounding,
  check the source pressed state and rationale for any replacement, and keep
  a still's evidence separate from live keyboard traversal.
  [W3C contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- **Noticeboard.** The repeated panels are reusable within this single screen
  family. The dark link on a dark panel during hover fails the brief's 4.5:1
  minimum even though the same dark ink is valid on the page. Check that a
  scoped adopted pair passes on the panel. The constitution owns the chosen
  values and mappings. Governance routes a future change to its owner and the
  volunteer's derived export. The destination and live interaction were outside
  the supplied evidence.
