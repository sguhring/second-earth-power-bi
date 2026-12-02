"""Shortlist: key findings (safest pick vs most Earth-like) replace the trade-off line, shorter legend line,
headline line 2 as Simon set it, scatter labels only for #1, the safest pick and the most Earth-like
(a label layer with identical axes sits under the interactive scatter). Edits SecondEarth9/ in place."""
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
F = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}
mref = lambda m: {"expr": F(m)}
AT = lambda e, k: f"CALCULATE ( {e}, REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = {k} )"
WORST = "MAX ( MAX ( [Rank Confidence-weighted], [Rank Cautious] ), [Rank Central] )"

# ---------- measures ----------
M = {
    "Shortlist Title Line 2": ('"The most Earth-like are not the surest."', None),
    "Top Score Key": ("MAXX ( FILTER ( ALL ( FactPlanet[PlanetKey] ), [Shortlist Rank] = 1 ), FactPlanet[PlanetKey] )", None),
    "Scatter Highlight": ("VAR _k = SELECTEDVALUE ( FactPlanet[PlanetKey] )\nRETURN\n"
                          "    IF ( NOT ISBLANK ( _k ) && ( _k = [Top Pick Key] || _k = [Contrast Pick Key] || _k = [Top Score Key] ), 1 )", None),
    "Label X": ("IF ( [Scatter Highlight] = 1, [P Earth-like] )", "0%"),
    "Label Y": ("IF ( [Scatter Highlight] = 1, [ESI] )", "0.000"),
    "Key Findings": (f"""VAR _k = [Top Pick Key]
VAR _ck = [Contrast Pick Key]
VAR _n = {AT("SELECTEDVALUE ( FactPlanet[PlanetName] )", "_k")}
VAR _p = {AT("[P Earth-like]", "_k")}
VAR _w = {AT(WORST, "_k")}
VAR _d = {AT("[Distance (ly)]", "_k")}
VAR _c = {AT("[Caveat Short]", "_k")}
VAR _cn = {AT("SELECTEDVALUE ( FactPlanet[PlanetName] )", "_ck")}
VAR _ce = {AT("[ESI]", "_ck")}
VAR _cp = {AT("[P Earth-like]", "_ck")}
VAR _cd = {AT("[Distance (ly)]", "_ck")}
VAR _cr = {AT("[Rank Lens Text]", "_ck")}
RETURN
    "• Safest pick: " & _n & ". " & FORMAT ( _p, "0%" ) & " likely to be Earth-like, never below rank " & _w
        & " in any lens, " & FORMAT ( _d, "0.0" ) & " light-years away"
        & IF ( _c <> "", "; " & LOWER ( _c ) ) & "."
        & UNICHAR ( 10 )
        & "• Most Earth-like: " & _cn & ". Similarity " & FORMAT ( _ce, "0.000" ) & ", ranks " & _cr
        & ", but only " & FORMAT ( _cp, "0%" ) & " likely and " & FORMAT ( _cd, "0.0" ) & " light-years away.\"""", None),
}

lines = TM.read_text(encoding="utf-8").split("\n")
out, i, done = [], 0, set()
while i < len(lines):
    ln = lines[i]
    name = next((n for n in M if ln.startswith(f"\tmeasure '{n}' =")), None)
    if name:
        out.append(f"\tmeasure '{name}' =")
        out += ["\t\t\t" + x for x in M[name][0].split("\n")]
        i += 1
        while i < len(lines) and lines[i].startswith("\t\t\t"):
            i += 1
        done.add(name)
        continue
    out.append(ln)
    i += 1
text = "\n".join(out)
anchor = "\tmeasure 'Sure Title Line 1' ="
assert text.count(anchor) == 1
for n, (e, fmt) in M.items():
    if n in done:
        continue
    body = "\n".join("\t\t\t" + x for x in e.split("\n"))
    text = text.replace(anchor, f"\tmeasure '{n}' =\n{body}\n" + (f"\t\tformatString: {fmt}\n" if fmt else "")
                        + "\t\tdisplayFolder: 06 Shortlist page\n\n" + anchor)
TM.write_text(text, encoding="utf-8")

# ---------- bottom lines ----------
f = SL / "tradeoff/visual.json"
t = load(f)
vc = t["visual"]["visualContainerObjects"]
vc["title"][0]["properties"]["text"] = mref("Key Findings")
vc["general"] = [{"properties": {"altText": mref("Key Findings")}}]
save(f, t)

f = SL / "legend/visual.json"
t = load(f)
t["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"] = lit(
    "'● Transit: radius measured.   ◆ Radial velocity: radius inferred, default error band.   "
    "Likely: ✓ at least 90%, ◐ 50 to 90%, ✗ below 50%.   Ranks: weighted · cautious · central lens.   "
    "Size OK, Zone OK: chance the true value is inside the limit.'")
save(f, t)

# ---------- scatter: label layer underneath ----------
f = SL / "bands/visual.json"
b = load(f)
lay = copy.deepcopy(b)
bvc, bo = b["visual"]["visualContainerObjects"], b["visual"]["objects"]
panel = next((x["properties"].get("color") for x in bvc.get("background", []) if "color" in x["properties"]), None)
bvc["background"] = [{"properties": {"show": lit("false")}}]
bvc["border"] = [{"properties": {"show": lit("false")}}]
bo["categoryLabels"][0]["properties"]["show"] = lit("false")
save(f, b)

lay["name"] = "bands_labels"
lay["position"]["z"] = b["position"]["z"] - 100
lay["position"]["tabOrder"] = b["position"]["tabOrder"] + 1
q = lay["visual"]["query"]["queryState"]
q.pop("Series", None)
q.pop("Tooltips", None)
q["X"]["projections"][0].update(field=F("Label X"), queryRef="FactPlanet.Label X", nativeQueryRef="Label X")
q["Y"]["projections"][0].update(field=F("Label Y"), queryRef="FactPlanet.Label Y", nativeQueryRef="Label Y")
lo = lay["visual"]["objects"]
lo["categoryLabels"] = [{"properties": {"show": lit("true"), "color": col("#FFD21F"), "fontSize": lit("10D"),
                                        "fontFamily": lit("'''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'")}}]
dot = panel if panel else col("#13202F")
lo["dataPoint"] = [{"properties": {"fill": copy.deepcopy(dot)}}]
lo["xAxisReferenceLine"][0]["properties"]["show"] = lit("false")
lay["visual"]["visualContainerObjects"]["general"] = [{"properties": {"altText": lit(
    "'Name labels for three points of the scatter: rank 1, the safest pick and the most Earth-like planet.'")}}]
if (SL / "bands_labels").exists():
    shutil.rmtree(SL / "bands_labels")
(SL / "bands_labels").mkdir()
save(SL / "bands_labels/visual.json", lay)
print("measures replaced", sorted(done), "| panel colour", json.dumps(panel))
