# Score versus minimum standards

1. Explore. Compare 25% and 50% training weight at training 85, quality 80, missing fail.
2. Explain. Team A has training 90% but quality 70%. Quality must gain ten points even when its weighted score looks acceptable.
3. Reproduce. Run `python3 -B run.py --output check` in readiness. Open scores.csv and locate A.
4. Guided rebuild. In a sheet separate weighted scores from pass flags. Filter passing teams, then sort descending. Divide each shortfall by five, round up and take the maximum.
5. Independent. Use only teams.csv and the assignment. Save a reversed decision and a missingness check.
6. Extend. Halve the improvement rate and price each additional training week.
7. Defend. Set an alternative gate before scoring a new team. Explain what evidence would justify it.

## Self-check
1. At equal weights and the initial floors, which team passes under missing fail?
2. Who leads before filtering at 25% training weight?
3. How long until all pass?

## First practice session · read a comparison
Open Experiment. Select setting = Train 85 quality 80 weight 50 missing fail. Choose Keep for comparison. Find teams ready. Write down the reading and what one row represents.
Select setting = Train 85 quality 80 weight 50 missing pass. Read the labels as printed, keeping any numeric codes as text. Both cases use 85% training and 80% quality floors, equal weights. The reading represents teams meeting both minimums.

1. Identify the change in missing training outcomes. Give both values and the units or categories. Which features stay fixed?
2. What happened to teams_ready? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Estimate facilitator hours per team. Which site is delayed when a readiness score hides a mandatory gap?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect teams.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
