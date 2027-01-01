# Overlapping demand
1. Explore. Identify simultaneous calls. Distinguish elapsed response from driving time.
2. Explain. A Hub token sent north at zero returns at minute 28 after eight each way and twelve stopped.
3. Reproduce. From preparedness run `python3 -B run.py zone-copy`. Compare OR-04.csv.
4. Guided rebuild. Track two next-free times. Compare departures after the call before breaking ties on drive. Recompute availability from actual departure. If later waits vanish, check the return leg.
5. Alone. Recreate twelve traces and locate the most delayed zone in each.
6. Extend. Shift a simultaneous request by a minute and compare the ranking.
7. Defend. Explain why a tiny tail sample cannot establish performance.

Check yourself. What is response for call three under two Hub tokens and ordinary travel? Which zone averages longest there with ascending IDs? Why does p90 equal the maximum?

## First practice session · read a comparison
Open Experiment. Select setting = Hub+Hub x1 order 1. Choose Keep for comparison. Find worst mean min. Write down the reading and what one row represents.
Select setting = Hub+Hub x1 order -1. Read the labels as printed, keeping any numeric codes as text. Both cases use two Hub vehicles and travel multiplier 1×. The reading represents highest zone mean in minutes.

1. Identify the change in simultaneous call order. Give both values and the units or categories. Which features stay fixed?
2. What happened to worst_mean_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price travel and transfer effort separately. Which region has the longest average under the pooled optimum?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect calls.csv, travel.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
