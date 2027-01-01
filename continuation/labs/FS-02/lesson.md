# Can later coverage help the morning?

1. Explore results.csv for a 300 m route and 45 minutes of work. Predict how the later roster affects I01.
2. Explain service versus waiting. A room vacated at 490 and started at 600 has already waited 110 minutes.
3. Reproduce I01’s ready times with both rosters. Compare rooms.csv.
4. Sort releases.csv by departure, then ID. Track each crew’s next opening and shift end. If the entire job cannot fit, try its next shift. Take the earlier feasible start across crews. Mark that crew busy and record room readiness.
5. Rebuild the grid without consulting the model.
6. Extend with a departure just after the last feasible start. Estimate the penalty for missing the shift.
7. Propose a third equal-hours roster. Defend it against a longer route and uneven morning demand.

Checks. Who waits behind I03 at baseline? How many productive hours are used? Can a longer route reduce measured cleaning delay? If a job crosses a break, check the entire block before assigning it.

## First practice session · read a comparison
Open Experiment. Select roster = standard · metres = 300 · clean min = 45. Choose Keep for comparison. Find avg min. Write down the reading and what one row represents.
Select roster = standard · metres = 300 · clean min = 30. Read the labels as printed, keeping any numeric codes as text. Both cases use standard roster and 300-metre route. The reading represents mean minutes from departure to readiness.

1. Identify the change in cleaning time per room. Give both values and the units or categories. Which features stay fixed?
2. What happened to avg_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price paid walking time. Does the farthest room benefit from a shorter average clean?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect releases.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
