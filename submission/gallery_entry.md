# Gallery entry: Find Us a Second Earth (Round 2)

Prepared 02.12.2026 from SecondEarth-v8.pbix (saved 17:42: yellow ring on the Why-this-order scatter centred on its point; 17:13: accessibility pass with screen-reader text and a colour-blind-safe Census timeline; board recommendation, limitation sentence and search-bias takeaway from 16:44; tab order and missing-data line from 16:18). Images and PDF exported at 17:39 with Power BI Desktop and the Windows regional format both set to English (United States), so all numbers use 6,470 and 0.897. Simon submits it himself in the Fabric Community Contests Gallery before 09.12.2026 23:59 PT.

## Files in this folder

| What the gallery asks for | File |
|---|---|
| An image of your report | `02_Shortlist.png` (1920 × 1080); `01_Census.png` and `03_How_sure_are_we.png` if more than one image is allowed |
| Your .pbix file | `Second_Earth.pbix` (copy of SecondEarth-v8.pbix, 17:42) |
| Short description | below |
| Official contest tag | `world champs atl 2027` (the form's tag list, pasted by Simon 02.12.; the finals are at FabCon Atlanta, 8 to 12 March 2027), optionally also `dataviz world championship`. If the official brief names another tag, the brief wins |
| Cover image (required) | `02_Shortlist.png` |
| Power BI Publish to Web URL | leave empty (it would make the report public on the web; the brief asks for the .pbix) |

`SecondEarth_all_pages.pdf` is the Power BI PDF export the images were cut from. `_old_german_format/` holds the 15:00 export with German number format (6.470, 0,897), `_old_1620/` the 16:20 set without the recommendation, `_old_1646/` the 16:46 set before the accessibility pass, and `_old_1716/` the 17:16 set with the off-centre ring; do not upload those.

## Title

Find Us a Second Earth: no single winner

## Description (about 245 words)

Four pages, built only with core Power BI visuals. Headlines, takeaways and findings are DAX measures, so they change with the slicers.

**Earth-like** means all three: rocky size (0.5 to 1.6 Earth radii), inside the star's conservative habitable zone (between the runaway-greenhouse and maximum-greenhouse limits), and not disputed in the archive. Mass is not used, because 65% of masses are estimates, limits or minimum masses. 18 of 6,470 planets qualify.

**Ranking:** the contest's Earth Similarity × the chance that the planet truly meets the definition, computed from its own error bars. Missing error bars get the 90th-percentile error of measured rocky planets instead of counting as exact. Three ranking lenses show which places hold.

**Recommendation:** there is no single winner, so the board gets an order. Look first at GJ 1002 b: 94% likely, never below rank 5 in any lens, 15.8 light-years away. Then Kepler-1649 c, the top score, but 300.7 light-years away and only rank 10 in the cautious lens. Then TOI-700 d, the most Earth-like (0.925) but only 82% likely. This is an observing priority, not proof of habitability: atmosphere, water and life are unknown.

**Pages:** Census for the public (including how the search shapes the catalogue: transit found 74% of all planets and sees small planets best around small stars), Shortlist for the board, "How sure are we?" for data quality and missing data, and a planet-card drillthrough.

**Accessibility:** every visual a keyboard reaches has alt text, most of it written by DAX measures so it states the current numbers; the tab order is set page by page; the palette was checked with deuteranopia, protanopia and tritanopia simulations, and every text colour meets 4.5:1 contrast.

## Concise version (02.12., Simon asked for a shorter, structured text; use this one in the post)

Find Us a Second Earth: 18 candidates, no single winner

The NASA Exoplanet Archive lists 6,470 confirmed planets. 183 lie in their star's habitable zone, 21 of those are rocky-sized, and 18 pass every rule. This report turns that census into a ranked observing order for the telescope board and shows how sure each rank is.

Earth-like = rocky size (0.5–1.6 Earth radii), inside the conservative habitable zone, not disputed in the archive. Mass is not used: 65% of masses are estimates, limits or minimum masses.

Page 1 · Census (for everyone)
- Five headline numbers and a discovery timeline by year and method; the Kepler and TESS eras stand out (record year 2016: 1,504 planets).
- A funnel from 6,470 planets to 18 Earth-like; click a step to filter the page.
- Takeaways written by DAX measures, e.g. transit found 74% of all planets and sees small planets best around small stars.

Page 2 · Shortlist (for the board)
- Score = Earth Similarity × the chance the planet truly meets the definition, computed from its own error bars.
- Three ranking lenses (confidence-weighted, cautious, central) show which ranks hold.
- A "Why this order?" scatter plots similarity against certainty and marks the three recommended planets.

Page 3 · How sure are we?
- How large the error bars are, what is really measured, and whether the ranking holds.
- Missing data is never treated as exact: 7 of 18 radii have no error bar and get the 90th-percentile error of measured rocky planets.

Planet card (drill-through)
Each planet against Earth, the chance it meets each rule, its place in the habitable zone, and every catalogue value with how it is known.

Design and accessibility
- Core Power BI visuals only; headlines, takeaways and most alt text are DAX measures, so they follow the slicers.
- Set tab order, colour-vision-checked palette, text contrast of at least 4.5:1.
- Data: organiser snapshot of the NASA Exoplanet Archive, frozen 15 Nov 2026. No external data.

Bottom line: look first at GJ 1002 b (94% likely, never below rank 5 in any lens, 15.8 light-years away). Then Kepler-1649 c, the top score but 300.7 light-years away, and TOI-700 d, the most Earth-like (0.925) but only 82% likely. An observing priority, not proof of habitability.

## Short version (if the field is small)

Earth-like = rocky size (0.5–1.6 Earth radii), inside the conservative habitable zone, not disputed: 18 of 6,470 planets. Ranked by Earth Similarity × the chance, from each planet's own error bars, that it truly qualifies; missing error bars are never treated as exact. No single winner, so a recommended order: GJ 1002 b first (safest), then Kepler-1649 c (top score, 300.7 light-years) and TOI-700 d (most Earth-like, only 82% likely). An observing priority, not proof of habitability.

## Still open before submitting

- Contest tag: `world champs atl 2027` from the form's list (check once against the official brief).
- Pages 3 and 4 (How sure are we?, Planet card): one last look.
- Screen reader: alt text and tab order audited from the files and the live model on 02.12. (17:13); nothing was listened to with Narrator. Optional 2-minute check: Ctrl+Win+Enter starts Narrator, click the report canvas, Ctrl+F6 then Tab through the visuals, Ctrl+Win+Enter stops it.
- Colour vision: done 02.12. (simulations of all three pages plus the palette validator); the only fix was the Census timeline (three groups, brown for Other methods).
- Optional: the Census scatter's log axis reads 1,000.0 and 100,000.0; zero decimals on that axis would read cleaner.
- Windows: set Regionales Format back to Deutsch (Deutschland) and Land oder Region back to Deutschland when the images are final (both were switched on 02.12. for the export).
