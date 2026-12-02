"""v8: more room for the info heading, tiles moved down."""
import json
from pathlib import Path
SL = Path(__file__).resolve().parents[1] / "SecondEarth8/SecondEarth8.Report/definition/pages/shortlist/visuals"
pos = {"info_head": (764, 80), "info_t1": (850, 52), "info_t2": (850, 52), "info_t3": (906, 52), "info_t4": (906, 52)}
for n, (y, h) in pos.items():
    p = SL / n / "visual.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["position"]["y"], d["position"]["height"] = y, h
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
print("ok")
