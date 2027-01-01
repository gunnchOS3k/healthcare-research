# GH-05 • Does an exit mean the same thing?

1. Explore. Compare x with y and z separately. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open workforce.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. Compare each simulated cohort to x. Require identical occupation, months and event. Retention ranges from (start − exits − unknown) / start through (start − exits) / start. Withhold comparisons with any definition mismatch. Otherwise report lower or higher only for separated intervals. Mark overlap unresolved.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open GH-05.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. X spans 87–92%. Y spans 104/120 to 108/120, overlapping x. Z tracks registration rather than job exit and stays on hold. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Inspect x versus s, then assume all unknown outcomes in s were retained. Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?

## First practice session · read a comparison
Open Experiment. Select setting = x vs y. Choose Keep for comparison. Find order vs x. Write down the reading and what one row represents.
Select setting = x vs z. Read the labels as printed, keeping any numeric codes as text. Both cases use reference x, 12 months, RN role and the same eligibility rule. The reading represents eligibility and ordering status.

1. Identify the change in comparison cohort. Give both values and the units or categories. Which features stay fixed?
2. What happened to order_vs_x? Read the exact second status and give a reason for the transition. A category has no arithmetic distance.
3. Estimate the cost of tracing unknown exits. Could apparent retention reverse if the missing people came from one cohort?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect workforce.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
