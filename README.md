# Find Us a Second Earth

The NASA Exoplanet Archive lists 6,470 confirmed planets. 183 lie in their star's habitable zone, 21 of those are rocky-sized, and 18 pass every rule. This report turns that census into a ranked observing order for the telescope board and shows how sure each rank is.

**Earth-like** = rocky size (0.5–1.6 Earth radii), inside the conservative habitable zone, not disputed in the archive. Mass is not used: 65% of masses are estimates, limits or minimum masses.

## Page 1 · Census (for everyone)

- Five headline numbers and a discovery timeline by year and method. The Kepler and TESS eras stand out (record year 2016: 1,504 planets).
- A funnel from 6,470 planets to 18 Earth-like; click a step to filter the page.
- Takeaways written by DAX measures, e.g. transit found 74% of all planets and sees small planets best around small stars.

## Page 2 · Shortlist (for the board)

- Score = Earth Similarity × the chance the planet truly meets the definition, computed from its own error bars.
- Three ranking lenses (confidence-weighted, cautious, central) show which ranks hold.
- A "Why this order?" scatter plots similarity against certainty and marks the three recommended planets.

## Page 3 · How sure are we?

- How large the error bars are, what is really measured, and whether the ranking holds.
- Missing data is never treated as exact: 7 of 18 radii have no error bar and get the 90th-percentile error of measured rocky planets.

## Planet card (drill-through)

Each planet against Earth, the chance it meets each rule, its place in the habitable zone, and every catalogue value with how it is known.

## Design and accessibility

- Core Power BI visuals only. Headlines, takeaways and most alt text are DAX measures, so they follow the slicers.
- Set tab order, a palette checked for colour-vision deficiency, and text contrast of at least 4.5:1.
- Data: organiser snapshot of the NASA Exoplanet Archive, frozen 15 Nov 2026. No external data.

**Bottom line:** look first at GJ 1002 b (94% likely, never below rank 5 in any lens, 15.8 light-years away). Then Kepler-1649 c, the top score but 300.7 light-years away, and TOI-700 d, the most Earth-like (0.925) but only 82% likely. This is an observing priority, not proof of habitability.

## Power BI Community entry

[Find Us a Second Earth — No Single Winner](https://community.fabric.microsoft.com/discussions/pbi_contestsgallery/find-us-a-second-earth-no-single-winner/5451968)
