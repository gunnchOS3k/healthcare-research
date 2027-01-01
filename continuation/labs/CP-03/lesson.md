# A school handoff

1. Explore. At day three compare no review with four slots on day two.
2. Explain. R1 receives an original reply on day three. Day-two review reserves a slot. The tie goes to the original partner.
3. Reproduce. In outreach run `python3 -B run.py --output replay`. Inspect R1 and R2 in handoff.csv.
4. Guided rebuild. Make columns for pending at review, capacity used, final acceptance and update. Check the original reply before assigning the new owner. Leave unresolved dates blank.
5. Independent. Rebuild the eight tickets and retain every exception.
6. Extend. Prioritize tickets without a named contact before sorting by ID. Recheck later updates.
7. Defend. Separate transfer of responsibility from family communication.

## Self-check
1. What is R1's update day?
2. With four slots at day two, how many miss acceptance by day three?
3. Do family updates improve by that deadline?

## First practice session · read a comparison
Open Experiment. Select setting = Target 3 review 2 slots 1. Choose Keep for comparison. Find missed acceptance. Write down the reading and what one row represents.
Select setting = Target 3 review 2 slots 2. Read the labels as printed, keeping any numeric codes as text. Both cases use day 3 target and day 2 review. The reading represents missed acceptances.

1. Identify the change in backup capacity. Give both values and the units or categories. Which features stay fixed?
2. What happened to missed_acceptance? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include backup coordination time. Which partner lacks confirmation when the primary contact is absent?

## If you get stuck
Use All settings to check lines 3 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect referrals.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
