# Shift coverage

1. Explore. Set one required trainer, no absences and one relief. Toggle night eligibility.
2. Explain. C has two on day, one evening and none at night. Its day surplus cannot cover another shift.
3. Reproduce. Run `python3 -B run.py --output check` in readiness. Inspect coverage.csv.
4. Guided rebuild. Subtract an absence first. Calculate positive shortfalls for nine cells. Remove ineligible shifts from assignment choices only. Assign one relief person and recalculate before assigning the next.
5. Independent. Rebuild the assignment from the raw roster. Record unused relief.
6. Extend. Restrict an additional shift and test a different tie order.
7. Defend. Explain what remains open if training is scheduled only in the daytime.

## Self-check
1. Which shift fails at one required with no relief or absences?
2. Can three daytime relief trainers solve it?
3. With A night absent who receives one unrestricted relief trainer?

## First practice session · read a comparison
Open Experiment. Select setting = Need 1 relief 0 absent None night relief 1. Choose Keep for comparison. Find unfilled slots. Write down the reading and what one row represents.
Select setting = Need 1 relief 0 absent A night night relief 1. Read the labels as printed, keeping any numeric codes as text. Both cases use one trainer required per shift, no relief added and night eligibility on. The reading represents unfilled trainer slots.

1. Identify the change in A night absence. Give both values and the units or categories. Which features stay fixed?
2. What happened to unfilled_slots? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include relief shifts in the training budget. Which shift loses coverage during a simultaneous rollout?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect roster.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
