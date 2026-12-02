import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth7"
CENSUS = ROOT / "SecondEarth7.Report/definition/pages/census"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}

t = ROOT / "SecondEarth7.SemanticModel/definition/tables/Funnel Bridge.tmdl"
raw = t.read_bytes().decode("utf-8")
new = raw
for a, b in [
    ('"S", FactPlanet[SizeClass]\r\n', '"S", FactPlanet[SizeClass],\r\n\t\t\t\t                "D", FactPlanet[IsControversial]\r\n'),
    ("GENERATESERIES ( 1, 4 )", "GENERATESERIES ( 1, 5 )"),
    ('( [N] = 3 || [S] = "Rocky" )', '( [N] = 3 || ( [S] = "Rocky" && ( [N] = 4 || [D] = FALSE () ) ) )'),
]:
    if "\r\n" not in raw:
        a, b = a.replace("\r\n", "\n"), b.replace("\r\n", "\n")
    assert new.count(a) == 1, a
    new = new.replace(a, b)
t.write_bytes(new.encode("utf-8"))

f = CENSUS / "visuals/funnel/visual.json"
d = load(f)
d["visual"]["visualContainerObjects"]["general"][0]["properties"]["keepLayerOrder"] = lit("true")
d["visual"]["visualContainerObjects"]["subTitle"][0]["properties"]["text"] = lit(
    "'Click a step to filter the page (last step drops disputed planets)'")
save(f, d)

f = CENSUS / "visuals/8636f262dbda811ba884/visual.json"
d = load(f)
d["position"]["height"] = 59
d["position"]["x"] += 8
save(f, d)

col = lambda p: {"Column": {"Expression": {"SourceRef": {"Entity": "Funnel Step"}}, "Property": p}}
off = [{"properties": {"show": lit("false")}}]
funnel = load(CENSUS / "visuals/funnel/visual.json")
flt = json.loads(json.dumps(funnel["filterConfig"]["filters"][0]))
flt["name"] = "earthlikestep"
cmp_ = flt["filter"]["Where"][0]["Condition"]["Comparison"]
cmp_["ComparisonKind"] = 0
cmp_["Right"] = {"Literal": {"Value": "5L"}}
hit = {
    "$schema": funnel["$schema"],
    "name": "answer_click",
    "position": {"x": 1002, "y": 980, "z": 23000, "height": 66, "width": 450, "tabOrder": 6500},
    "visual": {
        "visualType": "hundredPercentStackedBarChart",
        "query": {"queryState": {
            "Category": {"projections": [{"field": col("Step"), "queryRef": "Funnel Step.Step", "nativeQueryRef": "Step", "active": True}]},
            "Y": funnel["visual"]["query"]["queryState"]["Y"]}},
        "objects": {
            "categoryAxis": [{"properties": {"show": lit("false"), "showAxisTitle": lit("false"), "innerPadding": lit("0L")}}],
            "valueAxis": [{"properties": {"show": lit("false"), "showAxisTitle": lit("false"), "gridlineShow": lit("false")}}],
            "legend": off, "labels": off,
            "dataPoint": [{"properties": {"defaultColor": {"solid": {"color": lit("'#FFD21F'")}},
                                          "transparency": lit("100D"), "fillTransparency": lit("100D")}}]},
        "visualContainerObjects": {
            "title": off, "subTitle": off, "background": off, "border": off, "dropShadow": off, "visualHeader": off,
            "padding": [{"properties": {k: lit("0D") for k in ("top", "bottom", "left", "right")}}],
            "general": [{"properties": {"keepLayerOrder": lit("true"),
                                        "altText": lit("'Earth-like step of the funnel. Select it to show only the Earth-like planets on this page.'")}}]},
        "drillFilterOtherVisuals": True},
    "filterConfig": {"filters": [flt]},
}
p = CENSUS / "visuals/answer_click"
p.mkdir(exist_ok=True)
save(p / "visual.json", hit)

f = CENSUS / "page.json"
d = load(f)
vi = [(s, x, "DataFilter") for s in ("funnel", "answer_click") for x in ("timeline", "methods", "worlds", "kpis")]
vi += [("funnel", "answer_click", "NoFilter"), ("answer_click", "funnel", "NoFilter")]
d["visualInteractions"] = [dict(source=a, target=b, type=c) for a, b, c in vi]
save(f, d)
