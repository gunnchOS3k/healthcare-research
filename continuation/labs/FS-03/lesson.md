# Lunch cutoff
1. Explore. Mark the orders active at minute 30 and compare to noon demand.
2. Explain. Day one has 56 batched then. Eleven cancel. Of 73 final requests only 45 are in that batch.
3. Reproduce. In energy run `python3 -B run.py kitchen-copy`. Match FS-03.csv.
4. Guided rebuild. Build two lists by day for cutoff and noon. Count overlap. Calculate batch finish before counting late deliveries. Verify prepared equals final demand plus waste.
5. Alone. Prepare a three-day comparison across nine settings.
6. Extend. Add five minutes to every finish and retest the slowest line.
7. Defend. Why might averages conceal a bad day for one group?

Check yourself. Why exclude day two group b at minute 30? How many are late at the slow final cutoff? When does minute 90 reduce both waste and delays?

## First practice session · read a comparison
Open Experiment. Select setting = 1 per min at 30. Choose Keep for comparison. Find discarded. Write down the reading and what one row represents.
Select setting = 1 per min at 60. Read the labels as printed, keeping any numeric codes as text. Both cases use 09:00 start and one tray per minute. The reading represents discarded trays.

1. Identify the change in batch time. Give both values and the units or categories. Which features stay fixed?
2. What happened to discarded? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include preparation labor. Which group receives late service after production is reduced?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect order_groups.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
