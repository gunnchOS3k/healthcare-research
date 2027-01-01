# HA-05 • A common workload

1. Explore. Select Week 1, Known. Compare Raw with 50% simple. Predict what a complex-heavy unit gains.
2. Explain. For A, 81 of 90 simple and 4 of 10 complex requests meet the administrative target. Raw performance is 85 of 100. A half-and-half score gives both classes the same weight.
3. Reproduce. From accessflow run `python3 -B run.py --output check`. Open check/HA-05.csv and filter Week 1. Confirm A's raw count before computing differences.
4. Guided rebuild. Create one subtotal per unit and class using a spreadsheet pivot table. Use timely divided by total minus unknown, enclosing the denominator in parentheses. Multiply simple and complex rates by their assigned shares, add and convert to percent. Check that both denominators are positive. Subtract B's percentage from A's. Never average weekly percentages without weights.
5. Independent. Use only the exercise and inputs for the next attempt. Save your formulas and target population.
6. Extend. Remove one week and compute the missing-outcome bounds again. Compare a 70% simple workload.
7. Defend. Propose a coding validation sample and a condition under which leaders should withhold a rank.

## Self-check
1. Which unit leads between A and B at week one under equal weights?
2. How does the four-week A minus B gap change at equal weights?
3. Can the missing outcomes reverse the standardized comparison?

## First practice session · read a comparison
Open Experiment. Select setting = All, Known, Raw. Choose Keep for comparison. Find A minus B pp. Write down the reading and what one row represents.
Select setting = All, Known, 10% simple. Read the labels as printed, keeping any numeric codes as text. Both cases use all weeks and known outcomes. The reading represents percentage points, unit A minus B.

1. Identify the change in task mix. Give both values and the units or categories. Which features stay fixed?
2. What happened to A_minus_B_pp? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price follow-up on missing observations. Could unequal completeness alone change which service appears to perform better?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect units.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
