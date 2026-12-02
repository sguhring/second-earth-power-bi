"""Headline line 1 as Simon set it ("No single winner."), headline alt text reads both lines, and the scatter's
label layer hides its own title, subtitle, axis text and gridlines (they doubled the interactive scatter's text).
Edits SecondEarth9/ in place."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
SL = ROOT / "SecondEarth9.Report/definition/pages/shortlist/visuals"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda h: {"solid": {"color": lit(f"'{h}'")}}
mref = lambda m: {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}}
PANEL = "#152436"

lines = TM.read_text(encoding="utf-8").split("\n")
out, i, hit = [], 0, 0
while i < len(lines):
    if lines[i] == "\tmeasure 'Shortlist Title Line 1' =":
        out += [lines[i], '\t\t\t"No single winner."']
        i += 1
        while i < len(lines) and lines[i].startswith("\t\t\t"):
            i += 1
        hit += 1
        continue
    out.append(lines[i])
    i += 1
assert hit == 1
src = "\n".join(out)
anchor = "\tmeasure 'Sure Title Line 1' ="
if "measure 'Alt Shortlist Headline'" not in src:
    src = src.replace(anchor, "\tmeasure 'Alt Shortlist Headline' =\n\t\t\t[Shortlist Title Line 1] & \" \" & [Shortlist Title Line 2]\n"
                      "\t\tdisplayFolder: 09 Alt text\n\n" + anchor)
TM.write_text(src, encoding="utf-8")

f = SL / "headline/visual.json"
d = load(f)
d["visual"]["visualContainerObjects"]["general"] = [{"properties": {"altText": mref("Alt Shortlist Headline")}}]
save(f, d)

f = SL / "bands_labels/visual.json"
d = load(f)
c = d["visual"]["visualContainerObjects"]
for k in ("title", "subTitle"):
    c[k][0]["properties"]["fontColor"] = col(PANEL)
o = d["visual"]["objects"]
for ax in ("categoryAxis", "valueAxis"):
    p = o[ax][0]["properties"]
    p["labelColor"], p["titleColor"], p["gridlineShow"] = col(PANEL), col(PANEL), lit("false")
save(f, d)
print("ok")
