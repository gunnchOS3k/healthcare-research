# GH-03 • Are exchange indicators comparable?

1. Explore. Compare test-b and test-d with the reference. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open indicators.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. Use the US-reference as a metadata target. Compare every other row on year, action, population frame and boundary. Require a nonmissing percentage in both the year-only and all-fields policies. Count each mismatch and flag false alignment when the weaker check passes despite differences. Rows marked test are artificial.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open GH-03.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. Test-b has the same year but a different action. The weaker check would compare it. Test-d aligns on all four fields and has a value. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Erase the value on test-d. Does full field agreement suffice? Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?

## First practice session · read a comparison
Open Experiment. Select setting = test-b year-only. Choose Keep for comparison. Find false alignment. Write down the reading and what one row represents.
Select setting = test-b all-fields. Read the labels as printed, keeping any numeric codes as text. Both cases use the same artificial test-b and reference. The reading represents false alignment indicator, 1 means false alignment.

1. Identify the change in alignment test. Give both values and the units or categories. Which features stay fixed?
2. What happened to false_alignment? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Budget time for definition review. Which professionals are excluded from one survey population but counted by another?

## If you get stuck
Use All settings to check lines 6 and 7, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect indicators.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
