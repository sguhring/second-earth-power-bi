"""Shortlist: the two key findings move into the info box (title + text each); the bottom finding lines,
the info heading and the four value tiles go. Edits SecondEarth9/ in place."""
import copy
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
SL = ROOT / "SecondEarth9.Report/definition/pages/shortlist/visuals"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda h: {"solid": {"color": lit(f"'{h}'")}}
mref = lambda m: {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}}
AT = lambda e, k: f"CALCULATE ( {e}, REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = {k} )"
WORST = "MAX ( MAX ( [Rank Confidence-weighted], [Rank Cautious] ), [Rank Central] )"
SEGOE = "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
SEMI = "'''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"

name = lambda k: AT("SELECTEDVALUE ( FactPlanet[PlanetName] )", k)
M = {
    "Finding Safest Title": f'VAR _k = [Top Pick Key] RETURN "Safest pick: " & {name("_k")}',
    "Finding Safest Text": f"""VAR _k = [Top Pick Key]
VAR _p = {AT("[P Earth-like]", "_k")}
VAR _w = {AT(WORST, "_k")}
VAR _d = {AT("[Distance (ly)]", "_k")}
VAR _c = {AT("[Caveat Short]", "_k")}
RETURN
    FORMAT ( _p, "0%" ) & " likely to be Earth-like, never below rank " & _w & " in any lens, "
        & FORMAT ( _d, "0.0" ) & " light-years away" & IF ( _c <> "", "; " & LOWER ( _c ) ) & \".\"""",
    "Finding Similar Title": f'VAR _k = [Contrast Pick Key] RETURN "Most Earth-like: " & {name("_k")}',
    "Finding Similar Text": f"""VAR _ck = [Contrast Pick Key]
VAR _ce = {AT("[ESI]", "_ck")}
VAR _cp = {AT("[P Earth-like]", "_ck")}
VAR _cd = {AT("[Distance (ly)]", "_ck")}
VAR _cr = {AT("[Rank Lens Text]", "_ck")}
RETURN
    "Similarity " & FORMAT ( _ce, "0.000" ) & ", ranks " & _cr & ", but only " & FORMAT ( _cp, "0%" )
        & " likely and " & FORMAT ( _cd, "0.0" ) & " light-years away.\"""",
}
src = TM.read_text(encoding="utf-8")
anchor = "\tmeasure 'Sure Title Line 1' ="
assert src.count(anchor) == 1
for n, e in M.items():
    assert f"measure '{n}'" not in src, n
    body = "\n".join("\t\t\t" + x for x in e.split("\n"))
    src = src.replace(anchor, f"\tmeasure '{n}' =\n{body}\n\t\tdisplayFolder: 06 Shortlist page\n\n" + anchor)
TM.write_text(src, encoding="utf-8")

base = load(SL / "info_head/visual.json")
for gone in ("tradeoff", "finding2", "info_head", "info_t1", "info_t2", "info_t3", "info_t4"):
    if (SL / gone).exists():
        shutil.rmtree(SL / gone)

bg = load(SL / "info_bg/visual.json")["position"]          # x 1422, y 722, w 470, h 244
for i, (key, alt) in enumerate((("Finding Safest", "Key Finding Safest"), ("Finding Similar", "Key Finding Similar"))):
    d = copy.deepcopy(base)
    d["name"] = f"finding_{i + 1}"
    d["position"] = {"x": bg["x"] + 22, "y": bg["y"] + 18 + i * 114, "z": bg["z"] + 100 + i * 100,
                     "height": 100, "width": bg["width"] - 44, "tabOrder": 4620 + i}
    c = d["visual"]["visualContainerObjects"]
    c["title"] = [{"properties": {"show": lit("true"), "text": mref(f"{key} Title"), "fontSize": lit("16D"),
                                  "fontColor": col("#F2F5F8"), "fontFamily": lit(SEMI), "bold": lit("false"),
                                  "titleWrap": lit("true"), "alignment": lit("'left'")}}]
    c["subTitle"] = [{"properties": {"show": lit("true"), "text": mref(f"{key} Text"), "fontSize": lit("13D"),
                                     "fontColor": col("#A9B8C8"), "fontFamily": lit(SEGOE),
                                     "titleWrap": lit("true"), "alignment": lit("'left'")}}]
    c["general"] = [{"properties": {"altText": mref(alt)}}]
    (SL / d["name"]).mkdir(exist_ok=True)
    save(SL / d["name"] / "visual.json", d)

# thin rule between the two findings
rule = copy.deepcopy(base)
rule["name"] = "finding_rule"
rule["position"] = {"x": bg["x"] + 22, "y": bg["y"] + 124, "z": bg["z"] + 150, "height": 1,
                    "width": bg["width"] - 44, "tabOrder": -6300}
rc = rule["visual"]["visualContainerObjects"]
rc["title"] = [{"properties": {"show": lit("false")}}]
rc.pop("subTitle", None)
rc["general"] = [{"properties": {"altText": lit("''")}}]
rule["visual"].setdefault("objects", {})["fill"] = [{"properties": {"show": lit("true"), "fillColor": col("#2C3F55"),
                                                                    "transparency": lit("0D")}}]
(SL / "finding_rule").mkdir(exist_ok=True)
save(SL / "finding_rule/visual.json", rule)
print("ok", bg)
