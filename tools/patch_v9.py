"""Shortlist: table in formula order (Earth Similarity x Likely = Score) and a similarity-vs-chance scatter
in place of the band chart. Edits SecondEarth9/ in place."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
SL = ROOT / "SecondEarth9.Report/definition/pages/shortlist/visuals"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda h: {"solid": {"color": lit(f"'{h}'")}}
SEGOE = "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
F = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}
C = lambda e, c: {"Column": {"Expression": {"SourceRef": {"Entity": e}}, "Property": c}}

# ---------- measure: alt text for the scatter ----------
src = TM.read_text(encoding="utf-8")
if "measure 'Alt Rank Scatter'" not in src:
    expr = """VAR _pool = FILTER ( ALL ( FactPlanet[PlanetName] ), NOT ISBLANK ( [Shortlist Rank] ) )
VAR _sim = MAXX ( TOPN ( 1, _pool, [ESI], DESC ), FactPlanet[PlanetName] )
VAR _top = MAXX ( TOPN ( 1, _pool, [Suitability Score], DESC ), FactPlanet[PlanetName] )
RETURN
    "Scatter of the " & COUNTROWS ( _pool ) & " Earth-like planets: Earth Similarity upwards, chance that the planet truly qualifies to the right. "
        & "The score multiplies the two, so planets in the top-right rank first. Most Earth-like: " & _sim & ". Highest score: " & _top & ".\""""
    body = "\n".join("\t\t\t" + ln for ln in expr.split("\n"))
    anchor = "\tmeasure 'Sure Title Line 1' ="
    assert src.count(anchor) == 1
    src = src.replace(anchor, f"\tmeasure 'Alt Rank Scatter' =\n{body}\n\t\tdisplayFolder: 06 Shortlist page\n\n" + anchor)
    TM.write_text(src, encoding="utf-8")

# ---------- table ----------
f = SL / "ranking/visual.json"
t = load(f)
pr = t["visual"]["query"]["queryState"]["Values"]["projections"]
by = {p["queryRef"]: p for p in pr}
if "FactPlanet.ESI" not in by:
    by["FactPlanet.ESI"] = {"field": F("ESI"), "queryRef": "FactPlanet.ESI", "nativeQueryRef": "ESI"}
order = ["Shortlist Rank", "PlanetName", "Distance (ly)", "Found By", "ESI", "Likely Text", "Suitability Score",
         "Rank Range Text", "Caveat Short"]
names = {"ESI": "Earth Similarity", "Likely Text": "× Likely Earth-like", "Suitability Score": "= Score"}
pr[:] = [by[f"FactPlanet.{n}"] for n in order]
for n, lab in names.items():
    by[f"FactPlanet.{n}"]["displayName"] = lab
widths = {"Shortlist Rank": 44, "PlanetName": 146, "Distance (ly)": 92, "Found By": 132, "ESI": 112,
          "Likely Text": 136, "Suitability Score": 140, "Rank Range Text": 90, "Caveat Short": 196}
o = t["visual"]["objects"]
o["columnWidth"] = [{"properties": {"value": lit(f"{w}D")}, "selector": {"metadata": f"FactPlanet.{n}"}}
                    for n, w in widths.items()]
vals = o["values"]
if not any(v.get("selector", {}).get("metadata") == "FactPlanet.ESI" for v in vals):
    tint = copy.deepcopy(next(v for v in vals if v.get("selector", {}).get("metadata") == "FactPlanet.Found By"))
    tint["selector"]["metadata"] = "FactPlanet.ESI"
    vals.append(tint)
sub = t["visual"]["visualContainerObjects"].get("subTitle")
if sub and "Literal" in json.dumps(sub[0]["properties"].get("text", {})):
    sub[0]["properties"]["text"] = lit("'Read each row left to right: Earth Similarity × Likely Earth-like = Score (default lens)'")
save(f, t)

# ---------- scatter replaces the band chart ----------
f = SL / "bands/visual.json"
b = load(f)
vc = b["visual"]["visualContainerObjects"]
vc["title"][0]["properties"]["text"] = lit("'Why this order?'")
vc["subTitle"][0]["properties"]["text"] = lit(
    "'Up = more Earth-like, right = surer it truly qualifies. The score multiplies the two, so the top-right ranks first.'")
vc["general"] = [{"properties": {"altText": {"expr": F("Alt Rank Scatter")}}}]
tips = [p for p in b["visual"]["query"]["queryState"]["Tooltips"]["projections"]
        if p["queryRef"] in ("FactPlanet.Shortlist Rank", "FactPlanet.ESI Band Text", "FactPlanet.Flags Text")]
tips.insert(1, {"field": F("Suitability Score"), "queryRef": "FactPlanet.Suitability Score",
                "nativeQueryRef": "Suitability Score", "displayName": "Score"})
dm = C("DimDiscovery", "DiscoveryMethod")
b["visual"]["visualType"] = "scatterChart"
b["visual"]["query"] = {"queryState": {
    "Category": {"projections": [{"field": C("FactPlanet", "PlanetName"), "queryRef": "FactPlanet.PlanetName",
                                  "nativeQueryRef": "PlanetName", "active": True, "displayName": "Planet"}]},
    "Series": {"projections": [{"field": dm, "queryRef": "DimDiscovery.DiscoveryMethod",
                                "nativeQueryRef": "DiscoveryMethod", "displayName": "Found by"}]},
    "X": {"projections": [{"field": F("P Earth-like"), "queryRef": "FactPlanet.P Earth-like",
                           "nativeQueryRef": "P Earth-like", "displayName": "Likely Earth-like"}]},
    "Y": {"projections": [{"field": F("ESI"), "queryRef": "FactPlanet.ESI", "nativeQueryRef": "ESI",
                           "displayName": "Earth Similarity"}]},
    "Tooltips": {"projections": tips}}}
axis = lambda start, end, title: {"properties": {
    "show": lit("true"), "start": lit(start), "end": lit(end), "showAxisTitle": lit("true"), "titleText": lit(title),
    "titleColor": col("#A9B8C8"), "titleFontSize": lit("11D"), "labelColor": col("#A9B8C8"), "fontSize": lit("11D"),
    "fontFamily": lit(SEGOE), "gridlineShow": lit("true"), "gridlineColor": col("#2C3F55"), "gridlineStyle": lit("'dotted'")}}
sel = lambda v: {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": dm, "Right": {"Literal": {"Value": f"'{v}'"}}}}}]}
b["visual"]["objects"] = {
    "categoryAxis": [axis("0.35D", "1.02D", "'Likely Earth-like: chance it truly qualifies'")],
    "valueAxis": [axis("0.55D", "0.95D", "'Earth Similarity (1.0 = Earth)'")],
    "legend": [{"properties": {"show": lit("false")}}],
    "categoryLabels": [{"properties": {"show": lit("true"), "color": col("#F2F5F8"), "fontSize": lit("9D"),
                                       "fontFamily": lit(SEGOE)}}],
    "dataPoint": [{"properties": {"fill": col("#6F8FB0")}, "selector": sel("Transit")},
                  {"properties": {"fill": col("#E5E9D5")}, "selector": sel("Radial Velocity")}],
    "markers": [{"properties": {"markerSize": lit("6D")}}],
    "xAxisReferenceLine": [{"properties": {
        "show": lit("true"), "displayName": lit("'90%'"), "value": lit("0.9D"), "lineColor": col("#A9B8C8"),
        "style": lit("'dashed'"), "width": lit("1D"), "transparency": lit("0D"), "dataLabelShow": lit("true"),
        "dataLabelColor": col("#A9B8C8"), "dataLabelText": lit("'Name'"), "dataLabelHorizontalPosition": lit("'left'"),
        "dataLabelVerticalPosition": lit("'under'")}, "selector": {"id": "1"}}],
}
save(f, b)

# bottom legend line: the band wording no longer fits
f = SL / "legend/visual.json"
raw = f.read_text(encoding="utf-8")
if "so it gets the default band" in raw:
    raw = raw.replace("so it gets the default band", "so its size gets the default error band")
    f.write_text(raw, encoding="utf-8")
print("ok")
