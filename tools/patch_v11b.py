"""Info card taller: scatter 520 high, card panel 722-966, heading 104 high, tiles below."""
import json
from pathlib import Path
SL = Path(__file__).resolve().parents[1] / "SecondEarth9/SecondEarth9.Report/definition/pages/shortlist/visuals"
pos = {"bands": (186, 520), "info_bg": (722, 244), "info_head": (736, 104),
       "info_t1": (848, 52), "info_t2": (848, 52), "info_t3": (904, 52), "info_t4": (904, 52)}
for n, (y, h) in pos.items():
    p = SL / n / "visual.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["position"]["y"], d["position"]["height"] = y, h
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
print("ok")
