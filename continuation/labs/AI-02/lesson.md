# Could the prediction exist on time?

1. Explore future versus timely scores. Inspect the available flag before accepting any score.
2. For day one record 1 the later field arrives on day 32. It cannot inform a day-one decision.
3. Group training records by band. Band zero gives 0.10 after smoothing. A no-event row contributes 0.01 squared error.
4. Join frozen rates to test rows. Compare averages within each populated bin. Weight absolute gaps by row count. If signs cancel, check that absolute values precede aggregation.
5. Rebuild from challenge.md and events.csv.
6. Replace all test flags. Verify that timely estimates remain fixed.
7. Defend a feature availability rule and a plan for drift.

Checks. Is the flag available? Which days buffer training? Does doubling the bins alter squared error?

## First practice session · read a comparison
Open Experiment. Select setting = timely-early-5. Choose Keep for comparison. Find brier. Write down the reading and what one row represents.
Select setting = future-early-5. Read the labels as printed, keeping any numeric codes as text. Both cases use 800 records on days 151–230 and five calibration bins. The reading represents mean squared probability error.

1. Identify the change in predictors. Give both values and the units or categories. Which features stay fixed?
2. What happened to brier? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Cost a review at each threshold. Whose risk estimates are least reliable when outcomes are missing?

## If you get stuck
Use All settings to check lines 2 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect events.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
