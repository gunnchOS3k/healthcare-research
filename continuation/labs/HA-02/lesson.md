# HA-02 • Four hours of extra coverage

1. Explore. Keep Extra at zero. Compare base with starts 2 and 3. Predict which protects the longest waits.
2. Explain. Use day 1. At hour 0 two priority and one routine arrive. With immediate relief both priority requests start. At hour 1 a new priority takes one slot and the oldest routine waits one hour before starting in the second.
3. Reproduce. From accessflow run `python3 -B run.py --output check`. Open check/events.csv. Filter day 1, Extra 0 and start 0. Subtract arrival from start and sum.
4. Guided rebuild. Draw columns for time, arrivals, each waiting list and each worker. Append new arrivals. Take one from priority if possible, otherwise routine. Repeat for active relief. Cross off started requests. Continue after hour 7 until none remain. Check arrivals equal starts. Sort each group's waits across days without averaging daily percentiles.
5. Independent. Start a new sheet using the blank kit. Save the first comparison and any failed checks before consulting the key.
6. Extend. Move the burst to hour 6. Predict which desk will have unused hours. Retain the original for comparison.
7. Defend. Design a competing threshold and explain who pays the price. Present the change with one contrasting day.

## Self-check
1. How many total hours are waited on day 1 with immediate relief and no surge?
2. Which start minimizes total wait without a surge and does it also minimize both tails?
3. How much does one relief option cost across the twelve days?

## First practice session · read a comparison
Open Experiment. Select setting = Extra 0, start 0. Choose Keep for comparison. Find p p95 h. Write down the reading and what one row represents.
Select setting = Extra 0, start 1. Read the labels as printed, keeping any numeric codes as text. Both cases use no extra arrivals and the same paid relief. The reading represents priority 95th-percentile wait in hours.

1. Identify the change in relief start. Give both values and the units or categories. Which features stay fixed?
2. What happened to p_p95_h? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Count additional on-call hours. Which priority class experiences the longest tail if processing time varies?

## If you get stuck
Use All settings to check lines 3 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect days.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
