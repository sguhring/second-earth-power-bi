import json
from pathlib import Path
C = Path(__file__).resolve().parents[1] / "SecondEarth7/SecondEarth7.Report/definition/pages/census/visuals"
load = lambda n: json.loads((C / n / "visual.json").read_text(encoding="utf-8"))
def save(n, d):
    (C / n).mkdir(exist_ok=True)
    (C / n / "visual.json").write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
f, b = load("funnel"), load("take_bg")
fo, bo = f["visual"]["visualContainerObjects"], b["visual"]["visualContainerObjects"]
if fo["background"][0]["properties"]["show"] == lit("true"):
    bo["background"], bo["border"] = fo["background"], fo["border"]
    b["name"] = "funnel_bg"
    b["position"] = {"x": 992, "y": 672, "z": 12500, "height": 384, "width": 470, "tabOrder": -4002}
    save("funnel_bg", b)
    off = [{"properties": {"show": lit("false")}}]
    fo["background"], fo["border"] = off, off
    f["position"].update(x=992, y=672, height=306, width=470)
    fo["padding"][0]["properties"]["bottom"] = lit("6D")
    save("funnel", f)
