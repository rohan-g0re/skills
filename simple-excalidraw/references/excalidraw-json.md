# Excalidraw JSON — the mechanics that bite

`scripts/sx.py` emits all of this correctly. Read this when hand-editing a file, debugging one that opens with detached arrows or floating labels, or writing JSON without the builder (don't).

## File shape

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [ ... ],
  "appState": { "gridSize": 20, "gridStep": 5, "gridModeEnabled": false,
                "viewBackgroundColor": "#ffffff", "lockedMultiSelections": {} },
  "files": {}
}
```

Array order is z-order. Omit `index` and `created` on elements; Excalidraw assigns fractional indices itself, and hand-written ones are a needless way to break stacking. `updated` can be any fixed integer (the builder uses one constant so re-runs are byte-identical).

## Fields every element carries

```
id, type, x, y, width, height, angle (0), strokeColor, backgroundColor,
fillStyle ("solid"), strokeWidth (2), strokeStyle ("solid"), roughness (1),
opacity (100), groupIds ([]), frameId (null), roundness, seed, version (1),
versionNonce, isDeleted (false), boundElements ([] or list), updated, link (null), locked (false)
```

`seed` must differ per element; it drives the hand-drawn wobble, and identical seeds make every box wobble the same way. The builder derives `seed` and `versionNonce` from a blake2b hash of the id, so output is deterministic without being uniform.

## Rectangle

`roundness: {"type": 3}` for the rounded house style (`null` only on ER tables). `backgroundColor: "transparent"` or `"#e9ecef"`.

## Text bound inside a shape (a box label)

Two halves, both required:

1. On the text: `containerId: "<shape id>"`, `textAlign: "center"`, `verticalAlign: "middle"`, `autoResize: true`.
2. On the shape: `boundElements: [{"id": "<text id>", "type": "text"}]`.

Miss half two and the label floats free when the box is dragged. Text geometry: `height = lines × fontSize × 1.25`; `width = round(longest line chars × fontSize × 0.55)`, which is what every reference file carries (Excalifont capitals run wider on screen; give boxes room). `x`, `y` of the text = shape centre minus half the text's own width and height. Other text fields: `fontFamily: 5`, `lineHeight: 1.25`, `baseFontSize: null`, `labelPosition: null`, `originalText` = `text`.

Free text (a title, a note): `containerId: null`, `textAlign: "left"`, `verticalAlign: "top"`, `autoResize: false`.

## Arrow

```
type: "arrow", points: [[0,0],[dx,dy]], roundness: {"type": 2}, elbowed: false,
startArrowhead: null, endArrowhead: "arrow",
startBinding: {"elementId": "<from>", "focus": 0, "gap": 4},
endBinding:   {"elementId": "<to>",   "focus": 0, "gap": 4}
```

Both shapes must list the arrow back in their `boundElements` as `{"id": "<arrow id>", "type": "arrow"}`. Use the `focus` / `gap` binding form; Excalidraw recomputes the geometry from it on load and self-corrects sloppy endpoints. The newer `fixedPoint` form is a normalised 0..1 coordinate that has to be exactly right by hand. Arrow `x`, `y` is the start point; `width`, `height` are `abs(dx)`, `abs(dy)`.

An arrow label is a text with `containerId: "<arrow id>"` and the arrow carrying `boundElements: [{"id": "<text id>", "type": "text"}]`.

## Merging files onto one canvas

Every id must be renamed, and every reference to an id with it: `containerId`, `frameId`, each entry of `groupIds`, each `boundElements[].id`, and `startBinding.elementId` / `endBinding.elementId`. Skip one and the merged file opens with arrows detached and labels floating. `sx.merge` does this with a per-file prefix.

## Appending to an existing canvas

Load the file, keep the `elements` list by identity, `.extend()` new elements after it, and verify before writing: every old id is present, the old elements are still the prefix of the list in the original order, and no old element changed in any field (the one licensed exception is a `boundElements` entry appended when a new arrow binds to an old box). Refuse to write otherwise. A previous "append" that rebuilt the list from a filter silently deleted 122 elements from a user's canvas; this check is what makes that impossible.

Once the user has opened a canvas in the Excalidraw app and edited it (retitled a header, nudged an arrow, added a note), a merge script that regenerates the whole file will overwrite those edits without a trace. From that moment the canvas is theirs: append only. The app also re-serialises the file on save (thousands of changed lines, LF to CRLF), so a git diff on a canvas is noise; compare element counts and ids instead.

## Rendering

`scripts/render.py` drives headless Chromium through Playwright, loads `render_template.html`, which imports `exportToSvg` from `https://esm.sh/@excalidraw/excalidraw@0.18.0?bundle-deps`, and screenshots the SVG. The `?bundle-deps` suffix matters: the plain `?bundle` specifier resolves a transitive path that 404s and the page never signals ready. Chromium cannot screenshot a canvas much taller than ~16,000 px, so render diagrams one file at a time and never the merged canvas. Setup once:

```
pip install -r scripts/requirements.txt
python -m playwright install chromium
```
