# Style spec — the numbers

Every value here was measured from the reference set (eight pitch diagrams, 411 elements, plus the combined canvas of 792 elements). Where a number is a mode it says so. `scripts/sx.py` already hard-codes all of this; read this file when you are hand-editing JSON or checking a diagram someone else drew.

## Canvas

| property | value |
|---|---|
| `type` / `version` / `source` | `excalidraw` / `2` / `https://excalidraw.com` |
| `appState.viewBackgroundColor` | `#ffffff` |
| `appState.gridSize` / `gridStep` | `20` / `5` (author on a 10 px grid: 100% of widths and heights, 95% of x, 83% of y are multiples of 10) |
| `files` | `{}` — never embed images |
| frames, groups, links, rotation, freedraw, lines, diamonds | none. 0 of 411 elements. |
| one diagram's footprint | about 1900 × 1700 px, 50 elements: ~16 shapes, ~8 arrows, ~26 texts |

## Every shape, every time

| property | value |
|---|---|
| `fillStyle` | `solid` (130 of 130) |
| `strokeStyle` | `solid` (dashed only on arrows that mean "weak", "absent" or "reference", at most a few per diagram) |
| `roughness` | `1` (130 of 130 — the sketchy "artist" setting; never 0, never 2) |
| `opacity` | `100` |
| `strokeWidth` | `2`; `4` on the one box the diagram is about (15 of 130 shapes carry it, never more than one or two per diagram) |
| `roundness` | `{"type": 3}` on rectangles (sharp corners only in the ER sheet) |
| `angle` | `0` |

## Type

One font: `fontFamily: 5` (Excalifont). 215 of 215 text elements. No monospace, no Helvetica.

| role | fontSize | align | where |
|---|---|---|---|
| title | `39` | left / top | free text at x≈120, y≈30-60, sentence case, plain words |
| section head | `29` | left / top | free text above a column or row group |
| box name | `24` or `26` (`29` in the hero flow) | center / middle | bound inside the shape (`containerId`) |
| box role line | same size as the name | center / middle | second line of the same text element, lowercase |
| note | `20` or `22` | left / top | a free note beside or below the shapes |
| arrow label | `19` or `20` | center / middle | bound to the arrow |
| ER field list | `14` / `17` | left / top | reference sheets only |
| combined-canvas header | `64` red numeral + `52` ink title | left / top | only when merging diagrams onto one canvas |

Line height `1.25`. Text width = `round(chars × fontSize × 0.55)` (exact in every reference file; capitals render wider, so leave padding); height = `lines × fontSize × 1.25`. A box label is `textAlign: center`, `verticalAlign: middle`, and the box's `boundElements` lists it.

## Words

| what | measured | rule |
|---|---|---|
| box name (first line) | median 4 words, 64% ≤ 5 | ≤ 5 words, usually a NOUN in CAPS |
| box second line | lowercase role, a few words | optional; one line; what it does or decides |
| arrow label | mean 2.4 words, max 5; only 12% of arrows have one | label only when something nameable moves ("records in", "835", "verdicts out") |
| free note | median 8 words | at most one or two per diagram, beside the shapes, never inside |
| footnote | up to ~90 words | one, full width, at the very bottom, when the picture needs one caveat |

## Colour

Six strokes exist. A diagram uses ink plus up to four of the others (two or three is typical), and each colour means one thing inside that diagram.

| name | hex | used for |
|---|---|---|
| ink | `#1e1e1e` | default stroke and text (43% of all strokes) |
| blue | `#1971c2` | inputs, sources, the data side |
| red | `#e03131` | the hero: the engine, the decision, the exception |
| orange | `#f08c00` | storage, rules, "pending", side flows |
| green | `#2f9e44` | outputs, done, closed |
| purple | `#6741d9` | rare; ER "ingest" lane |

Fills: `transparent` (59 of 130) or grey `#e9ecef` (45 of 130) for storage, sources, external things. Nothing else in flow diagrams. ER sheets use three pastel tints — violet `#e5dbff`, amber `#fff3bf`, green `#d3f9d8` — one per lane.

Arrows: ink by default; coloured only when the colour says what moves (orange "records in" to the orange database). Grey `#868e96` dashed arrows are the ER foreign-key lines. Muted grey text `#55534e` for de-emphasised notes.

## Shapes and layout

| property | value |
|---|---|
| rectangle size, mode | `380×150`; then `340×110`, `460×110`, `240×110`, `260×180` |
| hero box | wider (`600×180`) and / or `strokeWidth: 4` |
| container (groups sources or an owner) | one big rounded rect, transparent, coloured stroke, its label a small free text or a box-name line at the top; e.g. `1460×340` |
| spine gap (vertical flow) | boxes centred on one x; row pitch constant within a diagram: `270`, `180` or `135` |
| table pitch | three columns at 3-6 distinct left edges; one row pitch, repeated exactly |
| side element | to the right of the spine, joined by one or two labelled arrows |
| title offset | title at the top-left; first shape ~90-100 px below it |

## Arrows

| property | value |
|---|---|
| `type` | `arrow`; 2 points, straight (80%); never elbowed |
| `endArrowhead` / `startArrowhead` | `"arrow"` / `null` (bidirectional only 4 of 66) |
| `strokeWidth` | `2` |
| bindings | `startBinding` and `endBinding` both set, `boundElements` on both shapes; a dangling arrow is a style break |
| labels | 12% of arrows; 2 words; text bound to the arrow (`containerId` = arrow id) |
| count | ~8 per diagram; two of the eight reference diagrams use 0-1 arrows and let row alignment carry the order |

## The three families

1. **Flow** (01 system overview, 05 verdict engine): one spine of 5-9 boxes top to bottom, a fan-in at the top or fan-out at the bottom, one side element (database) hanging off with labelled arrows. 8-13 boxes, 8-9 arrows.
2. **Table** (03 episode build, 06 rebate doors): a title, three column heads at `29`, 6-7 rows at one pitch, each row = [what arrived | what the system did | the verdict / decision]. The prose lives in the middle column at `20-22`. 0-1 arrows.
3. **Reference sheet** (08 data model): the one exception. Table name in a tinted header, `PK` / `FK` prefix, `column : type` lines at `14`, dashed grey FK → PK arrows, three lanes = three tints, a three-word legend on the title row, `strokeWidth: 4` on the tables that matter. No prose at all.

A fourth shape the user drew himself and approved: the **funnel** — three shrinking circles with one big number each (`12M → 4,224 → 372`), one diamond, two leader lines to two labelled boxes. Four shapes, six words. Use it when the whole point is a count collapsing.
