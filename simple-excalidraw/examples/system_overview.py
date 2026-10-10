"""Rebuild the reference system-overview diagram with sx.py.

This is the worked example for the house style: a titled canvas, one grouping
container, a row of sources inside it, a four-box spine down the middle, a
side store the spine writes to and reads back, two consumers fanning out at the
bottom, and two labelled arrows.

The coordinates are the reference canvas's own
(``docs/pitch/diagrams/01-system-overview.excalidraw``), so the output can be
diffed against it element for element.

Run:  python examples/system_overview.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from sx import BLUE, GREEN, GREY_FILL, ORANGE, RED, Diagram  # noqa: E402

OUT = Path(__file__).resolve().parent / "system_overview.excalidraw"

SOURCES = [
    ("PBM", "pharmacy payer"),
    ("MEDICAL\nPAYER", None),
    ("340B TPA", "Verity /\nCraneware"),
    ("BANK", None),
    ("BEACON", "manufacturer"),
]

d = Diagram("Where the data comes from", x=180, y=60)

# The grouping box carries no label of its own: the title above it already names
# the group, which is how the reference canvas does it.
d.container("sources", x=180, y=140, w=1460, h=340, color=BLUE)
for i, (name, sub) in enumerate(SOURCES):
    d.box(f"src{i}", name, sub=sub, x=200 + i * 290, y=250, w=260, h=180,
          color=BLUE, fill=GREY_FILL, size=26)

# The spine. Already placed, so flow() only draws the four arrows down it.
d.box("conn", "CONNECTORS", x=610, y=620, w=600, h=180)
d.box("ingest", "INGEST &\nCROSSWALK", x=610, y=920, w=600, h=180)
d.box("engine", "RECONCILIATION\nENGINE", x=610, y=1220, w=600, h=180,
      color=RED, emphasis=True)
d.box("api", "READ API", x=610, y=1520, w=600, h=180)
d.flow(["sources", "conn", "ingest", "engine", "api"])

# The store beside the spine, written by ingest and read back by the engine.
d.box("db", "DATABASE", x=1420, y=1070, w=340, h=180, color=ORANGE, fill=GREY_FILL)
d.arrow("ingest", "db", label="records in", color=ORANGE, dst_shift=-30)
d.arrow("db", "engine", label="verdicts out", color=ORANGE, src_shift=30, double=True)

# The two consumers, fanned out of the API's bottom edge.
d.box("dash", "DASHBOARD", x=300, y=1840, w=400, h=180, color=GREEN)
d.box("agent", "AI AGENT\nLAYER", x=1120, y=1840, w=400, h=180, color=GREEN)
d.arrow("api", "dash", src_shift=-150)
d.arrow("api", "agent", src_shift=150)

doc = d.save(OUT)
print(f"{OUT}  —  {len(doc['elements'])} elements")
