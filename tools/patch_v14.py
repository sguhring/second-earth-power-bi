"""Variant A: the three candidates (top score, safest pick, most Earth-like) highlighted everywhere.
Table rows tinted + names yellow, scatter ring under the three points, third statement in the box, legend note.
Edits SecondEarth9/ in place; --dax <file> only writes a DEFINE test query."""
import copy
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
SL = ROOT / "SecondEarth9.Report/definition/pages/shortlist/visuals"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda h: {"solid": {"color": lit(f"'{h}'")}}
mexpr = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}
mref = lambda m: {"expr": mexpr(m)}
AT = lambda e, k="_k": f"CALCULATE ( {e}, REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = {k} )"
YEL = "#FFD21F"

M = {
    "Candidate Tint": 'IF ( [Scatter Highlight] = 1, "#3D4A2E", "#152436" )',
    "Candidate Name Color": f'IF ( [Scatter Highlight] = 1, "{YEL}", "#F2F5F8" )',
    "Finding Top Title": 'VAR _k = [Top Score Key] RETURN "Top score: " & ' + AT("SELECTEDVALUE ( FactPlanet[PlanetName] )"),
    "Finding Top Text": f"""VAR _k = [Top Score Key]
VAR _sc = {AT("[Suitability Score]")}
VAR _p = {AT("[P Earth-like]")}
VAR _e = {AT("[ESI]")}
VAR _d = {AT("[Distance (ly)]")}
VAR _a = {AT("[Rank Confidence-weighted]")}
VAR _b = {AT("[Rank Cautious]")}
VAR _c = {AT("[Rank Central]")}
VAR _w = MAX ( MAX ( _a, _b ), _c )
VAR _l = SWITCH ( TRUE (), _w = _b, "cautious", _w = _c, "central", "confidence-weighted" )
RETURN
    "Score " & FORMAT ( _sc, "0.000" ) & ": " & FORMAT ( _p, "0%" ) & " likely and similarity " & FORMAT ( _e, "0.000" )
        & ", but " & FORMAT ( _d, "0.0" ) & " light-years away and only rank " & _w & " in the " & _l & " lens.\"""",
    "Alt Finding Top": '[Finding Top Title] & ". " & [Finding Top Text]',
    "Alt Finding Safest": '[Finding Safest Title] & ". " & [Finding Safest Text]',
    "Alt Finding Similar": '[Finding Similar Title] & ". " & [Finding Similar Text]',
}

if "--dax" in sys.argv:
    q = "DEFINE\n" + "".join(f"MEASURE FactPlanet[{n}] = {e}\n" for n, e in M.items())
    q += ('EVALUATE ROW("t",[Alt Finding Top],"s",[Alt Finding Safest],"m",[Alt Finding Similar])\n----\n'
          "DEFINE\n" + "".join(f"MEASURE FactPlanet[{n}] = {e}\n" for n, e in M.items()))
    q += ('EVALUATE FILTER ( ADDCOLUMNS ( VALUES ( FactPlanet[PlanetName] ), "tint", [Candidate Tint], '
          '"c", [Candidate Name Color], "r", [Shortlist Rank] ), NOT ISBLANK ( [r] ) && [tint] <> "#152436" )\n')
    Path(sys.argv[sys.argv.index("--dax") + 1]).write_text(q, encoding="utf-8")
    sys.exit()

# ---------- model ----------
src = TM.read_text(encoding="utf-8")
old_tint = "\tmeasure 'Rank 1 Tint' = IF ( [Shortlist Rank] = 1, \"#3D4A2E\", \"#152436\" )"
assert src.count(old_tint) == 1
src = src.replace(old_tint, "\tmeasure 'Candidate Tint' = " + M["Candidate Tint"])
for gone in ("Key Finding Safest", "Key Finding Similar"):          # replaced by the Alt Finding measures
    src, k = re.subn(rf"\tmeasure '{gone}' =\n(?:\t\t\t.*\n)+\t\tdisplayFolder: [^\n]*\n(?:\t\tlineageTag: [^\n]*\n)?\n", "", src)
    assert k == 1, gone
anchor = "\tmeasure 'Sure Title Line 1' ="
assert src.count(anchor) == 1
for n, e in M.items():
    if n == "Candidate Tint":
        continue
    assert f"measure '{n}'" not in src, n
    body = "\n".join("\t\t\t" + x for x in e.split("\n"))
    src = src.replace(anchor, f"\tmeasure '{n}' =\n{body}\n\t\tdisplayFolder: 06 Shortlist page\n\n" + anchor)
TM.write_text(src, encoding="utf-8")

# ---------- table: tint the three rows, names in yellow ----------
f = SL / "ranking/visual.json"
raw = f.read_text(encoding="utf-8").replace('"Rank 1 Tint"', '"Candidate Tint"')
t = json.loads(raw)
for v in t["visual"]["objects"]["values"]:
    if v.get("selector", {}).get("metadata") == "FactPlanet.PlanetName":
        v["properties"]["fontColor"] = {"solid": {"color": {"expr": mexpr("Candidate Name Color")}}}
save(f, t)

# ---------- scatter: shorter; label layer draws a yellow ring under the three points ----------
SH = 470
for n in ("bands", "bands_labels"):
    f = SL / n / "visual.json"
    d = load(f)
    d["position"]["height"] = SH
    if n == "bands_labels":
        o = d["visual"]["objects"]
        o["dataPoint"] = [{"properties": {"fill": col(YEL)}}]
        o["bubbles"] = [{"properties": {"bubbleSize": lit("4D")}}]
        o["markers"] = [{"properties": {"borderShow": lit("true"), "borderColor": col(YEL), "borderWidth": lit("2D")}}]
    save(f, d)

# ---------- box: three statements ----------
BX, BY, BW, BH = 1422, 186 + SH + 16, 470, 966 - (186 + SH + 16)          # 1422, 672, 470, 294
f = SL / "info_bg/visual.json"
d = load(f)
d["position"].update(y=BY, height=BH)
save(f, d)
tmpl = load(SL / "finding_1/visual.json")
blocks = [("finding_0", "Finding Top", "Alt Finding Top"), ("finding_1", "Finding Safest", "Alt Finding Safest"),
          ("finding_2", "Finding Similar", "Alt Finding Similar")]
for i, (name, key, alt) in enumerate(blocks):
    d = copy.deepcopy(tmpl)
    d["name"] = name
    d["position"] = {"x": BX + 22, "y": BY + 16 + i * 92, "z": 38100 + i * 100, "height": 84, "width": BW - 44,
                     "tabOrder": 4620 + i}
    c = d["visual"]["visualContainerObjects"]
    c["title"][0]["properties"].update(text=mref(f"{key} Title"), fontSize=lit("14D"), fontColor=col(YEL))
    c["subTitle"][0]["properties"].update(text=mref(f"{key} Text"), fontSize=lit("12D"))
    c["general"] = [{"properties": {"altText": mref(alt)}}]
    (SL / name).mkdir(exist_ok=True)
    save(SL / name / "visual.json", d)
rule = load(SL / "finding_rule/visual.json")
for i, name in enumerate(("finding_rule", "finding_rule2")):
    r = copy.deepcopy(rule)
    r["name"] = name
    r["position"].update(x=BX + 22, y=BY + 16 + (i + 1) * 92 - 7, width=BW - 44, z=38150 + i * 100, tabOrder=-6300 - i)
    (SL / name).mkdir(exist_ok=True)
    save(SL / name / "visual.json", r)

# ---------- legend: say what yellow means ----------
f = SL / "legend/visual.json"
d = load(f)
d["position"]["height"] = 48
p = d["visual"]["visualContainerObjects"]["title"][0]["properties"]
txt = p["text"]["expr"]["Literal"]["Value"]
if "Yellow:" not in txt:
    p["text"] = lit(txt[:-1] + "   Yellow: the three candidates described in the box on the right.'")
save(f, d)
print("ok box", BX, BY, BW, BH)
