# GH-01 • Who owns the scheduling decision?

1. Explore. Compare the current label in case 5 with the expanded scope. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open routes.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. For US-B, the narrow exercise expects Medicare as principal financing source, a practice as organizer and clinic scheduling. FI-county expects state, county and clinic. In a second scope include FI-capital with state, city and clinic. Keep all other scopes unresolved. Count role mismatches only when a route is known. Check both scopes for every row.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open GH-01.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. Case 4 mismatches all three roles. In case 5 the base route is unresolved. Including the capital makes county versus city a one-field discrepancy. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Replace county with city for case 5. Should that resolve the other routes? Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?

## First practice session · read a comparison
Open Experiment. Select setting = 5 base. Choose Keep for comparison. Find unresolved. Write down the reading and what one row represents.
Select setting = 5 include capital. Read the labels as printed, keeping any numeric codes as text. Both cases use case 5 with the original proposed roles. The reading represents unresolved indicator, 1 means unresolved.

1. Identify the change in route scope. Give both values and the units or categories. Which features stay fixed?
2. What happened to unresolved? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Estimate the work of a misdirected request. Which resident faces a special local organizing arrangement?

## If you get stuck
Use All settings to check lines 10 and 11, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect routes.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
