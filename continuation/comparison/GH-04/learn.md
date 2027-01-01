# GH-04 • Which travel definitions diverge?

1. Explore. Inspect 100 km and two 50 km returns. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open itineraries.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. Calculate same-week kilometres as twice one-way distance times return journeys. Test one-way distance offsets of 0, −1 and +1 km. Screen NSW when one way is at least 100 km or multiple journeys sum to at least 200 km in a week. Screen WA when one way is strictly above 100 km. Assume identical origins and closest eligible destination only for this comparison. Report both flags and NSW minus WA.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open GH-04.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. Exactly 100 km clears the inclusive test but fails the strict one. Two 50 km returns total 200 km and clear only the weekly rule. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Reduce each 50 km leg by a kilometre. Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?
