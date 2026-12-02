"""Shortlist table: narrower number columns, wrapped headers, wider Found by and Caveat, group labels realigned."""
import json
from pathlib import Path

SL = Path(__file__).resolve().parents[1] / "SecondEarth9/SecondEarth9.Report/definition/pages/shortlist/visuals"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
save = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
cols = [("Shortlist Rank", 34), ("PlanetName", 122), ("ESI", 84), ("Size OK", 64), ("Zone OK", 70),
        ("Likely Text", 78), ("Suitability Score", 112), ("Rank Lens Text", 88), ("Distance (ly)", 70),
        ("Found By", 128), ("Caveat Short", 214)]
X, PADL = 276, 22
f = SL / "ranking/visual.json"
t = load(f)
o = t["visual"]["objects"]
o["columnWidth"] = [{"properties": {"value": lit(f"{w}D")}, "selector": {"metadata": f"FactPlanet.{n}"}} for n, w in cols]
o["columnHeaders"][0]["properties"]["wordWrap"] = lit("true")
save(f, t)
names = [n for n, _ in cols]
for g, first, last in (("grp_score", "ESI", "Suitability Score"), ("grp_extra", "Distance (ly)", "Caveat Short")):
    i, j = names.index(first), names.index(last)
    x = X + PADL + sum(w for _, w in cols[:i]) + 4
    w = sum(w for _, w in cols[i:j + 1]) - 12
    for part in ("lbl", "rule"):
        p = SL / f"{g}_{part}/visual.json"
        d = load(p)
        d["position"].update(x=x, width=w)
        save(p, d)
print("ok", sum(w for _, w in cols))
