"""Shortlist table: full score breakdown (Earth Similarity, Size OK x Zone OK = Likely, Score), ranks of the
three lenses as "a · b · c", extra columns grouped as "Additional information". Edits SecondEarth9/ in place."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
PAGES = ROOT / "SecondEarth9.Report/definition/pages"
SL = PAGES / "shortlist/visuals"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda h: {"solid": {"color": lit(f"'{h}'")}}
F = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": m}}
SEGOE = "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
SEMI = "'''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"

# ---------- measures ----------
src = TM.read_text(encoding="utf-8")
new = {
    "Size OK": ("IF ( NOT ISBLANK ( [Shortlist Rank] ), [P Rocky Size] )", "0%"),
    "Zone OK": ("IF ( NOT ISBLANK ( [Shortlist Rank] ), [P In Habitable Zone] )", "0%"),
    "Rank Lens Text": ("VAR _a = [Rank Confidence-weighted]\nVAR _b = [Rank Cautious]\nVAR _c = [Rank Central]\n"
                       "RETURN IF ( NOT ISBLANK ( _a ), _a & \" · \" & _b & \" · \" & _c )", None),
}
block = ""
for n, (e, fmt) in new.items():
    if f"measure '{n}'" in src:
        continue
    body = "\n".join("\t\t\t" + ln for ln in e.split("\n"))
    block += f"\tmeasure '{n}' =\n{body}\n" + (f"\t\tformatString: {fmt}\n" if fmt else "") + "\t\tdisplayFolder: 06 Shortlist page\n\n"
anchor = "\tmeasure 'Sure Title Line 1' ="
assert src.count(anchor) == 1
src = src.replace(anchor, block + anchor)
old = '1, "Score = Earth Similarity × the chance that the planet truly qualifies",'
if old in src:
    src = src.replace(old, '1, "Score = Earth Similarity × Likely Earth-like, and Likely Earth-like = Size OK × Zone OK",')
TM.write_text(src, encoding="utf-8")

# ---------- table ----------
f = SL / "ranking/visual.json"
t = load(f)
v = t["visual"]
pr = v["query"]["queryState"]["Values"]["projections"]
by = {p["queryRef"]: p for p in pr}
for m in ("Size OK", "Zone OK", "Rank Lens Text"):
    by.setdefault(f"FactPlanet.{m}", {"field": F(m), "queryRef": f"FactPlanet.{m}", "nativeQueryRef": m})
cols = [("Shortlist Rank", "#", 34), ("PlanetName", "Planet", 124), ("ESI", "Earth Similarity", 98),
        ("Size OK", "Size OK", 64), ("Zone OK", "× Zone OK", 74), ("Likely Text", "= Likely", 78),
        ("Suitability Score", "Score", 126), ("Rank Lens Text", "Ranks (3 lenses)", 98),
        ("Distance (ly)", "Light-years", 78), ("Found By", "Found by", 116), ("Caveat Short", "Caveat", 192)]
pr[:] = [by[f"FactPlanet.{n}"] for n, _, _ in cols]
for n, lab, _ in cols:
    by[f"FactPlanet.{n}"]["displayName"] = lab
o = v["objects"]
o["columnWidth"] = [{"properties": {"value": lit(f"{w}D")}, "selector": {"metadata": f"FactPlanet.{n}"}} for n, _, w in cols]
vals = o["values"]
tmpl = next(x for x in vals if x.get("selector", {}).get("metadata") == "FactPlanet.Found By")
have = {x.get("selector", {}).get("metadata") for x in vals}
for n, _, _ in cols:
    if f"FactPlanet.{n}" not in have:
        x = copy.deepcopy(tmpl)
        x["selector"]["metadata"] = f"FactPlanet.{n}"
        vals.append(x)
cf = o["columnFormatting"]
cf[:] = [x for x in cf if x.get("selector", {}).get("metadata") != "FactPlanet.Rank Range Text"]
cf.append({"properties": {"alignment": lit("'Left'")}, "selector": {"metadata": "FactPlanet.Rank Lens Text"}})

# title and subtitle move to their own shape so group labels can sit above the column headers
vc = v["visualContainerObjects"]
X, Y, W, H = 276, 186, 1130, 780
PADL = 22
title_props = copy.deepcopy(vc["title"][0]["properties"])
sub_props = copy.deepcopy(vc["subTitle"][0]["properties"])
panel_bg, panel_border = copy.deepcopy(vc["background"]), copy.deepcopy(vc["border"])
vc["title"] = [{"properties": {"show": lit("false")}}]
vc["subTitle"] = [{"properties": {"show": lit("false")}}]
vc["background"] = [{"properties": {"show": lit("false")}}]
vc["border"] = [{"properties": {"show": lit("false")}}]
vc["padding"] = [{"properties": {"top": lit("0D"), "bottom": lit("10D"), "left": lit(f"{PADL}D"), "right": lit("18D")}}]
t["position"].update(x=X, y=Y + 92, height=H - 92, width=W)
save(f, t)

base = load(PAGES / "census/visuals/take_1/visual.json")


def shape(name, x, y, w, h, z, tab, title=None, sub=None, fill=None, panel=False):
    d = copy.deepcopy(base)
    d["name"] = name
    d["position"] = {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab}
    c = d["visual"]["visualContainerObjects"]
    if panel:
        c["background"], c["border"] = panel_bg, panel_border
        c["title"] = [{"properties": {"show": lit("false")}}]
    elif fill:
        d["visual"]["objects"]["fill"] = [{"properties": {"show": lit("true"), "fillColor": col(fill),
                                                         "transparency": lit("0D")}}]
        c["title"] = [{"properties": {"show": lit("false")}}]
    else:
        c["title"] = [{"properties": title}]
        if sub:
            c["subTitle"] = [{"properties": sub}]
    c["general"] = [{"properties": {"altText": lit("''")}}]
    (SL / name).mkdir(exist_ok=True)
    save(SL / name / "visual.json", d)


z0 = t["position"]["z"]
shape("rank_panel", X, Y, W, H, z0 - 600, -6001, panel=True)
shape("rank_title", X + PADL, Y + 16, W - 40, 50, z0 + 100, t["position"]["tabOrder"] + 1, title=title_props, sub=sub_props)


def group(name, first, last, label, tab):
    names = [n for n, _, _ in cols]
    i, j = names.index(first), names.index(last)
    x = X + PADL + sum(w for _, _, w in cols[:i]) + 4
    w = sum(w for _, _, w in cols[i:j + 1]) - 12
    props = {"show": lit("true"), "text": lit(f"'{label}'"), "fontSize": lit("10D"), "fontColor": col("#A9B8C8"),
             "fontFamily": lit(SEMI), "alignment": lit("'left'"), "titleWrap": lit("false")}
    shape(f"{name}_lbl", x, Y + 70, w, 16, z0 + 110, tab, title=props)
    shape(f"{name}_rule", x, Y + 88, w, 1, z0 + 120, -6100 - tab % 100, fill="#5D7590")


group("grp_score", "ESI", "Suitability Score", "HOW THE SCORE IS BUILT", -6201)
group("grp_extra", "Distance (ly)", "Caveat Short", "ADDITIONAL INFORMATION", -6202)

# bottom legend wording
f = SL / "legend/visual.json"
raw = f.read_text(encoding="utf-8")
raw = raw.replace("Rank range: across all three lenses.",
                  "Ranks: confidence-weighted · cautious · central lens. Size OK and Zone OK: chance the true value lies inside the limit.")
raw = raw.replace("Likely Earth-like: ✓", "Likely: ✓")
f.write_text(raw, encoding="utf-8")
print("ok")
