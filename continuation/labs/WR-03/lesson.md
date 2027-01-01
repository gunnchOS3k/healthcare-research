# Separate pace and completeness

1. Compare all methods at fast speed.
2. Nine peaks yield a count score of 0.9 and a flag.
3. Find such a run in consistency.csv and compare a complete trace.
4. Convert index differences to seconds. Check peak groups before calculating scores. One peak per high segment prevents double counting.
5. Rebuild from raw files alone.
6. Test dropping the first event versus an interior event.
7. Defend the assumptions needed to know a target count.

Checks. Is 0.95 flagged? Do uniformly short intervals guarantee a pace pass? Can a missing endpoint leave regular intervals?

## First practice session · read a comparison
Open Experiment. Select setting = usual-count. Choose Keep for comparison. Find correct pct. Write down the reading and what one row represents.
Select setting = usual-pace. Read the labels as printed, keeping any numeric codes as text. Both cases use usual speed and the same 60 trials. The reading represents correct percent, change in percentage points.

1. Identify the change in scoring rule. Give both values and the units or categories. Which features stay fixed?
2. What happened to correct_pct? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Cost an independent reference trace. Does a slower performance look like a missed repetition?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect labels.csv, signals.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
