"""Mockup of the Shortlist page (1920x1080) with the three candidates highlighted.
Usage: python -I -X utf8 mock_highlight.py <m.out> <out_dir>
Writes shortlist_highlight_A.html (one accent: tinted rows, yellow names, halo) and _B.html (role tags column)."""
import html
import re
import sys
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = []
for ln in src.read_text(encoding="utf-8", errors="replace").splitlines():
    if not ln.startswith("[r]="):
        continue
    kv = dict(re.findall(r"\[(\w+)\]=([^|]*?)(?: \||$)", ln))
    rows.append(dict(r=int(kv["r"]), n=kv["n"].strip(), esi=float(kv["esi"]), so=float(kv["so"]), zo=float(kv["zo"]),
                     p=float(kv["p"]), sc=float(kv["sc"]), rl=re.sub(r"\s*\W\s*", " · ", kv["rl"].strip()).strip(" ·"),
                     d=float(kv["d"]), fb="Transit" if "Transit" in kv["fb"] else "Radial velocity", cv=kv["cv"].strip()))
assert len(rows) == 18, len(rows)
ROLE = {"Kepler-1649 c": "Top score", "GJ 1002 b": "Safest pick", "TOI-700 d": "Most Earth-like"}

BG, WALL, PANEL, LINE, INK, MUTED, YEL, TINT = "#0D1826", "#09111C", "#152436", "#2C3F55", "#F2F5F8", "#A9B8C8", "#FFD21F", "#3D4A2E"
TRANSIT, RV, BAR = "#6F8FB0", "#E5E9D5", "#34485E"
de = lambda x, k=3: f"{x:.{k}f}".replace(".", ",")          # table numbers use the German decimal comma like the report
pct = lambda x: f"{round(x * 100):.0f}%"
mark = lambda p: "✓" if p >= 0.9 else ("◐" if p >= 0.5 else "✗")


def statements():
    k = next(r for r in rows if r["n"] == "Kepler-1649 c")
    worst = max(int(x) for x in k["rl"].split(" · "))
    return [
        ("Top score: Kepler-1649 c",
         f"Score {k['sc']:.3f}: {pct(k['p'])} likely and similarity {k['esi']:.3f}, "
         f"but {k['d']:.1f} light-years away and only rank {worst} in the cautious lens."),
        ("Safest pick: GJ 1002 b",
         "94% likely to be Earth-like, never below rank 5 in any lens, 15.8 light-years away; radius from minimum mass."),
        ("Most Earth-like: TOI-700 d",
         "Similarity 0.925, ranks 6 · 1 · 1, but only 82% likely and 101.5 light-years away."),
    ]


def page(variant):
    A = variant == "A"
    o = []
    add = o.append
    box = lambda x, y, w, h, style="": add(f'<div style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}"></div>')
    txt = lambda x, y, w, s, style="": add(f'<div style="left:{x}px;top:{y}px;width:{w}px;{style}">{s}</div>')
    # rail
    box(0, 0, 252, 1080, f"background:{WALL}")
    txt(28, 34, 210, "Second Earth", f"font:600 24px Georgia,serif;color:{INK}")
    txt(28, 66, 210, "Telescope target selection", f"font:14px 'Segoe UI';color:{MUTED}")
    for i, (lab, y) in enumerate((("01 Census", 140), ("02 Shortlist", 192), ("03 How sure are we?", 244))):
        if i == 1:
            box(0, 176, 252, 52, "background:#1B2C42")
            box(0, 176, 6, 52, f"background:{YEL}")
        txt(28, y, 220, lab, f"font:{'600 ' if i == 1 else ''}14px 'Segoe UI';color:{INK if i == 1 else MUTED}")
    box(8, 372, 236, 118, "background:#2A3D55;border-radius:6px")
    txt(18, 380, 220, "Rank by", f"font:13px 'Segoe UI';color:{INK}")
    for i, s in enumerate(("Confidence-weighted similarity", "Cautious similarity (low edge)", "Central similarity")):
        txt(18, 404 + i * 24, 226, ("◉ " if i == 0 else "○ ") + s, f"font:13px 'Segoe UI';color:{INK}")
    txt(28, 508, 200, "Score = Earth Similarity × Likely Earth-like, and Likely Earth-like = Size OK × Zone OK",
        f"font:13px/1.45 'Segoe UI';color:{MUTED}")
    box(28, 640, 196, 48, f"border:1px solid #2C3F55;background:#20344B")
    txt(28, 650, 196, "Select a row for the full<br>planet card", f"font:13px/1.3 'Segoe UI';color:{INK};text-align:center")
    txt(28, 1000, 206, "NASA Exoplanet Archive, frozen<br>15 Nov 2026 · 6,470 planets", f"font:13px/1.4 'Segoe UI';color:{MUTED}")
    # header
    txt(292, 28, 1400, "02 SHORTLIST · for the board", f"font:600 14px 'Segoe UI';color:{YEL}")
    txt(292, 50, 1500, "Eighteen worlds pass the test.", f"font:40px Georgia,serif;color:{INK}")
    txt(292, 100, 1500, "The most Earth-like are not the surest.", f"font:40px Georgia,serif;color:{YEL}")
    txt(292, 158, 1500, "Earth-like = rocky size (0.5 to 1.6 Earth radii), inside the star's conservative habitable zone, "
        "not disputed in the archive.", f"font:15px 'Segoe UI';color:{MUTED}")
    # table panel
    box(276, 186, 1130, 780, f"background:{PANEL};border:1px solid {LINE};border-radius:4px")
    txt(298, 202, 1090, "From most to least suitable", f"font:600 20px 'Segoe UI';color:{INK}")
    txt(298, 230, 1090, "Score = Earth Similarity × Likely Earth-like, and Likely Earth-like = Size OK × Zone OK",
        f"font:14px 'Segoe UI';color:{MUTED}")
    if A:
        cols = [("#", 34), ("Planet", 122), ("Earth<br>Similarity", 84), ("Size OK", 64), ("× Zone<br>OK", 70),
                ("= Likely", 78), ("Score", 112), ("Ranks (3<br>lenses)", 88), ("Light-<br>years", 70), ("Found by", 128),
                ("Caveat", 214)]
    else:
        cols = [("#", 30), ("Planet", 118), ("Pick", 112), ("Earth<br>Similarity", 76), ("Size OK", 60), ("× Zone<br>OK", 66),
                ("= Likely", 74), ("Score", 96), ("Ranks (3<br>lenses)", 80), ("Light-<br>years", 62), ("Found by", 116),
                ("Caveat", 200)]
    xs, x = [], 298
    for _, w in cols:
        xs.append(x)
        x += w
    gi = [c for c, _ in cols].index
    gx = lambda a, b: (xs[gi(a)] + 4, xs[gi(b)] + dict(cols)[b] - xs[gi(a)] - 12)
    for lab, (a, b) in (("HOW THE SCORE IS BUILT", ("Earth<br>Similarity", "Score")),
                        ("ADDITIONAL INFORMATION", ("Light-<br>years", "Caveat"))):
        x0, w = gx(a, b)
        txt(x0, 256, w, lab, f"font:600 13px 'Segoe UI';color:{MUTED}")
        box(x0, 274, w, 1, f"background:#5D7590")
    for (lab, w), x0 in zip(cols, xs):
        txt(x0 + 4, 284, w - 6, lab, f"font:13px/1.3 'Segoe UI';color:#8FB3D9")
    y0, rh = 336, 33.4
    for i, r in enumerate(rows):
        y = y0 + i * rh
        hit = r["n"] in ROLE
        if A and hit:
            box(298, y, sum(w for _, w in cols), rh, f"background:{TINT}")
        box(298, y + rh - 1, sum(w for _, w in cols), 1, f"background:{LINE}")
        name_col = YEL if (A and hit) else INK
        cells = [(str(r["r"]), INK, "left"), (html.escape(r["n"]), name_col, "left")]
        if not A:
            cells.append((ROLE.get(r["n"], ""), YEL, "left"))
        cells += [(de(r["esi"]), INK, "right"), (pct(r["so"]), INK, "right"), (pct(r["zo"]), INK, "right"),
                  (f"{mark(r['p'])} {pct(r['p'])}", INK, "left"), ("", INK, "right"), (r["rl"], INK, "left"),
                  (de(r["d"], 1), INK, "right"), (("● " if r["fb"] == "Transit" else "◆ ") + r["fb"], INK, "left"),
                  (html.escape(r["cv"]), INK, "left")]
        for (s, c, al), (lab, w), x0 in zip(cells, cols, xs):
            if lab == "Score":
                box(x0 + 4, y + 7, (w - 50) * r["sc"] / 1.0, rh - 14, f"background:{BAR}")
                txt(x0 + 4, y + 8, w - 8, de(r["sc"]), f"font:14px 'Segoe UI';color:{INK};text-align:right")
                continue
            wt = ""
            txt(x0 + 4, y + 8, w - 10, s, f"font:{wt}14px 'Segoe UI';color:{c};text-align:{al};white-space:nowrap;overflow:hidden")
    leg = ("● Transit: radius measured.   ◆ Radial velocity: radius inferred, default error band.   Likely: ✓ at least 90%, "
           "◐ 50 to 90%, ✗ below 50%.   Ranks: weighted · cautious · central lens.   Size OK, Zone OK: chance the true value is inside the limit.")
    txt(292, 976, 1580, leg, f"font:14px 'Segoe UI';color:{MUTED};white-space:pre")
    # scatter panel (shorter so the box can hold three statements)
    sx, sy, sw, sh = 1422, 186, 470, 470
    box(sx, sy, sw, sh, f"background:{PANEL};border:1px solid {LINE};border-radius:4px")
    txt(sx + 18, sy + 16, sw - 36, "Why this order?", f"font:600 20px 'Segoe UI';color:{INK}")
    txt(sx + 18, sy + 44, sw - 36, "Up = more Earth-like, right = surer it truly qualifies. The score multiplies the two, "
        "so the top-right ranks first.", f"font:14px/1.35 'Segoe UI';color:{MUTED}")
    px0, px1, py0, py1 = sx + 70, sx + sw - 20, sy + 100, sy + sh - 62
    X = lambda v: px0 + (v - 0.35) / (1.02 - 0.35) * (px1 - px0)
    Y = lambda v: py1 - (v - 0.55) / (0.95 - 0.55) * (py1 - py0)
    svg = [f'<svg style="left:0;top:0" width="1920" height="1080">']
    for v in (0.6, 0.7, 0.8, 0.9):
        svg.append(f'<line x1="{px0}" x2="{px1}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{LINE}" stroke-dasharray="2 3"/>')
        svg.append(f'<text x="{px0 - 10}" y="{Y(v) + 5:.1f}" fill="{MUTED}" font-size="14" text-anchor="end">{de(v, 1)}</text>')
    for v in (0.4, 0.6, 0.8, 1.0):
        svg.append(f'<text x="{X(v):.1f}" y="{py1 + 22}" fill="{MUTED}" font-size="14" text-anchor="middle">{v:.0%}</text>')
    svg.append(f'<line x1="{X(0.9):.1f}" x2="{X(0.9):.1f}" y1="{py0}" y2="{py1}" stroke="{MUTED}" stroke-dasharray="4 3"/>')
    svg.append(f'<text x="{X(0.9) - 4:.1f}" y="{py1 - 6}" fill="{MUTED}" font-size="12" text-anchor="end">90%</text>')
    svg.append(f'<text x="{(px0 + px1) / 2:.0f}" y="{py1 + 44}" fill="{MUTED}" font-size="14" font-weight="600" '
               f'text-anchor="middle">Likely Earth-like: chance it truly qualifies</text>')
    svg.append(f'<text transform="translate({sx + 24},{(py0 + py1) / 2:.0f}) rotate(-90)" fill="{MUTED}" font-size="14" '
               f'font-weight="600" text-anchor="middle">Earth Similarity (1.0 = Earth)</text>')
    for r in rows:
        if r["n"] in ROLE:
            svg.append(f'<circle cx="{X(r["p"]):.1f}" cy="{Y(r["esi"]):.1f}" r="9" fill="{YEL}"/>')
    for r in rows:
        c = TRANSIT if r["fb"] == "Transit" else RV
        svg.append(f'<circle cx="{X(r["p"]):.1f}" cy="{Y(r["esi"]):.1f}" r="5.5" fill="{c}" stroke="{PANEL}" stroke-width="1"/>')
    lab_pos = {"Kepler-1649 c": (0, -15, "middle"), "GJ 1002 b": (-14, 6, "end"), "TOI-700 d": (-14, -6, "end")}
    for r in rows:
        if r["n"] in lab_pos:
            dx, dy, an = lab_pos[r["n"]]
            svg.append(f'<text x="{X(r["p"]) + dx:.1f}" y="{Y(r["esi"]) + dy:.1f}" fill="{YEL}" font-size="13" '
                       f'font-weight="600" text-anchor="{an}">{r["n"]}</text>')
    svg.append("</svg>")
    # findings box
    bx, by, bw, bh = 1422, 672, 470, 294
    box(bx, by, bw, bh, f"background:{PANEL};border:1px solid {LINE};border-radius:4px")
    for i, (t, s) in enumerate(statements()):
        y = by + 18 + i * 92
        if i:
            box(bx + 22, y - 10, bw - 44, 1, f"background:{LINE}")
        if A:
            txt(bx + 22, y, bw - 44, t, f"font:600 19px 'Segoe UI';color:{YEL}")
        else:
            role, name = t.split(": ")
            txt(bx + 22, y, bw - 44, f'<span style="color:{YEL}">{role}:</span> {name}', f"font:600 19px 'Segoe UI';color:{INK}")
        txt(bx + 22, y + 28, bw - 44, s, f"font:15px/1.35 'Segoe UI';color:{MUTED}")
    body = "\n".join(o) + "\n" + "\n".join(svg)
    title = "Shortlist highlight A" if A else "Shortlist highlight B"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>html,body{{margin:0;background:{BG}}} #p{{position:relative;width:1920px;height:1080px;background:{BG};overflow:hidden;
font-family:'Segoe UI',sans-serif}} #p div,#p svg{{position:absolute;box-sizing:border-box}} text{{font-family:'Segoe UI'}}</style>
</head><body><div id="p">
{body}
</div></body></html>"""


out.mkdir(parents=True, exist_ok=True)
for v in "AB":
    (out / f"shortlist_highlight_{v}.html").write_text(page(v), encoding="utf-8")
print("ok", [s[0] for s in statements()], statements()[0][1])
