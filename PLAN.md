# Find Us a Second Earth: entry plan

Power BI Dataviz World Champs 2027, Round 2. It closes on **09.12.2026 at 23:59 PT, which is 10.12. at 07:59 in Lisbon**.
Plan written 25.11.2026. Simon builds the report in Power BI Desktop. This folder holds:

| File | What it is |
|---|---|
| `data/*.csv` | The five contest CSVs from `earth2_csv.zip`, unpacked unchanged (FactPlanet, DimStar, DimDiscovery, DimYear, RefSolarSystem). |
| `PLAN.md` | This plan. Every number in it comes from these CSVs: read with pandas, snapshot 2026-11-15. |
| `measures.dax` | Calculated tables (Part A), all measures as one DAX query (Part B), and checks with expected values (Part C). |

**Not seen yet:** the starter .pbix. The zip held only the CSVs, so I could not read the data dictionary. Section 1.5 rebuilds every pre-calculated column from the data, and each rebuild matches 100 % of rows. Please still compare the wording with the dictionary in the starter, and check that its table and column names equal the CSV names. If the starter's model differs, the measures need the new names.

---

## 1. Data profile (from the real files)

### 1.1 Model

| Table | Rows | Key | Join |
|---|---:|---|---|
| FactPlanet | 6,470 | PlanetKey | StarKey → DimStar, DiscoveryKey → DimDiscovery, DiscoveryYear → DimYear |
| DimStar | 4,862 | StarKey | Every star hosts at least one planet |
| DimDiscovery | 139 | DiscoveryKey | One row per method × facility × telescope × mission combination |
| DimYear | 35 | Year | 1992 to 2026, with Decade and Era (Early ground surveys to 2008, Kepler era 2009–2017, TESS era 2018–) |
| RefSolarSystem | 8 | PlanetName | The Sun's planets, with the same derived columns; Earth is the reference |

### 1.2 Census: how many planets, and how they were found

- **6,470 planets around 4,862 stars.** 1,073 stars have more than one planet, and 58 planets are flagged as disputed (`IsControversial`).
- **Distance:** the median planet is 1,137 light-years away. 541 lie within 100 ly. The nearest are Proxima Cen b and d at 4.2 ly.
- **Size classes:** 2,517 super-Earths or mini-Neptunes, 2,218 gas giants, 1,207 rocky, 513 Neptune-like, 8 too small and 7 unknown.

| Method | Planets | Share | First year |
|---|---:|---:|---:|
| Transit | 4,799 | 74.2 % | 2002 |
| Radial velocity | 1,205 | 18.6 % | 1995 |
| Microlensing | 294 | 4.5 % | 2004 |
| Imaging | 98 | 1.5 % | 2004 |
| Seven other methods (TTV 29, ETV 17, orbital brightness 9, pulsar timing 8, astrometry 8, pulsation timing 2, disk kinematics 1) | 74 | 1.1 % | 1992 (pulsar timing) |

| Era | Planets | Transit | Radial velocity | Microlensing | Imaging | Other |
|---|---:|---:|---:|---:|---:|---:|
| Early ground surveys (1992–2008) | 318 | 42 | 246 | 8 | 17 | 5 |
| Kepler era (2009–2017) | 3,276 | 2,745 | 425 | 47 | 29 | 30 |
| TESS era (2018–15.11.2026) | 2,876 | 2,012 | 534 | 239 | 52 | 39 |

- **By year:** 1992 starts with 2 pulsar planets, and 1993 has no discovery at all. The record year is **2016 with 1,504 planets, 1,432 of them by transit**; 2014 is second with 872. Then come 2021 with 564 and 2026 with 380 up to 15 November. Nearly half (44.5 %) were found from 2018 on.
- **By mission:** Kepler and K2 found 3,337 planets (51.6 %) and TESS found 1,026 (15.9 %). The other 2,038 are ground-based and 69 come from other space missions.

### 1.3 Missing values in the fields the shortlist needs

Each figure is the share of planets with the value blank. Star fields are joined through StarKey.

| Field | All 6,470 | Rocky size (1,207) | In habitable zone (188) | Earth-like 18 |
|---|---:|---:|---:|---:|
| Radius | 0.8 % | 0.0 % | 2.7 % | 0 % |
| Mass | 0.5 % | 0.0 % | 0.0 % | 0 % |
| Orbital period | 5.5 % | 0.7 % | 0.0 % | 0 % |
| Equilibrium temperature | 8.3 % | 5.2 % | 1.6 % | 0 % |
| Insolation | 9.2 % | 6.4 % | 0.0 % | 0 % |
| Star temperature | 4.8 % | 0.9 % | 0.0 % | 0 % |
| Distance | 0.4 % | 0.6 % | 0.0 % | 0 % |

Blank values understate the real gap. Many values that are present are estimates, limits or have no error bar. The 4-state view below is the one the Method page shows. Shares are of all planets, and the Earth-like 18 are in brackets.

| Field | Measured with error bars | Measured, no error bars | Estimate, limit or minimum | Missing |
|---|---:|---:|---:|---:|
| Radius | 69.4 % (61.1 %) | 5.9 % (0 %) | 23.9 % (38.9 %) | 0.8 % |
| Mass | 34.6 % (22.2 %) | 0.3 % (0 %) | 64.6 % (77.8 %) | 0.5 % |
| Insolation | 73.3 % (94.4 %) | 17.5 % (5.6 %) | 0 % | 9.2 % |
| Equilibrium temperature | 42.8 % (94.4 %) | 48.8 % (5.6 %) | 0 % | 8.3 % |
| Orbital period | 86.7 % (100 %) | 7.8 % (0 %) | 0 % | 5.5 % |
| Star temperature | 90.9 % (100 %) | 4.3 % (0 %) | 0 % | 4.8 % |
| Distance | 97.9 % (100 %) | 1.7 % (0 %) | 0 % | 0.4 % |

- **Radius:** 23.9 % are estimated from mass with a mass–radius relationship (`RadiusSource = Estimated`), and none of those has an error bar.
- **Mass:** 46.9 % is estimated from radius, 14.0 % is a measured minimum mass (M sin i) and 3.7 % are upper or lower limits. Together that is the 64.6 % in the table.
- **Insolation:** the dataset never fills it in. 292 of the 596 blanks are microlensing planets, which lack stellar luminosity.

### 1.4 How large the uncertainties are

Each figure is the half-width of the error bar, (|err1| + |err2|) / 2, as a share of the value. Rows without error bars, or with both errors 0, are left out.

| Field | Values with error bars | Median, all | 90th pct, all | Median, Earth-like 18 | 90th pct, Earth-like 18 |
|---|---:|---:|---:|---:|---:|
| Radius | 70.0 % | 7.8 % | 25.0 % | 4.1 % (11 planets) | 11.2 % |
| Mass | 48.6 % | 13.4 % | 53.6 % | 11.7 % (10) | 16.7 % |
| Insolation | 81.4 % | 6.8 % | 30.9 % | 9.9 % (17) | 23.8 % |
| Equilibrium temperature | 46.7 % | 2.3 % | 7.2 % | 2.9 % (17) | 8.5 % |
| Orbital period | 91.8 % | < 0.05 % | 0.4 % | < 0.05 % (18) | 0.1 % |
| Star temperature | 95.5 % | 1.6 % | 3.3 % | 1.7 % (18) | 2.8 % |
| Distance | 98.3 % | 1.0 % | 4.3 % | 0.2 % (18) | 0.9 % |

Orbital period, star temperature and distance are near-exact. **Radius and insolation carry the uncertainty that matters**, and both decide "Earth-like". Mass is the least certain field, and two thirds of its values are not measured at all. Further details:
- 39 insolation values and 44 orbit distances have both errors set to 0.
- Kepler-62 f, an Earth-like candidate, is one of the zero-error insolations.
- Among rocky planets with measured radii (n = 1,031), the 90th percentile of the relative radius error is **27.9 %**.
- Among rocky planets with insolation errors (n = 1,060), the same figure is **29.1 %**.
- These two numbers are the default bands in rule R2 below.

### 1.5 How the pre-calculated columns are built

I rebuilt each column from the other columns. Every rule below reproduces the column on all rows.

| Column | Rule (verified) |
|---|---|
| `DimStar[HZInnerFlux]`, `[HZOuterFlux]` | Kopparapu et al. 2014 polynomials in (Teff − 5780 K). Inner edge = runaway greenhouse for a 1 Earth-mass planet (Sun: 1.107 S⊕). Outer edge = maximum greenhouse (Sun: 0.356 S⊕). Largest deviation 2·10⁻¹⁶. |
| `DimStar[HZInnerAU]`, `[HZOuterAU]` | √(L / S_edge), with L = 10^StarLogLuminosity. 12 stars have fluxes but no luminosity, so no AU value. |
| `DimStar[HZModelRange]` | *Within* for 2,600–7,200 K (6,080 planets). *Extrapolated* for 2,320–2,600 K or 7,200–7,500 K (28 planets, among them all of TRAPPIST-1 at 2,566 K). *Outside model range* (53 planets) and *No star temperature* (309 planets) get no fluxes. |
| `FactPlanet[HZStatus]` | *Too hot* if Insolation > inner flux, *Too cold* if < outer flux, otherwise *In zone*. *Unknown* if insolation (596) or the star's fluxes (41) are missing. Counts: Too hot 5,248, Too cold 397, In zone 188, Unknown 637. |
| `FactPlanet[HZPosition]` | ln(S_inner / S) / ln(S_inner / S_outer), so 0 = hot edge and 1 = cold edge. Earth = 0.090, Mars = 0.832. |
| `FactPlanet[HZCertainty]` | The 1σ insolation interval [S + err2, S + err1]: *Entirely in zone* (163), *Partly in zone* (58), *Outside zone* (5,612), *Unknown* (637). **A missing error bar counts as zero width**, so 37 of the 163 "entirely" planets have no error bar. |
| `FactPlanet[SizeClass]` | From radius: too small < 0.5, **rocky 0.5–1.6**, super-Earth / mini-Neptune 1.6–3.5, Neptune-like 3.5–6, gas giant ≥ 6 Earth radii. Without a radius it uses mass (`SizeBasis = Mass only`, 43 planets: 42 gas giants ≥ 100 Earth masses and one 6.2 Earth-mass super-Earth). 7 planets are Unknown. |
| `FactPlanet[RockyCertainty]` | The 1σ radius interval against 0.5–1.6: *Entirely* (903), *Partly* (694), *Not rocky size* (4,823). It is blank for the 43 mass-only planets. **Missing errors also count as zero width**, so 174 of the 903 "entirely rocky" planets have no radius error. |
| `FactPlanet[IsBaselineCandidate]` | HZStatus = In zone **and** SizeClass = Rocky, on central values: 21 planets. |
| `FactPlanet[CandidateConfidence]` | Low if the radius is estimated (9). High if Entirely in zone, Entirely rocky size and the HZ model is Within (3). Otherwise Medium (9). |
| `FactPlanet[EarthSimilarity]` | ESI = 1 − √(½[((R−1)/(R+1))² + ((S−1)/(S+1))²]) with R in Earth radii and S in Earth flux, rounded to 3 decimals. This is the radius-plus-flux form; Earth = 1, Venus = 0.778, Mars = 0.645. It is blank when R or S is missing (635 planets). This is the contest's calculation, not NASA's. |

### 1.6 Findings that carry the story

1. **High Earth Similarity can mislead.** The most Earth-similar planet in the archive, Teegarden's Star b (ESI 0.968), is *too hot*. So are 16 of the 28 planets with ESI ≥ 0.8. The habitable zone has to be the first test, and ESI only orders the planets that pass it.
2. **There is no second Earth around a second Sun.** 81 habitable-zone planets orbit Sun-like G stars, and none is rocky-sized. All 21 rocky habitable-zone planets orbit M dwarfs (17) or K dwarfs (4). The only G-star near miss, Kepler-452 b (1.63 Earth radii), is flagged as disputed.
3. **The board faces a trade-off between near targets and measured ones.**
   - The 7 radial-velocity candidates all lie within 31 ly, but none has a measured radius. Their radii are inferred from mass, and 6 of the 7 from a *minimum* mass.
   - The 11 transiting candidates have measured radii, but only TRAPPIST-1 e, f and g (41 ly) lie within 50 ly.
4. **The certainty columns look surer than the data.** Of the 13 baseline planets labelled "entirely in zone" and "entirely rocky", only 5 have real error bars on both values.
5. **Missing insolation hides no candidate.**
   - For 267 of the 596 planets without insolation, it can be derived from star luminosity, star mass and orbital period (Kepler's third law).
   - The same formula on planets that do have insolation gives a median ratio of 1.00, with 83 % within ±20 % (n = 5,812).
   - 4 of the 267 would land in the habitable zone, and none of those is rocky-sized.

---

## 2. Definition of "Earth-like"

A planet is **Earth-like** when all three rules hold on its catalogue (central) values.

| # | Rule | Threshold | Why |
|---|---|---|---|
| 1 | **Temperate** | Insolation between its star's *maximum-greenhouse* (outer) and *runaway-greenhouse* (inner) flux, i.e. `HZStatus = In zone` | Liquid surface water is possible there. These are the conservative limits from the dataset, not the optimistic "recent Venus / early Mars" ones. Earth sits at HZ position 0.09 and Venus (1.91 S⊕) falls outside, so the rule separates the two solar planets that look most alike. |
| 2 | **Rocky size** | 0.5 ≤ radius ≤ 1.6 Earth radii, i.e. `SizeClass = Rocky` | Above about 1.6 Earth radii most planets carry thick hydrogen envelopes (the radius valley sits at 1.5–2.0). Below 0.5 a planet is too small to hold an atmosphere for long; Mercury is 0.38 and Mars just passes at 0.53. These are the dataset's own class limits. |
| 3 | **Real** | `IsControversial = False` | A telescope's first targets must exist. The 3 disputed planets that pass rules 1 and 2 (GJ 667 C e, GJ 667 C f, Kepler-186 f) go on a watch list and are not ranked. |

- **Mass is not part of the definition.** 64.6 % of masses are estimates, limits or minimum masses. Mass estimated from radius would count the radius twice, and minimum masses would penalise radial-velocity planets for an unknown tilt. Mass appears on the planet card as a cross-check.
- **The star must fit the HZ model.** This follows from rule 1, because only stars of 2,320–7,500 K have flux limits. *Extrapolated* stars (TRAPPIST-1) stay in and are flagged.
- **Result:** 6,470 planets → 5,794 with radius, insolation and an HZ model → 183 in the zone → 21 rocky → **18 Earth-like** → 10 at least 90 % likely to qualify within their error bars.

---

## 3. Ranking method

### 3.1 Score

**Suitability = Earth Similarity × P(Earth-like).**

- **Earth Similarity** is the dataset's `EarthSimilarity` (ESI). It measures how close radius and insolation are to Earth's.
- **P(Earth-like)** is P(rocky size) × P(in the habitable zone), so radius and insolation errors are treated as independent. Each factor is the probability that the true value lies inside the rule's limits, given the catalogue value and its 1σ error bars.
- **Error model:** a two-piece normal, using the lower error below the catalogue value and the upper error above it. DAX `NORM.DIST` computes this directly.
- **What it means:** the similarity we can count on. A planet right at the hot edge of its zone, such as LP 890-9 c at HZ position 0.01, loses a third of its score. Kepler-1652 b, whose radius sits exactly on the 1.6 limit, loses half from the size rule alone and 61 % in total.

### 3.2 Uncertainty band

The **ESI band** is ESI evaluated across the 1σ box of radius × insolation.
- **Low edge:** the box corner farthest from Earth.
- **High edge:** the point nearest Earth; this is 1.000 if the box contains Earth itself.

The shortlist shows the band as error bars and as text.

### 3.3 Missing-data rules

| Rule | What happens | Affected |
|---|---|---|
| R1 | No radius, no insolation or no HZ model: the planet cannot be judged and nothing is imputed. | 676 planets |
| R2 | Error bars missing or both 0: use the 90th-percentile relative error of measured rocky planets (radius ±27.9 %, insolation ±29.1 %), never zero. This is pessimistic, comes from the data and is computed by a measure. | 7 radii and 1 insolation among the 18 |
| R3 | An estimated radius gets R2's band and a flag. If it was inferred from a minimum mass (M sin i), the flag says so, because the true mass and radius are probably larger. | 7 radial-velocity candidates (6 from minimum mass) |
| R4 | Mass and equilibrium temperature are shown but not scored. Most masses are not measured, and equilibrium temperature follows from insolation plus an assumed albedo, so it adds nothing. | all |
| R5 | Disputed planets are not ranked and go on a watch list. | 3 |
| R6 | A planet whose HZ model is extrapolated is ranked and flagged. | TRAPPIST-1 e, f, g |
| R7 | Missing insolation is derived **only to test** whether a candidate is hidden. The derived values never enter the ranking. | 267 derivable, 0 hidden |

No dataset value is changed. Everything above is measures; the calculated columns only add labels and sort orders, and the calculated table `World` lists the planets plus Earth for one scatter. On import, empty text becomes blank and the 43 `HZPosition` values written "inf" are read as infinity.

### 3.4 Lenses and stability

A "Rank lens" slicer re-ranks the same 18 planets three ways:
- **Confidence-weighted** (the default): ESI × P.
- **Cautious:** the low edge of the band.
- **Central:** plain ESI.

Ties are broken by distance, nearer first. The table shows each planet's **rank range** across the three lenses. A bump chart on the Method page shows the same ranges.

How stable the order is:
- 6 planets stay in the top 10 under every lens: Kepler-1649 c, TRAPPIST-1 e, GJ 1002 b, Proxima Cen b, Wolf 1069 b and TOI-700 d.
- Only GJ 1002 b stays in the top 5 under all three.
- The page says this openly: the board should read a rank together with its range.

### 3.5 Expected result (default lens; Check 3 in `measures.dax` must reproduce it)

| Rank | Planet | ly | Found by | Radius (R⊕) | ESI | ESI band | P rocky | P in HZ | P Earth-like | Score | Rank range | Flags |
|---:|---|---:|---|---|---:|---|---:|---:|---:|---:|---|---|
| 1 | Kepler-1649 c | 301 | Transit | 1.06 | 0.897 | 0.722–0.913 | 1.000 | 0.955 | 0.954 | 0.856 | 1–10 | |
| 2 | TRAPPIST-1 e | 41 | Transit | 0.92 | 0.845 | 0.831–0.859 | 1.000 | 1.000 | 1.000 | 0.845 | 2–8 | HZ model extrapolated |
| 3 | GJ 1002 b | 16 | RV | 1.03 est. | 0.860 | 0.809–0.880 | 0.944 | 1.000 | 0.944 | 0.811 | 3–5 | radius from minimum mass |
| 4 | Proxima Cen b | 4.2 | RV | 1.02 est. | 0.845 | 0.781–0.878 | 0.945 | 1.000 | 0.945 | 0.799 | 4–7 | radius from minimum mass |
| 5 | Wolf 1069 b | 31 | RV | 1.08 est. | 0.849 | 0.801–0.866 | 0.930 | 1.000 | 0.930 | 0.790 | 5–6 | radius from minimum mass |
| 6 | TOI-700 d | 102 | Transit | 1.145 | 0.925 | 0.884–0.955 | 1.000 | 0.815 | 0.815 | 0.754 | 1–6 | |
| 7 | GJ 1061 d | 12 | RV | 1.16 est. | 0.816 | 0.727–0.875 | 0.892 | 0.999 | 0.891 | 0.727 | 7–11 | radius estimated from mass |
| 8 | Kepler-1229 b | 866 | Transit | 1.40 | 0.750 | 0.710–0.793 | 0.965 | 1.000 | 0.965 | 0.724 | 8–13 | |
| 9 | TRAPPIST-1 f | 41 | Transit | 1.045 | 0.677 | 0.666–0.688 | 1.000 | 1.000 | 1.000 | 0.677 | 9–15 | HZ model extrapolated |
| 10 | Kepler-62 f | 981 | Transit | 1.41 | 0.735 | 0.636–0.816 | 0.997 | 0.908 | 0.905 | 0.665 | 10–14 | insolation without error bars; mass upper limit |
| 11 | Teegarden's Star c | 12 | RV | 1.02 est. | 0.659 | 0.628–0.675 | 0.945 | 1.000 | 0.945 | 0.623 | 11–16 | radius from minimum mass |
| 12 | LP 890-9 c | 106 | Transit | 1.367 | 0.885 | 0.869–0.897 | 1.000 | 0.692 | 0.692 | 0.612 | 2–12 | mass upper limit |
| 13 | Kepler-442 b | 1,194 | Transit | 1.34 | 0.822 | 0.556–0.933 | 0.991 | 0.733 | 0.726 | 0.597 | 9–17 | |
| 14 | TOI-715 b | 138 | Transit | 1.55 | 0.793 | 0.696–0.845 | 0.783 | 0.940 | 0.735 | 0.583 | 12–14 | |
| 15 | TRAPPIST-1 g | 41 | Transit | 1.129 | 0.575 | 0.566–0.585 | 1.000 | 0.999 | 0.999 | 0.574 | 15–18 | HZ model extrapolated |
| 16 | GJ 1002 c | 16 | RV | 1.10 est. | 0.581 | 0.552–0.595 | 0.923 | 0.941 | 0.868 | 0.504 | 16–18 | radius from minimum mass |
| 17 | GJ 3378 b | 25 | RV | 1.32 est. | 0.897 | 0.806–1.000 | 0.763 | 0.581 | 0.443 | 0.397 | 2–17 | radius from minimum mass |
| 18 | Kepler-1652 b | 822 | Transit | 1.60 | 0.821 | 0.760–0.877 | 0.500 | 0.783 | 0.391 | 0.321 | 8–18 | |

- **Watch list (disputed, not ranked):** GJ 667 C f (ESI 0.764, P 0.63), Kepler-186 f (0.615, P 0.62) and GJ 667 C e (0.599, P 0.53).
- **Near misses**, where only the error bars reach the box: Kepler-438 b (too hot centrally, ESI 0.876), Kepler-452 b (1.63 R⊕, disputed, G star), Kepler-296 f (1.80 R⊕), K2-288 B b (1.90 R⊕), K2-9 b, Kepler-441 b and EPIC 201757695.02.
  - EPIC 201757695.02 has an insolation error of ±729 S⊕, which shows why error bars must be displayed.

---

## 4. Pages: 4 reachable pages + 1 tooltip page

| # | Page | Audience | Size | Counts against the 5-page limit? |
|---|---|---|---|---|
| 1 | **Census**: what is out there and how we found it | Curious public | 1920 × 1080 | yes |
| 2 | **Shortlist**: 18 Earth-like candidates, ranked | Telescope board | 1920 × 1080 | yes |
| 3 | **How sure are we?** Definition, certainty and data gaps | Board, judges | 1920 × 1080 | yes |
| 4 | **Planet card** (drillthrough on PlanetName, hidden from tabs) | Both | 1920 × 1080 | yes, it is reachable |
| – | Tooltip "Candidate" (hidden, tooltip page type) | – | 480 × 320 | no, tooltip pages do not count |

- **Page sizes:** set every page to custom 1920 × 1080; the default 16:9 is only 1280 × 720. Never make a page taller or wider, because a larger page counts as more than one.
- **No bookmarks.** Navigation uses built-in page-navigation buttons and drillthrough, which create no bookmarks. Toggles are slicers on disconnected tables.
- **That is 4 of 5 pages.** The fifth stays empty on purpose.

---

## 5. Visuals per page (all core visuals, 0 custom visuals, so 100 % built-in)

**Design:** olive, cream and yellow, with a serif headline. The palette is Simon's (29.11.2026): olive green #76944C, light green #C8DAA6, cream #FBF5DB, yellow #FFD21F, warm grey #C0B6AC. Cream is the page. Dark olive #26331A (the palette green taken dark; added because the palette has no dark colour) is the rail and all text. Olive green is the lead data colour, light green marks highlights, yellow is the single accent and warm grey is context. The full-size mockup of all four pages, drawn from the contest data, is `mockups/report_pages_olive.html`. Build the pages to match it.

Coordinates are x, y, w, h in pixels on the 1920 × 1080 canvas.

### Shared frame (every page)
| Area | Visual | Fields / measures |
|---|---|---|
| 0, 0, 252, 1080 | Rectangle shape, dark olive #26331A, no border | Left rail background, hidden from tab order |
| 28, 32, 200, 60 | Text box | "Second Earth" (Segoe UI Semibold 18 pt) and "Target selection panel" (12 pt) |
| 0, 124, 252, 160 | **Page navigator**, vertical, text #C8DAA6 | Census, Shortlist, How sure are we?; the selected page has fill #344523, cream text and a 6 px yellow bar on the left (a rectangle shape per page). Planet card is hidden and reached by drillthrough only. |
| 28, 370, 200, up to 380 | Page-specific slicers | see each page |
| 28, 990, 200, 56 | Text box with a dynamic value | "NASA Exoplanet Archive", [Snapshot Date Text], [Planets] |
| 292, 24, 1400, 22 | Text box, Segoe UI Semibold 10 pt, #4F6B2A | Eyebrow: page number, page name and audience, e.g. "02 SHORTLIST · for the board" |
| 292, 48, 1400, 96 | Text box with dynamic values, **Georgia 32 pt**, two lines | Line 1 in #26331A, line 2 in #55633F; see each page |
| 292, 146, 1400, 26 | Text box, Segoe UI 12 pt, #55633F | One-line sub-headline (pages 2 to 4) |

- **Typography:** Georgia for the two-line headline, the key figures on Census and the values on the Planet card. Segoe UI for everything else. Two families, no third.
- **Panels:** #FFFCEE (one step lighter than the page), 1 px border #E2DAB9, radius 6 px, no shadow. Panel title Segoe UI Semibold 15 pt, subtitle 11 pt.
- **Takeaway panel:** one dark-olive panel per page (Census, How sure) holds the sentence to remember, with a small yellow heading, cream text and #C8DAA6 secondary text.
- **Yellow and light green never carry text or thin marks on cream** (1.3 : 1 and 1.4 : 1). Yellow appears on the dark rail and dark panels, or as a filled button with dark-olive text (9.2 : 1). Light green is a background tint only.
- **Rail text:** cream for the selected item, #C8DAA6 for the rest; slicer selection in yellow.
- **Spacing:** 24 px inside panels, 16 px between panels, main area starts at x = 276.

### Page 1 · Census (public)
Headline: "[Planets] planets, found in 34 years." / "Eighteen of them might be like Earth." (both lines from measures: [Planets], year span, [Earth-like Planets All]).

| Area | Visual | Fields / measures |
|---|---|---|
| rail | Slicer, vertical list, single select | DimYear[Era] |
| 292, 168, 1588, 60 | Card (new), 5 callouts in Georgia, no background, dividers on | [Planets], [Host Stars], [Multi-planet Systems], [Planets Within 100 ly], [Nearest Distance (ly)] |
| 276, 244, 900, 412 | **Stacked column chart** (one y-axis, no secondary axis): "When were they found?" | X DimYear[Year]; Y [Planets]; Legend DimDiscovery[Method Group]; Tooltips [Planets Cumulative], renamed "Planets known by then"; subtitle bound to [Discovery Timeline Text] with fx |
| 1192, 244, 700, 412 | **Clustered bar chart**, sorted descending: "How were they found?" | DimDiscovery[DiscoveryMethod] (top 5 plus "other" via Top N filter), [Share of Planets], data labels as %, [Planets] in tooltips |
| 276, 672, 700, 384 | **Scatter**: "What kinds of worlds?" | X OrbitalPeriodDays (log), Y RadiusEarth (log), Details PlanetKey, Legend DimDiscovery[Method Group Short] (Transit, Radial Velocity, Other methods: a scatter gets at most 3 colours); constant lines Y = 1.6 "rocky-size limit" and the Earth point from RefSolarSystem as a labelled constant-line pair |
| 992, 672, 470, 384 | **Funnel**: "How few are like Earth?" | 'Funnel Step'[Step] sorted by StepOrder, [Funnel Count]; last step in olive green, the rest in warm grey #C0B6AC |
| 1478, 672, 414, 384 | Rectangle shape, dark olive, radius 6 px | Takeaway panel background |
| 1502, 690, 366, 270 | Text box with a dynamic value, Georgia 15 pt, cream | Heading "THE TAKEAWAY" in yellow, then [Habitable Zone Text] |
| 1502, 976, 366, 52 | Button, page navigation, yellow fill, dark-olive text | "See the shortlist" → Shortlist |

### Page 2 · Shortlist (board)
Headline: [Shortlist Headline], split over two lines ("Eighteen worlds pass the test." / "Ten of them almost certainly."). Sub-headline: the one-sentence definition.

| Area | Visual | Fields / measures |
|---|---|---|
| rail | Slicer, vertical list, single select | 'Rank Lens'[Lens] |
| rail | Text (bound to [Lens Subtitle]) | Explains the selected lens. Built 30.11.: the size slider was dropped, so all 18 planets always show and the table and chart rows line up. |
| 276, 186, 1130, 780 | **Table** | [Shortlist Rank], PlanetName, [Distance (ly)], [Found By], [Suitability Score] (data bar #C0B6AC), [Likely Text] (✓ ◐ ✗ plus %), [Rank Range Text], [Caveat Short]; visual filter Box Group = Earth-like; sorted by rank; rank-1 row tinted by [Rank 1 Tint] |
| 1422, 186, 470, 780 | **Stacked bar chart as a range chart** | Y PlanetName sorted by rank; X a transparent [Band Start], then the 1σ band in two pieces around a dark tick at the catalogue value (green transit, blue radial velocity); axis 0.5 to 1.02; constant line X = 1. The tick is 0.006 wide for visibility. |
| 292, 976, 1580, 24 | Text (legend) | Green circle = transit, radius measured. Blue diamond = radial velocity, radius inferred, default band. |
| 292, 1008, 1580, 56 | Text | [Trade-off Text] |
| – | Drillthrough | Right-click any planet → Planet card; tooltip page on the table and the band chart |

The "Similarity vs certainty" scatter is no longer on this page: the table and the band chart carry both values per row. [Nearest Candidate Text] and [Shortlist Missing Data Text] move to the tooltip page and to page 3.

### Page 3 · How sure are we?
Headline: "Sure about size and sunlight." / "Much less sure about mass." Sub-headline from [Definition Text].

| Area | Visual | Fields / measures |
|---|---|---|
| 276, 204, 700, 440 | **Scatter**: "The Earth-like box" | X [Box X] (position in the zone, -0.6 to 1.5), Y [Box Y] (Earth radii, linear 0 to 4, so planets above 4 are off the chart), Details PlanetName, Legend Box Group, Size [Box Size]; dashed lines at 0, 1, 0.5 and 1.6. Built 30.11.; marker shapes: circle Earth-like, triangle near miss, diamond disputed, square other. |
| 992, 204, 500, 440 | **100 % stacked bar chart**: "What is really measured?" | Y 'Quality Field'[Field], X [Quality Share], Legend 'Quality State'[State]; labels are cream text on dark chips |
| rail | Slicer, single choice | 'Quality Scope'[Scope], default All planets; drives headline, quality and error charts |
| 1508, 204, 384, 440 | **Clustered bar chart**: "How large are the error bars?" | Y 'Quality Field'[Field], X [Relative Error] (linear, axis end [Error Axis Max]), Legend 'Error Stat'[Statistic] |
| 276, 656, 820, 408 | **Line chart as a bump chart**: "Does the ranking hold?" | X 'Rank Lens'[Lens], Y [Shortlist Rank] (axis reversed, 1 at the top), Legend PlanetName, visual filter [Shortlist Rank] is not blank; line colour by discovery method, set per series (transit planets olive green, radial-velocity planets blue); the 6 planets that stay in the top 10 get a 3 px line, the rest 1.5 px; series labels on, so the name and not the colour identifies each planet |
| 1112, 664, 780, 392 | Rectangle shape, dark olive, plus a text box with 5 dynamic values in cream | Heading "HOW MISSING DATA WAS HANDLED" in yellow; [Missing Data Rules Text], [Hidden Candidate Check Text], [Certainty Column Caveat Text], [Similarity Trap Text], [Shortlist Missing Data Text] |

### Page 4 · Planet card (drillthrough, field FactPlanet[PlanetName])
Built 30.11. Headline: [Card Line 1] / [Card Line 2]. Sub-headline: [Card Subhead]. Hidden page, default planet TRAPPIST-1 e, opened by the button on the Shortlist or by right-click.

| Area | Visual | Fields / measures |
|---|---|---|
| 1716, 40, 172, 46 | Back button | built-in back action |
| 276, 204, 540, 420 | Table "Catalogue values" | 'Earth Compare'[Metric], [Card Value], [Card Unit], [Card Known] |
| 832, 204, 560, 420 | Scatter strip "Where in the habitable zone?" | 'System'[Sys Letter], [Sys Position] (-1 to 2.5), [Sys Y], [Sys Dot Size], colour [Sys Colour]; lines at 0, 1 and Earth |
| 1408, 204, 484, 420 | Clustered bar chart "Compared with Earth" | 'Earth Compare'[Metric], [Ratio to Earth], line at 1, axis end [Compare Axis Max] |
| 276, 640, 800, 250 | Clustered bar chart "How certain is it?" | 'Certainty Rule'[Rule], [P Rule] |
| 276, 900, 800, 164 | Range bar "Earth Similarity" | the Shortlist band measures, axis 0 to 1.02; [ESI Subtitle] with caveats |
| 1092, 640, 800, 424 | Table "The ... system" | 'System'[Sys Name], [Sys Radius], [Sys Sunlight], [Sys Zone], [Sys Size]; row tint [Sys Tint] |

### Tooltip page "Candidate" (480 × 320, hidden)
A card with [Card Title], a multi-row card with [ESI Band Text], [P Rocky Size], [P In Habitable Zone] and [P Earth-like], and a text box with [Flags Text] and [Nearest Candidate Text].

**Built-in share:** the four built pages hold 75 objects (30.11.). All are core visuals, so the share is 100 %. There is no Deneb, no SVG measure, no HTML visual and no image.

---

## 6. DAX measures (`measures.dax`)

### Setup order
1. Load the data and set up the relationships (header of `measures.dax`).
2. Create the Part A tables and the three calculated columns (Method Group, Method Group Short, Box Group).
3. Paste the whole file into **DAX query view** and run it.
4. Compare the 6 result tabs with the expected values in Part C.
5. Click **Update model with changes**, which saves all measures in one step.

### Measure groups (display folders)
| Folder | Measures | Purpose |
|---|---|---|
| 01 Settings | Rocky Min/Max Radius, Certainty Cut-off, Default Error Percentile, High Similarity Cut-off | Thresholds live in one place; every narrative quotes them from here |
| 02 Census | Planets, Host Stars, Multi-planet Systems, Disputed Planets, Planets Within 100 ly, Nearest/Median Distance, Planets Cumulative, Share of Planets, Snapshot Date Text, **Census Headline**, **Discovery Timeline Text**, **Habitable Zone Text**, Funnel Count | Page 1 |
| 03 Definition | Earth-like Planets (+ All, Sure, Sure All), Is Earth-like, Share Mass Not Measured, **Definition Text**, **Eligibility Text** | Rules 1–3 |
| 04 Planet values | Planet Radius/Insolation, ESI, HZ Position, Distance (ly), HZ Inner/Outer Flux, Discovery Method, Method Colour, Default Rel Error Radius/Insolation, Radius/Insolation Error Missing, Radius/Insolation Low/High, **ESI Low/High**, ESI Band Text, **P Rocky Size**, **P In Habitable Zone**, **P Earth-like**, Flags Text | Section 3 |
| 05 Ranking | **Suitability Score**, Suitability Score Ranked, **Shortlist Rank**, Rank Confidence-weighted/Cautious/Central, Rank Range Text, Shortlist Size Value, In Shortlist, Closeness | Lenses and top-N |
| 06 Shortlist narrative | **Shortlist Headline**, Nearest Candidate Text, Trade-off Text, Shortlist Missing Data Text, Ranking Stability Text | Page 2 |
| 07 Data gaps | Quality Scope Rows, Quality Count, Quality Share, Relative Error, Unrankable Planets, Insolation Missing (+ Microlensing), Insolation Derivable, Derived Insolation (Rocky) In Zone, Hidden Candidate Check Text, Entirely Rocky/In Zone (+ Without Error Bars), Certainty Column Caveat Text, High Similarity Planets/Too Hot, Similarity Trap Text, Missing Data Rules Text | Page 3 |
| 08 Planet card | Card Title, Card Radius/Insolation/Mass Text, System Text, Earth HZ Position, Ratio to Earth | Page 4 |
| 09 Alt text | Alt Discovery Timeline, Alt Methods, Alt Funnel, Alt Shortlist Table, Alt Ranking Stability, Alt Certainty Scatter, Alt Earth-like Box, Stable Top 10 | Dynamic alt text |

### Narrative text the measures should produce (unfiltered)
- **Census Headline:** "6,470 planets orbit 4,862 stars, and 1,073 of those stars have more than one. Transit found 74% of them."
- **Discovery Timeline Text:** "The record year was 2016: 1,504 planets, 1,432 of them by transit. The Kepler and K2 missions found 52% of all planets, TESS 16%."
- **Habitable Zone Text:** "188 planets sit in their star's habitable zone, 81 of them around Sun-like G stars. None of those 81 is rocky-sized: the 21 rocky-sized ones all orbit cooler M and K dwarfs."
- **Shortlist Headline:** "18 planets meet our Earth-like definition, and 10 of them are at least 90% likely to truly qualify. Ranked by confidence-weighted similarity, Kepler-1649 c comes first: Earth Similarity 0.897 (1σ band 0.722–0.913), 95% likely Earth-like."
- **Nearest Candidate Text:** "The nearest candidate, Proxima Cen b (4.2 light-years), ranks 4. Caveat: radius inferred from a minimum mass."
- **Trade-off Text:** "The board faces a trade-off. 7 candidates were found by radial velocity: all lie within 31 light-years, and none has a measured radius. The 11 transiting candidates have measured radii, but only 3 lie within 50 light-years."
- **Hidden Candidate Check Text:** "596 planets have no insolation value, 292 of them found by microlensing. For 267 we derived it from the star's luminosity and the orbit (Kepler's third law): 4 would sit in the habitable zone, none of rocky size. Missing insolation hides no Earth-like candidate. Derived values are used only for this check."

### Notes on the DAX
- **Number format:** set the model locale to English so FORMAT writes "6,470" and not "6.470".
- **Planet values:** they read through SELECTEDVALUE or MAXX(FactPlanet, RELATED(...)), because a planet filter does not reach DimStar (filters flow from dimension to fact).
- **Ranking:** RANKX runs over the 18 eligible rows from CALCULATETABLE(REMOVEFILTERS(FactPlanet), …), so ranks ignore the visual's own filters. Do not put DimStar slicers on page 2, or ranks go blank.
- **Speed:** if Performance Analyzer shows more than about 1 s for the table, the two default-error measures are the place to cache. Replace them with a one-row calculated table built by the same PERCENTILEX.INC expressions, and read it with MAX().
- **Boolean type:** `IsControversial` must load as True/False. If it loads as text, use `= "False"`.

---

## 7. Accessibility checklist (10 points)

**Status 30.11. (v5):** done: alt text on every object in the tab order, decorative shapes hidden, tab order (Power BI visits the highest tabOrder number first, so the file stores 5000 minus the order), marker shapes, text at 11 pt or more except slightly smaller bump-chart labels (10) and the quality chart legend (10.5), colour-blind simulation from screenshots. Contrast of grey context bars is 1.9 : 1 (their values are printed beside or on them). Open: Narrator, Windows colour filters, keyboard run in the published report.

**Alt text**
- [ ] Every visual has alt text of at most 250 characters (Format → General → Alt text). Use fx with the measures from folder 09 where the content changes (timeline, methods, funnel, shortlist table, bump chart, certainty scatter, Earth-like box).
- [ ] Text boxes, the gauge and the cards get a short static alt text that names what they show.
- [ ] Decorative shapes and backgrounds are marked *Hidden from tab order* and have no alt text.

**Tab order** (Selection pane → Tab order, per page)
- [ ] Census: headline → page navigator → Era slicer → key figures → timeline → methods → scatter → funnel → habitable-zone text → button.
- [ ] Shortlist: headline → page navigator → lens slicer → lens note → table → band chart → legend → trade-off text.
- [ ] How sure: headline → page navigator → box scatter → quality bars → scope slicer → error bars → bump chart → rules text.
- [ ] Planet card: headline → back button → values → habitable-zone gauge → Earth comparison → certainty bars → similarity band → system text.

**Contrast** (WCAG 2.1; computed for this palette on the page colour #FBF5DB and the panel colour #FFFCEE)
| Use | Colour | On page | On card |
|---|---|---:|---:|
| Body text, headlines (dark olive) | #26331A | 12.2 : 1 | 13.0 : 1 |
| Secondary text | #55633F | 5.9 : 1 | 6.3 : 1 |
| Eyebrow text | #4F6B2A | 5.5 : 1 | 5.9 : 1 |
| Series 1, olive green (palette) | #76944C | 3.1 : 1 | 3.3 : 1 |
| Series 2, blue | #2A78D6 | 4.0 : 1 | 4.3 : 1 |
| Series 3, raspberry | #C0457E | 4.4 : 1 | 4.6 : 1 |
| Series 4, dark brown | #7A4A00 | 6.8 : 1 | 7.3 : 1 |
| "Other" groups (neutral, never a fifth hue) | #3A382F | 10.7 : 1 | 11.4 : 1 |
| Status good (icon + label only) | #1E8E3E | 3.8 : 1 | 4.1 : 1 |
| Status warning (icon + label only) | #B26A00 | 3.9 : 1 | 4.1 : 1 |
| Status bad (icon + label only) | #C4381F | 4.9 : 1 | 5.2 : 1 |
| Context bars and points (palette warm grey) | #C0B6AC | 1.8 : 1 | 1.9 : 1 (background or fill only) |
| Highlight tint (palette light green) | #C8DAA6 | 1.4 : 1 | 1.5 : 1 (background or fill only) |
| Accent fill (palette yellow) | #FFD21F | 1.3 : 1 | 1.4 : 1 (background or fill only) |

On the dark-olive rail and takeaway panels: cream text 12.2 : 1, light green #C8DAA6 8.9 : 1, yellow 9.2 : 1. Dark-olive text on the yellow button 9.2 : 1.

**Which colour goes where** (always in this order; set each series colour by name in the format pane, because Power BI otherwise assigns theme colours alphabetically)
| Visual | Olive green | Blue | Raspberry | Ochre | Neutral |
|---|---|---|---|---|---|
| Discovery timeline (stacked columns) | Transit | Radial Velocity | Microlensing | Imaging | Other (7 methods) |
| "What kinds of worlds?" scatter | Transit | Radial Velocity | – | – | Other methods |
| Shortlist scatter, bump chart | Transit | Radial velocity | – | – | – |
| Earth-like box scatter | Earth-like | Disputed | Near miss | – | Other planets |
| "What is measured?" stacked bars | Measured with error bars | Measured, no error bars | Estimate, limit or minimum | – | Missing |
| "How large are the error bars?" | Median | 90th percentile | – | – | – |
| Single-series bars, funnel, gauge | all | – | – | – | – |

- [ ] Text ≥ 4.5 : 1 and chart marks ≥ 3 : 1. All text and series colours above pass; the three palette tints are never text or thin marks.
- [ ] Yellow is never a data colour. If a chart needs a fifth group, it folds into the neutral.
- [ ] No orange or red series next to the olive green: the pair fails the red-green check (ΔE 4.4 under deuteranopia).
- [ ] Series colours are marks only. Text, values and labels stay #26331A or #55633F, including legend labels and data labels.
- [ ] No visual shows a sixth colour. If Power BI invents a tint, a series was not assigned by name.

**Colour-vision deficiency**
- [ ] The four series colours were machine-checked on the panel colour (dataviz palette validator, light mode). In stacking order the worst neighbouring pair keeps ΔE 13.7 under deuteranopia. The first three, used in scatters, keep ΔE 9.3 across all pairs under deuteranopia and 9.0 under tritanopia.
- [ ] Olive green is the weakest mark (3.1 : 1 on the page, 3.3 : 1 on panels), so green series always carry data labels or a legend plus the marker shape.
- [ ] Colour is never the only cue:
  - transit = circle and RV = diamond markers;
  - P icons carry text labels;
  - legends are always on, plus direct labels on the bump chart and the box scatter;
  - stacked bars keep data labels on and a 2 px gap between segments.
- [ ] Test every page with Windows 11 Settings → Accessibility → Color filters (Deuteranopia, Protanopia, Tritanopia, Grayscale). Keep the screenshots for the submission notes.

**Keyboard and screen reader**
- [ ] Ctrl+F6 reaches the canvas, Tab moves between visuals, Ctrl+→ enters a visual, and "Show as a table" works on every chart.
- [ ] Narrator reads title, type and alt text in a sensible order on all 4 pages.
- [ ] Every chart has a title phrased as a question or finding, and axis titles have units (Earth radii, × Earth's sunlight, light-years).
- [ ] Minimum font sizes: 11 pt for labels and table cells, 12 pt for body text, 32 pt for the page headline. Use Georgia for headlines and key figures, Segoe UI for everything else.
- [ ] Nothing animates by itself, and there is no text inside images.

**Theme file** (saved as `second_earth_theme.json` in this folder; View → Themes → Browse for themes)
```json
{
  "name": "Second Earth olive cream yellow",
  "dataColors": [
    "#76944C",
    "#2A78D6",
    "#C0457E",
    "#7A4A00",
    "#3A382F"
  ],
  "background": "#FFFCEE",
  "foreground": "#26331A",
  "tableAccent": "#76944C",
  "good": "#1E8E3E",
  "neutral": "#B26A00",
  "bad": "#C4381F",
  "textClasses": {
    "callout": {
      "fontSize": 26,
      "fontFace": "Georgia",
      "color": "#26331A"
    },
    "title": {
      "fontSize": 15,
      "fontFace": "Segoe UI Semibold",
      "color": "#26331A"
    },
    "header": {
      "fontSize": 12,
      "fontFace": "Segoe UI Semibold",
      "color": "#26331A"
    },
    "label": {
      "fontSize": 11,
      "fontFace": "Segoe UI",
      "color": "#55633F"
    }
  },
  "visualStyles": {
    "page": {
      "*": {
        "background": [
          {
            "color": {
              "solid": {
                "color": "#FBF5DB"
              }
            },
            "transparency": 0
          }
        ]
      }
    },
    "*": {
      "*": {
        "background": [
          {
            "color": {
              "solid": {
                "color": "#FFFCEE"
              }
            },
            "transparency": 0
          }
        ],
        "border": [
          {
            "show": true,
            "color": {
              "solid": {
                "color": "#E2DAB9"
              }
            },
            "radius": 6
          }
        ],
        "dropShadow": [
          {
            "show": false
          }
        ],
        "visualHeader": [
          {
            "show": false
          }
        ]
      }
    }
  }
}
```

### Second skin: light editorial (after the main build is finished)

**Order of work:** build and finish the report in the main design (olive, cream and yellow) first. Only then save a copy of the .pbix and apply the editorial skin to the copy. The layout, visuals, measures and alt text are identical; only colours and a few shapes change. Submit one of the two, not both (one entry per round).

Mockup: `mockups/report_pages_editorial.html`. Theme: `second_earth_theme_editorial.json`.

**What changes when the skin is applied**
- [ ] View → Themes → Browse for themes → `second_earth_theme_editorial.json`.
- [ ] Left rail: rectangle fill white, 1 px right border #BFCBD3. Add a red tab (44 × 16 px, #E3120B) at the top left of the rail.
- [ ] Every panel: radius 0. Add a 2 px red line across the top edge and a red tab (36 × 10 px) at its top-left corner. These are shapes, hidden from tab order.
- [ ] Page navigator: selected page fill #E3EBF0 with a 4 px red bar; text #121212.
- [ ] Headline text box: line 1 #121212, line 2 #4A5258. Panel titles Segoe UI Bold.
- [ ] Re-assign the series colours by name in every chart (theme colours do not follow the entity): blue, orange, green, ochre, neutral, in the same order as the main build.
- [ ] Data bars in the shortlist table: #8FA6B5. Funnel: last step blue, the rest #8FA6B5.
- [ ] Method Colour measure: change the five hex values to the editorial data colours if any visual uses it.
- [ ] Re-run the Windows colour filters and Narrator on all four pages.

**Contrast** (page #FFFFFF, panel #E3EBF0)
| Use | Colour | On page | On panel |
|---|---|---:|---:|
| Body text, headlines | #121212 | 18.7 : 1 | 15.5 : 1 |
| Secondary text | #4A5258 | 8.0 : 1 | 6.6 : 1 |
| Accent rule and tab (red, never data or text) | #E3120B | 4.8 : 1 | 4.0 : 1 |
| Series 1, blue | #2A78D6 | 4.4 : 1 | 3.7 : 1 |
| Series 2, orange | #D2551F | 4.2 : 1 | 3.4 : 1 |
| Series 3, green | #13946A | 3.8 : 1 | 3.2 : 1 |
| Series 4, ochre | #7A4A00 | 3.7 : 1 | 3.1 : 1 |
| "Other" groups (neutral) | #7A7A7A | 4.3 : 1 | 3.6 : 1 |
| Status good (icon + label only) | #1E8E3E | 4.2 : 1 | 3.5 : 1 |
| Status warning (icon + label only) | #B26A00 | 4.2 : 1 | 3.5 : 1 |
| Status bad (icon + label only) | #C4381F | 5.3 : 1 | 4.4 : 1 |

- The data colours pass the palette validator on the panel colour in light mode: worst neighbouring pair ΔE 8.5 under protanopia, first three across all pairs ΔE 10.0 under deuteranopia, every mark at least 3 : 1.
- Style source: The Economist Group brand guide (2017), used for conventions only: serif headlines with sans labels, a red accent rule, blue-grey panels, red used sparingly. No logo, name or proprietary font is used.

---

## 8. Fair-play checklist (5 points; one line per rule in the brief)

- [ ] Submit the **.pbix only**, as one entry with the contest tag, in the Fabric Community Contests Gallery before 09.12.2026 23:59 PT.
- [ ] **At most 5 reachable pages:** 4 are used (Census, Shortlist, How sure, Planet card); the tooltip page does not count.
- [ ] **No bookmarks.** Navigation is page-navigation buttons plus drillthrough. Bookmarks pane is empty.
- [ ] **Every page exactly 1920 × 1080.** The tooltip page is a tooltip type at 480 × 320.
- [ ] **A Census page** for the public (what is out there and how it was found) and **a Shortlist page** for the board, both present.
- [ ] **"Earth-like" defined** with thresholds on the report: the [Definition Text] measure on page 3, quoted in short on page 2.
- [ ] **5 to 25 planets ranked** from most to least suitable: 18 are ranked, all of them always visible.
- [ ] **Certainty of the key measurements shown:** ESI band, P(rocky), P(in HZ), error-bar chart, relative-error chart and rank ranges.
- [ ] **Missing data shown, and its handling stated:** quality chart, rules R1–R7 on page 3, flags per planet, and the hidden-candidate check.
- [ ] **At least 75 % built-in visuals:** 100 %, with no custom visuals imported.
- [ ] **No page built mainly from Deneb, SVG or HTML:** none used.
- [ ] **No dataset value changed:** no Power Query step replaces, fills or deletes values. Added items are only calculated tables, the `Method Group` and `Box Group` labels, and measures.
- [ ] **No external or newer data:** no web source, no refresh from NASA, nothing typed in apart from labels. RefSolarSystem is part of the contest data, and the habitable-zone model is already in DimStar.
- [ ] **No planet images**, photos or artist's impressions, and no generated pictures. Icons in the report are text symbols only.
- [ ] **Earth Similarity labelled** as "the contest's Earth Similarity score (not NASA's)" in the table header tooltip and on page 3.
- [ ] **Own original work.** These measures are drafts for Simon, who builds and edits the report himself.

---

## 9. Gallery description (draft, 120 words)

> Four pages, core Power BI visuals only; every sentence on them is a DAX measure. Census shows the public what is out there and how it was found; Shortlist gives the telescope board a ranked list.
> Earth-like = rocky size (0.5 to 1.6 Earth radii), inside its star's conservative habitable zone (runaway- to maximum-greenhouse limit) and not disputed in the archive. 18 of 6,470 planets qualify; none orbits a Sun-like star.
> Rank = Earth Similarity × the probability, from each planet's own error bars, that it truly meets the definition. Each candidate shows its similarity band and its rank range under two other lenses. Missing error bars are never treated as exact; a check shows missing insolation hides no candidate.

Gallery image: a 1920 × 1080 screenshot of the Shortlist page, with no planet imagery.

---

## 10. Schedule (about 16 hours, kept away from the thesis December milestone)

| When | Step | Hours |
|---|---|---:|
| 26.–27.11. | Get the starter .pbix, check names, relationships and the data dictionary; Part A tables; run `measures.dax`; all 6 checks match | 2.5 |
| 28.–30.11. | Theme, page sizes, Census page | 3 |
| 01.–03.12. | Shortlist page plus tooltip page | 4 |
| 04.–05.12. | "How sure are we?" page and Planet card | 3.5 |
| 06.–07.12. | Accessibility pass (alt text, tab order, colour filters, Narrator, keyboard) and Performance Analyzer | 2 |
| 08.12. | Fair-play checklist, screenshot, gallery text, **submit a day early** | 1 |

After it is posted:
- **Applications:** the gallery link can go into the Leonhard Weiss and Bentley InnoMed letters as one sentence: Power BI, DAX measures, uncertainty and missing data made visible. Do not mention Fabric, and write "finalist" only if it happens.

---

## 11. Open points for Simon

1. **Starter .pbix and dictionary.** Please download the starter .pbix as well and save it in this folder. I can then check table and column names, any measures it already has, and the data-dictionary wording against section 1.5.
2. **Relationship to DimYear.** If the starter has no `DiscoveryYear → DimYear[Year]` relationship, create it. The timeline, cumulative and peak-year measures need it.
3. **Error bars on bar charts.** If your Desktop build offers no error bars on the clustered bar chart, use the line-chart fallback in section 5.
4. **Your call on the default lens.** Confidence-weighted puts Kepler-1649 c first. Cautious would put TOI-700 d first, and Central also puts TOI-700 d first. The plan argues for confidence-weighted because it applies the definition and the error bars together.
5. **Brief rules.** I worked from the brief summary in your notes, not the official page. Please check the official brief once for anything not listed in section 8, such as the tag name or the image size.

**Status 01.12.2026 (v6):** Simon chose the Night + Yellow palette. SecondEarth-v6.pbix is v5 recoloured (generator tools/build_pbip_v6.py, project SecondEarth6/, theme second_earth_theme_night.json); page #0D1826, panel #152436, text #F2F5F8, yellow #FFD21F only for the answer. Census funnel ends at Rocky size, the 18 is its own yellow block (measure Earth-like Number, follows the era slicer). v5 unchanged. Simon edits v6 by hand from here: never regenerate or overwrite it. Open: drillthrough and colour-vision check not repeated in v6.

**Status 01.12.2026 22:20 (v7, current file):** SecondEarth-v7.pbix = Simon hand-edited v6 plus finished Census page (project SecondEarth7/, patches tools/patch_v7.py and patch_v7b.py): Funnel Bridge has step 5 (6470/5794/183/21/18); yellow block clickable via transparent 100% bar chart answer_click; funnel and block filter the other charts; funnel_bg shape holds the card so selecting the funnel never hides the 18. Click tests passed (18, 21, 183, Kepler 8). Work only in v7; v5/v6 unchanged (v6 on disk lacks the last hand edits). Not repeated: pages 2 to 4, screen reader, colour vision.

**Status 02.12.2026 10:10 (v8, current file):** SecondEarth-v8.pbix = v7 plus finished Shortlist page (project SecondEarth8/, patches tools/patch_v8.py, v8b, v8c, v8d). Band chart 548 px high with a light tick (#F2F5F8) and 10 pt labels, all 18 rows visible. Below it an info card made of shapes (info_bg, info_head, info_t1..t4) bound to new measures Top Pick Key, Info Key, Info Heading, Info Subtitle, Info Rank/Likely/Radius/Sunlight/Distance/Method Text, Alt Info Card: with no row selected it shows the nearest planet at least 90 % likely (Proxima Cen b), a selected row shows that planet. Button renamed "Open full planet card". The new cardVisual was dropped because it hid its second tile row. Tested: default card, Kepler-1652 b selected. v7 unchanged. Not rechecked: pages 3 and 4, screen reader, colour vision.

**Status 02.12.2026 11:25 (v8 updated, current file):** SecondEarth-v8.pbix now has the Shortlist table in formula order (Earth Similarity, × Likely Earth-like, = Score) and the band chart replaced by a scatter "Why this order?" (X = P Earth-like, Y = ESI, colour = method, dashed 90% line, alt text measure Alt Rank Scatter). Project SecondEarth9/, patch tools/patch_v9.py; previous v8 kept as SecondEarth-v8_backup_1011.pbix (band chart version). Error bands no longer on page 2; they remain on page 3 and in the tooltip 1σ band. Tested: Kepler-1652 b point click updates card, button and table.

**Status 02.12.2026 11:50:** Shortlist table rebuilt in project SecondEarth9/ (patches tools/patch_v10.py, patch_v10b.py, rowPadding 6): columns # | Planet | HOW THE SCORE IS BUILT (Earth Similarity, Size OK, × Zone OK, = Likely, Score) | Ranks (3 lenses) "a · b · c" (measure Rank Lens Text) | ADDITIONAL INFORMATION (Light-years, Found by, Caveat). New measures Size OK, Zone OK, Rank Lens Text; Lens Subtitle lens 1 now names the full formula. Table title moved to shape rank_title, panel to rank_panel, group labels grp_score_*/grp_extra_*. Boxplot rejected (no built-in boxplot; only 3 ranks per planet). Not yet saved into SecondEarth-v8.pbix (a Windows shell window blocked the clicks); backups SecondEarth-v8_backup_1011.pbix and _1124.pbix.

**Status 02.12.2026 12:34:** SecondEarth-v8.pbix saved with the full score-breakdown table (see 11:50 entry), all 18 rows visible. Project SecondEarth9/ matches it (rowPadding 6 re-applied after an older window saved over it). Backups: SecondEarth-v8_backup_1011.pbix (band chart), _1124.pbix (scatter, old table).

- 02.12.2026 13:14: Shortlist info card default is now the safest pick (GJ 1002 b: >=90 % likely, never below rank 5 in any lens, 15.8 ly) with TOI-700 d as contrast (ranks 6 · 1 · 1, only 82 % likely). Measures Top Pick Key and Contrast Pick Key (tools/patch_v11.py, positions patch_v11b.py). Saved as SecondEarth-v8.pbix; project SecondEarth9 saved from the same window. Backup before this step: SecondEarth-v8_backup_1234.pbix. Still open before 9.12.: pages 3 and 4, tab order/screen reader, colour-vision check.
- 02.12.2026 13:38: headline line 2 'The most Earth-like are not the surest.' (Simon's own edit, carried into the project); two key-finding lines at the bottom replace the trade-off sentence (measures Key Finding Safest / Key Finding Similar, also alt text); legend line shortened to fit; scatter labels only for #1, safest pick and most Earth-like via label layer 'bands_labels' under the interactive scatter (measures Top Score Key, Scatter Highlight, Label X, Label Y). tools/patch_v12.py + patch_v12b.py. Saved v8.pbix and project; previous v8 in SecondEarth-v8_backup_1314.pbix.
- 02.12.2026 14:06: both key findings moved into the info box (shapes finding_1/finding_2 + finding_rule; measures Finding Safest/Similar Title/Text, alt text Key Finding Safest/Similar); info heading, four value tiles and the bottom finding lines removed (tools/patch_v13.py). Saved in project SecondEarth9 at 14:06; v8.pbix NOT yet overwritten because the old v8 window was still open (v8 13:37 also in SecondEarth-v8_backup_1337.pbix).
- 02.12.2026 14:08: SecondEarth-v8.pbix saved with the findings in the info box (same state as project SecondEarth9 14:06).
- 02.12.2026 14:40: variant A built (tools/patch_v14.py, mockup tools/mock_highlight.py, mockups/shortlist_highlight_A/B): the three candidates (Top Score Key, Top Pick Key, Contrast Pick Key) get the olive row tint (measure Candidate Tint, was Rank 1 Tint) and yellow names (Candidate Name Color) in the table, a yellow ring in the scatter (label layer bands_labels: yellow fill, bubbleSize 4, yellow border), and three statements in the box (finding_0 Top score with measures Finding Top Title/Text, finding_1 Safest, finding_2 Most Earth-like; alt text Alt Finding Top/Safest/Similar; Key Finding Safest/Similar deleted). Scatter 470 high, box y 672 h 294, legend 2 lines with 'Yellow: the three candidates described in the box on the right.' Saved project 14:39 and v8.pbix 14:40 (confirmed by file time); previous v8 in SecondEarth-v8_backup_1408.pbix; Simon's own save SecondEarth-v8_14_35.pbix.
- 02.12.2026 15:02: submission pack in submission/ (02_Shortlist.png main image, 01_Census.png, 03_How_sure_are_we.png, cut from the Power BI PDF export at 1920x1080; Second_Earth.pbix = v8 15:00; gallery_entry.md with title, ~170-word description, short version, open points). Contest tag not found: community.fabric.microsoft.com returns 403 to automated reads, Simon takes it from the brief. Also 15:00: headline line 1 'No single winner.' (Simon's edit), headline alt text = both lines (Alt Shortlist Headline), scatter label layer hides its own title/axis text (doubled text looked bold) - tools/patch_v15.py. Open: German locale shows decimal commas and 'Alle auswählen' in the export images.
- 02.12.2026 15:35: images and PDF in submission/ exported again with English number format (6,470 / 0.897 / 'Select all'). Needed both Power BI Desktop application language en-US (HKCU UICulture) AND Windows Regionales Format English (United States): Desktop visuals take their number format from the Windows regional format, not from the app language; the format list only offers installed languages, so Simon added English (US) as a language first. Old German-format export and the 15:00 pbix copy in submission/_old_german_format/. Second_Earth.pbix = v8 saved 15:26 (Simon saved v8 on close at 15:19 and 15:26; project SecondEarth9 is still at 14:59, so any change after 15:00 is only in v8). Simon to set Windows Regionales Format and Land oder Region back to Deutschland afterwards. Optional cosmetic: Census scatter log axis reads 1,000.0 / 100,000.0.
- 02.12.2026 16:20: tools/patch_v16.py: tab order fixed (Power BI tabs from the HIGHEST tabOrder down; negative = left out; checked in the Selection pane): Census headline line 2 now after line 1; Shortlist reads rail button, table title, table, scatter, Top score / Safest / Most Earth-like, legend, missing-data line, source; label layer bands_labels out of the tab order. New measure 'Shortlist Gap Line' + shape gap_note (x 292, y 1026, 12 pt, alt text = measure): 'Missing data: 7 of 18 radii and 1 of 18 insolation values have no error bar; they get the 90th-percentile error ... never zero. Mass is not scored. More on page 3.' (first run lacked the closing DAX quote: Python triple quote ate it; fixed). Project saved 16:17, v8.pbix 16:18 (backup SecondEarth-v8_backup_1605.pbix), submission images/PDF/pbix refreshed 16:20. Reviewed Tiago Bocardi's public Round 2 report (Mission, Census, Shortlist pages; evidence classes A/B/C, explicit 'Board recommendation #01 Kepler-1649 c', decision caveat 'observation priority, not confirmed habitability', census bias notes 'transit found 74%, so the catalogue favours planets that pass in front of their star', table shows radius/starlight intervals).
- 02.12.2026 16:46: tools/patch_v17.py (Simon: 'GJ 1002 b add the 3'). (1) Board recommendation in the Shortlist box, measure-driven: 'Look first: GJ 1002 b, the safest pick' (box moved to the top), 'Then Kepler-1649 c, the top score', 'Then TOI-700 d, the most Earth-like'; Top Score Key now uses the confidence-weighted rank, so the box and the yellow rows show the same three planets in every lens (before, the cautious and central lenses named TOI-700 d twice and highlighted only two rows); Finding Top Text score pinned to lens 1. (2) Shortlist subtitle adds 'This is an observing priority, not proof of habitability: atmosphere, water and life are unknown.' (subhead width 1590). (3) Census takeaway line 3, new measure 'Takeaway Line 3' + shape take_3 (y 876, h 104, Georgia 15, tabOrder between line 2 and the button, alt text = measure): 'Partly how we search: transit found 74% of all 6,470 planets and sees small planets best around small stars.' (top method and share follow the era slicer; blank when no rocky planet in the zone); take_1/take_2 tightened to h 70 and their alt text is now the measure, not a literal. Tab order checked in the Selection pane. Project saved 16:43, v8.pbix 16:44 (backup SecondEarth-v8_backup_1640.pbix), submission images/PDF/pbix refreshed 16:46 (previous set in submission/_old_1620), gallery_entry.md description updated.
- 02.12.2026 17:16: accessibility pass (Simon: 'Yes, check next'). Colour vision: Machado 2009 simulations (deuteranopia, protanopia, tritanopia, greyscale) of the three exported pages plus the dataviz palette validator on the panel surface #152436. Yellow highlights and the shape-coded scatters hold; the Census timeline's five method colours did not (light blue vs tan dE 13.4 under normal vision, all five close in greyscale) and light blue meant 'Other (7 methods)' there but all other methods in the scatter below. Fix (tools/patch_v18.py): timeline stacks Method Group Short (Transit #6F8FB0, Radial Velocity #E5E9D5, Other methods #96674C), the scatter's Other methods also #96674C (validator: CVD worst dE 13.9, normal 15.5, brown 3.25:1 on the panel; lightness-band and chroma-floor checks fail by design of the muted palette). Text contrast measured on the rendered PNGs: all text 5.2:1 or more (slicers #0D1826 on #7488A0 about 5.3:1, yellow names on the olive rows 6.9:1); only the table score bars and funnel bars sit below 3:1, both labelled with numbers. Screen reader (Power BI reads title, type, alt text): 'Alt Rank Scatter' had been broken since patch_v9 (lost closing DAX quote, also fixed in patch_v9.py), so the Why-this-order scatter had no alt text; alt text that repeated the title was replaced (findings box alt = finding text, Shortlist headline alt = line 2, takeaways 'Takeaway n of 3', gap line 'Missing data on the shortlist'); Census headline alt = new measure 'Alt Census Headline' ('18 of them might be like Earth.') and the line-3 shape is out of the tab order; table heading alt (was empty) = Lens Subtitle. No live Narrator listen. After reopening, the slow Census scatter query (about 10 s) was cancelled once by page switching ('The operation was canceled'); Performance analyzer > Refresh visuals redrew it, and the export is clean. Project saved 17:12, v8.pbix 17:13 (backup SecondEarth-v8_backup_1650.pbix), submission images/PDF/pbix refreshed 17:16 (previous set in submission/_old_1646), gallery_entry.md has an Accessibility paragraph.
- 02.12.2026 17:43: tools/patch_v19.py (Simon: the yellow ring around the three recommended points did not fit). The ring is the label layer bands_labels drawn under the scatter bands; only bands_labels carried the panel border (#2C3F55, radius 6), which moved its plot area by about 1.5 px, so the ring showed as a crescent at the lower right. bands now carries the same border (drawn on the same spot), and the ring point is larger (bubbleSize 4 -> 12), so a 2 px ring sits evenly around each point (checked pixel by pixel on the 1920 export). Project saved 17:38, PDF exported 17:39, v8.pbix 17:42 (backup SecondEarth-v8_backup_1713.pbix), submission images/PDF/pbix refreshed 17:43 (previous set in submission/_old_1716). Known leftover: neighbouring points still cover part of the GJ 1002 b ring and label (the label layer has to stay underneath, or it would block the scatter tooltips).
