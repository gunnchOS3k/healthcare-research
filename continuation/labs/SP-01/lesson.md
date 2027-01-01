# Travel choices

1. Compare locations in grid.svg before applying disruption.
2. A has 15 requests and no alternative. Central takes 50 minutes. North takes 25.
3. Check zones.csv for A under both settings. A disruption raises each time by 20.
4. Select the smaller valid trip per zone. Multiply by requests before summing. If a trip becomes zero, check for an absent alternate.
5. Rebuild the map and totals from the raw kit.
6. Try one return-trip penalty for hard-to-reach zones.
7. Defend a choice for the longest journey and the number reached.

Checks. Does a 30-minute trip count? Which group defines priority? Which location limits the worst trip after disruption?

## First practice session · read a comparison
Open Experiment. Select setting = Central-0-30. Choose Keep for comparison. Find worst priority min. Write down the reading and what one row represents.
Select setting = Central-20-30. Read the labels as printed, keeping any numeric codes as text. Both cases use Central session and a 30-minute screen. The reading represents longest priority journey in minutes.

1. Identify the change in added travel from y=0. Give both values and the units or categories. Which features stay fixed?
2. What happened to worst_priority_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price the extra route. Who travels farther when the worst priority journey improves?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect routes.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
