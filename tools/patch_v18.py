"""Accessibility pass (02.12.2026): screen-reader text and colour-vision fixes.

Screen reader (Power BI reads a visual's title, its type, then its alt text):
- 'Alt Rank Scatter' had been broken since patch_v9 (closing DAX quote lost), so the "Why this order?" scatter had no alt text.
- Alt text that repeated the title is replaced, so nothing is read twice: findings box (alt = the finding text only),
  Shortlist headline (alt = line 2 only), takeaways 1 to 3 and the missing-data line (short labels).
- Census headline: alt reads "18 of them might be like Earth."; the separate line-3 shape leaves the tab order (it was read
  as "of them might be like Earth" followed by "18").
- Table heading "From most to least suitable" had empty alt text; it now reads the lens formula.
Colour vision:
- Census timeline stacks three groups instead of five (Transit, Radial Velocity, Other methods), the same groups as the
  scatter below. Other methods is brown #96674C in both charts (validator: CVD worst dE 13.9, normal-vision 15.5, 3.25:1 on
  the panel). Before, light blue meant "Other (7 methods)" in the timeline and all other methods in the scatter, and
  light blue against tan fell below the normal-vision floor (dE 13.4).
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

src = TM.read_text(encoding="utf-8")


def swap(old, new):
    global src
    if new in src:
        return
    assert src.count(old) == 1, (src.count(old), old[:90])
    src = src.replace(old, new)


# ---------- model ----------
swap('". Highest score: " & _top & ".\n',
     '". Highest score: " & _top & ". The three yellow points are the planets in the recommendation box."\n')
for k in ("Top", "Safest", "Similar"):
    swap(f"\tmeasure 'Alt Finding {k}' = [Finding {k} Title] & \". \" & [Finding {k} Text]\n",
         f"\tmeasure 'Alt Finding {k}' = [Finding {k} Text]\n")
swap("\tmeasure 'Alt Shortlist Headline' = [Shortlist Title Line 1] & \" \" & [Shortlist Title Line 2]\n",
     "\tmeasure 'Alt Shortlist Headline' = [Shortlist Title Line 2]\n")
anchor = "\tmeasure 'Alt Shortlist Headline' ="
if "measure 'Alt Census Headline'" not in src:
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\tmeasure 'Alt Census Headline' = [Census Title Line 2] & \" \" & [Census Title Line 3]\n"
                              "\t\tdisplayFolder: 09 Alt text\n\n" + anchor)
TM.write_text(src, encoding="utf-8")


def set_alt(page, name, alt):
    f = PG / page / "visuals" / name / "visual.json"
    v = load(f)
    v["visual"].setdefault("visualContainerObjects", {})["general"] = [{"properties": {"altText": alt}}]
    save(f, v)
    return f, v


# ---------- report: alt text and tab order ----------
set_alt("census", "headline", mref("Alt Census Headline"))
f = PG / "census/visuals/8636f262dbda811ba884/visual.json"
v = load(f); v["position"]["tabOrder"] = -1; save(f, v)
for i, n in enumerate(("take_1", "take_2", "take_3"), 1):
    set_alt("census", n, lit(f"'Takeaway {i} of 3'"))
set_alt("shortlist", "gap_note", lit("'Missing data on the shortlist'"))
set_alt("shortlist", "rank_title", mref("Lens Subtitle"))

# ---------- report: timeline in three groups, shared colours ----------
COL = {"Transit": "'#6F8FB0'", "Radial Velocity": "'#E5E9D5'", "Other methods": "'#96674C'"}
f = PG / "census/visuals/timeline/visual.json"
v = load(f)
proj = v["visual"]["query"]["queryState"]["Series"]["projections"][0]
proj["field"]["Column"]["Property"] = "Method Group Short"
proj["queryRef"], proj["nativeQueryRef"] = "DimDiscovery.Method Group Short", "Method Group Short"
dps = v["visual"]["objects"]["dataPoint"]
keep = [d for d in dps if "selector" not in d]
tmpl = next(d for d in dps if "selector" in d)
new = []
for val, col in COL.items():
    d = copy.deepcopy(tmpl)
    cmp_ = d["selector"]["data"][0]["scopeId"]["Comparison"]
    cmp_["Left"]["Column"]["Property"] = "Method Group Short"
    cmp_["Right"]["Literal"]["Value"] = f"'{val}'"
    d["properties"]["fill"]["solid"]["color"] = lit(col)
    new.append(d)
v["visual"]["objects"]["dataPoint"] = keep + new
save(f, v)

f = PG / "census/visuals/worlds/visual.json"
v = load(f)
for d in v["visual"]["objects"]["dataPoint"]:
    r = d.get("selector", {}).get("data", [{}])[0].get("scopeId", {}).get("Comparison", {}).get("Right", {})
    if r.get("Literal", {}).get("Value") == "'Other methods'":
        d["properties"]["fill"]["solid"]["color"] = lit(COL["Other methods"])
save(f, v)
print("ok")
