"""Key findings as two shapes (shape titles ignore UNICHAR(10)); scatter labels 9 pt. Edits SecondEarth9/ in place."""
import copy
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
SL = ROOT / "SecondEarth9.Report/definition/pages/shortlist/visuals"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
mref = lambda m: {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}}

src = TM.read_text(encoding="utf-8")
m = re.search(r"\tmeasure 'Key Findings' =\n(.*?)\n\t\tdisplayFolder: 06 Shortlist page\n\n", src, re.S)
assert m, "Key Findings not found"
body = m.group(1)
head, ret = body.split("\t\t\tRETURN\n")
r1, r2 = ret.split("\t\t\t        & UNICHAR ( 10 )\n")
r2 = r2.replace("\t\t\t        & \"• Most Earth-like", "\t\t\t    \"• Most Earth-like")
new = (f"\tmeasure 'Key Finding Safest' =\n{head}\t\t\tRETURN\n{r1.rstrip()}\n\t\tdisplayFolder: 06 Shortlist page\n\n"
       f"\tmeasure 'Key Finding Similar' =\n{head}\t\t\tRETURN\n{r2.rstrip()}\n\t\tdisplayFolder: 06 Shortlist page\n\n")
src = src.replace(m.group(0), new)
TM.write_text(src, encoding="utf-8")

f = SL / "tradeoff/visual.json"
t = load(f)
t["position"]["height"] = 24
vc = t["visual"]["visualContainerObjects"]
vc["title"][0]["properties"]["text"] = mref("Key Finding Safest")
vc["general"] = [{"properties": {"altText": mref("Key Finding Safest")}}]
save(f, t)
t2 = copy.deepcopy(t)
t2["name"] = "finding2"
t2["position"].update(y=t["position"]["y"] + 28, z=t["position"]["z"] + 50, tabOrder=t["position"]["tabOrder"] + 1)
v2 = t2["visual"]["visualContainerObjects"]
v2["title"][0]["properties"]["text"] = mref("Key Finding Similar")
v2["general"] = [{"properties": {"altText": mref("Key Finding Similar")}}]
if (SL / "finding2").exists():
    shutil.rmtree(SL / "finding2")
(SL / "finding2").mkdir()
save(SL / "finding2/visual.json", t2)

f = SL / "bands_labels/visual.json"
b = load(f)
b["visual"]["objects"]["categoryLabels"][0]["properties"]["fontSize"] = lit("9D")
save(f, b)
print("ok")
