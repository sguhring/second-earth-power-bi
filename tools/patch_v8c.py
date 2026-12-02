"""v8: replace the multi-tile card with shapes (panel, heading, 2x2 value tiles)."""
import copy
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth8"
PAGES = ROOT / "SecondEarth8.Report/definition/pages"
SL = PAGES / "shortlist/visuals"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
mref = lambda m: {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}}
SEGOE = "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
SEMI = "'''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"
col = lambda h: {"solid": {"color": lit(f"'{h}'")}}

if (SL / "info_card").exists():
    shutil.rmtree(SL / "info_card")
base = load(PAGES / "census/visuals/take_1/visual.json")
bands = load(SL / "bands/visual.json")["visual"]["visualContainerObjects"]


def shape(name, x, y, w, h, z, tab, title=None, sub=None, alt=None, panel=False):
    d = copy.deepcopy(base)
    d["name"] = name
    d["position"] = {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab}
    c = d["visual"]["visualContainerObjects"]
    if panel:
        c["background"] = copy.deepcopy(bands["background"])
        c["border"] = copy.deepcopy(bands["border"])
        c["title"] = [{"properties": {"show": lit("false")}}]
    else:
        tp = c["title"][0]["properties"]
        tp["text"], tp["fontSize"], tp["fontColor"], tp["fontFamily"] = title
        tp["bold"] = lit("false")
        if sub:
            text, size, color, fam = sub
            c["subTitle"] = [{"properties": {"show": lit("true"), "text": text, "fontSize": size, "fontColor": color,
                                             "fontFamily": fam, "titleWrap": lit("true"), "alignment": lit("'left'")}}]
    c["general"] = [{"properties": {"altText": alt if alt else lit("''")}}]
    (SL / name).mkdir(exist_ok=True)
    (SL / name / "visual.json").write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")


shape("info_bg", 1422, 750, 470, 216, 38000, -5001, panel=True)
shape("info_head", 1444, 764, 430, 66, 38100, 4620,
      title=(mref("Info Heading"), lit("15D"), col("#F2F5F8"), lit(SEMI)),
      sub=(mref("Info Subtitle"), lit("11D"), col("#A9B8C8"), lit(SEGOE)), alt=mref("Alt Info Card"))
tiles = [("Info Rank Text", "rank and score"), ("Info Likely Text", "chance it truly qualifies"),
         ("Info Radius Text", "radius, Earth = 1 (* default band)"), ("Info Sunlight Text", "sunlight, Earth = 1 (zone)")]
for i, (m, label) in enumerate(tiles):
    shape(f"info_t{i+1}", 1444 + (i % 2) * 220, 842 + (i // 2) * 60, 210, 52, 38200 + i * 100, -5002 - i,
          title=(lit(f"'{label}'"), lit("10D"), col("#A9B8C8"), lit(SEGOE)),
          sub=(mref(m), lit("14D"), col("#F2F5F8"), lit(SEMI)))
print("ok")
