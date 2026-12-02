"""Writes the Power BI project (PBIP) for the Second Earth entry. args: round2 folder, output folder"""
import csv, json, os, re, shutil, sys

SRC, OUT = sys.argv[1:3]
NAME = "SecondEarth"
# Night + Yellow. Yellow is reserved for the answer (Earth, Earth-like, rank 1) and the main buttons
INK, SUB, EYE, PAGE, PANEL, LINE = "#F2F5F8", "#A9B8C8", "#FFD21F", "#0D1826", "#152436", "#2C3F55"
OLIVE, BLUE, RASP, OCHRE, NEUT, LGREEN, YEL, GREY = "#6F8FB0", "#E5E9D5", "#DAB593", "#96674C", "#A2C8F0", "#A9B8C8", "#FFD21F", "#34485E"  # names kept from v5: transit, radial velocity, microlensing, imaging, other, soft text, highlight, context
CARD = "#7488A0"
DARK, RAIL, NAVSEL, NAVHOV, TAKE, MID = "#0D1826", "#09111C", "#20344B", "#17283B", "#20344B", "#5D7590"


shutil.rmtree(os.path.join(OUT, "SecondEarth.Report", "definition", "pages"), ignore_errors=True)


def w(path, obj):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj, indent=2, ensure_ascii=False))


# ------------------------------------------------------------------ model
dax = open(os.path.join(SRC, "measures.dax"), encoding="utf-8").read()
for a, b in [("#76944C", OLIVE), ("#2A78D6", BLUE), ("#C0457E", RASP), ("#7A4A00", OCHRE), ("#3A382F", NEUT)]:
    dax = dax.replace(a, b)
partA = re.search(r"/\*\n(.*?)\*/", dax, re.S).group(1)
body = dax[dax.index("\nDEFINE"):dax.index("//  PART C")]
measures, folder = [], ""
cur = None
for ln in body.split("\n"):
    m = re.match(r"\s*// ===== (.*?) =====", ln)
    if m:
        folder = re.sub(r"[:(].*", "", m.group(1)).strip()
        cur = None
        continue
    m = re.match(r"    MEASURE FactPlanet\[(.+?)\] =(.*)", ln)
    if m:
        cur = {"name": m.group(1), "folder": folder, "lines": [m.group(2).strip()] if m.group(2).strip() else []}
        measures.append(cur)
        continue
    if cur is not None and not ln.strip().startswith("//"):
        cur["lines"].append(ln[8:] if ln.startswith("        ") else ln)
FMT = {"0.0%": ["Share of Planets", "Share Mass Not Measured", "Quality Share", "Relative Error", "Default Rel Error Radius", "Default Rel Error Insolation"],
       "0%": ["P Rocky Size", "P In Habitable Zone", "P Earth-like", "Certainty Cut-off"],
       "0.000": ["ESI", "ESI Low", "ESI High", "Suitability Score"],
       "#,0": ["Planets", "Host Stars", "Multi-planet Systems", "Disputed Planets", "Planets Within 100 ly", "Planets Cumulative", "Funnel Count"],
       '0.0" ly"': ["Nearest Distance (ly)", "Median Distance (ly)"], "0.0": ["Distance (ly)"], '0.0##"×"': ["Ratio to Earth"]}
fmt = {n: f for f, ns in FMT.items() for n in ns}
ms = []
for m in measures:
    e = "\n".join(m["lines"]).strip()
    d = {"name": m["name"], "expression": e.split("\n"), "displayFolder": m["folder"]}
    if m["name"] in fmt:
        d["formatString"] = fmt[m["name"]]
    ms.append(d)

WORDS = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen",
         "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"]
sw = ", ".join(f'{i}, "{x}"' for i, x in enumerate(WORDS))
EXTRA = [
    ("Census Title Line 1", """VAR _y0 = MIN ( FactPlanet[DiscoveryYear] )
VAR _y1 = MAX ( FactPlanet[DiscoveryYear] )
RETURN
    IF (
        ISFILTERED ( DimYear[Era] ),
        FORMAT ( [Planets], "#,0" ) & " planets, found from " & _y0 & " to " & _y1 & ".",
        FORMAT ( [Planets], "#,0" ) & " planets, found in " & ( _y1 - _y0 ) & " years."
    )"""),
    ("Census Title Line 2", f"""VAR _n = [Earth-like Planets]
RETURN
    SWITCH ( _n, {sw}, FORMAT ( _n, "#,0" ) ) & " of them might be like Earth.\""""),
    ("Timeline Subtitle", """VAR _years = ADDCOLUMNS ( VALUES ( DimYear[Year] ), "@n", [Planets] )
VAR _peak = TOPN ( 1, _years, [@n], DESC )
VAR _y = MAXX ( _peak, DimYear[Year] )
VAR _n = MAXX ( _peak, [@n] )
VAR _transit = CALCULATE ( [Planets], DimYear[Year] = _y, DimDiscovery[DiscoveryMethod] = "Transit" ) + 0
VAR _kepler = CALCULATE ( [Planets], DimYear[Year] = _y, DimDiscovery[Mission] IN { "Kepler", "K2" } ) + 0
RETURN
    "Record year " & _y & ": " & FORMAT ( _n, "#,0" ) & " planets, " & FORMAT ( _transit, "#,0" ) & " of them by transit, "
        & FORMAT ( _kepler, "#,0" ) & " from Kepler and K2\""""),
    ("Takeaway Line 1", """VAR _z = CALCULATE ( [Planets], FactPlanet[HZStatus] = "In zone" ) + 0
VAR _g = CALCULATE ( [Planets], FactPlanet[HZStatus] = "In zone", DimStar[SpectralClass] = "G" ) + 0
RETURN
    FORMAT ( _z, "#,0" ) & " planets sit in their star's habitable zone, " & _g & " of them around Sun-like stars.\""""),
    ("Takeaway Line 2", """VAR _g = CALCULATE ( [Planets], FactPlanet[HZStatus] = "In zone", DimStar[SpectralClass] = "G" ) + 0
VAR _rg = CALCULATE ( [Planets], FactPlanet[HZStatus] = "In zone", FactPlanet[SizeClass] = "Rocky", DimStar[SpectralClass] = "G" ) + 0
VAR _r = CALCULATE ( [Planets], FactPlanet[HZStatus] = "In zone", FactPlanet[SizeClass] = "Rocky" ) + 0
VAR _mk = CALCULATE ( [Planets], FactPlanet[HZStatus] = "In zone", FactPlanet[SizeClass] = "Rocky", DimStar[SpectralClass] IN { "M", "K" } ) + 0
RETURN
    IF ( _rg = 0, "None of those " & _g & " is rocky-sized. ", _rg & " of those are rocky-sized. " )
        & IF ( _r > 0 && _mk = _r, "Every rocky planet in a habitable zone orbits a cooler, smaller star.",
            _mk & " of the " & _r & " rocky planets in a habitable zone orbit a cooler, smaller star." )"""),
    ("Source Text", """"NASA Exoplanet Archive, frozen " & FORMAT ( DATEVALUE ( CALCULATE ( MAX ( FactPlanet[SnapshotDate] ), REMOVEFILTERS () ) ), "d mmm yyyy" )
    & " · " & FORMAT ( CALCULATE ( [Planets], REMOVEFILTERS () ), "#,0" ) & " planets\""""),
    ("World Period", """IF (
    SELECTEDVALUE ( World[World Group] ) = "Earth",
    CALCULATE ( MAX ( RefSolarSystem[OrbitalPeriodDays] ), RefSolarSystem[PlanetName] = "Earth" ),
    IF ( NOT ISBLANK ( SELECTEDVALUE ( World[World Key] ) ), CALCULATE ( MAX ( FactPlanet[OrbitalPeriodDays] ) ) )
)"""),
    ("World Radius", """IF (
    SELECTEDVALUE ( World[World Group] ) = "Earth",
    CALCULATE ( MAX ( RefSolarSystem[RadiusEarth] ), RefSolarSystem[PlanetName] = "Earth" ),
    IF ( NOT ISBLANK ( SELECTEDVALUE ( World[World Key] ) ), CALCULATE ( MAX ( FactPlanet[RadiusEarth] ) ) )
)"""),
    ("World Size", """IF ( SELECTEDVALUE ( World[World Group] ) = "Earth", 150, 4 )"""),
    ("Worlds Subtitle", """VAR _far = COUNTROWS ( FILTER ( FactPlanet, FactPlanet[OrbitalPeriodDays] > 100000 && NOT ISBLANK ( FactPlanet[RadiusEarth] ) ) ) + 0
RETURN
    "Each method sees a different slice" & IF ( _far > 0, " (" & _far & " with orbits over 100,000 days off the chart)" )"""),
    ("Alt Worlds", """"Scatter on log axes: planet radius against orbital period by discovery method. Transit finds mostly close-in planets; radial velocity reaches longer orbits. Earth lies alone at long period and small radius.\""""),
]
SL = [
    ("Shortlist Title Line 1", f"""VAR _n = [Earth-like Planets All]
RETURN
    SWITCH ( _n, {sw}, FORMAT ( _n, "#,0" ) ) & " worlds pass the test.\""""),
    ("Shortlist Title Line 2", f"""VAR _n = [Earth-like Planets Sure All]
RETURN
    SWITCH ( _n, {sw}, FORMAT ( _n, "#,0" ) ) & " of them almost certainly.\""""),
    ("Shortlist Subtitle", """"Earth-like = rocky size (" & FORMAT ( [Rocky Min Radius], "0.0" ) & " to " & FORMAT ( [Rocky Max Radius], "0.0" )
    & " Earth radii), inside the star's conservative habitable zone, not disputed in the archive.\""""),
    ("Lens Subtitle", """SWITCH (
    SELECTEDVALUE ( 'Rank Lens'[LensOrder], 1 ),
    1, "Score = Earth Similarity × the chance that the planet truly qualifies",
    2, "Score = low edge of the Earth Similarity band",
    3, "Score = Earth Similarity at the catalogue values"
)"""),
    ("Likely Text", """VAR _p = [P Earth-like]
RETURN
    IF (
        NOT ISBLANK ( [Shortlist Rank] ),
        SWITCH ( TRUE (), _p >= [Certainty Cut-off], "✓ ", _p >= 0.5, "◐ ", "✗ " ) & FORMAT ( _p, "0%" )
    )"""),
    ("Found By", """SWITCH ( [Discovery Method], "Radial Velocity", "◆ Radial velocity", BLANK (), BLANK (), "● " & [Discovery Method] )"""),
    ("Caveat Short", """VAR _f = [Flags Text]
VAR _a = SUBSTITUTE ( _f, "Radius inferred from a minimum mass", "Radius from minimum mass" )
VAR _b = SUBSTITUTE ( _a, "Radius estimated from mass", "Radius from mass" )
VAR _c = SUBSTITUTE ( _b, "Habitable-zone model extrapolated for this star", "Zone model extrapolated" )
VAR _d = SUBSTITUTE ( _c, "Insolation without error bars · Mass is", "No sunlight error · mass is" )
RETURN SUBSTITUTE ( SUBSTITUTE ( _d, "an upper limit", "a limit" ), "No sunlight error · mass is a limit", "No sunlight error, mass limit" )"""),
    ("Rank 1 Tint", """IF ( [Shortlist Rank] = 1, "#3D4A2E", "#152436" )"""),
    ("Earth-like Number", """FORMAT ( COALESCE ( CALCULATE ( [Funnel Count], 'Funnel Step'[StepOrder] = 5 ), 0 ), "0" )"""),
    ("Band Start", "[ESI Low]"),
    ("Band Below Transit", 'IF ( [Discovery Method] = "Transit", MAX ( 0, [ESI] - 0.003 - [ESI Low] ) )'),
    ("Band Below RV", 'IF ( [Discovery Method] = "Radial Velocity", MAX ( 0, [ESI] - 0.003 - [ESI Low] ) )'),
    ("Band Tick", "IF ( NOT ISBLANK ( [ESI] ), 0.006 )"),
    ("Band Above Transit", 'IF ( [Discovery Method] = "Transit", MAX ( 0, [ESI High] - [ESI] - 0.003 ) )'),
    ("Band Above RV", 'IF ( [Discovery Method] = "Radial Velocity", MAX ( 0, [ESI High] - [ESI] - 0.003 ) )'),
    ("Alt Band", """VAR _n = [Earth-like Planets All]
RETURN
    "Range bars in rank order: the 1-sigma band of Earth Similarity for " & _n
        & " candidates, axis 0.5 to 1.0, where 1.0 is Earth. A dark tick marks the catalogue value. Widest band: "
        & CONCATENATEX ( TOPN ( 1, FILTER ( ALL ( FactPlanet ), FactPlanet[Box Group] = "Earth-like" ), [ESI High] - [ESI Low], DESC ), FactPlanet[PlanetName], ", " ) & ".\""""),
]
for n, e in SL:
    d = {"name": n, "expression": e.split("\n"), "displayFolder": "06 Shortlist page"}
    if n.startswith("Band"):
        d["formatString"] = "0.000"
    ms.append(d)
HS = [
    ("Sure Title Line 1", """VAR _s = CALCULATE ( [Quality Share], 'Quality Field'[FieldOrder] = 1, 'Quality State'[StateOrder] = 1 )
RETURN FORMAT ( _s, "0%" ) & " of the sizes are measured with error bars.\""""),
    ("Sure Title Line 2", """VAR _r = CALCULATE ( [Quality Share], 'Quality Field'[FieldOrder] = 1, 'Quality State'[StateOrder] = 1 )
VAR _m = CALCULATE ( [Quality Share], 'Quality Field'[FieldOrder] = 2, 'Quality State'[StateOrder] = 1 )
RETURN IF ( _m < _r, "Only ", "" ) & FORMAT ( _m, "0%" ) & " of the masses are.\""""),
    ("Scope Subtitle", """"Shown for: " & LOWER ( SELECTEDVALUE ( 'Quality Scope'[Scope], "All planets" ) ) & " (" & FORMAT ( [Quality Scope Rows], "#,0" ) & ")\""""),
    ("Error Subtitle", """"Half-width, % of value; " & LOWER ( SELECTEDVALUE ( 'Quality Scope'[Scope], "All planets" ) )"""),
    ("Error Axis Max", "1.3 * MAXX ( CROSSJOIN ( ALL ( 'Quality Field' ), ALL ( 'Error Stat' ) ), [Relative Error] )"),
    ("Box X", """VAR _x = SELECTEDVALUE ( FactPlanet[HZPosition] )
VAR _y = SELECTEDVALUE ( FactPlanet[RadiusEarth] )
RETURN IF ( NOT ISBLANK ( _x ) && _x >= -0.6 && _x <= 1.5 && _y >= 0.4 && _y <= 4, _x )"""),
    ("Box Y", """IF ( NOT ISBLANK ( [Box X] ), SELECTEDVALUE ( FactPlanet[RadiusEarth] ) )"""),
    ("Box Size", """IF ( NOT ISBLANK ( [Box X] ), IF ( SELECTEDVALUE ( FactPlanet[Box Group] ) = "Other planets", 4, 12 ) )"""),
    ("Box Count", """COUNTROWS ( FILTER ( FactPlanet, NOT ISBLANK ( FactPlanet[HZPosition] ) && FactPlanet[HZPosition] >= -0.6 && FactPlanet[HZPosition] <= 1.5
    && FactPlanet[RadiusEarth] >= 0.4 && FactPlanet[RadiusEarth] <= 4 ) ) + 0"""),
    ("Box Subtitle", """"Box: " & FORMAT ( [Rocky Min Radius], "0.0" ) & " to " & FORMAT ( [Rocky Max Radius], "0.0" ) & " Earth radii, inside the zone (" & FORMAT ( [Box Count], "#,0" ) & " planets nearby shown)\""""),
    ("Alt Box", """"Scatter: radius against position in the habitable zone for the " & FORMAT ( [Box Count], "#,0" )
    & " planets near the Earth-like box. The box, 0.5 to 1.6 Earth radii and inside the zone, holds " & [Earth-like Planets All] & " undisputed planets.\""""),
    ("Alt Quality", """VAR _r = CALCULATE ( [Quality Share], 'Quality Field'[FieldOrder] = 1, 'Quality State'[StateOrder] = 1 )
VAR _m = CALCULATE ( [Quality Share], 'Quality Field'[FieldOrder] = 2, 'Quality State'[StateOrder] = 1 )
RETURN "Stacked bars: how seven fields are known, " & LOWER ( SELECTEDVALUE ( 'Quality Scope'[Scope], "All planets" ) )
    & ". Measured with error bars: radius " & FORMAT ( _r, "0%" ) & ", mass " & FORMAT ( _m, "0%" ) & ".\""""),
    ("Alt Errors", """VAR _r = CALCULATE ( [Relative Error], 'Quality Field'[FieldOrder] = 1, 'Error Stat'[Percentile] = 0.5 )
VAR _m = CALCULATE ( [Relative Error], 'Quality Field'[FieldOrder] = 2, 'Error Stat'[Percentile] = 0.5 )
RETURN "Bars: median and 90th-percentile size of the error bars for seven fields. Median: radius " & FORMAT ( _r, "0.0%" ) & ", mass " & FORMAT ( _m, "0.0%" ) & ".\""""),
    ("Bump Subtitle", """[Stable Top 10] & " planets (thick lines) stay in the top 10 under all three lenses\""""),
]
for n, e in HS:
    d = {"name": n, "expression": e.split("\n"), "displayFolder": "07 How sure page"}
    if n.startswith("Box ") and n in ("Box X", "Box Y"):
        d["formatString"] = "0.00"
    ms.append(d)
SYS = "'System'[Sys StarKey] = _star"
CD = [
    ("Card Line 1", """SELECTEDVALUE ( FactPlanet[PlanetName], "Select one planet" )"""),
    ("Card Line 2", """VAR _p = FORMAT ( [P Earth-like], "0%" )
RETURN
    SWITCH (
        TRUE (),
        NOT HASONEVALUE ( FactPlanet[PlanetKey] ), "Open this page from a planet on the Shortlist.",
        [Is Earth-like], "Rank " & [Shortlist Rank] & " of " & [Earth-like Planets All] & ". " & _p & " likely to be Earth-like.",
        SELECTEDVALUE ( FactPlanet[IsControversial] ) = TRUE (), "Not ranked: disputed in the archive.",
        ISBLANK ( [P Earth-like] ), "Not ranked: too little data to judge.",
        "Not ranked. " & _p & " likely to be Earth-like."
    )"""),
    ("Card Subhead", """IF (
    HASONEVALUE ( FactPlanet[PlanetKey] ),
    MAXX (
        FactPlanet,
        VAR _d = RELATED ( DimStar[DistanceLy] )
        VAR _t = RELATED ( DimStar[StarTempK] )
        VAR _c = RELATED ( DimStar[SpectralClass] )
        RETURN
            "Orbits " & RELATED ( DimStar[StarName] ) & IF ( LEN ( _c ) = 1, ", a class " & _c & " star" )
                & IF ( NOT ISBLANK ( _t ), " at " & FORMAT ( _t, "0" ) & " K" )
                & IF ( NOT ISBLANK ( _d ), ", " & FORMAT ( _d, "#,0.0" ) & " light-years away" )
                & ". Found by " & LOWER ( RELATED ( DimDiscovery[DiscoveryMethod] ) ) & " in " & FactPlanet[DiscoveryYear] & "."
    ) & IF ( [Is Earth-like], " Ranked by " & LOWER ( SELECTEDVALUE ( 'Rank Lens'[Lens], "Confidence-weighted similarity" ) ) & "." )
)"""),
    ("Card Value", """SWITCH (
    SELECTEDVALUE ( 'Earth Compare'[MetricOrder] ),
    1, FORMAT ( [Planet Radius], "0.000" ),
    2, FORMAT ( SELECTEDVALUE ( FactPlanet[MassEarth] ), "#,0.000" ),
    3, FORMAT ( [Planet Insolation], "#,0.000" ),
    4, FORMAT ( SELECTEDVALUE ( FactPlanet[EquilibriumTempK] ), "#,0" ),
    5, FORMAT ( SELECTEDVALUE ( FactPlanet[OrbitalPeriodDays] ), "#,0.00" )
)"""),
    ("Card Unit", """SWITCH ( SELECTEDVALUE ( 'Earth Compare'[MetricOrder] ), 1, "Earth radii", 2, "Earth masses", 3, "× Earth's", 4, "K", 5, "days" )"""),
    ("Card Known", """VAR _m = SELECTEDVALUE ( 'Earth Compare'[MetricOrder] )
VAR _u = SWITCH ( _m, 1, SELECTEDVALUE ( FactPlanet[RadiusEarthUpper] ), 2, SELECTEDVALUE ( FactPlanet[MassEarthUpper] ), 3, SELECTEDVALUE ( FactPlanet[InsolationUpper] ), 4, SELECTEDVALUE ( FactPlanet[EquilibriumTempKUpper] ), 5, SELECTEDVALUE ( FactPlanet[OrbitalPeriodDaysUpper] ) )
VAR _l = ABS ( SWITCH ( _m, 1, SELECTEDVALUE ( FactPlanet[RadiusEarthLower] ), 2, SELECTEDVALUE ( FactPlanet[MassEarthLower] ), 3, SELECTEDVALUE ( FactPlanet[InsolationLower] ), 4, SELECTEDVALUE ( FactPlanet[EquilibriumTempKLower] ), 5, SELECTEDVALUE ( FactPlanet[OrbitalPeriodDaysLower] ) ) )
VAR _src = SWITCH ( _m, 1, SELECTEDVALUE ( FactPlanet[RadiusSource] ), 2, SELECTEDVALUE ( FactPlanet[MassSource] ) )
VAR _f = SWITCH ( _m, 4, "0.0", 5, "0.00000", "0.000" )
VAR _type = SELECTEDVALUE ( FactPlanet[MassType] )
VAR _bars = NOT ISBLANK ( _u ) && NOT ISBLANK ( _l ) && ( _u <> 0 || _l <> 0 )
RETURN
    SWITCH (
        TRUE (),
        NOT HASONEVALUE ( FactPlanet[PlanetKey] ), BLANK (),
        [Card Value] = "", "missing",
        _src IN { "Estimated", "Upper limit", "Lower limit" }, LOWER ( _src ),
        NOT _bars, "no error bars",
        FORMAT ( _u, "+" & _f ) & " / −" & FORMAT ( _l, _f ) & IF ( _m = 2 && _type IN { "Msini", "Msin(i)/sin(i)" }, ", minimum" )
    )"""),
    ("Sys Same Star", """VAR _star = SELECTEDVALUE ( FactPlanet[StarKey] )
RETURN HASONEVALUE ( FactPlanet[PlanetKey] ) && HASONEVALUE ( 'System'[Sys Key] ) && SELECTEDVALUE ( 'System'[Sys StarKey] ) = _star"""),
    ("Sys Radius", """IF ( [Sys Same Star], SELECTEDVALUE ( 'System'[Sys RadiusValue] ) )"""),
    ("Sys Sunlight", """IF ( [Sys Same Star], SELECTEDVALUE ( 'System'[Sys SunValue] ) )"""),
    ("Sys Zone", """VAR _z = SELECTEDVALUE ( 'System'[Sys ZoneText] )
RETURN IF ( [Sys Same Star], IF ( _z = "In zone", "✓ In zone", _z ) )"""),
    ("Sys Size", """IF ( [Sys Same Star], SELECTEDVALUE ( 'System'[Sys SizeText] ) )"""),
    ("Sys Tint", """IF ( [Sys Same Star] && SELECTEDVALUE ( 'System'[Sys Key] ) = SELECTEDVALUE ( FactPlanet[PlanetKey] ), "#2B4058", "#152436" )"""),
    ("Sys Position", f"""VAR _star = SELECTEDVALUE ( FactPlanet[StarKey] )
VAR _x = MAXX ( FILTER ( 'System', {SYS} ), 'System'[Sys Position Value] )
RETURN IF ( HASONEVALUE ( FactPlanet[PlanetKey] ) && HASONEVALUE ( 'System'[Sys Letter] ) && NOT ISBLANK ( _x ) && _x >= -1 && _x <= 2.5, _x )"""),
    ("Sys Y", """IF ( NOT ISBLANK ( [Sys Position] ), 0.5 )"""),
    ("Sys Dot Size", """IF ( NOT ISBLANK ( [Sys Position] ), IF ( SELECTEDVALUE ( 'System'[Sys Letter] ) = SELECTEDVALUE ( FactPlanet[PlanetLetter] ), 12, 4 ) )"""),
    ("Sys Colour", """IF ( SELECTEDVALUE ( 'System'[Sys Letter] ) = SELECTEDVALUE ( FactPlanet[PlanetLetter] ), "#FFD21F", "#A2C8F0" )"""),
    ("Sys Count", f"""VAR _star = SELECTEDVALUE ( FactPlanet[StarKey] )
RETURN COUNTROWS ( FILTER ( 'System', {SYS} ) ) + 0"""),
    ("Sys Shown", f"""VAR _star = SELECTEDVALUE ( FactPlanet[StarKey] )
RETURN COUNTROWS ( FILTER ( 'System', {SYS} && NOT ISBLANK ( 'System'[Sys Position Value] ) && 'System'[Sys Position Value] >= -1 && 'System'[Sys Position Value] <= 2.5 ) ) + 0"""),
    ("Sys Star", """IF ( HASONEVALUE ( FactPlanet[PlanetKey] ), MAXX ( FactPlanet, RELATED ( DimStar[StarName] ) ) )"""),
    ("Sys Title", """"The " & COALESCE ( [Sys Star], "planet's" ) & " system\""""),
    ("Sys Subtitle", """[Sys Count] & IF ( [Sys Count] = 1, " known planet", " known planets" ) & " around this star; this planet is tinted\""""),
    ("Zone Subtitle", """IF (
    ISBLANK ( [HZ Position] ) || [Sys Shown] = 0,
    "No position on this scale for this planet",
    [Sys Shown] & " of " & [Sys Count] & IF ( [Sys Count] = 1, " planet", " planets" ) & " of the star on this scale, by letter. Yellow = this planet."
        & IF ( CONCATENATEX ( FactPlanet, RELATED ( DimStar[HZModelRange] ) ) = "Extrapolated", " Zone edges extrapolated for this star." )
)"""),
    ("Compare Axis Max", "1.25 * MAX ( 1, MAXX ( ALL ( 'Earth Compare' ), [Ratio to Earth] ) )"),
    ("P Rule", """SWITCH ( SELECTEDVALUE ( 'Certainty Rule'[RuleOrder] ), 1, [P Rocky Size], 2, [P In Habitable Zone], 3, [P Earth-like] )"""),
    ("ESI Subtitle", """IF ( ISBLANK ( [ESI] ), "Earth Similarity not available", FORMAT ( [ESI], "0.000" ) & IF ( NOT ISBLANK ( [ESI Low] ), " (1σ band " & FORMAT ( [ESI Low], "0.000" ) & " to " & FORMAT ( [ESI High], "0.000" ) & ")" ) )
    & IF ( [Flags Text] <> "", ". Caveat: " & [Flags Text] )"""),
    ("Alt Card Values", """"Table: radius, mass, sunlight, temperature and year length of " & [Card Line 1] & ", with error bars. Radius " & FORMAT ( [Planet Radius], "0.00" ) & " Earth radii, sunlight " & FORMAT ( [Planet Insolation], "0.00" ) & " times Earth's.\""""),
    ("Alt Card Zone", """"Strip: planets of " & [Sys Star] & " by position in the habitable zone, 0 hot edge, 1 cold edge. " & [Card Line 1] & IF ( ISBLANK ( [HZ Position] ), " has no position.", " sits at " & FORMAT ( [HZ Position], "0.00" ) & "." )"""),
    ("Alt Card Compare", """"Bars: " & [Card Line 1] & " relative to Earth. Radius " & CALCULATE ( FORMAT ( [Ratio to Earth], "0.00" ), 'Earth Compare'[MetricOrder] = 1 ) & ", sunlight " & CALCULATE ( FORMAT ( [Ratio to Earth], "0.00" ), 'Earth Compare'[MetricOrder] = 3 ) & ", year length " & CALCULATE ( FORMAT ( [Ratio to Earth], "0.000" ), 'Earth Compare'[MetricOrder] = 5 ) & " times Earth's.\""""),
    ("Alt Card Certainty", """"Bars: chance of rocky size " & FORMAT ( [P Rocky Size], "0%" ) & ", in the habitable zone " & FORMAT ( [P In Habitable Zone], "0%" ) & ", both " & FORMAT ( [P Earth-like], "0%" ) & ".\""""),
    ("Alt Card ESI", """"Range bar: Earth Similarity of " & [Card Line 1] & ": " & FORMAT ( [ESI], "0.000" ) & ", band " & FORMAT ( [ESI Low], "0.000" ) & " to " & FORMAT ( [ESI High], "0.000" ) & ".\""""),
    ("Alt Card System", """"Table of the " & [Sys Count] & " known planets of " & [Sys Star] & " with radius, sunlight, zone and size class.\""""),
]
for n, e in CD:
    d = {"name": n, "expression": e.split("\n"), "displayFolder": "08 Planet card page"}
    f = {"Sys Radius": "0.000", "Sys Sunlight": "#,0.000", "Sys Position": "0.00", "P Rule": "0%"}.get(n)
    if f:
        d["formatString"] = f
    ms.append(d)
for n, e in EXTRA:
    d = {"name": n, "expression": e.split("\n"), "displayFolder": "02 Census page"}
    if n in ("World Period", "World Radius"):
        d["formatString"] = "#,0.##"
    ms.append(d)
ms.append({"name": "Method Share", "expression": "[Share of Planets]", "displayFolder": "02 Census page",
           "formatStringDefinition": {"expression": "\"0.0%\" & \"\"\"   \" & FORMAT ( [Planets], \"#,0\" ) & \"\"\"\""}})

TYPES = {"i": ("int64", "Int64.Type"), "f": ("double", "type number"), "s": ("string", "type text"), "b": ("boolean", "type logical")}


def kind(vals):
    v = [x for x in vals if x != ""]
    if set(v) <= {"True", "False"}:
        return "b"
    for k, t in (("i", int), ("f", float)):
        try:
            [t(x) for x in v]
            return k
        except ValueError:
            pass
    return "s"


tables = []
for t in ["FactPlanet", "DimStar", "DimDiscovery", "DimYear", "RefSolarSystem"]:
    rows = list(csv.DictReader(open(os.path.join(SRC, "data", t + ".csv"), encoding="utf-8")))
    cols, mt = [], []
    for c in rows[0]:
        k = kind([r[c] for r in rows])
        cols.append({"name": c, "dataType": TYPES[k][0], "sourceColumn": c, "summarizeBy": "none"})
        mt.append(f'{{"{c}", {TYPES[k][1]}}}')
    num = [f'"{c["name"]}"' for c in cols if c["dataType"] != "string"]
    tables.append({"name": t, "columns": cols, "partitions": [{"name": t, "mode": "import", "source": {"type": "m", "expression": [
        "let", f'    Source = Csv.Document(File.Contents(DataFolder & "{t}.csv"), [Delimiter=",", Columns={len(cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        "    Blanks = Table.ReplaceValue(Headers, \"\", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),",
        '    Infinity = ' + ('Table.TransformColumns(Blanks, {{"HZPosition", each if _ = "inf" then #infinity else _, type any}})' if t == "FactPlanet" else 'Blanks') + ',',
        '    Typed = Table.TransformColumnTypes(Infinity, {' + ", ".join(mt) + '}, "en-US")', "in", "    Typed"]}}]})
T = {t["name"]: t for t in tables}
T["FactPlanet"]["measures"] = ms


def calc_col(table, name, expr, typ="string", sort=None, hidden=False):
    c = {"type": "calculated", "name": name, "dataType": typ, "expression": expr.split("\n"), "summarizeBy": "none"}
    if sort:
        c["sortByColumn"] = sort
    if hidden:
        c["isHidden"] = True
    T[table]["columns"].append(c)


blocks = re.split(r"\n\n+", re.sub(r"(?m)^//.*\n", "", partA).strip())
sorts = {"Lens": "LensOrder", "Step": "StepOrder", "Field": "FieldOrder", "State": "StateOrder", "Scope": "ScopeOrder", "Metric": "MetricOrder", "Statistic": "Percentile"}
for b in blocks:
    name, expr = b.split(" =\n", 1)
    name = name.strip()
    if name in ("Method Group", "Method Group Short"):
        calc_col("DimDiscovery", name, expr, sort=name + " Order")
        order = ('SWITCH ( DimDiscovery[DiscoveryMethod], "Transit", 1, "Radial Velocity", 2, "Microlensing", 3, "Imaging", 4, 5 )'
                 if name == "Method Group" else 'SWITCH ( DimDiscovery[DiscoveryMethod], "Transit", 1, "Radial Velocity", 2, 3 )')
        calc_col("DimDiscovery", name + " Order", order, "int64", hidden=True)
    elif name == "Box Group":
        calc_col("FactPlanet", name, expr, sort="Box Group Order")
        order = expr.replace('"Earth-like",', "4,").replace('"Disputed (watch list)"', "3").replace('"Near miss: error bars reach the box"', "2").replace('"Other planets"', "1")
        calc_col("FactPlanet", "Box Group Order", order, "int64", hidden=True)
    else:
        cs = re.findall(r'"([\w ]+)", (STRING|INTEGER|DOUBLE)', expr) or [("Shortlist Size", "INTEGER")]
        ty = {"STRING": "string", "INTEGER": "int64", "DOUBLE": "double"}
        tables.append({"name": name, "columns": [
            {"type": "calculatedTableColumn", "name": c, "dataType": ty[k], "isNameInferred": True, "isDataTypeInferred": True, "sourceColumn": f"[{c}]", "summarizeBy": "none",
             **({"sortByColumn": sorts[c]} if c in sorts else {})} for c, k in cs],
            "partitions": [{"name": name, "mode": "import", "source": {"type": "calculated", "expression": expr.split("\n")}}]})
calc_col("DimDiscovery", "Method Bar", 'IF (\n    DimDiscovery[DiscoveryMethod] IN { "Transit", "Radial Velocity", "Microlensing", "Imaging", "Transit Timing Variations" },\n    DimDiscovery[DiscoveryMethod],\n    "6 other methods"\n)', sort="Method Bar Order")
calc_col("DimDiscovery", "Method Bar Order", 'SWITCH ( DimDiscovery[DiscoveryMethod], "Transit", 1, "Radial Velocity", 2, "Microlensing", 3, "Imaging", 4, "Transit Timing Variations", 5, 6 )', "int64", hidden=True)
WORLD = '''UNION (
    SELECTCOLUMNS (
        FILTER ( FactPlanet, NOT ISBLANK ( FactPlanet[OrbitalPeriodDays] ) && NOT ISBLANK ( FactPlanet[RadiusEarth] ) ),
        "World Key", FactPlanet[PlanetKey],
        "World Name", FactPlanet[PlanetName],
        "World Group", RELATED ( DimDiscovery[Method Group Short] ),
        "World Order", RELATED ( DimDiscovery[Method Group Short Order] )
    ),
    ROW ( "World Key", 0, "World Name", "Earth", "World Group", "Earth", "World Order", 4 )
)'''
tables.append({"name": "World", "columns": [
    {"type": "calculatedTableColumn", "name": c, "dataType": k, "isNameInferred": True, "isDataTypeInferred": True, "sourceColumn": f"[{c}]", "summarizeBy": "none",
     **({"sortByColumn": "World Order"} if c == "World Group" else {})}
    for c, k in [("World Key", "int64"), ("World Name", "string"), ("World Group", "string"), ("World Order", "int64")]],
    "partitions": [{"name": "World", "mode": "import", "source": {"type": "calculated", "expression": WORLD.split("\n")}}]})
SYSTEM = """SELECTCOLUMNS (
    FactPlanet,
    "Sys Key", FactPlanet[PlanetKey],
    "Sys Name", FactPlanet[PlanetName],
    "Sys StarKey", FactPlanet[StarKey],
    "Sys Letter", FactPlanet[PlanetLetter],
    "Sys Position Value", IF ( FactPlanet[HZPosition] < 1000, FactPlanet[HZPosition] ),
    "Sys RadiusValue", FactPlanet[RadiusEarth],
    "Sys SunValue", FactPlanet[Insolation],
    "Sys ZoneText", FactPlanet[HZStatus],
    "Sys SizeText", FactPlanet[SizeClass]
)"""
RULE = """DATATABLE (
    "Rule", STRING, "RuleOrder", INTEGER,
    { { "Rocky size", 1 }, { "In habitable zone", 2 }, { "Both: Earth-like", 3 } }
)"""
for tn, ex, cs in [("System", SYSTEM, [("Sys Key", "int64"), ("Sys Name", "string"), ("Sys StarKey", "int64"), ("Sys Letter", "string"), ("Sys Position Value", "double"), ("Sys RadiusValue", "double"), ("Sys SunValue", "double"), ("Sys ZoneText", "string"), ("Sys SizeText", "string")]),
                   ("Certainty Rule", RULE, [("Rule", "string"), ("RuleOrder", "int64")])]:
    tables.append({"name": tn, "columns": [{"type": "calculatedTableColumn", "name": c, "dataType": k, "isNameInferred": True, "isDataTypeInferred": True, "sourceColumn": f"[{c}]", "summarizeBy": "none",
        **({"sortByColumn": "RuleOrder"} if c == "Rule" else {})} for c, k in cs],
        "partitions": [{"name": tn, "mode": "import", "source": {"type": "calculated", "expression": ex.split("\n")}}]})
rel = [("FactPlanet", "StarKey", "DimStar", "StarKey"), ("FactPlanet", "DiscoveryKey", "DimDiscovery", "DiscoveryKey"), ("FactPlanet", "DiscoveryYear", "DimYear", "Year"), ("FactPlanet", "PlanetKey", "World", "World Key")]
data_dir = os.path.join(os.path.abspath(SRC), "data") + "\\"
w(f"{NAME}.SemanticModel/model.bim", {"name": NAME, "compatibilityLevel": 1605, "model": {
    "culture": "en-US", "sourceQueryCulture": "en-US", "defaultPowerBIDataSourceVersion": "powerBI_V3", "discourageImplicitMeasures": False,
    "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
    "tables": tables,
    "relationships": [{"name": f"rel{i}", "fromTable": a, "fromColumn": b, "toTable": c, "toColumn": d} for i, (a, b, c, d) in enumerate(rel)],
    "expressions": [{"name": "DataFolder", "kind": "m", "expression": f'"{data_dir}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'}],
    "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]}})
w(f"{NAME}.SemanticModel/definition.pbism", {"version": "4.0", "settings": {}})
w(f"{NAME}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": False}})

# ------------------------------------------------------------------ report
R = f"{NAME}.Report"
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
w(f"{R}/definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
w(f"{R}/definition/version.json", {"$schema": SCH + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
theme = json.load(open(os.path.join(SRC, "second_earth_theme_night.json"), encoding="utf-8"))
w(f"{R}/StaticResources/RegisteredResources/second_earth_theme.json", theme)
w(f"{R}/definition/report.json", {"$schema": SCH + "report/1.0.0/schema.json",
    "themeCollection": {"customTheme": {"name": "second_earth_theme.json", "reportVersionAtImport": "5.59", "type": "RegisteredResources"}},
    "layoutOptimization": "None",
    "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "second_earth_theme.json", "path": "second_earth_theme.json", "type": "CustomTheme"}]}],
    "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized"}})


def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}L"
    elif isinstance(v, float):
        s = f"{v:g}D"
    else:
        s = "'" + v.replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def col(h):
    return {"solid": {"color": lit(h)}}


def meas(n):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "FactPlanet"}}, "Property": n}}


def column(t, c):
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}


def fx(n):
    return {"expr": meas(n)}


def o(selector=None, **p):
    d = {"properties": p}
    if selector:
        d["selector"] = selector
    return [d]


SANS = "'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif"
SEMI = "'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif"
GEO = "Georgia"


def pm(n, disp=None):
    d = {"field": meas(n), "queryRef": f"FactPlanet.{n}", "nativeQueryRef": n}
    if disp:
        d["displayName"] = disp
    return d


def pc(t, c, disp=None):
    d = {"field": column(t, c), "queryRef": f"{t}.{c}", "nativeQueryRef": c, "active": True}
    if disp:
        d["displayName"] = disp
    return d


def val_sel(t, c, v):
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": column(t, c), "Right": {"Literal": {"Value": "'" + v.replace("'", "''") + "'"}}}}}]}


count = 0


def visual(page, name, pos, vtype, query=None, objects=None, vco=None, tab=0, alt=None, filters=None, sort=None):
    global count
    count += 1
    x, y, wd, h = pos
    vco = dict(vco or {})
    vco.setdefault("background", o(show=False))
    vco.setdefault("border", o(show=False))
    vco.setdefault("title", o(show=False))
    vco.setdefault("visualHeader", o(show=False))
    vco.setdefault("padding", o(top=0.0, bottom=0.0, left=0.0, right=0.0))
    if alt is not None:
        vco["general"] = o(altText=alt if isinstance(alt, dict) else lit(alt))
    v = {"visualType": vtype, "drillFilterOtherVisuals": True, "visualContainerObjects": vco}
    if query:
        v["query"] = {"queryState": {r: {"projections": p} for r, p in query.items()}}
        if sort:
            v["query"]["sortDefinition"] = {"sort": sort, "isDefaultSort": False}
    if objects:
        v["objects"] = objects
    d = {"$schema": SCH + "visualContainer/1.0.0/schema.json", "name": name,
         "position": {"x": x, "y": y, "z": count * 1000, "height": h, "width": wd, "tabOrder": 5000 - tab}, "visual": v}
    if tab < 0:
        d["position"]["tabOrder"] = -1
    if filters:
        d["filterConfig"] = {"filters": filters}
    w(f"{R}/definition/pages/{page}/visuals/{name}/visual.json", d)


# fix value types inside `o` calls
_o = o


def o(selector=None, **p):  # noqa: F811
    q = {}
    for k, v in p.items():
        q[k] = v if isinstance(v, dict) else lit(v)
    return _o(selector, **q)


def rect(page, name, pos, fill, radius=0):
    visual(page, name, pos, "shape", objects={
        "shape": o(tileShape="rectangleRounded" if radius else "rectangle", **({"roundEdge": radius} if radius else {})),
        "fill": o({"id": "default"}, show=True, fillColor=col(fill), transparency=0.0),
        "outline": o(show=False)}, tab=-1)


TEXT_ALT = {"eyebrow": "Section label", "source": "Data source and freeze date", "subhead": "Definition or context for this page", "answer_head": "Last step of the funnel", "answer_num": "Number of Earth-like planets in the selection", "take_head": "Heading of the takeaway box",
    "take_1": "Takeaway, first sentence", "take_2": "Takeaway, second sentence", "lens_note": "How the selected ranking method works", "legend": "Legend for the table and the range chart",
    "tradeoff": "Conclusion for the board", "scope_note": "What the selector changes", "rules_head": "Heading of the missing-data box", "rule_0": "Rule for missing values", "rule_1": "Missing error bars on the shortlist",
    "rule_2": "Check for hidden candidates", "rule_3": "Caveat about the certainty columns", "rule_4": "Why similarity alone misleads", "nav_text": "Current page: Planet card"}


def text(page, name, pos, title, size, color, font=SANS, tab=0, sub=None, subcolor=None, subsize=None, subfont=None, bold=False):
    """text as a container title (bindable to a measure) on a transparent shape; a screen reader gets the title, then the alt text"""
    size = max(size, 11)
    alt = sub if sub is not None else TEXT_ALT[name]
    t = dict(show=True, text=title if isinstance(title, dict) else lit(title), fontSize=float(size), fontColor=col(color), fontFamily=font, titleWrap=True, alignment="left", bold=bold)
    vco = {"title": o(**t)}
    if sub is not None:
        vco["subTitle"] = o(show=True, text=sub if isinstance(sub, dict) else lit(sub), fontSize=float(subsize or size), fontColor=col(subcolor or color), fontFamily=subfont or font, titleWrap=True, alignment="left")
        vco["spacing"] = o(customizeSpacing=True, spaceBelowTitle=2.0)
    visual(page, name, pos, "shape", objects={"shape": o(tileShape="rectangle"), "fill": o(show=False), "outline": o(show=False)},
           vco=vco, tab=tab, alt=alt)


def panel(title, sub):
    return {"background": o(show=True, color=col(PANEL), transparency=0.0),
            "border": o(show=True, color=col(LINE), radius=6),
            "title": o(show=True, text=title, fontSize=15.0, fontColor=col(INK), fontFamily=SEMI, alignment="left"),
            "subTitle": o(show=True, text=sub, titleWrap=True, fontSize=11.0, fontColor=col(SUB), fontFamily=SANS, alignment="left"),
            "padding": o(top=16.0, bottom=10.0, left=22.0, right=18.0)}


PAGES = [("census", "01   Census"), ("shortlist", "02   Shortlist"), ("certainty", "03   How sure are we?"), ("card", "Planet card")]


def frame(pid, n, eyebrow):
    rect(pid, "rail", (0, 0, 252, 1080), RAIL)
    text(pid, "brand", (28, 32, 210, 72), "Second Earth", 18, INK, GEO, 50, "Telescope target selection", LGREEN, 11, SANS)
    visual(pid, "navigator", (0, 124, 252, 156), "pageNavigator", objects={
        "layout": o(orientation=1, cellPadding=0), "pages": o(showHiddenPages=False, showTooltipPages=False),
        "fill": o({"id": "default"}, show=True, fillColor=col(RAIL), transparency=0.0) + o({"id": "selected"}, show=True, fillColor=col(NAVSEL), transparency=0.0) + o({"id": "hover"}, show=True, fillColor=col(NAVHOV), transparency=0.0),
        "text": o({"id": "default"}, show=True, fontColor=col(LGREEN), fontSize=12.0, fontFamily=SANS, horizontalAlignment="left", leftMargin=28) + o({"id": "selected"}, show=True, fontColor=col(INK), bold=True, fontSize=12.0, horizontalAlignment="left", leftMargin=28),
        "outline": o(show=False) + sum([o({"id": i}, show=False, lineColor=col(RAIL), transparency=100.0, weight=0.0) for i in ("default", "selected", "hover", "pressed")], []),
        "accentBar": o({"id": "default"}, show=False) + o({"id": "selected"}, show=False)},
        tab=100, alt="Page navigation: Census, Shortlist, How sure are we?")
    rect(pid, "navbar", (0, 124 + 52 * n, 6, 52), YEL)
    text(pid, "source", (28, 1000, 206, 56), fx("Source Text"), 10, LGREEN, tab=1300)
    text(pid, "eyebrow", (292, 26, 1400, 22), eyebrow, 10, EYE, SEMI, 10)


def page(pid, name):
    extra = {}
    if pid == "card":
        fld = column("FactPlanet", "PlanetName")
        extra = {"type": "Drillthrough", "visibility": "HiddenInViewMode",
            "pageBinding": {"name": "cardBinding", "type": "Drillthrough", "referenceScope": "Default", "parameters": [{"name": "Param_planet", "boundFilter": "planetFilter", "fieldExpr": fld}]},
            "filterConfig": {"filters": [{"name": "planetFilter", "field": fld, "type": "Categorical", "howCreated": "Drillthrough", "filter": {"Version": 2, "From": [{"Name": "f", "Entity": "FactPlanet", "Type": 0}],
                "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": "PlanetName"}}], "Values": [[{"Literal": {"Value": "'TRAPPIST-1 e'"}}]]}}}]}}]}}
    w(f"{R}/definition/pages/{pid}/page.json", {**extra, "$schema": SCH + "page/1.0.0/schema.json", "name": pid, "displayName": name, "displayOption": "FitToPage", "height": 1080, "width": 1920,
        "objects": {"background": o(color=col(PAGE), transparency=0.0), "outspace": o(color=col(RAIL), transparency=0.0)}})


w(f"{R}/definition/pages/pages.json", {"$schema": SCH + "pagesMetadata/1.0.0/schema.json", "pageOrder": [p for p, _ in PAGES], "activePageName": "census"})
for p, n in PAGES:
    page(p, n)

P = "census"
frame(P, 0, "01 CENSUS · for everyone")
text(P, "headline", (292, 46, 1500, 112), fx("Census Title Line 1"), 30, INK, GEO, 20, fx("Census Title Line 2"), YEL, 30, GEO)

rect(P, "rail_rule", (28, 352, 196, 1), LINE)
visual(P, "era_slicer", (3, 372, 246, 142), "slicer", {"Values": [pc("DimYear", "Era")]}, {
    "data": o(mode="Basic"),
    "selection": o(selectAllCheckboxEnabled=True, singleSelect=True),
    "header": o(show=True, text="Discovery era", fontColor=col(DARK), textSize=11.0, fontFamily=SANS),
    "items": o(fontColor=col(DARK), textSize=11.0, fontFamily=SANS, padding=3)},
    vco={"background": o(show=True, color=col(CARD), transparency=0.0), "border": o(show=True, color=col(CARD), radius=6), "padding": o(top=6.0, bottom=6.0, left=0.0, right=0.0)}, tab=150, alt="Slicer: discovery era. Pick one era to filter the whole page.",
    sort=[{"field": column("DimYear", "Era"), "direction": "Ascending"}])

kp = [("Planets", "planets"), ("Host Stars", "host stars"), ("Multi-planet Systems", "stars with several planets"), ("Planets Within 100 ly", "planets within 100 light-years"), ("Nearest Distance (ly)", "to the nearest planet")]
visual(P, "kpis", (284, 160, 1608, 76), "cardVisual", {"Data": [pm(a, b) for a, b in kp]}, {
    "value": o({"id": "default"}, fontFamily=GEO, fontSize=24.0, fontColor=col(INK), horizontalAlignment="left", labelDisplayUnits=1.0),
    "label": o({"id": "default"}, show=True, position="belowValue", fontFamily=SANS, fontSize=11.0, fontColor=col(SUB), horizontalAlignment="left"),
    "fillCustom": o({"id": "default"}, show=False), "outline": o({"id": "default"}, show=False),
    "accentBar": o({"id": "default"}, show=False), "shadowCustom": o({"id": "default"}, show=False),
    "divider": o({"id": "default"}, show=False),
    "cardCalloutArea": o(show=False, backgroundShow=False, backgroundTransparency=100.0) + o({"id": "default"}, show=True, backgroundShow=False, backgroundTransparency=100.0, backgroundFillColor=col(PAGE)),
    "padding": o({"id": "default"}, paddingUniform=4, paddingSelection="Uniform"),
    "layout": o(columnCount=5, cellPadding=8)}, tab=200, alt="Key figures: planets, host stars, stars with several planets, planets within 100 light-years, distance to the nearest planet.")

axis = dict(labelColor=col(SUB), fontSize=11.0, fontFamily=SANS)
visual(P, "timeline", (276, 244, 900, 412), "columnChart",
       {"Category": [pc("DimYear", "Year")], "Series": [pc("DimDiscovery", "Method Group")], "Y": [pm("Planets")], "Tooltips": [pm("Planets Cumulative", "Planets known by then")]},
       {"legend": o(show=True, position="Top", showTitle=False, fontSize=11.0, labelColor=col(SUB)),
        "categoryAxis": o(show=True, showAxisTitle=False, axisType="Scalar", start=1991.0, end=2027.0, **axis),
        "valueAxis": o(show=True, showAxisTitle=True, axisStyle="showTitleOnly", titleText="planets per year", titleColor=col(SUB), titleFontSize=11.0, gridlineColor=col(LINE), gridlineStyle="dotted", labelDisplayUnits=1.0, **axis),
        "layout": o(ribbonGapSize=1),
        "labels": o(show=False),
        "dataPoint": sum([o(val_sel("DimDiscovery", "Method Group", g), fill=col(c)) for g, c in [("Transit", OLIVE), ("Radial Velocity", BLUE), ("Microlensing", RASP), ("Imaging", OCHRE), ("Other (7 methods)", NEUT)]], [])},
       panel("When were they found?", fx("Timeline Subtitle")), tab=300, alt=fx("Alt Discovery Timeline"))

visual(P, "methods", (1192, 244, 700, 412), "clusteredBarChart",
       {"Category": [pc("DimDiscovery", "Method Bar")], "Y": [pm("Method Share", "Share of planets")], "Tooltips": [pm("Planets")]},
       {"categoryAxis": o(show=True, showAxisTitle=False, maxMarginFactor=40, labelColor=col(INK), fontSize=12.0, fontFamily=SANS, concatenateLabels=False),
        "valueAxis": o(show=False, gridlineShow=False, start=0.0, end=1.2),
        "labels": o(show=True, color=col(INK), fontSize=12.0, fontFamily=SANS, labelPosition="OutsideEnd", labelDisplayUnits=1.0),
        "dataPoint": o(defaultColor=col(OLIVE)) + o(val_sel("DimDiscovery", "Method Bar", "6 other methods"), fill=col(NEUT)),
        "legend": o(show=False)},
       panel("How were they found?", "Share of all planets and number of planets, by discovery method"), tab=400, alt=fx("Alt Methods"),
       sort=[{"field": column("DimDiscovery", "Method Bar"), "direction": "Ascending"}])

WG = lambda v: val_sel("World", "World Group", v)
wcol = [("Transit", OLIVE, "circle"), ("Radial Velocity", BLUE, "diamond"), ("Other methods", NEUT, "triangle"), ("Earth", YEL, "square")]
visual(P, "worlds", (276, 672, 700, 384), "scatterChart",
       {"Category": [pc("World", "World Name", "Planet")], "Series": [pc("World", "World Group")], "X": [pm("World Period", "Orbital period, days")], "Y": [pm("World Radius", "Earth radii")], "Size": [pm("World Size")]},
       {"legend": o(show=True, position="TopRight", showTitle=False, fontSize=11.0, labelColor=col(SUB)),
        "categoryAxis": o(show=True, axisScale="log", logAxisScale=True, start=0.1, end=100000.0, showAxisTitle=True, titleText="orbital period, days", titleColor=col(SUB), titleFontSize=11.0, labelDisplayUnits=1.0, gridlineShow=False, **axis),
        "valueAxis": o(show=True, axisScale="log", logAxisScale=True, start=0.2, end=40.0, showAxisTitle=True, titleText="Earth radii", titleColor=col(SUB), titleFontSize=11.0, gridlineColor=col(LINE), labelDisplayUnits=1.0, **axis),
        "bubbles": o(bubbleSize=-20, markerShape="circle") + sum([o(WG(g), markerShape=m) for g, _, m in wcol], []),
        "fillPoint": o(show=True),
        "dataPoint": sum([o(WG(g), fill=col(c), transparency=0.0 if g == "Earth" else 45.0) for g, c, _ in wcol], []),
        "markers": o(borderShow=False),
        "categoryLabels": o(show=False) + o(WG("Earth"), show=True, color=col(YEL), fontSize=12.0),
        "y1AxisReferenceLine": o({"id": "1"}, show=True, displayName="rocky-size limit", value={"expr": meas("Rocky Max Radius")}, lineColor=col(SUB), style="dashed", width=1.0, transparency=0.0, dataLabelShow=True, dataLabelText="Name", dataLabelColor=col(SUB), dataLabelHorizontalPosition="right", dataLabelVerticalPosition="above"),
        }, panel("What kinds of worlds?", fx("Worlds Subtitle")), tab=500, alt=fx("Alt Worlds"))

ff = [{"name": "funnelsteps", "field": column("Funnel Step", "StepOrder"), "type": "Advanced", "filter": {"Version": 2, "From": [{"Name": "f", "Entity": "Funnel Step", "Type": 0}],
       "Where": [{"Condition": {"Comparison": {"ComparisonKind": 4, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": "StepOrder"}}, "Right": {"Literal": {"Value": "4L"}}}}}]}}]
FS = lambda v: val_sel("Funnel Step", "Step", v)
visual(P, "funnel", (992, 672, 470, 384), "funnel", {"Category": [pc("Funnel Step", "Step")], "Y": [pm("Funnel Count")]},
       {"categoryAxis": o(show=True, color=col(INK), labelColor=col(INK), fontSize=11.0, fontFamily=SANS),
        "labels": o(show=True, color=col(INK), fontSize=12.0, labelPosition="OutsideEnd", labelDisplayUnits=1.0, funnelLabelStyle="Data value"),
        "percentBarLabel": o(show=False),
        "dataPoint": o(defaultColor=col(GREY))},
       {**panel("How few are like Earth?", "From every known planet to the shortlist"), "padding": o(top=16.0, bottom=84.0, left=22.0, right=18.0)}, tab=600, alt=fx("Alt Funnel"), filters=ff,
       sort=[{"field": column("Funnel Step", "Step"), "direction": "Ascending"}])

rect(P, "answer_bg", (1002, 980, 450, 66), YEL, 10)
text(P, "answer_head", (1020, 998, 130, 32), "Earth-like", 13, DARK, SEMI, 610)
text(P, "answer_num", (1160, 978, 180, 66), fx("Earth-like Number"), 34, DARK, SEMI, 620)
visual(P, "take_bg", (1478, 672, 414, 384), "shape", objects={"shape": o(tileShape="rectangle"), "fill": o(show=False), "outline": o(show=False)}, vco={"background": o(show=True, color=col(TAKE), transparency=0.0), "border": o(show=True, color=col(TAKE), radius=6)}, tab=-1)
text(P, "take_head", (1502, 694, 366, 26), "THE TAKEAWAY", 10, INK, SEMI, 690)
text(P, "take_1", (1502, 728, 366, 110), fx("Takeaway Line 1"), 15, INK, GEO, 700)
text(P, "take_2", (1502, 826, 366, 140), fx("Takeaway Line 2"), 15, INK, GEO, 710)
visual(P, "go_shortlist", (1502, 984, 366, 52), "actionButton", objects={
    "icon": o({"id": "default"}, shapeType="blank", show=False),
    "text": o(show=True) + o({"id": "default"}, text="See the shortlist →", fontColor=col(DARK), fontSize=13.0, fontFamily=SEMI, horizontalAlignment="center", verticalAlignment="middle"),
    "fill": o(show=True) + o({"id": "default"}, fillColor=col(YEL), transparency=0.0),
    "outline": o(show=False), "shape": o(tileShape="rectangleRounded", roundEdge=10)},
    vco={"visualLink": o(show=True, type="PageNavigation", navigationSection="shortlist")}, tab=800, alt="Button: go to the Shortlist page")

P = "shortlist"
frame(P, 1, "02 SHORTLIST · for the board")
text(P, "headline", (292, 46, 1500, 112), fx("Shortlist Title Line 1"), 30, INK, GEO, 20, fx("Shortlist Title Line 2"), YEL, 30, GEO)
text(P, "subhead", (292, 154, 1500, 26), fx("Shortlist Subtitle"), 12, SUB, SANS, 30)
rect(P, "rail_rule", (28, 352, 196, 1), LINE)
LENS = "Confidence-weighted similarity"
visual(P, "lens_slicer", (3, 372, 246, 118), "slicer", {"Values": [pc("Rank Lens", "Lens")]}, {
    "data": o(mode="Basic"),
    "general": [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "r", "Entity": "Rank Lens", "Type": 0}], "Where": [{"Condition": {"In": {
        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "r"}}, "Property": "Lens"}}], "Values": [[{"Literal": {"Value": "'" + LENS + "'"}}]]}}}]}}}}],
    "selection": o(selectAllCheckboxEnabled=False, singleSelect=True, strictSingleSelect=True),
    "header": o(show=True, text="Rank by", fontColor=col(DARK), textSize=11.0, fontFamily=SANS),
    "items": o(fontColor=col(DARK), textSize=11.0, fontFamily=SANS, padding=3)},
    vco={"background": o(show=True, color=col(CARD), transparency=0.0), "border": o(show=True, color=col(CARD), radius=6), "padding": o(top=6.0, bottom=6.0, left=0.0, right=0.0)}, tab=150, alt="Slicer: rank the planets by confidence-weighted, cautious or central similarity.")
text(P, "lens_note", (28, 508, 200, 110), fx("Lens Subtitle"), 10, LGREEN, SANS, 160)


def only18():
    return [{"name": "onlyshort", "field": column("FactPlanet", "Box Group"), "type": "Categorical", "filter": {"Version": 2, "From": [{"Name": "f", "Entity": "FactPlanet", "Type": 0}],
        "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": "Box Group"}}], "Values": [[{"Literal": {"Value": "'Earth-like'"}}]]}}}]}}]


COLS = [("m", "Shortlist Rank", "#", 46), ("c", "PlanetName", "Planet", 168), ("m", "Distance (ly)", "Light-years", 100), ("m", "Found By", "Found by", 148), ("m", "Suitability Score", "Score", 150),
        ("m", "Likely Text", "Likely Earth-like", 128), ("m", "Rank Range Text", "Rank range", 98), ("m", "Caveat Short", "Caveat", 234)]
vals = [pc("FactPlanet", n, d) if k == "c" else pm(n, d) for k, n, d, _ in COLS]
vals = [{k: v for k, v in x.items() if k != "active"} for x in vals]  # "active" blanks a tableEx


def Q(n):
    return {"metadata": f"FactPlanet.{n}"}


def wild(n):
    return {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"FactPlanet.{n}"}


tint = [{"properties": {"backColor": {"solid": {"color": {"expr": meas("Rank 1 Tint")}}}}, "selector": wild(n)} for _, n, _, _ in COLS]
bar = {"positiveColor": col(GREY), "negativeColor": col(GREY), "axisColor": col(PANEL), "reverseDirection": lit(False), "hideText": lit(False), "minValue": lit(0.0), "maxValue": lit(1.35)}
visual(P, "ranking", (276, 186, 1130, 780), "tableEx", {"Values": vals}, {
    "grid": o(gridVertical=False, gridHorizontal=True, gridHorizontalColor=col(LINE), gridHorizontalWeight=1, rowPadding=7, outlineColor=col(LINE), outlineWeight=1, textSize=11.0),
    "columnHeaders": o(fontColor=col(SUB), backColor=col(PANEL), fontSize=11.0, fontFamily=SANS, outline="BottomOnly", wordWrap=False),
    "values": o(fontColorPrimary=col(INK), backColorPrimary=col(PANEL), fontColorSecondary=col(INK), backColorSecondary=col(PANEL), fontSize=11.0, fontFamily=SANS, wordWrap=False) + tint,
    "total": o(totals=False),
    "columnWidth": sum([o(Q(n), value=float(wd)) for _, n, _, wd in COLS], []),
    "columnFormatting": [{"properties": {"dataBars": bar}, "selector": Q("Suitability Score")}]
        + o(Q("Likely Text"), alignment="Left") + o(Q("Rank Range Text"), alignment="Left") + o(Q("Shortlist Rank"), alignment="Left") + o(Q("Caveat Short"), alignment="Left"),
    }, panel("From most to least suitable", fx("Lens Subtitle")), tab=300, alt=fx("Alt Shortlist Table"), filters=only18(),
    sort=[{"field": meas("Shortlist Rank"), "direction": "Ascending"}])

SEG = [("Band Start", PANEL, 100.0), ("Band Below Transit", OLIVE, 0.0), ("Band Below RV", BLUE, 0.0), ("Band Tick", DARK, 0.0), ("Band Above Transit", OLIVE, 0.0), ("Band Above RV", BLUE, 0.0)]
dp = []
for n, c, t in SEG:
    dp += o(Q(n), fill=col(c), fillTransparency=t)
visual(P, "bands", (1422, 186, 470, 780), "barChart",
    {"Category": [pc("FactPlanet", "PlanetName", "Planet")], "Y": [pm(n) for n, _, _ in SEG], "Tooltips": [pm("Shortlist Rank", "Rank"), pm("ESI", "Earth Similarity"), pm("ESI Band Text", "1σ band"), pm("P Earth-like", "Likely Earth-like"), pm("Flags Text", "Caveats")]},
    {"legend": o(show=False),
     "categoryAxis": o(show=True, showAxisTitle=False, labelColor=col(INK), fontSize=11.0, fontFamily=SANS, concatenateLabels=False, maxMarginFactor=40, innerPadding=62.0),
     "valueAxis": o(show=True, start=0.5, end=1.02, showAxisTitle=True, titleText="Earth Similarity (1.0 = Earth)", titleColor=col(SUB), titleFontSize=11.0, gridlineColor=col(LINE), gridlineStyle="dotted", **axis),
     "labels": o(show=False), "dataPoint": dp,
     "y1AxisReferenceLine": o({"id": "1"}, show=True, displayName="Earth", value=1.0, lineColor=col(SUB), style="dashed", width=1.0, transparency=0.0)},
    panel("How sure is each value?", "Tick = catalogue value, bar = 1σ band. Earth Similarity is the contest's own score, not NASA's."), tab=400, alt=fx("Alt Band"), filters=only18(),
    sort=[{"field": meas("Shortlist Rank"), "direction": "Ascending"}])
text(P, "legend", (292, 976, 1580, 24), "● Blue-grey: transit, radius measured.   ◆ Cream: radial velocity, radius inferred, so it gets the default band.   Likely Earth-like: ✓ at least 90%, ◐ 50 to 90%, ✗ below 50%.   Rank range: across all three lenses.", 11, SUB, SANS, 500)
text(P, "tradeoff", (292, 1008, 1580, 56), fx("Trade-off Text"), 13, INK, SEMI, 600)

P = "certainty"
frame(P, 2, "03 HOW SURE ARE WE? · for the board")
text(P, "headline", (292, 46, 1500, 112), fx("Sure Title Line 1"), 30, INK, GEO, 20, fx("Sure Title Line 2"), YEL, 30, GEO)
text(P, "subhead", (292, 152, 1590, 48), fx("Definition Text"), 11, SUB, SANS, 30)
rect(P, "rail_rule", (28, 352, 196, 1), LINE)
visual(P, "scope_slicer", (3, 372, 246, 142), "slicer", {"Values": [pc("Quality Scope", "Scope")]}, {
    "data": o(mode="Basic"),
    "general": [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "r", "Entity": "Quality Scope", "Type": 0}], "Where": [{"Condition": {"In": {
        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "r"}}, "Property": "Scope"}}], "Values": [[{"Literal": {"Value": "'All planets'"}}]]}}}]}}}}],
    "selection": o(selectAllCheckboxEnabled=False, singleSelect=True, strictSingleSelect=True),
    "header": o(show=True, text="Data quality for", fontColor=col(DARK), textSize=11.0, fontFamily=SANS),
    "items": o(fontColor=col(DARK), textSize=11.0, fontFamily=SANS, padding=3)},
    vco={"background": o(show=True, color=col(CARD), transparency=0.0), "border": o(show=True, color=col(CARD), radius=6), "padding": o(top=6.0, bottom=6.0, left=0.0, right=0.0)},
    tab=150, alt="Slicer: which planets the two data-quality charts and the headline describe.")
text(P, "scope_note", (28, 530, 200, 90), "Changes the headline and the two data-quality charts.", 10, LGREEN, SANS, 160)

BG = lambda v: val_sel("FactPlanet", "Box Group", v)
bcol = [("Other planets", MID, "square", 35.0), ("Near miss: error bars reach the box", RASP, "triangle", 0.0), ("Disputed (watch list)", BLUE, "diamond", 0.0), ("Earth-like", YEL, "circle", 0.0)]
rl = dict(show=True, lineColor=col(SUB), style="dashed", width=1.0, transparency=0.0, dataLabelShow=True, dataLabelText="Name", dataLabelColor=col(SUB))
visual(P, "box", (276, 204, 700, 440), "scatterChart",
    {"Category": [pc("FactPlanet", "PlanetName", "Planet")], "Series": [pc("FactPlanet", "Box Group")], "X": [pm("Box X", "Position in the zone")], "Y": [pm("Box Y", "Earth radii")], "Size": [pm("Box Size")]},
    {"legend": o(show=True, position="Top", showTitle=False, fontSize=11.0, labelColor=col(SUB)),
     "categoryAxis": o(show=True, start=-0.6, end=1.5, showAxisTitle=True, titleText="position in the habitable zone (0 = hot edge, 1 = cold edge)", titleColor=col(SUB), titleFontSize=11.0, gridlineShow=False, labelDisplayUnits=1.0, **axis),
     "valueAxis": o(show=True, start=0.0, end=4.0, showAxisTitle=True, titleText="Earth radii", titleColor=col(SUB), titleFontSize=11.0, gridlineColor=col(LINE), labelDisplayUnits=1.0, **axis),
     "bubbles": o(bubbleSize=-23, markerShape="circle") + sum([o(BG(g), markerShape=m) for g, _, m, _ in bcol], []), "fillPoint": o(show=True), "markers": o(borderShow=False),
     "dataPoint": sum([o(BG(g), fill=col(c), transparency=t) for g, c, _, t in bcol], []),
     "categoryLabels": o(show=False),
     "xAxisReferenceLine": o({"id": "1"}, displayName="hot edge", value=0.0, **rl) + o({"id": "2"}, displayName="cold edge", value=1.0, **rl),
     "y1AxisReferenceLine": o({"id": "1"}, displayName="1.6 Earth radii", value={"expr": meas("Rocky Max Radius")}, **dict(rl, dataLabelShow=False))
        + o({"id": "2"}, displayName="0.5 Earth radii", value={"expr": meas("Rocky Min Radius")}, **dict(rl, dataLabelShow=False))},
    panel("The Earth-like box", fx("Box Subtitle")), tab=300, alt=fx("Alt Box"))

QS = lambda v: val_sel("Quality State", "State", v)
visual(P, "quality", (992, 204, 500, 440), "hundredPercentStackedBarChart",
    {"Category": [pc("Quality Field", "Field")], "Series": [pc("Quality State", "State")], "Y": [pm("Quality Share", "Share of planets")], "Tooltips": [pm("Quality Count", "Planets")]},
    {"legend": o(show=True, position="Top", showTitle=False, fontSize=10.5, labelColor=col(SUB)),
     "categoryAxis": o(show=True, showAxisTitle=False, labelColor=col(INK), fontSize=11.0, fontFamily=SANS, concatenateLabels=False, maxMarginFactor=40),
     "valueAxis": o(show=False, gridlineShow=False),
     "layout": o(ribbonGapSize=2),
     "labels": o(show=True, color=col(INK), fontSize=11.0, enableBackground=True, backgroundColor=col(DARK), backgroundTransparency=0.0, labelDisplayUnits=1.0, labelPrecision=0),
     "dataPoint": sum([o(QS(n), fill=col(c)) for n, c in [("With error bars", OLIVE), ("No error bars", BLUE), ("Estimate or limit", RASP), ("Missing", NEUT)]], [])},
    panel("What is really measured?", fx("Scope Subtitle")), tab=400, alt=fx("Alt Quality"), sort=[{"field": column("Quality Field", "Field"), "direction": "Ascending"}])

visual(P, "errors", (1508, 204, 384, 440), "clusteredBarChart",
    {"Category": [pc("Quality Field", "Field")], "Series": [pc("Error Stat", "Statistic")], "Y": [pm("Relative Error", "Relative error")]},
    {"legend": o(show=True, position="Top", showTitle=False, fontSize=11.0, labelColor=col(SUB)),
     "categoryAxis": o(show=True, showAxisTitle=False, labelColor=col(INK), fontSize=11.0, fontFamily=SANS, concatenateLabels=False, maxMarginFactor=45),
     "valueAxis": o(show=False, gridlineShow=False, start=0.0, end={"expr": meas("Error Axis Max")}),
     "labels": o(show=True, color=col(INK), fontSize=11.0, labelPosition="OutsideEnd", labelDisplayUnits=1.0),
     "dataPoint": o(val_sel("Error Stat", "Statistic", "Median"), fill=col(OLIVE)) + o(val_sel("Error Stat", "Statistic", "90th percentile"), fill=col(BLUE))},
    panel("How large are the error bars?", fx("Error Subtitle")), tab=500, alt=fx("Alt Errors"), sort=[{"field": column("Quality Field", "Field"), "direction": "Ascending"}])

RV = ["GJ 1002 b", "Proxima Cen b", "Wolf 1069 b", "GJ 1061 d", "Teegarden's Star c", "GJ 1002 c", "GJ 3378 b"]
TR = ["Kepler-1649 c", "TRAPPIST-1 e", "TOI-700 d", "Kepler-1229 b", "TRAPPIST-1 f", "Kepler-62 f", "LP 890-9 c", "Kepler-442 b", "TOI-715 b", "TRAPPIST-1 g", "Kepler-1652 b"]
STABLE = ["Kepler-1649 c", "TRAPPIST-1 e", "GJ 1002 b", "Proxima Cen b", "Wolf 1069 b", "TOI-700 d"]
PN = lambda v: val_sel("FactPlanet", "PlanetName", v)
visual(P, "bump", (276, 656, 820, 408), "lineChart",
    {"Category": [pc("Rank Lens", "Lens")], "Series": [pc("FactPlanet", "PlanetName")], "Y": [pm("Shortlist Rank", "Rank")]},
    {"legend": o(show=False),
     "categoryAxis": o(show=True, showAxisTitle=False, labelColor=col(INK), fontSize=11.0, fontFamily=SANS),
     "valueAxis": o(show=True, invertAxis=True, start=0.5, end=18.5, showAxisTitle=True, titleText="rank", titleColor=col(SUB), titleFontSize=11.0, gridlineShow=False, **axis),
     "lineStyles": o(strokeWidth=1, showMarker=True, markerSize=4) + sum([o(PN(n), strokeWidth=4, showMarker=True, markerSize=6) for n in STABLE], [])
        + sum([o(PN(n), markerShape="diamond") for n in RV if n not in STABLE], []),
     "dataPoint": sum([o(PN(n), fill=col(BLUE)) for n in RV] + [o(PN(n), fill=col(OLIVE)) for n in TR], []),
     "seriesLabels": o(show=True, seriesPosition="Right", fontSize=10.0, seriesColor=col(INK), color=col(INK), maxMarginFactor=30),
     "labels": o(show=False)},
    panel("Does the ranking hold?", fx("Bump Subtitle")), tab=600, alt=fx("Alt Ranking Stability"), filters=only18(),
    sort=[{"field": column("Rank Lens", "Lens"), "direction": "Ascending"}])

visual(P, "rules_bg", (1112, 656, 780, 408), "shape", objects={"shape": o(tileShape="rectangle"), "fill": o(show=False), "outline": o(show=False)},
    vco={"background": o(show=True, color=col(TAKE), transparency=0.0), "border": o(show=True, color=col(TAKE), radius=6)}, tab=-1)
text(P, "rules_head", (1136, 674, 730, 22), "HOW MISSING DATA WAS HANDLED", 10, INK, SEMI, 690)
for k, m in enumerate(["Missing Data Rules Text", "Shortlist Missing Data Text", "Hidden Candidate Check Text", "Certainty Column Caveat Text", "Similarity Trap Text"]):
    text(P, f"rule_{k}", (1136, [698, 776, 834, 912, 970][k], 734, [78, 58, 78, 58, 78][k]), fx(m), 11, INK if k % 2 == 0 else LGREEN, SANS, 700 + k)

def button(page, name, pos, label, link, tab, alt, disabled=None, fill=PANEL):
    tx = o(show=True) + o({"id": "default"}, text=label, fontColor=col(DARK if fill == YEL else INK), fontSize=12.0, fontFamily=SEMI, horizontalAlignment="center", verticalAlignment="middle")
    fl = o(show=True) + o({"id": "default"}, fillColor=col(fill), transparency=0.0)
    if disabled:
        tx += o({"id": "disabled"}, text=disabled, fontColor=col(LGREEN), fontSize=11.0, fontFamily=SANS, horizontalAlignment="center", verticalAlignment="middle")
        fl += o({"id": "disabled"}, fillColor=col(NAVSEL), transparency=0.0)
    visual(page, name, pos, "actionButton", objects={"icon": o({"id": "default"}, shapeType="blank", show=False), "text": tx, "fill": fl,
        "outline": o(show=True) + o({"id": "default"}, lineColor=col(LINE), weight=1.0, transparency=0.0), "shape": o(tileShape="rectangleRounded", roundEdge=10)},
        vco={"visualLink": o(show=True, **link)}, tab=tab, alt=alt)


button("shortlist", "open_card", (28, 640, 196, 48), "Open planet card →", dict(type="Drillthrough", drillthroughSection="card"), 350,
       "Button: open the planet card of the selected planet", "Select a planet first", YEL)
P = "card"
frame(P, 3, "PLANET CARD · for the board")
rect(P, "nav_here", (6, 280, 246, 52), NAVSEL)
text(P, "nav_text", (26, 294, 200, 30), "↳   Planet card", 12, INK, SEMI, 110)
rect(P, "rail_rule", (28, 352, 196, 1), LINE)
text(P, "headline", (292, 46, 1380, 112), fx("Card Line 1"), 30, INK, GEO, 20, fx("Card Line 2"), YEL, 30, GEO)
text(P, "subhead", (292, 154, 1580, 26), fx("Card Subhead"), 12, SUB, SANS, 30)
button(P, "back", (1716, 40, 172, 46), "← Back", dict(type="Back"), 40, "Button: back to the page you came from")


def table(name, pos, cols, title, sub, tab, alt, sort, tintm=None, size=12.0, pad=9, wrap=False):
    vs = [({k: v for k, v in pc(t, n, d).items() if k != "active"} if t else pm(n, d)) for t, n, d, _, _ in cols]
    qn = lambda t, n: {"metadata": f"{t or 'FactPlanet'}.{n}"}
    tn = [{"properties": {"backColor": {"solid": {"color": {"expr": meas(tintm)}}}}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], **qn(t, n)}} for t, n, _, _, _ in cols] if tintm else []
    visual(P, name, pos, "tableEx", {"Values": vs}, {
        "grid": o(gridVertical=False, gridHorizontal=True, gridHorizontalColor=col(LINE), gridHorizontalWeight=1, rowPadding=pad, outlineColor=col(LINE), outlineWeight=1, textSize=size),
        "columnHeaders": o(fontColor=col(SUB), backColor=col(PANEL), fontSize=11.0, fontFamily=SANS, outline="BottomOnly", wordWrap=False),
        "values": o(fontColorPrimary=col(INK), backColorPrimary=col(PANEL), fontColorSecondary=col(INK), backColorSecondary=col(PANEL), fontSize=size, fontFamily=SANS, wordWrap=wrap) + tn,
        "total": o(totals=False),
        "columnWidth": sum([o(qn(t, n), value=float(wd)) for t, n, _, wd, _ in cols], []),
        "columnFormatting": sum([o(qn(t, n), alignment=al) for t, n, _, _, al in cols], [])},
        panel(title, sub), tab=tab, alt=alt, sort=sort)


table("values", (276, 204, 540, 420), [("Earth Compare", "Metric", "Quantity", 134, "Left"), (None, "Card Value", "Value", 64, "Right"), (None, "Card Unit", "Unit", 98, "Left"), (None, "Card Known", "Error bars or source", 184, "Left")],
      "Catalogue values", "Value in the archive and how it is known", 300, fx("Alt Card Values"), [{"field": column("Earth Compare", "Metric"), "direction": "Ascending"}], size=11.0, pad=15)
visual(P, "zone", (832, 204, 560, 420), "scatterChart",
    {"Category": [pc("System", "Sys Letter", "Planet")], "X": [pm("Sys Position", "Position in the zone")], "Y": [pm("Sys Y", " ")], "Size": [pm("Sys Dot Size")]},
    {"legend": o(show=False),
     "categoryAxis": o(show=True, start=-1.1, end=2.6, showAxisTitle=True, titleText="position (0 = hot edge, 1 = cold edge)", titleColor=col(SUB), titleFontSize=11.0, gridlineShow=False, labelDisplayUnits=1.0, **axis),
     "valueAxis": o(show=False, start=0.0, end=1.0, showAxisTitle=False, gridlineShow=False),
     "bubbles": o(bubbleSize=-10, markerShape="circle"), "fillPoint": o(show=True), "markers": o(borderShow=False),
     "dataPoint": [{"properties": {"fill": {"solid": {"color": {"expr": meas("Sys Colour")}}}}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}],
     "categoryLabels": o(show=True, color=col(INK), fontSize=13.0, fontFamily=SEMI),
     "xAxisReferenceLine": o({"id": "1"}, displayName="hot edge", value=0.0, **rl) + o({"id": "2"}, displayName="cold edge", value=1.0, **rl)
        + o({"id": "3"}, displayName="Earth", value={"expr": meas("Earth HZ Position")}, **dict(rl, style="dotted", dataLabelVerticalPosition="under", dataLabelHorizontalPosition="right"))},
    panel("Where in the habitable zone?", fx("Zone Subtitle")), tab=400, alt=fx("Alt Card Zone"))
CM = lambda v: val_sel("Earth Compare", "Metric", v)
visual(P, "compare", (1408, 204, 484, 420), "clusteredBarChart",
    {"Category": [pc("Earth Compare", "Metric")], "Y": [pm("Ratio to Earth", "Times Earth")]},
    {"legend": o(show=False),
     "categoryAxis": o(show=True, showAxisTitle=False, labelColor=col(INK), fontSize=11.0, fontFamily=SANS, concatenateLabels=False, maxMarginFactor=40, innerPadding=45.0),
     "valueAxis": o(show=False, gridlineShow=False, start=0.0, end={"expr": meas("Compare Axis Max")}),
     "labels": o(show=True, color=col(INK), fontSize=11.0, labelPosition="OutsideEnd", labelDisplayUnits=1.0, enableBackground=True, backgroundColor=col(PANEL), backgroundTransparency=0.0),
     "dataPoint": o(fill=col(OLIVE)),
     "y1AxisReferenceLine": o({"id": "1"}, displayName="Earth", value=1.0, **dict(rl, dataLabelShow=False))},
    panel("Compared with Earth", "Dashed line: Earth = 1.0"), tab=500, alt=fx("Alt Card Compare"), sort=[{"field": column("Earth Compare", "Metric"), "direction": "Ascending"}])
CR = lambda v: val_sel("Certainty Rule", "Rule", v)
visual(P, "certain", (276, 640, 800, 250), "clusteredBarChart",
    {"Category": [pc("Certainty Rule", "Rule")], "Y": [pm("P Rule", "Chance")]},
    {"legend": o(show=False),
     "categoryAxis": o(show=True, showAxisTitle=False, labelColor=col(INK), fontSize=12.0, fontFamily=SANS, concatenateLabels=False, maxMarginFactor=40, innerPadding=40.0),
     "valueAxis": o(show=False, gridlineShow=False, start=0.0, end=1.12),
     "labels": o(show=True, color=col(INK), fontSize=12.0, labelPosition="OutsideEnd", labelDisplayUnits=1.0, labelPrecision=0),
     "dataPoint": o(fill=col(MID)) + o(CR("Both: Earth-like"), fill=col(YEL))},
    panel("How certain is it?", "Chance that the true value meets each rule, from this planet's own error bars"), tab=600, alt=fx("Alt Card Certainty"), sort=[{"field": column("Certainty Rule", "Rule"), "direction": "Ascending"}])
SEG4 = [("Band Start", PANEL, 100.0), ("Band Below Transit", OLIVE, 0.0), ("Band Below RV", BLUE, 0.0), ("Band Tick", DARK, 0.0), ("Band Above Transit", OLIVE, 0.0), ("Band Above RV", BLUE, 0.0)]
visual(P, "esi", (276, 900, 800, 164), "barChart",
    {"Category": [pc("FactPlanet", "PlanetName", "Planet")], "Y": [pm(n) for n, _, _ in SEG4]},
    {"legend": o(show=False),
     "categoryAxis": o(show=True, showAxisTitle=False, labelColor=col(INK), fontSize=12.0, fontFamily=SANS, concatenateLabels=False, maxMarginFactor=40, innerPadding=50.0),
     "valueAxis": o(show=True, start=0.0, end=1.02, showAxisTitle=False, gridlineColor=col(LINE), gridlineStyle="dotted", **axis),
     "labels": o(show=False), "dataPoint": sum([o(Q(n), fill=col(c), fillTransparency=t) for n, c, t in SEG4], []),
     "y1AxisReferenceLine": o({"id": "1"}, show=True, displayName="Earth", value=1.0, lineColor=col(SUB), style="dashed", width=1.0, transparency=0.0)},
    panel("Earth Similarity (1.0 = Earth)", fx("ESI Subtitle")), tab=700, alt=fx("Alt Card ESI"))
table("system", (1092, 640, 800, 424), [("System", "Sys Name", "Planet", 190, "Left"), (None, "Sys Radius", "Earth radii", 105, "Right"), (None, "Sys Sunlight", "Sunlight, × Earth", 140, "Right"), (None, "Sys Zone", "Zone", 105, "Left"), (None, "Sys Size", "Size", 205, "Left")],
      fx("Sys Title"), fx("Sys Subtitle"), 800, fx("Alt Card System"), [{"field": column("System", "Sys Name"), "direction": "Ascending"}], "Sys Tint", 12.0, 7)
print("measures", len(ms), "tables", len(tables), "visuals", count)
