#!/usr/bin/env python3
"""Simplicity linter for .excalidraw files.

Enforces the house style for simple architectural diagrams -- few boxes, one
flow, short plain labels, few colors, a hand font, arrows bound to shapes --
and rejects the dense style: code/evidence blocks, legends, sidebars, many
colors, monospace text, 30+ shapes.

    python lint.py <file.excalidraw> [...]   PASS/FAIL + findings, exit 1 on ERROR
    python lint.py --measure <file> [...]    raw metrics, no verdict
    python lint.py --json <file> [...]       machine-readable findings
    python lint.py --strict <file> [...]     WARN counts as ERROR
"""
import argparse
import json
import os
import re
import sys

# Thresholds, calibrated on two real sets. "house" = docs/pitch/diagrams/01..08
# (8 files, must pass); "rejected" = docs/images/{agent-loop, arch-system,
# crosswalk-bridges, domain-two-track, engine-pipeline, human-gate} (must fail).
LIMITS = {
    # ERROR limits; each comment is the measured range of both sets.
    "boxes": 24,            # house 9-22, rejected 18-41 (ranges overlap: catches 4/6)
    "arrows": 24,           # house 0-23 (23 = the ER diagram), rejected 8-17
    "label_words": 6,       # house 1-4 words on a label's first line, rejected 4-14
    "free_text": 18,        # house 1-13 free texts, rejected 23-45
    "free_text_words": 95,  # house 5-89 (an 89-word footnote in 04), rejected 16-29
    "stroke_colors": 6,     # house 3-5, rejected 7-10
    "fill_colors": 5,       # house 1-3, rejected 7-11
    "evidence": 0,          # house 0 code-syntax boxes, rejected 2-5
    # WARN limits.
    "box_words": 40,        # house 4-91 (91 = 08's ER field list), rejected 14-84
    "free_text_words_warn": 60,
    "elements": 110,        # house 29-104, rejected 88-168
    "dashed": 3,            # house 0-23 (23 = 08's ER relations), rejected 1-14
    # Geometry / detector tuning.
    "title_top_pct": 0.15,
    "title_font_size": 24,
    "overlap_shrink": 2.0,
    "note_bar_frac": 0.55,  # a shape this wide is a note strip, prose allowed
}

SHAPES = ("rectangle", "ellipse", "diamond")
HAND_FONTS = (1, 5)  # 1 = Virgil, 5 = Excalifont
FONT_NAMES = {1: "Virgil", 2: "Helvetica", 3: "Cascadia/monospace",
              5: "Excalifont", 6: "Nunito", 7: "Lilita One", 8: "Comic Shanns"}
# Code syntax only. File names and bare symbols are house style (02, 04 and 07
# label boxes with them), so no extension matching here.
ALWAYS_TOKENS = ("()", "=>", "::", "GET /", "POST /", "SELECT ", "CREATE TABLE",
                 "def ")
BLOCK_TOKENS = ("->",)  # fine in a 3-word label, code in a block of text
BULLET = re.compile(r"^\s*[-•]")
PY_STMT = re.compile(r"^\s*(for\b.*\bin\b|if\b|while\b|def\b|class\b).*:\s*$")
SEPARATORS = "·|—–/-→>=*."  # a token of only these is punctuation, not a word


def load(path):
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    return [e for e in doc.get("elements", []) if not e.get("isDeleted")]


def bbox(e):
    x, y = e.get("x", 0.0), e.get("y", 0.0)
    return (x, y, x + e.get("width", 0.0), y + e.get("height", 0.0))


def encloses(outer, inner, tol=1.0):
    """Does `outer` fully contain the smaller `inner`?"""
    a, b = bbox(outer), bbox(inner)
    if a[0] > b[0] + tol or a[1] > b[1] + tol or a[2] < b[2] - tol or a[3] < b[3] - tol:
        return False
    return (a[2] - a[0]) * (a[3] - a[1]) > (b[2] - b[0]) * (b[3] - b[1])


def intersects(e1, e2, pad):
    """Do the two bboxes overlap once each is shrunk by `pad` on every side?"""
    a, b = bbox(e1), bbox(e2)
    return (a[0] + pad < b[2] - pad and b[0] + pad < a[2] - pad
            and a[1] + pad < b[3] - pad and b[1] + pad < a[3] - pad)


def nwords(text):
    """Words, with separator punctuation ("A · B / C") not counted."""
    return sum(1 for w in text.split() if w.strip(SEPARATORS))


def evidence_hits(body):
    """Code-syntax signals in one box's label text."""
    lines = [ln for ln in body.splitlines() if ln.strip()]
    hits = ["{...}"] if ("{" in body and "}" in body) else []
    hits += [t for t in ALWAYS_TOKENS if t in body]
    if len(lines) >= 2 or nwords(body) >= 6:  # blocky enough for -> to mean code
        hits += [t for t in BLOCK_TOKENS if t in body]
    if any(PY_STMT.match(ln) for ln in lines):
        hits.append("code statement")
    if sum(1 for ln in lines if BULLET.match(ln)) >= 3:
        hits.append("3+ bullet lines")
    return hits


def metrics(els):
    """Every number the checks and --measure need, computed once."""
    shapes = [e for e in els if e["type"] in SHAPES]
    arrows = [e for e in els if e["type"] == "arrow"]
    texts = [e for e in els if e["type"] == "text"]
    rects = [e for e in shapes if e["type"] == "rectangle"]

    containers = [r for r in rects
                  if sum(1 for s in shapes if s is not r and encloses(r, s)) >= 2]
    cont_ids = set(id(c) for c in containers)
    plain = [s for s in shapes if id(s) not in cont_ids]

    # A label is text Excalidraw bound to a shape (containerId) OR text that
    # simply sits inside one. These diagrams use both, so geometry decides.
    by_id = dict((s.get("id"), s) for s in shapes)
    labels, free = {}, []   # labels: shape id -> list of text bodies
    for t in texts:
        cid = t.get("containerId")
        owner = by_id.get(cid) if cid else None
        if owner is None and cid:
            continue  # bound to an arrow or line: an arrow label, not free text
        inside = [] if owner else [s for s in shapes if encloses(s, t, tol=4.0)]
        if inside:
            owner = min(inside, key=lambda s: s.get("width", 0) * s.get("height", 0))
        if owner is None:
            free.append(t)
        else:
            labels.setdefault(owner.get("id"), []).append(t.get("text", "") or "")

    canvas_w = (max([bbox(e)[2] for e in els] or [1.0])
                - min([bbox(e)[0] for e in els] or [0.0]))
    label_first, label_total, wide, evidence = [], [], [], []
    for sid, bodies in labels.items():
        body = "\n".join(bodies)
        first = next((ln for ln in body.splitlines() if ln.strip()), sid or "")
        snip = first.strip()[:40]   # for the message; count words on the full line
        hits = evidence_hits(body)
        if hits:
            evidence.append((snip, hits))
        # A full-width bar is a note strip, not a flow box: prose is its job.
        if (by_id.get(sid) or {}).get("width", 0) >= (LIMITS["note_bar_frac"]
                                                      * max(canvas_w, 1.0)):
            wide.append(snip)
        else:
            label_first.append((nwords(first), snip))
            label_total.append(nwords(body))

    fonts = {}
    for t in texts:
        fonts[t.get("fontFamily") or 1] = fonts.get(t.get("fontFamily") or 1, 0) + 1
    bad_fonts = dict((FONT_NAMES.get(f, str(f)), n)
                     for f, n in fonts.items() if f not in HAND_FONTS)

    strokes = set(e.get("strokeColor") for e in shapes + arrows if e.get("strokeColor"))
    fills = set(e.get("backgroundColor") for e in shapes
                if e.get("backgroundColor") not in (None, "transparent"))
    unbound = [a for a in arrows
               if a.get("startBinding") is None or a.get("endBinding") is None]
    dashed = [e for e in els if e.get("strokeStyle") in ("dashed", "dotted")]

    overlaps = [(a.get("id", "?"), b.get("id", "?"))
                for i, a in enumerate(plain) for b in plain[i + 1:]
                if not (encloses(a, b) or encloses(b, a))  # nesting is deliberate
                and intersects(a, b, LIMITS["overlap_shrink"])]

    top = min([bbox(e)[1] for e in els] or [0.0])
    span = max(max([bbox(e)[3] for e in els] or [0.0]) - top, 1.0)
    title = [t for t in free
             if (t.get("fontSize") or 16) >= LIMITS["title_font_size"]
             and bbox(t)[1] <= top + LIMITS["title_top_pct"] * span]

    return {
        "elements": len(els), "shapes": len(shapes), "containers": len(containers),
        "boxes": len(plain), "arrows": len(arrows), "texts": len(texts),
        "unbound_arrows": len(unbound), "fonts": fonts, "note_bars": len(wide),
        "bad_fonts": bad_fonts, "bad_font_count": sum(bad_fonts.values()),
        "max_label_words": max([w for w, _ in label_first] or [0]),
        "worst_label": max(label_first or [(0, "")], key=lambda p: p[0])[1],
        "max_box_words": max(label_total or [0]), "free_text": len(free),
        "max_free_words": max([nwords(t.get("text", "") or "") for t in free] or [0]),
        "evidence": evidence, "stroke_colors": len(strokes), "fill_colors": len(fills),
        "overlaps": overlaps, "dashed": len(dashed), "has_title": bool(title),
        "n_evidence": len(evidence), "n_overlaps": len(overlaps),
    }


def checks(m):
    """-> list of (level, check, message, value, limit); fires when value > limit."""
    L = LIMITS
    fontmsg = "non-hand font: " + ", ".join("%s x%d" % kv
                                            for kv in sorted(m["bad_fonts"].items()))
    collide = "shapes collide: " + ", ".join("%s~%s" % p for p in m["overlaps"][:4])
    rules = [
        ("ERROR", "box-count", "too many boxes for one flow", m["boxes"], L["boxes"]),
        ("ERROR", "arrow-count", "too many arrows", m["arrows"], L["arrows"]),
        ("WARN", "arrow-binding", "arrows not bound at both ends", m["unbound_arrows"], 0),
        ("ERROR", "font", fontmsg, m["bad_font_count"], 0),
        ("ERROR", "label-length", "label first line too long: %r" % m["worst_label"],
         m["max_label_words"], L["label_words"]),
        ("WARN", "box-words", "one box holds a paragraph", m["max_box_words"], L["box_words"]),
        ("ERROR", "free-text", "too much floating text", m["free_text"], L["free_text"]),
        ("ERROR", "free-text-length", "sidebar/legend text", m["max_free_words"],
         L["free_text_words"]),
        ("ERROR", "stroke-colors", "too many stroke colors", m["stroke_colors"],
         L["stroke_colors"]),
        ("ERROR", "fill-colors", "too many background fills", m["fill_colors"],
         L["fill_colors"]),
        ("ERROR", "overlap", collide, m["n_overlaps"], 0),
        ("WARN", "element-count", "canvas is getting dense", m["elements"], L["elements"]),
        ("WARN", "dashed", "dashed/dotted strokes are rare", m["dashed"], L["dashed"]),
    ]
    out = [r for r in rules if r[3] > r[4]]
    for label, hits in m["evidence"]:
        out.append(("ERROR", "evidence-block",
                    "code/evidence block inside diagram: %r [%s]"
                    % (label, ", ".join(hits)), len(hits), L["evidence"]))
    if L["free_text_words"] >= m["max_free_words"] > L["free_text_words_warn"]:
        out.append(("WARN", "free-text-length", "long floating paragraph",
                    m["max_free_words"], L["free_text_words_warn"]))
    if not m["has_title"]:
        out.append(("WARN", "title", "no title text in the top %d%% at >=%dpt"
                    % (L["title_top_pct"] * 100, L["title_font_size"]), 0, 1))
    return out


MEASURE_KEYS = ("elements", "shapes", "containers", "boxes", "arrows", "unbound_arrows",
                "texts", "note_bars", "free_text", "max_label_words", "max_box_words",
                "max_free_words", "stroke_colors", "fill_colors", "n_evidence",
                "n_overlaps", "dashed")


def main(argv=None):
    ap = argparse.ArgumentParser(description="simplicity linter for .excalidraw")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--measure", action="store_true", help="print raw metrics only")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--strict", action="store_true", help="treat WARN as ERROR")
    args = ap.parse_args(argv)

    results, failed = [], False
    for path in args.files:
        try:
            m = metrics(load(path))
        except Exception as exc:  # an unreadable file is itself a failure
            failed = True
            results.append({"file": path, "ok": False, "findings": [
                {"level": "ERROR", "check": "parse", "message": str(exc),
                 "value": 0, "limit": 0}]})
            continue
        found = checks(m)
        bad = bool(found) if args.strict else any(f[0] == "ERROR" for f in found)
        failed = failed or bad
        results.append({
            "file": path, "ok": not bad,
            "metrics": dict((k, m[k]) for k in MEASURE_KEYS),
            "fonts": dict((FONT_NAMES.get(f, str(f)), n) for f, n in m["fonts"].items()),
            "has_title": m["has_title"],
            "evidence_hits": [h for _, hits in m["evidence"] for h in hits],
            "findings": [{"level": lv, "check": c, "message": msg, "value": v,
                          "limit": lim} for lv, c, msg, v, lim in found],
        })

    if args.measure:
        keep = ("file", "metrics", "fonts", "has_title")
        results = [dict((k, r.get(k)) for k in keep) for r in results]
    if args.as_json:
        print(json.dumps(results, indent=2))
    elif args.measure:
        for r in results:
            mm = r.get("metrics") or {}
            print("%-34s %s font=%s title=%s" % (
                os.path.basename(r["file"]),
                " ".join("%s=%s" % (k, mm[k]) for k in MEASURE_KEYS if k in mm),
                r.get("fonts"), r.get("has_title")))
    else:
        for r in results:
            print("%s %s" % ("PASS" if r["ok"] else "FAIL", r["file"]))
            for f in r["findings"]:
                print("  %s %s: %s (%s > %s)" % (f["level"], f["check"],
                                                 f["message"], f["value"], f["limit"]))
    return 0 if args.measure else (1 if failed else 0)


if __name__ == "__main__":
    sys.exit(main())
