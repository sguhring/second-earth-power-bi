"""Board recommendation, honest limit and census search-bias line (02.12.2026).

1. Shortlist box reads as a recommended order: "Look first: <safest>", "Then <top score>", "Then <most Earth-like>".
   The safest box moves to the top. Top Score Key now uses the confidence-weighted lens, so the box and the
   yellow highlights show the same three planets whatever lens is picked (before, lenses 2 and 3 named TOI-700 d twice).
2. Shortlist subtitle adds: an observing priority, not proof of habitability.
3. Census takeaway gets a third line: the catalogue reflects how we search (transit share, small stars).
Edits SecondEarth9/ in place."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
PG = ROOT / "SecondEarth9.Report/definition/pages"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
mref = lambda m: {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}}

NAME = "CALCULATE ( SELECTEDVALUE ( FactPlanet[PlanetName] ), REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = _k )"
src = TM.read_text(encoding="utf-8")


def swap(old, new):
    global src
    if new in src:
        return
    assert src.count(old) == 1, (src.count(old), old[:80])
    src = src.replace(old, new)


# ---------- 1. recommended order ----------
swap("\tmeasure 'Top Score Key' = MAXX ( FILTER ( ALL ( FactPlanet[PlanetKey] ), [Shortlist Rank] = 1 ), FactPlanet[PlanetKey] )",
     "\tmeasure 'Top Score Key' = MAXX ( FILTER ( ALL ( FactPlanet[PlanetKey] ), [Rank Confidence-weighted] = 1 ), FactPlanet[PlanetKey] )")
swap("VAR _sc = CALCULATE ( [Suitability Score], REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = _k )",
     "VAR _sc = CALCULATE ( [Suitability Score], REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = _k, REMOVEFILTERS ( 'Rank Lens' ), 'Rank Lens'[LensOrder] = 1 )")
swap(f"VAR _k = [Top Pick Key] RETURN \"Safest pick: \" & {NAME}\n",
     f"VAR _k = [Top Pick Key] RETURN \"Look first: \" & {NAME} & \", the safest pick\"\n")
swap(f"VAR _k = [Top Score Key] RETURN \"Top score: \" & {NAME}\n",
     f"VAR _k = [Top Score Key] RETURN \"Then \" & {NAME} & \", the top score\"\n")
swap(f"VAR _k = [Contrast Pick Key] RETURN \"Most Earth-like: \" & {NAME}\n",
     f"VAR _k = [Contrast Pick Key] RETURN \"Then \" & {NAME} & \", the most Earth-like\"\n")

# ---------- 2. honest limit ----------
swap("\" Earth radii), inside the star's conservative habitable zone, not disputed in the archive.\"\n",
     "\" Earth radii), inside the star's conservative habitable zone, not disputed in the archive. "
     "This is an observing priority, not proof of habitability: atmosphere, water and life are unknown.\"\n")

# ---------- 3. census search bias ----------
TL3 = """VAR _r = CALCULATE ( [Planets], REMOVEFILTERS ( 'Funnel Step' ), FactPlanet[HZStatus] = "In zone", FactPlanet[SizeClass] = "Rocky", KEEPFILTERS ( NOT ISBLANK ( FactPlanet[RadiusEarth] ) ) ) + 0
VAR _mk = CALCULATE ( [Planets], REMOVEFILTERS ( 'Funnel Step' ), FactPlanet[HZStatus] = "In zone", FactPlanet[SizeClass] = "Rocky", DimStar[SpectralClass] IN { "M", "K" }, KEEPFILTERS ( NOT ISBLANK ( FactPlanet[RadiusEarth] ) ) ) + 0
VAR _all = CALCULATE ( [Planets], REMOVEFILTERS ( 'Funnel Step' ), REMOVEFILTERS ( DimDiscovery ) )
VAR _t = ADDCOLUMNS ( ALL ( DimDiscovery[DiscoveryMethod] ), "@n", CALCULATE ( [Planets], REMOVEFILTERS ( 'Funnel Step' ) ) )
VAR _top = TOPN ( 1, _t, [@n], DESC )
VAR _m = MAXX ( _top, DimDiscovery[DiscoveryMethod] )
VAR _s = DIVIDE ( MAXX ( _top, [@n] ), _all )
RETURN
    IF (
        _r > 0 && _mk > 0,
        "Partly how we search: " & LOWER ( _m ) & " found " & FORMAT ( _s, "0%" ) & " of all "
            & FORMAT ( _all, "#,0" ) & " planets and sees small planets best around small stars."
    )"""
anchor = "\tmeasure 'Source Text' ="
if "measure 'Takeaway Line 3'" not in src:
    assert src.count(anchor) == 1
    body = "\n".join("\t\t\t" + x for x in TL3.split("\n"))
    src = src.replace(anchor, f"\tmeasure 'Takeaway Line 3' =\n{body}\n\t\tdisplayFolder: 02 Census page\n\n" + anchor)
TM.write_text(src, encoding="utf-8")

# ---------- report: shortlist ----------
SL = PG / "shortlist/visuals"
for name, y, order in (("finding_1", 688, 5000), ("finding_0", 780, 4000)):   # safest on top, then top score
    f = SL / name / "visual.json"
    v = load(f)
    v["position"]["y"], v["position"]["tabOrder"] = y, order
    save(f, v)
f = SL / "subhead/visual.json"
v = load(f)
v["position"]["width"] = 1590
save(f, v)

# ---------- report: census takeaway ----------
CV = PG / "census/visuals"
for name, y, h, m in (("take_1", 728, 70, "Takeaway Line 1"), ("take_2", 802, 70, "Takeaway Line 2")):
    f = CV / name / "visual.json"
    v = load(f)
    v["position"]["y"], v["position"]["height"] = y, h
    v["visual"]["visualContainerObjects"]["general"] = [{"properties": {"altText": mref(m)}}]
    save(f, v)
d = copy.deepcopy(load(CV / "take_2/visual.json"))
d["name"] = "take_3"
d["position"] = {"x": 1502, "y": 876, "z": 20500, "height": 104, "width": 366, "tabOrder": 1500}
d["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"] = mref("Takeaway Line 3")
d["visual"]["visualContainerObjects"]["general"] = [{"properties": {"altText": mref("Takeaway Line 3")}}]
(CV / "take_3").mkdir(exist_ok=True)
save(CV / "take_3/visual.json", d)
print("ok")
