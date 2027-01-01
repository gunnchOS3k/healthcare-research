# Which layout shortens travel?

1. Sketch A through D above E through H. Mark exclusions before searching for routes.
2. Distance counts each trip. For North with both crossings open, trace A–B–F and compare it with A–E–F.
3. Multiply the shorter distance by 120. Reconcile that slice against routes.csv.
4. Create one row per origin and destination. Expand the nearest reachable node first, record the cheapest path, then sum volume times length. If a shortcut looks suspicious, check the stair exclusion.
5. Set aside all solutions and rebuild with challenge.md and inputs.
6. Raise A to F demand one trip at a time. Identify when the preferred plan changes.
7. Present to facilities leadership. Explain who could face longer trips despite an aggregate gain.

Checks. Which route wins the hand example? How many initial trips? Does doubling A to F change the winner with no closures?

## First practice session · read a comparison
Open Experiment. Select setting = North-0-1. Choose Keep for comparison. Find daily metres. Write down the reading and what one row represents.
Select setting = North-0-2. Read the labels as printed, keeping any numeric codes as text. Both cases use North network, no closures and stairs excluded. The reading represents daily walking distance in metres.

1. Identify the change in A to F trips. Give both values and the units or categories. Which features stay fixed?
2. What happened to daily_metres? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Charge walking time for all trips. Which room is isolated when the short link closes?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect edges.csv, trips.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
