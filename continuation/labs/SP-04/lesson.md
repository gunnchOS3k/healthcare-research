# Work that cannot move

1. Compare listed absences across rosters.
2. Day one’s first late task uses 20 minutes of 90.
3. With one late worker the next task uses 60. Check support.csv.
4. Keep a remaining-time column per worker. If no one fits, mark missed and continue. Count distinct dates with misses.
5. Work the raw kit independently.
6. Add the documentation increment to every task.
7. Defend a roster using frequency and total workload.

Checks. How much remains after 20 and 60? Are repeated absence fields additive? Can smaller tasks fit after a miss?

## First practice session · read a comparison
Open Experiment. Select setting = 3-listed-0. Choose Keep for comparison. Find gap days. Write down the reading and what one row represents.
Select setting = 3-listed-15. Read the labels as printed, keeping any numeric codes as text. Both cases use three early staff, one late staff and listed absences. The reading represents days with a gap.

1. Identify the change in added work per task. Give both values and the units or categories. Which features stay fixed?
2. What happened to gap_days? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Budget late coverage. Can fewer total misses leave more days with at least one family waiting?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect schedule.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
