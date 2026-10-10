---
name: simple-excalidraw
description: Draws simple architectural Excalidraw diagrams, the kind a person sketches on a whiteboard - a handful of boxes, one flow direction, plain-English labels, colour that means something, a hand-drawn look and nothing decorative. Use whenever the user asks for an Excalidraw diagram, a system or architecture diagram, a block diagram, a flow or pipeline picture, a sketch for a pitch, deck, README, design note or walkthrough, or an ER sheet; whenever they say a diagram should be simple, minimal, high-level, idiot-proof, "like my drawings" or "like the other diagrams"; and whenever they complain that a diagram is too complex, too dense, has too many arrows, subtitles or details, or is "just blocks". Also use to add a diagram to an existing canvas without redrawing it, or to merge several diagrams onto one canvas. Builds the .excalidraw JSON with the bundled builder, checks it with the bundled linter, renders a PNG and looks at it before handing anything over.
---

# Simple Excalidraw

A diagram in this style answers one question for a reader who was not in the room. It shows what talks to what, in which direction, and stops. The picture carries the structure; the person presenting it carries the argument. Everything below exists to keep prose, code and decoration off the canvas, because that is exactly where earlier diagrams went wrong (`references/origin.md` has the before-and-after). Out of scope: charts of data, UI mockups, and diagrams that live inside Markdown as Mermaid.

## The contract

Every diagram keeps three promises. Break one and the diagram fails, however accurate it is.

1. **One idea per diagram.** The title states it in plain words ("Where the data comes from", "How a verdict is computed"). A second idea is a second file. If a term on the diagram needs defining, the definition is its own earlier diagram, not a paragraph on this one.
2. **Readable cold in thirty seconds.** Every box is a thing with a name. Every arrow is something moving from one thing to another. Nothing needs a legend, a key, a "how to read this" note or a sidebar.
3. **Nothing on the canvas that the speaker could say instead.** Numbers, names and shapes belong on it. Explanations, caveats, code and evidence do not. Visual density is the failure mode; missing information is not.

## Before drawing

Pin down four things. They decide most of the layout before any element exists.

- **The question.** Write the title first, as a sentence fragment a non-engineer would say. If the title needs a technical noun, the diagram is probably explaining too much.
- **The occasion.** A pitch or a slide gets five to nine boxes. A walkthrough or a design note tolerates up to about fourteen. An ER sheet is a reference and plays by its own rules (see the families below).
- **The reference set.** Look for diagrams the user already has, in the repo or attached. Match their font, palette, box size and title style exactly; a new diagram should look drawn by the same hand on the same day. When the user hands over a reference format ("table name, column names, types, how they connect"), copy that format literally. With no reference in sight, `references/style-spec.md` is the reference, and the builder already applies it.
- **The facts.** Names, counts and identifiers come from the code, the schema or the database, never from memory. Numbers on a diagram are exact (4,224, not "about 4,000"); a round number reads as a guess.

## The method

1. **List the actors.** Nouns only: systems, stores, roles, documents. Count them. Past fourteen, split into a series where each diagram redraws the previous one and adds one part, so the reader watches the system assemble. Three or more moving parts never get introduced in a single picture.
2. **Choose the family.**
   - *Flow*: a spine of five to nine boxes in one direction, a fan-in at the top or a fan-out at the bottom, at most one side element hanging off with labelled arrows. Two symmetric lanes that split and rejoin (the same machine, two sources) are still a flow. The default.
   - *Table*: a title, three column heads, six or seven rows at one constant pitch. Each row is [what arrived | what the system did | the outcome]. Alignment carries the order, so it needs zero or one arrow. Use it for "arrival by arrival" and "door by door" stories.
   - *Funnel*: three shrinking circles, one big number each, two leader lines to two labelled boxes. Four shapes, six words. Use it when the whole point is a count collapsing.
   - *Reference sheet*: an ER diagram. Table name in a tinted header, `PK` / `FK` prefixes, `column : type` lines, dashed grey arrows from FK to PK, three lanes in three tints, heavier strokes on the tables that matter. No prose anywhere.
3. **Pick one direction and lay the spine.** Top to bottom for pipelines, left to right for handoffs between parties. Boxes on the spine share one centre line; rows repeat one pitch; everything sits on a 10 px grid. Side things go to the side and join the spine with one or two arrows. Containers appear only to say "these belong to one owner or one side", never for decoration.
4. **Name things.** A box label is a NOUN in capitals, five words or fewer, with an optional lowercase second line saying what it does or decides ("BEACON / manufacturer", "TPA / verifies the claim qualifies"). Use the words the audience uses: product words on a product slide, the codebase's exact symbol (`pbm_claim_events.jsonl`, `TRN02`, `A-04 / C-09`) on a technical one, so a slide can be checked against the repo. Words like mock, synthetic, demo, harness, prompt or LLM stay off a product pitch.
5. **Draw arrows.** One arrow per relationship, bound to a shape at both ends, straight, one head. Label an arrow only when something nameable moves along it, in five words or fewer ("records in", "835", "verdicts out"). Dashed means weak, absent or not yet real, and a diagram carries at most a few of those.
6. **Assign colour by meaning.** Ink for everything by default, then accents, each standing for one thing inside this diagram and never more than four: blue for inputs and sources, red for the one box the diagram is about, orange for storage and rules and waiting, green for outputs and done. Two or three is typical; the moment a colour needs a legend there are too many. Grey fill marks storage, sources and things outside the system. Emphasis is a 4 px stroke on one box, never an extra shape or a bigger label.
7. **Allow one footnote.** If the picture truly needs a caveat, it is one full-width note at the very bottom. One. Everything else the speaker says out loud.
8. **Build, check, look, deliver.** Write the diagram as a short Python script against `scripts/sx.py`, run `scripts/lint.py`, render with `scripts/render.py`, open the PNG and fix what is wrong (overlapping text, an arrow not touching its box, a label wider than its box). Hand-written JSON is how arrows end up bound to nothing; the builder exists so that cannot happen.

```
python my_diagram.py                                   # imports sx from the skill's scripts/ dir
python <skill>/scripts/lint.py out.excalidraw --measure   # the counts in this skill's own vocabulary
python <skill>/scripts/lint.py out.excalidraw          # ERROR = fix it; WARN = look at it
python <skill>/scripts/render.py out.excalidraw        # writes out.png beside it; needs network
                                                       #   (fetches Excalidraw from esm.sh) and, once:
                                                       #   pip install -r scripts/requirements.txt
                                                       #   python -m playwright install chromium
python <skill>/scripts/sx.py merge ALL.excalidraw 01.excalidraw 02.excalidraw
python <skill>/scripts/sx.py append canvas.excalidraw new.excalidraw
```

The linter's limits were set from the approved set and the rejected set: every approved diagram passes, every rejected one fails on five or more counts. An ERROR is a style break; a WARN (a long footnote, an unbound ER arrow) is the linter asking you to look. PASS is a floor, not the contract: the limits sit well above the budgets in this file, so `--measure` against the box and arrow counts above is the real check, and only the rendered PNG shows text sitting on a line or a label shrunk to fit.

## The look

One font, one line weight, one sketch level, five colours. The full measured spec with every number lives in `references/style-spec.md`; the builder already applies all of it.

| | |
|---|---|
| font | Excalifont (`fontFamily: 5`), everywhere |
| sizes | title 39 · section head 29 · box text 24-29 (29 on a short spine, 26 for small boxes, 24 when a box holds two lines of body) · free notes 20-22 · arrow label 19-20. A box's name and its role line share one size; caps versus lowercase is the whole hierarchy |
| strokes | width 2; width 4 on the one emphasised box; `roughness: 1`; rounded corners |
| colours | ink `#1e1e1e` · blue `#1971c2` · red `#e03131` · orange `#f08c00` · green `#2f9e44`; fills transparent or grey `#e9ecef` |
| boxes | about 380×150 or 340×110; the hero box wider; small boxes 260×180 when several sit inside one container |
| arrows | two points, bound both ends, `endArrowhead: "arrow"`, roughly eight per diagram, one in eight labelled |
| canvas | white, `gridSize: 20`, one diagram about 1900×1700 px, 30-60 elements |

A machine-made diagram gives itself away by a monospace font, a Tailwind palette, `roughness: 0`, twelve colours and 13 px text. Each of those is a tell, not a style choice.

## Anti-patterns

Each one on its own was enough to get a diagram rejected.

- **The changelog.** Rows of boxes narrating what was built in which phase. "Just blocks." No components, no direction, no arrows, so it cannot answer what talks to what. If a box is a verb phrase or a past-tense sentence, it is a changelog.
- **The evidence block.** A JSON payload, a `CREATE TABLE`, a code snippet or a file path pasted onto the canvas to prove the diagram is real. Proof belongs in the document or the demo; the diagram shows the shape.
- **The legend.** A colour key means the colours stopped meaning anything on their own. Cut colours until the legend is unnecessary.
- **The sidebar.** "Reading this diagram", "colour key", a column of bullet notes. Everything the speaker would say, typed onto the picture.
- **Subtitle creep.** Every box gets a second line, then a third. Only the boxes whose role is not obvious from their name get a role line, and it is one line.
- **Arrow spaghetti.** Crossing arrows, two arrows between the same pair, arrows drawn to empty canvas. One relationship, one straight bound arrow.
- **The everything diagram.** Three zoom levels on one canvas, 150 elements, 3,000 characters of text, rendered so small that labels reach 5 pt in the deck. Split it into a series.
- **The engineering title.** "RECONCILIATION ARCHITECTURE" in capitals where "Where the data comes from" was the question. The title is the idea in the audience's words.
- **The rounded number.** "12M" on a diagram whose real figure is 12,093,235,200 reads as a guess and gets challenged.
- **The redraw.** Regenerating an existing canvas from scratch to add one diagram. Canvases grow by appending; elements that already exist keep their ids, positions and bytes.

## Worked example

The approved system overview, rebuilt with the builder (`examples/system_overview.py` is the full script, `examples/system_overview.excalidraw` its output):

```python
from sx import Diagram, BLUE, RED, ORANGE, GREEN, GREY_FILL

d = Diagram("Where the data comes from", x=180, y=60)
d.container("sources", x=180, y=140, w=1460, h=340, color=BLUE)      # no label: the title names it
for i, (name, sub) in enumerate([("PBM", "pharmacy payer"), ("MEDICAL\nPAYER", None),
        ("340B TPA", "Verity /\nCraneware"), ("BANK", None), ("BEACON", "manufacturer")]):
    d.box(f"src{i}", name, sub=sub, x=200 + i * 290, y=250, w=260, h=180,
          color=BLUE, fill=GREY_FILL, size=26)
d.box("conn", "CONNECTORS", x=610, y=620, w=600, h=180)
d.box("ingest", "INGEST &\nCROSSWALK", x=610, y=920, w=600, h=180)
d.box("engine", "RECONCILIATION\nENGINE", x=610, y=1220, w=600, h=180, color=RED, emphasis=True)
d.box("api", "READ API", x=610, y=1520, w=600, h=180)
d.flow(["sources", "conn", "ingest", "engine", "api"])                # four arrows down the spine
d.box("db", "DATABASE", x=1420, y=1070, w=340, h=180, color=ORANGE, fill=GREY_FILL)
d.arrow("ingest", "db", label="records in", color=ORANGE, dst_shift=-30)
d.arrow("db", "engine", label="verdicts out", color=ORANGE, src_shift=30, double=True)
d.box("dash", "DASHBOARD", x=300, y=1840, w=400, h=180, color=GREEN)
d.box("agent", "AI AGENT\nLAYER", x=1120, y=1840, w=400, h=180, color=GREEN)
d.arrow("api", "dash", src_shift=-150)
d.arrow("api", "agent", src_shift=150)
d.save("system_overview.excalidraw")
```

Twelve boxes, one container, eight arrows, two arrow labels, four colours each meaning one thing, one title, no notes. The output matches the approved reference element for element; the script is shorter than the JSON of the first box in the diagram it replaced. `src_shift` / `dst_shift` slide an arrow's endpoint along the box edge so two arrows leaving one box fan out instead of stacking.

## Builder API

`scripts/sx.py` is standard-library Python. A diagram script lives wherever the user wants it and starts with `sys.path.insert(0, "<path to this skill>/scripts")` before `from sx import ...`. Coordinates are canvas pixels, origin top-left, on a 10 px grid.

| call | what it does |
|---|---|
| `Diagram(title, *, x=120, y=40, size=39)` | the canvas; the title is free text at the top-left |
| `.container(id, label=None, *, x, y, w, h, color, fill)` | a grouping box; `label=None` draws it bare, which is what the references do when the title already names the group |
| `.box(id, name, *, x, y, w, h, sub=None, color=INK, fill="transparent", size=29, emphasis=False)` | a labelled box; `name` is line one, `sub` an optional lowercase second line at the same size; `emphasis=True` is the 4 px stroke |
| `.arrow(src, dst, *, label=None, color=INK, double=False, src_shift=0, dst_shift=0)` | a straight arrow bound at both ends; sides are chosen from relative position; a label sits on the line and Excalidraw masks the stroke behind it. A round trip (request and reply, a loop) is one arrow with `double=True`, never two arrows between the same pair. Drawing the same pair twice raises |
| `.flow(ids, direction=None, gap=120)` | arrows the listed shapes in order. With no `direction` it moves nothing; `direction="down"` or `"right"` also lays them out from the first one at `gap` spacing |
| `.note(body, *, x, y, size=22)` | free text: the one footnote, a column head. Use `.bounds()` to put it under everything |
| `.move(id, x, y)` · `.bounds()` · `.save(path)` | reposition a shape with its label · `(x0, y0, x1, y1)` of the canvas · write the file and return the dict |
| `sx.merge(paths, out, gap=700)` · `sx.append(canvas, new, gap=700)` | combine diagrams on one canvas · add one below an existing canvas, append-only, refuses otherwise |

Colours are module constants: `INK BLUE RED ORANGE GREEN PURPLE` for strokes, `GREY_FILL` plus `BLUE_FILL RED_FILL ORANGE_FILL GREEN_FILL` for fills. A label that does not fit its box is shrunk down to 14 px without a warning; size boxes so that never happens, and read the render: a box whose text is visibly smaller than its neighbours' was too small.

## Series, canvases and appending

- **A series** is several files in one folder, numbered in speaking order (`01-…`, `02-…`), so the user can open and edit each one. Render each to its own PNG; a merged canvas taller than about 16,000 px will not export as one image.
- **A combined canvas** for whiteboard walkthroughs is built with `sx.merge(...)`: diagrams stacked vertically with a 700 px gap, each under a red two-digit number and a title, every id namespaced so arrows stay bound after the merge.
- **Appending** to a canvas the user already has is done with `sx.append(...)`, which places the new diagram below everything and refuses to write unless every pre-existing element is byte-identical and still first in the list. Never regenerate a user's canvas; never touch elements in it that you did not create.

## JSON gotchas

The builder handles these; read `references/excalidraw-json.md` before hand-editing anything or debugging a file that opens wrong.

- A bound label needs both halves: `containerId` on the text and a `{"id", "type": "text"}` entry in the shape's `boundElements`. Same for arrows: `startBinding` / `endBinding` on the arrow and the arrow listed in both shapes' `boundElements`, or the arrow stops following the box.
- Bindings use `{"elementId", "focus": 0, "gap": 4}`. Excalidraw recomputes geometry from those on load; the newer `fixedPoint` form has to be exactly right by hand.
- Text height is `lines × fontSize × 1.25`. Width for Excalifont is `chars × fontSize × 0.55` (the value every reference file uses), and capitals run wider than that estimate, so size boxes with room.
- Every element needs its own `seed`; identical seeds flatten the sketch wobble. Omit `index` and `created`; array order is the z-order.
- Merging two files without renaming every id and every reference to it leaves arrows detached and labels floating.

## Output

Hand over the `.excalidraw` path and the `.png` path for each diagram, the lint result, and one line per diagram saying what question it answers. Do not describe the diagram in prose; the user will look at it. Facts you were given but did not draw because they belong to a second idea go in the handover as "not drawn, next diagram", never crammed onto the canvas and never silently dropped. When something could not be drawn simply, say which family it needs and why, rather than drawing it complex.
