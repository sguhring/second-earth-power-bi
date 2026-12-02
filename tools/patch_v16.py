"""Tab order fixes (Census headline line 2 after line 1; Shortlist: rail button, table, scatter, findings top-down;
label layer of the scatter out of the tab order) and a measure-driven missing-data line on the Shortlist page.
Power BI tabs from the highest tabOrder to the lowest; a negative tabOrder leaves a visual out.
Edits SecondEarth9/ in place."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
PG = ROOT / "SecondEarth9.Report/definition/pages"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
mref = lambda m: {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}}

# ---------- model: short missing-data line for page 2 ----------
GAP = """VAR _pool =
    CALCULATETABLE (
        FactPlanet,
        REMOVEFILTERS ( FactPlanet ),
        FactPlanet[HZStatus] = "In zone",
        FactPlanet[SizeClass] = "Rocky",
        FactPlanet[IsControversial] = FALSE ()
    )
VAR _n = COUNTROWS ( _pool )
VAR _r = COUNTROWS ( FILTER ( _pool, [Radius Error Missing] ) ) + 0
VAR _s = COUNTROWS ( FILTER ( _pool, [Insolation Error Missing] ) ) + 0
RETURN
    "Missing data: " & _r & " of " & _n & " radii and " & _s & " of " & _n & " insolation values have no error bar; they get the "
        & FORMAT ( [Default Error Percentile] * 100, "0" ) & "th-percentile error of measured rocky planets (±"
        & FORMAT ( [Default Rel Error Radius], "0.0%" ) & " radius, ±" & FORMAT ( [Default Rel Error Insolation], "0.0%" )
        & " insolation), never zero. Mass is not scored. More on page 3.\""""
src = TM.read_text(encoding="utf-8")
anchor = "\tmeasure 'Shortlist Missing Data Text' ="
assert src.count(anchor) == 1
if "measure 'Shortlist Gap Line'" not in src:
    body = "\n".join("\t\t\t" + x for x in GAP.split("\n"))
    src = src.replace(anchor, f"\tmeasure 'Shortlist Gap Line' =\n{body}\n\t\tdisplayFolder: 06 Shortlist narrative\n\n" + anchor)
TM.write_text(src, encoding="utf-8")

# ---------- tab order ----------
TAB = {
    "census": {"8636f262dbda811ba884": 14500},                     # headline line 2 right after line 1
    "shortlist": {"open_card": 4830, "bands": 4690, "finding_0": 4682, "finding_1": 4681, "finding_2": 4680,
                  "bands_labels": -4601, "gap_note": 4450},
}
# ---------- new visual: gap line under the legend ----------
SL = PG / "shortlist/visuals"
d = copy.deepcopy(load(SL / "legend/visual.json"))
d["name"] = "gap_note"
d["position"] = {"x": 292, "y": 1026, "z": 36100, "height": 30, "width": 1580, "tabOrder": 4450}
t = d["visual"]["visualContainerObjects"]["title"][0]["properties"]
t["text"] = mref("Shortlist Gap Line")
t["fontSize"] = lit("12D")
t["fontColor"] = {"solid": {"color": lit("'#F2F5F8'")}}
t["titleWrap"] = lit("false")
d["visual"]["visualContainerObjects"]["general"] = [{"properties": {"altText": mref("Shortlist Gap Line")}}]
(SL / "gap_note").mkdir(exist_ok=True)
save(SL / "gap_note/visual.json", d)

for page, m in TAB.items():
    for name, order in m.items():
        f = PG / page / "visuals" / name / "visual.json"
        v = load(f)
        v["position"]["tabOrder"] = order
        save(f, v)
print("ok")
