# HP-01 • Which reviews remain open?

1. Explore. Compare r4 with r6 in both settings. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open reviews.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. Each flag is a completed fictional review. For US context check treatment review, for UK context service classification. The full office checklist also requires channel review plus promotion review for an offer. Count absent records per message under one versus full checks, reporting a missed hold if the single review misses any remaining requirement.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open HP-01.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. Both r4 primary flags are present. The offer lacks promotion review. Full screening finds one gap in each setting. In r6 none of these recorded checks is missing. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Change channel_checked from 1 to 0 for r6. Leave promotion_reviewed at 1. Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?

## First practice session · read a comparison
Open Experiment. Select setting = r3 UK one. Choose Keep for comparison. Find missed hold. Write down the reading and what one row represents.
Select setting = r3 UK full. Read the labels as printed, keeping any numeric codes as text. Both cases use message r3 in the same illustrative UK context. The reading represents missed hold indicator, 1 means missed.

1. Identify the change in review scope. Give both values and the units or categories. Which features stay fixed?
2. What happened to missed_hold? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Fund review of missing scope information. Who may receive a premature answer when only one field is checked?

## If you get stuck
Use All settings to check lines 12 and 13, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect reviews.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
