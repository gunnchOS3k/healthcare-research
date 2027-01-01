# First barrier audit

1. Explore. Compare keyboard alone with keyboard plus zoom after repair 24.
2. Explain. Flag steps 2 and 4 for keyboard. The first defect stops progress but both need review.
3. Reproduce. In navigation run `python3 -B run.py --output check`. Read priorities.csv.
4. Guided rebuild. Copy four step numbers. Cross off repaired defects. Count uninterrupted steps before the first remaining flag. Add repair hours once per step across routes.
5. Independent. Start from the input kit. Keep a separate list of unreachable later steps.
6. Extend. Add a new two-mode combination.
7. Defend. Design a test using an actual device before asserting usability.

## Self-check
1. What does 24 cost?
2. Does it enable keyboard with zoom?
3. What remains blocked after 234?

## First practice session · read a comparison
Open Experiment. Select setting = keyboard repair None. Choose Keep for comparison. Find barriers. Write down the reading and what one row represents.
Select setting = keyboard+zoom repair None. Read the labels as printed, keeping any numeric codes as text. Both cases use the same unrepaired script. The reading represents scripted barriers.

1. Identify the change in access route. Give both values and the units or categories. Which features stay fixed?
2. What happened to barriers? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Fund an assisted route. Does the first barrier disappear for someone relying on a keyboard?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect steps.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
