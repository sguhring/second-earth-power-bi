"""v8 fix: band chart 540 high, compact 2x2 info card, distance/method in the card subtitle."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / "SecondEarth8"
SL = ROOT / "SecondEarth8.Report/definition/pages/shortlist/visuals"
TM = ROOT / "SecondEarth8.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}

s = TM.read_text(encoding="utf-8")
def swap(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
# chance: just the percentage
i = s.index("\tmeasure 'Info Likely Text' =")
j = s.index("\t\tdisplayFolder", i)
s = s[:i] + "\tmeasure 'Info Likely Text' =\n\t\t\tVAR _k = [Info Key]\n\t\t\tRETURN FORMAT ( CALCULATE ( [P Earth-like], REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = _k ), \"0%\" )\n" + s[j:]
swap('" default band" )', '"*" )')
swap("""\"Caveat: \" & _c & \".\" ),""",
     """\"Caveat: \" & _c & \".\" ) & \"  \" & [Info Distance Text] & \", \" & [Info Method Text] & \".\",""")
swap("""\" likely Earth-like. Click a row to see any other.\"""",
     """\" likely Earth-like: \" & [Info Distance Text] & \", \" & [Info Method Text] & \". Click a row to see any other.\"""")
swap("Radius in Earth radii \" & [Info Radius Text]", "Radius in Earth radii \" & SUBSTITUTE ( [Info Radius Text], \"*\", \" with the default error band\" )")
TM.write_text(s, encoding="utf-8")

b = load(SL / "bands/visual.json")
b["position"]["height"] = 548
b["visual"]["objects"]["categoryAxis"][0]["properties"]["fontSize"] = lit("10D")
save(SL / "bands/visual.json", b)

k = load(SL / "info_card/visual.json")
k["position"].update(y=750, height=216)
pr = k["visual"]["query"]["queryState"]["Data"]["projections"]
keep = {"Info Rank Text": "rank and score", "Info Likely Text": "chance it truly qualifies",
        "Info Radius Text": "radius, Earth = 1 (*default band)", "Info Sunlight Text": "sunlight, Earth = 1 (zone)"}
pr[:] = [p for p in pr if p["nativeQueryRef"] in keep]
for p in pr:
    p["displayName"] = keep[p["nativeQueryRef"]]
k["visual"]["objects"]["value"][0]["properties"]["fontSize"] = lit("14D")
save(SL / "info_card/visual.json", k)
print("ok")
