"""Scatter ring alignment (02.12.2026).

The yellow ring on the "Why this order?" scatter is a second scatter (bands_labels) drawn under the real one (bands).
Only the lower one carried the panel border, which moved its plot area by about 1.5 px, so the ring showed as a
crescent at the lower right. Both visuals now carry the same border, so their plot areas coincide; the ring point is
a little larger so it reads as a ring around the point.
Edits SecondEarth9/ in place."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
SL = ROOT / "SecondEarth9.Report/definition/pages/shortlist/visuals"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}

RING = sys.argv[1] if len(sys.argv) > 1 else "12D"

lab = load(SL / "bands_labels/visual.json")
top = load(SL / "bands/visual.json")
top["visual"]["visualContainerObjects"]["border"] = copy.deepcopy(lab["visual"]["visualContainerObjects"]["border"])
save(SL / "bands/visual.json", top)

lab["visual"]["objects"]["bubbles"] = [{"properties": {"bubbleSize": lit(RING)}}]
save(SL / "bands_labels/visual.json", lab)
print("ok, ring bubbleSize", RING)
