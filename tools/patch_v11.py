"""Info card default = safest pick (>= cut-off, best worst rank across the three lenses) plus the most
Earth-like planet as contrast. Edits SecondEarth9/ in place; --dax writes a DEFINE query for testing instead."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "SecondEarth9"
TM = ROOT / "SecondEarth9.SemanticModel/definition/tables/FactPlanet.tmdl"
AT = lambda e, k="_k": f"CALCULATE ( {e}, REMOVEFILTERS ( FactPlanet ), FactPlanet[PlanetKey] = {k} )"
WORST = "MAX ( MAX ( [Rank Confidence-weighted], [Rank Cautious] ), [Rank Central] )"
POOL = """VAR _pool =
    CALCULATETABLE (
        VALUES ( FactPlanet[PlanetKey] ),
        REMOVEFILTERS ( FactPlanet ),
        FactPlanet[HZStatus] = "In zone",
        FactPlanet[SizeClass] = "Rocky",
        FactPlanet[IsControversial] = FALSE ()
    )"""
M = {
    "Top Pick Key": POOL + f"""
VAR _t =
    ADDCOLUMNS (
        _pool,
        "@p", VAR _k = FactPlanet[PlanetKey] RETURN {AT("[P Earth-like]")},
        "@w", VAR _k = FactPlanet[PlanetKey] RETURN {AT(WORST)},
        "@r", VAR _k = FactPlanet[PlanetKey] RETURN {AT("[Rank Confidence-weighted]")}
    )
VAR _best = TOPN ( 1, FILTER ( _t, [@p] >= [Certainty Cut-off] ), [@w], ASC, [@r], ASC )
RETURN MAXX ( _best, FactPlanet[PlanetKey] )""",
    "Contrast Pick Key": POOL + f"""
VAR _t = ADDCOLUMNS ( _pool, "@e", VAR _k = FactPlanet[PlanetKey] RETURN {AT("[ESI]")} )
RETURN MAXX ( TOPN ( 1, _t, [@e], DESC ), FactPlanet[PlanetKey] )""",
    "Info Heading": "VAR _k = [Info Key]\nVAR _n = " + AT("SELECTEDVALUE ( FactPlanet[PlanetName] )")
    + "\nRETURN IF ( [Info Is Selected], \"Selected: \", \"Safest pick: \" ) & _n",
    "Info Subtitle": f"""VAR _k = [Info Key]
VAR _c = {AT("[Caveat Short]")}
VAR _d = {AT("[Distance (ly)]")}
VAR _w = {AT(WORST)}
VAR _ck = [Contrast Pick Key]
VAR _cn = {AT("SELECTEDVALUE ( FactPlanet[PlanetName] )", "_ck")}
VAR _cr = {AT("[Rank Lens Text]", "_ck")}
VAR _cp = {AT("[P Earth-like]", "_ck")}
VAR _noCav = _c = "" || ISBLANK ( _c )
RETURN
    IF (
        [Info Is Selected],
        IF ( _noCav, "No caveat in the archive.", "Caveat: " & _c & "." ) & "  " & [Info Distance Text] & ", " & [Info Method Text] & ".",
        "At least " & FORMAT ( [Certainty Cut-off], "0%" ) & " likely, never below rank " & _w & " in any lens, "
            & FORMAT ( _d, "0.0" ) & " light-years" & IF ( _noCav, "", "; " & LOWER ( _c ) ) & ". "
            & IF ( _ck <> _k && _cp < [Certainty Cut-off],
                _cn & " is more Earth-like (ranks " & _cr & ") but only " & FORMAT ( _cp, "0%" ) & " likely." )
    )""",
}

if "--dax" in sys.argv:
    q = "DEFINE\n" + "".join(f"MEASURE FactPlanet[{n}] = {e}\n" for n, e in M.items())
    q += 'EVALUATE ROW("h",[Info Heading],"s",[Info Subtitle],"r",[Info Rank Text],"l",[Info Likely Text])\n----\n'
    q += "DEFINE\n" + "".join(f"MEASURE FactPlanet[{n}] = {e}\n" for n, e in M.items())
    q += 'EVALUATE CALCULATETABLE(ROW("h",[Info Heading],"s",[Info Subtitle]),FactPlanet[PlanetName]="TOI-700 d")\n'
    Path(sys.argv[sys.argv.index("--dax") + 1]).write_text(q, encoding="utf-8")
    sys.exit()

lines = TM.read_text(encoding="utf-8").split("\n")
out, i, done = [], 0, set()
while i < len(lines):
    ln = lines[i]
    name = next((n for n in M if ln.startswith(f"\tmeasure '{n}' =")), None)
    if name:
        out.append(f"\tmeasure '{name}' =")
        out += ["\t\t\t" + x for x in M[name].split("\n")]
        i += 1
        while i < len(lines) and lines[i].startswith("\t\t\t"):
            i += 1
        done.add(name)
        continue
    out.append(ln)
    i += 1
text = "\n".join(out)
missing = [n for n in M if n not in done]
anchor = "\tmeasure 'Sure Title Line 1' ="
for n in missing:
    body = "\n".join("\t\t\t" + x for x in M[n].split("\n"))
    text = text.replace(anchor, f"\tmeasure '{n}' =\n{body}\n\t\tdisplayFolder: 06 Shortlist page\n\n" + anchor)
TM.write_text(text, encoding="utf-8")
print("replaced", sorted(done), "added", missing)
