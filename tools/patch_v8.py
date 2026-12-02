"""v8: Shortlist info card, shorter band chart, bright tick, renamed button. Edits SecondEarth8/ in place."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth8"
PAGES = ROOT / "SecondEarth8.Report/definition/pages"
SL = PAGES / "shortlist/visuals"
TM = ROOT / "SecondEarth8.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
mref = lambda m: {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}}

# ---------- measures ----------
AT = lambda k: f"CALCULATE ( {k}, REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = _k )"
M = {
    "Top Pick Key": """VAR _pool =
    CALCULATETABLE (
        VALUES ( FactPlanet[PlanetKey] ),
        REMOVEFILTERS ( FactPlanet ),
        FactPlanet[HZStatus] = "In zone",
        FactPlanet[SizeClass] = "Rocky",
        FactPlanet[IsControversial] = FALSE ()
    )
VAR _t =
    ADDCOLUMNS (
        _pool,
        "@p", VAR _k = FactPlanet[PlanetKey] RETURN CALCULATE ( [P Earth-like], REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = _k ),
        "@d", VAR _k = FactPlanet[PlanetKey] RETURN CALCULATE ( [Distance (ly)], REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = _k )
    )
VAR _best = TOPN ( 1, FILTER ( _t, [@p] >= [Certainty Cut-off] ), [@d], ASC )
RETURN MAXX ( _best, FactPlanet[PlanetKey] )""",
    "Info Is Selected": "HASONEVALUE ( FactPlanet[PlanetKey] ) && [Is Earth-like]",
    "Info Key": "IF ( [Info Is Selected], SELECTEDVALUE ( FactPlanet[PlanetKey] ), [Top Pick Key] )",
    "Info Heading": "VAR _k = [Info Key]\nVAR _n = " + AT("SELECTEDVALUE ( FactPlanet[PlanetName] )")
    + "\nRETURN IF ( [Info Is Selected], \"Selected: \", \"Nearest near-certain pick: \" ) & _n",
    "Info Subtitle": "VAR _k = [Info Key]\nVAR _c = " + AT("[Caveat Short]")
    + "\nRETURN\n    IF (\n        [Info Is Selected],\n        IF ( _c = \"\" || ISBLANK ( _c ), \"No caveat in the archive.\", \"Caveat: \" & _c & \".\" ),\n"
    "        \"The closest planet that is at least \" & FORMAT ( [Certainty Cut-off], \"0%\" ) & \" likely Earth-like. Click a row to see any other.\"\n    )",
    "Info Rank Text": "VAR _k = [Info Key]\nRETURN\n    \"#\" & " + AT("[Shortlist Rank]") + " & \" of \" & [Earth-like Planets All]\n        & \"  ·  score \" & FORMAT ( "
    + AT("[Suitability Score]") + ", \"0.000\" )",
    "Info Likely Text": "VAR _k = [Info Key]\nRETURN\n    FORMAT ( " + AT("[P Earth-like]") + ", \"0%\" )\n        & \"  (size \" & FORMAT ( "
    + AT("[P Rocky Size]") + ", \"0%\" ) & \", zone \" & FORMAT ( " + AT("[P In Habitable Zone]") + ", \"0%\" ) & \")\"",
    "Info Radius Text": "VAR _k = [Info Key]\nRETURN\n    FORMAT ( " + AT("[Planet Radius]") + ", \"0.00\" ) & \"  (\" & FORMAT ( "
    + AT("[Radius Low]") + ", \"0.00\" ) & \"–\" & FORMAT ( " + AT("[Radius High]") + ", \"0.00\" ) & \")\"\n        & IF ( "
    + AT("[Radius Error Missing]") + ", \" default band\" )",
    "Info Sunlight Text": "VAR _k = [Info Key]\nRETURN\n    FORMAT ( " + AT("[Planet Insolation]") + ", \"0.00\" ) & \"  (zone \" & FORMAT ( "
    + AT("[HZ Outer Flux]") + ", \"0.00\" ) & \"–\" & FORMAT ( " + AT("[HZ Inner Flux]") + ", \"0.00\" ) & \")\"",
    "Info Distance Text": "VAR _k = [Info Key]\nRETURN FORMAT ( " + AT("[Distance (ly)]") + ", \"0.0\" ) & \" light-years\"",
    "Info Method Text": "VAR _k = [Info Key]\nRETURN " + AT("[Found By]"),
    "Alt Info Card": "[Info Heading] & \". Rank \" & [Info Rank Text] & \". Chance it truly qualifies \" & [Info Likely Text]\n    & \". Radius in Earth radii \" & [Info Radius Text] & \". Sunlight, Earth = 1, \" & [Info Sunlight Text]\n    & \". \" & [Info Distance Text] & \", found by \" & [Info Method Text] & \". \" & [Info Subtitle]",
}
src = TM.read_text(encoding="utf-8")
assert "measure 'Info Key'" not in src
anchor = "\tmeasure 'Sure Title Line 1' ="
assert src.count(anchor) == 1
block = ""
for name, expr in M.items():
    body = "\n".join("\t\t\t" + ln for ln in expr.split("\n"))
    block += f"\tmeasure '{name}' =\n{body}\n\t\tdisplayFolder: 06 Shortlist page\n\n"
src = src.replace(anchor, block + anchor)
src = src.replace("A dark tick marks the catalogue value", "A light tick marks the catalogue value")
TM.write_text(src, encoding="utf-8")

# ---------- band chart ----------
f = SL / "bands/visual.json"
b = load(f)
b["position"]["height"] = 476
b["visual"]["objects"]["categoryAxis"][0]["properties"]["innerPadding"] = lit("40D")
for dp in b["visual"]["objects"]["dataPoint"]:
    if dp["selector"]["metadata"] == "FactPlanet.Band Tick":
        dp["properties"]["fill"]["solid"]["color"] = lit("'#F2F5F8'")
save(f, b)

# ---------- info card ----------
k = load(PAGES / "census/visuals/kpis/visual.json")
fields = [("Info Rank Text", "rank and score"), ("Info Likely Text", "chance it truly qualifies"),
          ("Info Radius Text", "radius, Earth = 1 (1σ band)"), ("Info Sunlight Text", "sunlight, Earth = 1"),
          ("Info Distance Text", "distance"), ("Info Method Text", "found by")]
k["name"] = "info_card"
k["position"] = {"x": 1422, "y": 678, "z": 38000, "height": 288, "width": 470, "tabOrder": 4620}
k["visual"]["query"]["queryState"]["Data"]["projections"] = [
    {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}},
     "queryRef": f"FactPlanet.{m}", "nativeQueryRef": m, "displayName": lab} for m, lab in fields]
o = k["visual"]["objects"]
vp = o["value"][0]["properties"]
vp["fontFamily"] = lit("'''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'")
vp["fontSize"] = lit("13D")
lp = o["label"][0]["properties"]
lp["position"] = lit("'aboveValue'")
lp["fontSize"] = lit("10D")
o["layout"][0]["properties"]["columnCount"] = lit("2L")
o["layout"][0]["properties"]["cellPadding"] = lit("6L")
b2 = b["visual"]["visualContainerObjects"]
c = k["visual"]["visualContainerObjects"]
c["background"] = copy.deepcopy(b2["background"])
c["border"] = copy.deepcopy(b2["border"])
c["padding"] = copy.deepcopy(b2["padding"])
c["visualHeader"] = copy.deepcopy(b2["visualHeader"])
t = copy.deepcopy(b2["title"])
t[0]["properties"]["text"] = mref("Info Heading")
s = copy.deepcopy(b2["subTitle"])
s[0]["properties"]["text"] = mref("Info Subtitle")
c["title"], c["subTitle"] = t, s
c["general"] = [{"properties": {"altText": mref("Alt Info Card")}}]
(SL / "info_card").mkdir(exist_ok=True)
save(SL / "info_card/visual.json", k)

# ---------- button ----------
f = SL / "open_card/visual.json"
raw = f.read_text(encoding="utf-8")
assert raw.count("'Open planet card →'") == 1 and raw.count("'Select a planet first'") == 1
raw = raw.replace("'Open planet card →'", "'Open full planet card →'").replace(
    "'Select a planet first'", "'Select a row for the full planet card'")
f.write_text(raw, encoding="utf-8")
print("ok")
