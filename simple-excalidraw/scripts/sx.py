"""Build .excalidraw JSON in one fixed "simple architectural" house style.

The style is not invented here, it is measured off two hand-authored reference
canvases (``01-system-overview.excalidraw`` and ``05-verdict-engine.excalidraw``):
Excalifont, hand-drawn roughness, rounded rectangles, a six-colour palette, text
sized at ``chars * fontSize * 0.55`` wide and ``lines * fontSize * 1.25`` tall,
and arrows bound at both ends with ``{"focus": 0, "gap": 4}``.  Matching the
measurements matters: a label whose ``width`` disagrees with its glyphs is
re-laid-out the moment Excalidraw opens the file, and the diagram you shipped is
not the diagram the reader sees.

Deterministic by construction.  ``seed`` and ``versionNonce`` come from a
``blake2b`` digest of the element id and ``updated`` is a fixed constant, so
re-running a build is byte-identical and a diff shows only what changed.

    from sx import Diagram, BLUE, ORANGE, GREY_FILL

    d = Diagram("Where the data comes from", x=180, y=60)
    d.container("sources", x=180, y=140, w=1460, h=340, color=BLUE)
    d.box("pbm", "PBM", sub="pharmacy payer", x=200, y=250, w=260, h=180,
          color=BLUE, fill=GREY_FILL, size=26)
    d.box("conn", "CONNECTORS", x=610, y=620, w=600, h=180)
    d.flow(["sources", "conn"])
    d.save("out.excalidraw")

    python sx.py merge ALL.excalidraw 01.excalidraw 02.excalidraw
    python sx.py append living-canvas.excalidraw new-band.excalidraw --gap 700
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Iterable, Sequence

# ─────────────────────────── house style (measured) ───────────────────────────

FONT_FAMILY = 5          # Excalifont
ROUGHNESS = 1            # hand-drawn
STROKE_WIDTH = 2
EMPHASIS_STROKE_WIDTH = 4   # measured: the one box 01 and 05 each want you to look at
STROKE_STYLE = "solid"
FILL_STYLE = "solid"
OPACITY = 100
RECT_ROUNDNESS = {"type": 3}   # rounded rectangle
ARROW_ROUNDNESS = {"type": 2}  # 2-point line
VIEW_BACKGROUND = "#ffffff"
GRID_SIZE = 20
GRID_STEP = 5

#: Fixed so a re-run is byte-identical.  The references stamp every element with 1.
UPDATED = 1

#: Excalifont advance width as a fraction of font size.  Verified against 14 text
#: elements in the references; every one is round(chars * size * 0.55) exactly.
CHAR_W = 0.55
LINE_HEIGHT = 1.25

TITLE_SIZE = 39          # measured: both references' titles
LABEL_SIZE = 29          # measured: the spine boxes in 01
NOTE_SIZE = 22           # measured: the footnote in 05
ARROW_LABEL_SIZE = 20    # measured: "records in" / "verdicts out" in 01
CONTAINER_LABEL_SIZE = 22
MIN_LABEL_SIZE = 14      # floor for auto-shrink
LABEL_PAD_X = 20         # horizontal breathing room inside a box
LABEL_PAD_Y = 15

BIND_GAP = 4             # measured: every binding in both references
BIND_FOCUS = 0

TITLE_X, TITLE_Y = 120, 40   # measured: 05.  01 sits at (180, 60)

# merge() headers, in the style of docs/pitch/diagrams/build_all_in_one.py
MERGE_GAP = 700
HEADER_DROP = 220
HEADER_NUM_SIZE = 64
HEADER_TITLE_SIZE = 52

# palette
INK = "#1e1e1e"
BLUE = "#1971c2"
RED = "#e03131"
ORANGE = "#f08c00"
GREEN = "#2f9e44"
PURPLE = "#6741d9"
GREY_FILL = "#e9ecef"
BLUE_FILL = "#e7f5ff"
RED_FILL = "#ffe3e3"
ORANGE_FILL = "#fff4e6"
GREEN_FILL = "#ebfbee"
TRANSPARENT = "transparent"


# ───────────────────────────── element primitives ─────────────────────────────


def _derive(identifier: str, salt: str) -> int:
    """Stable pseudo-random int for ``seed`` / ``versionNonce``.

    ``blake2b`` rather than ``hash()``, which is salted per process by
    ``PYTHONHASHSEED`` and would make every re-run produce a different file.
    """
    digest = hashlib.blake2b(f"{salt}:{identifier}".encode("utf-8"), digest_size=4)
    return int.from_bytes(digest.digest(), "big") % 2_000_000_000


def text_size(body: str, size: int) -> tuple[int, float]:
    """Width/height Excalidraw will itself compute for ``body`` at ``size``."""
    lines = body.split("\n")
    width = round(max(len(line) for line in lines) * size * CHAR_W)
    return width, len(lines) * size * LINE_HEIGHT


def _base(eid: str, kind: str, *, x: float, y: float, w: float, h: float,
          stroke: str, fill: str, stroke_width: int) -> dict[str, Any]:
    """The field set every element in the references carries, in their order."""
    return {
        "id": eid, "type": kind,
        "x": x, "y": y, "width": w, "height": h,
        "angle": 0,
        "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": FILL_STYLE, "strokeWidth": stroke_width,
        "strokeStyle": STROKE_STYLE, "roughness": ROUGHNESS, "opacity": OPACITY,
        "groupIds": [], "frameId": None, "roundness": None,
        "seed": _derive(eid, "seed"), "version": 1,
        "versionNonce": _derive(eid, "nonce"), "isDeleted": False,
        "boundElements": [], "updated": UPDATED, "link": None, "locked": False,
    }


def _rect(eid: str, *, x: float, y: float, w: float, h: float,
          stroke: str, fill: str, stroke_width: int = STROKE_WIDTH) -> dict[str, Any]:
    el = _base(eid, "rectangle", x=x, y=y, w=w, h=h,
               stroke=stroke, fill=fill, stroke_width=stroke_width)
    el["roundness"] = dict(RECT_ROUNDNESS)
    return el


def _text(eid: str, *, x: float, y: float, body: str, size: int, color: str,
          align: str = "left", valign: str = "top",
          container: str | None = None) -> dict[str, Any]:
    w, h = text_size(body, size)
    el = _base(eid, "text", x=x, y=y, w=w, h=h,
               stroke=color, fill=TRANSPARENT, stroke_width=STROKE_WIDTH)
    el.update({
        "text": body, "originalText": body, "fontSize": size,
        "baseFontSize": None, "fontFamily": FONT_FAMILY,
        "textAlign": align, "verticalAlign": valign,
        "containerId": container,
        # bound labels resize with their container; free text does not
        "autoResize": container is not None,
        "lineHeight": LINE_HEIGHT, "labelPosition": None,
    })
    return el


def _centre_in(label: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
    label["x"] = x + w / 2 - label["width"] / 2
    label["y"] = y + h / 2 - label["height"] / 2


def _fit(body: str, size: int, w: float, h: float, who: str = "") -> int:
    """Shrink ``size`` until the label fits the box, so text never overflows.

    The floor is ``MIN_LABEL_SIZE``: below it the label is unreadable anyway, so a
    label that still does not fit is a box that is too small or a line that wants
    breaking, and the caller hears about it rather than shipping clipped text.
    """
    while size > MIN_LABEL_SIZE:
        tw, th = text_size(body, size)
        if tw <= w - 2 * LABEL_PAD_X and th <= h - 2 * LABEL_PAD_Y:
            return size
        size -= 1
    tw, th = text_size(body, size)
    if tw > w - 2 * LABEL_PAD_X or th > h - 2 * LABEL_PAD_Y:
        print(f"sx: label on {who!r} overflows its box even at {size}px "
              f"({tw:.0f}x{th:.0f} in {w:.0f}x{h:.0f}) — widen it or break the line",
              file=sys.stderr)
    return size


# ──────────────────────────────── the diagram ────────────────────────────────


class Diagram:
    """One canvas.  Boxes carry caller-supplied ids; text and arrows are named for them."""

    def __init__(self, title: str | None = None, *, x: float = TITLE_X,
                 y: float = TITLE_Y, color: str = INK, size: int = TITLE_SIZE) -> None:
        self.elements: list[dict[str, Any]] = []
        self._shapes: dict[str, dict[str, Any]] = {}
        self._notes = 0
        self.title = title
        if title:
            self.elements.append(
                _text("title", x=x, y=y, body=title, size=size, color=color))

    # ---- shapes -------------------------------------------------------------

    def container(self, id: str, label: str | None = None, *, x: float, y: float,
                  w: float, h: float, color: str = INK, fill: str = TRANSPARENT,
                  size: int = CONTAINER_LABEL_SIZE) -> str:
        """A grouping box, optionally with a small label at top-left inside it.

        ``label=None`` draws the box bare, which is what the reference canvases do
        when the diagram title already names the group.  A container is a shape like
        any other: ``arrow`` and ``flow`` accept its id.
        """
        eid = id
        rect = _rect(eid, x=x, y=y, w=w, h=h, stroke=color, fill=fill)
        self.elements.append(rect)
        entry: dict[str, Any] = {"rect": rect, "label": None, "mode": "corner"}
        if label:
            tag = _text(f"{eid}_t", x=x + LABEL_PAD_X, y=y + LABEL_PAD_X,
                        body=label, size=size, color=color)
            self.elements.append(tag)
            entry["label"] = tag
        self._shapes[eid] = entry
        return eid

    def box(self, id: str, name: str, *, x: float, y: float, w: float, h: float,
            sub: str | None = None, color: str = INK, fill: str = TRANSPARENT,
            size: int = LABEL_SIZE, emphasis: bool = False) -> str:
        """A labelled box: first line the NAME, optional second line a role.

        ``emphasis=True`` thickens the stroke to 4, the references' way of marking
        the one box the diagram is about.  The label shrinks to fit rather than
        overflowing.
        """
        body = f"{name}\n{sub}" if sub else name
        rect = _rect(id, x=x, y=y, w=w, h=h, stroke=color, fill=fill,
                     stroke_width=EMPHASIS_STROKE_WIDTH if emphasis else STROKE_WIDTH)
        label = _text(f"{id}_t", x=x, y=y, body=body, size=_fit(body, size, w, h, id),
                      color=color, align="center", valign="middle", container=id)
        label["strokeWidth"] = STROKE_WIDTH  # the references never thicken label strokes
        _centre_in(label, x, y, w, h)
        rect["boundElements"] = [{"type": "text", "id": label["id"]}]
        self.elements += [rect, label]
        self._shapes[id] = {"rect": rect, "label": label, "mode": "centre"}
        return id

    def note(self, body: str, *, x: float, y: float, color: str = INK,
             size: int = NOTE_SIZE, id: str | None = None) -> str:
        """Free-standing footnote text, left aligned."""
        self._notes += 1
        eid = id or f"note{self._notes}"
        self.elements.append(_text(eid, x=x, y=y, body=body, size=size, color=color))
        return eid

    # ---- arrows -------------------------------------------------------------

    def arrow(self, src: str, dst: str, *, label: str | None = None,
              color: str = INK, size: int = ARROW_LABEL_SIZE, double: bool = False,
              src_shift: float = 0, dst_shift: float = 0, id: str | None = None) -> str:
        """Straight 2-point arrow bound to both shapes; sides auto-chosen.

        ``src_shift`` / ``dst_shift`` slide an endpoint along its edge, for fanning
        several arrows out of one box.
        """
        a = self._shapes[src]["rect"]
        b = self._shapes[dst]["rect"]
        (x1, y1), (x2, y2) = _endpoints(a, b, src_shift, dst_shift)
        eid = id or f"a_{src}_{dst}"
        if any(e["id"] == eid for e in self.elements):
            raise ValueError(
                f"arrow id {eid!r} already exists: {src} -> {dst} is drawn twice "
                "(flow() plus arrow() on the same pair?). One pair, one arrow; "
                "use double=True for a round trip, or pass id= for a deliberate second arrow."
            )
        el = _base(eid, "arrow", x=x1, y=y1, w=abs(x2 - x1), h=abs(y2 - y1),
                   stroke=color, fill=TRANSPARENT, stroke_width=STROKE_WIDTH)
        el["roundness"] = dict(ARROW_ROUNDNESS)
        el.update({
            "points": [[0, 0], [x2 - x1, y2 - y1]],
            "startBinding": {"elementId": src, "focus": BIND_FOCUS, "gap": BIND_GAP},
            "endBinding": {"elementId": dst, "focus": BIND_FOCUS, "gap": BIND_GAP},
            "startArrowhead": "arrow" if double else None,
            "endArrowhead": "arrow",
            "elbowed": False,
        })
        self.elements.append(el)
        a["boundElements"] = a["boundElements"] + [{"type": "arrow", "id": eid}]
        b["boundElements"] = b["boundElements"] + [{"type": "arrow", "id": eid}]

        if label:
            tag = _text(f"{eid}_t", x=0, y=0, body=label, size=size, color=color,
                        align="center", valign="middle", container=eid)
            _centre_in(tag, min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
            el["boundElements"] = [{"type": "text", "id": tag["id"]}]
            self.elements.append(tag)
        return eid

    # ---- layout helpers -----------------------------------------------------

    def move(self, shape_id: str, x: float, y: float) -> None:
        """Reposition a shape and whatever label rides on it."""
        entry = self._shapes[shape_id]
        rect, label = entry["rect"], entry["label"]
        rect["x"], rect["y"] = x, y
        if label is None:
            return
        if entry["mode"] == "centre":
            _centre_in(label, x, y, rect["width"], rect["height"])
        else:
            label["x"], label["y"] = x + LABEL_PAD_X, y + LABEL_PAD_X

    def flow(self, ids: Sequence[str], gap: float = 120,
             direction: str | None = None, **arrow_kwargs: Any) -> list[str]:
        """Arrow already-placed shapes together in order.

        With no ``direction`` nothing moves — the shapes keep the coordinates they
        were given and only the arrows are added.  ``direction="down"`` first
        stacks them on the first shape's column, ``direction="right"`` lays them
        out along the first shape's row, both ``gap`` apart.
        """
        if direction is not None:
            first = self._shapes[ids[0]]["rect"]
            column = first["x"] + first["width"] / 2
            row = first["y"] + first["height"] / 2
            for prev_id, next_id in zip(ids, ids[1:]):
                prev = self._shapes[prev_id]["rect"]
                nxt = self._shapes[next_id]["rect"]
                if direction == "right":
                    self.move(next_id, prev["x"] + prev["width"] + gap,
                              row - nxt["height"] / 2)
                else:
                    self.move(next_id, column - nxt["width"] / 2,
                              prev["y"] + prev["height"] + gap)
        return [self.arrow(a, b, **arrow_kwargs) for a, b in zip(ids, ids[1:])]

    # ---- output -------------------------------------------------------------

    def bounds(self) -> tuple[float, float, float, float]:
        return _bounds(self.elements)

    def to_dict(self) -> dict[str, Any]:
        return _document(self.elements)

    def save(self, path: str | Path) -> dict[str, Any]:
        """Write the canvas and return the document dict."""
        return write_json(self.to_dict(), path)


def _endpoints(a: dict[str, Any], b: dict[str, Any],
               src_shift: float, dst_shift: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """Pick the two edges that face each other, then the point on each."""
    ax0, ay0, ax1, ay1 = a["x"], a["y"], a["x"] + a["width"], a["y"] + a["height"]
    bx0, by0, bx1, by1 = b["x"], b["y"], b["x"] + b["width"], b["y"] + b["height"]
    acx, acy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
    bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2

    if by0 >= ay1:
        side = "down"
    elif by1 <= ay0:
        side = "up"
    elif bx0 >= ax1:
        side = "right"
    elif bx1 <= ax0:
        side = "left"
    else:  # overlapping in both axes: fall back to the dominant axis
        side = ("down" if bcy >= acy else "up") if abs(bcy - acy) >= abs(bcx - acx) \
            else ("right" if bcx >= acx else "left")

    if side == "down":
        return (acx + src_shift, ay1 + BIND_GAP), (bcx + dst_shift, by0 - BIND_GAP)
    if side == "up":
        return (acx + src_shift, ay0 - BIND_GAP), (bcx + dst_shift, by1 + BIND_GAP)
    if side == "right":
        return (ax1 + BIND_GAP, acy + src_shift), (bx0 - BIND_GAP, bcy + dst_shift)
    return (ax0 - BIND_GAP, acy + src_shift), (bx1 + BIND_GAP, bcy + dst_shift)


# ──────────────────────── canvas-level operations ────────────────────────────


def write_json(doc: dict[str, Any], path: str | Path) -> dict[str, Any]:
    """Write a document dict to ``path`` and return it.  One writer, one format."""
    out = Path(path)
    if out.parent != Path(""):
        out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
                   encoding="utf-8")
    return doc


def _document(elements: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {
            "gridSize": GRID_SIZE, "gridStep": GRID_STEP, "gridModeEnabled": False,
            "viewBackgroundColor": VIEW_BACKGROUND, "lockedMultiSelections": {},
        },
        "files": {},
    }


def _bounds(elements: Iterable[dict[str, Any]]) -> tuple[float, float, float, float]:
    live = [e for e in elements if not e.get("isDeleted")]
    xs0 = [e["x"] for e in live]
    ys0 = [e["y"] for e in live]
    xs1 = [e["x"] + e.get("width", 0) for e in live]
    ys1 = [e["y"] + e.get("height", 0) for e in live]
    return min(xs0), min(ys0), max(xs1), max(ys1)


def renamespace(elements: list[dict[str, Any]], tag: str) -> list[dict[str, Any]]:
    """Prefix every id and rewrite every reference that points at one.

    Without this a merged file loads with arrows detached from their shapes and
    labels floating free of their containers: ``containerId``, ``frameId``,
    ``groupIds``, ``boundElements[].id`` and ``start/endBinding.elementId`` all
    name ids and all have to move together.
    """
    def nid(old: Any) -> Any:
        return f"{tag}{old}" if old else old

    for e in elements:
        e["id"] = nid(e["id"])
        if e.get("containerId"):
            e["containerId"] = nid(e["containerId"])
        if e.get("frameId"):
            e["frameId"] = nid(e["frameId"])
        if e.get("groupIds"):
            e["groupIds"] = [nid(g) for g in e["groupIds"]]
        if e.get("boundElements"):
            e["boundElements"] = [{**b, "id": nid(b["id"])} for b in e["boundElements"]]
        for side in ("startBinding", "endBinding"):
            binding = e.get(side)
            if isinstance(binding, dict) and binding.get("elementId"):
                e[side] = {**binding, "elementId": nid(binding["elementId"])}
    return elements


def _load(source: Any) -> tuple[list[dict[str, Any]], str]:
    """Elements plus a heading, from a Diagram, a document dict or a path."""
    if isinstance(source, Diagram):
        return copy.deepcopy(source.elements), source.title or "Untitled"
    doc = source if isinstance(source, dict) else \
        json.loads(Path(source).read_text(encoding="utf-8"))
    elements = [copy.deepcopy(e) for e in doc["elements"] if not e.get("isDeleted")]
    heading = next((e["text"] for e in elements
                    if e["type"] == "text" and not e.get("containerId")
                    and e.get("fontSize", 0) >= TITLE_SIZE), None)
    if heading is None:
        heading = Path(str(source)).stem if not isinstance(source, dict) else "Untitled"
    return elements, heading.split("\n")[0]


def merge(paths: Sequence[Any], out: str | Path, gap: float = MERGE_GAP,
          numbered: bool = True) -> dict[str, Any]:
    """Stack several canvases vertically under "01  Title" headers, ids re-namespaced."""
    merged: list[dict[str, Any]] = []
    cursor = 0.0
    for n, item in enumerate(paths, start=1):
        source, heading = (item if isinstance(item, tuple) else (item, None))
        elements, found = _load(source)
        heading = heading or found
        renamespace(elements, f"d{n}_")
        x0, y0, _, y1 = _bounds(elements)
        dx, dy = -x0, cursor + HEADER_DROP - y0
        for e in elements:
            e["x"] += dx
            e["y"] += dy
        if numbered:
            merged.append(_text(f"hdr{n}_num", x=0, y=cursor, body=f"{n:02d}",
                                size=HEADER_NUM_SIZE, color=RED))
        merged.append(_text(f"hdr{n}_txt", x=130 if numbered else 0, y=cursor + 8,
                            body=heading, size=HEADER_TITLE_SIZE, color=INK))
        merged += elements
        cursor += HEADER_DROP + (y1 - y0) + gap

    return write_json(_document(merged), out)


class AppendViolation(RuntimeError):
    """Raised when a write would do anything other than add elements at the end."""


def _free_prefix(existing: set[str]) -> str:
    for n in range(1, 1000):
        tag = f"ap{n}_"
        if not any(i.startswith(tag) for i in existing):
            return tag
    raise AppendViolation("no free id namespace on this canvas")


def append(canvas_path: str | Path, diagram_or_path: Any,
           gap: float = MERGE_GAP) -> dict[str, Any]:
    """Add one diagram BELOW everything on an existing canvas, append-only.

    Append, never redraw: the existing elements keep their ids, coordinates and
    nonces.  The check below is the point of the function — it refuses to write
    unless every pre-existing element is byte-identical and the old id list is
    still a prefix of the new one.
    """
    canvas = Path(canvas_path)
    document = json.loads(canvas.read_text(encoding="utf-8"))
    old = document["elements"]
    old_blobs = [json.dumps(e, sort_keys=True, ensure_ascii=False) for e in old]
    old_ids = [str(e["id"]) for e in old]

    elements, _ = _load(diagram_or_path)
    renamespace(elements, _free_prefix(set(old_ids)))
    if old:
        cx0, _, _, cy1 = _bounds(old)
        x0, y0, _, _ = _bounds(elements)
        dx, dy = cx0 - x0, cy1 + gap - y0
        for e in elements:
            e["x"] += dx
            e["y"] += dy

    combined = old + elements
    new_blobs = [json.dumps(e, sort_keys=True, ensure_ascii=False) for e in combined]
    new_ids = [str(e["id"]) for e in combined]
    if new_blobs[:len(old_blobs)] != old_blobs:
        raise AppendViolation("an existing element would change; refusing to write")
    if new_ids[:len(old_ids)] != old_ids:
        raise AppendViolation("the existing id order would change; refusing to write")
    clash = set(old_ids) & {str(e["id"]) for e in elements}
    if clash:
        raise AppendViolation(f"id collision with the existing canvas: {sorted(clash)[:5]}")

    document["elements"] = combined
    return write_json(document, canvas)


# ──────────────────────────────────── CLI ────────────────────────────────────


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("merge", help="stack canvases into one numbered canvas")
    m.add_argument("out")
    m.add_argument("sources", nargs="+")
    m.add_argument("--gap", type=float, default=MERGE_GAP)
    m.add_argument("--no-numbers", action="store_true")

    a = sub.add_parser("append", help="add a canvas below an existing one")
    a.add_argument("canvas")
    a.add_argument("source")
    a.add_argument("--gap", type=float, default=MERGE_GAP)

    args = parser.parse_args(argv)
    if args.cmd == "merge":
        doc = merge(args.sources, args.out, gap=args.gap, numbered=not args.no_numbers)
        print(f"{args.out}: {len(args.sources)} diagrams, {len(doc['elements'])} elements")
    else:
        before = len(json.loads(Path(args.canvas).read_text(encoding="utf-8"))["elements"])
        doc = append(args.canvas, args.source, gap=args.gap)
        print(f"{args.canvas}: {before} kept + {len(doc['elements']) - before} appended "
              f"= {len(doc['elements'])} elements")
    return 0


if __name__ == "__main__":
    sys.exit(main())
