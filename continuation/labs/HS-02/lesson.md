# Protecting a daytime schedule

1. Explore open access at $80 collected, $4,200 monthly. Before switching standby refill on, predict whether evening volume will change.
2. Explain the two clocks. A move vacates a daytime visit at booking. Evening revenue arises on attendance. In week one the fourth request switches. The seventh misses.
3. Reproduce month one with no refill. Four weeks of 22 requests give 88 bookings. Deduct ten misses. Subtract 18 moved daytime appointments from 78 evening attendances to obtain net growth.
4. Rebuild by sorting week then position. Set an eligible flag, then count eligible entries so far in that week. Book only eligible rows at counts up to 30. Multiply each activity flag by the booked indicator. Sum by month and deduct fixed costs once. If protecting daytime does not remove every move, inspect the eligibility condition before checking the revenue column.
5. Use only challenge.md and the raw log to reconstruct all settings in a blank file.
6. Extend with an additional missed appointment per week. Distinguish previously attended switches from new requests.
7. Propose an access safeguard for workers without evening transport. Defend the proposal against a revenue reduction.

Check yourself. What is month one’s no-refill margin? Does a refill create a second evening visit? When does the required volume exceed the 30-slot ceiling?

## First practice session · read a comparison
Open Experiment. Select setting = open-0-80-4200. Choose Keep for comparison. Find attended. Write down the reading and what one row represents.
Select setting = protect-0-80-4200. Read the labels as printed, keeping any numeric codes as text. Both cases use no refill, $80 per attendance and $4,200 monthly fixed cost. The reading represents evening attendances per year.

1. Identify the change in switch requests. Give both values and the units or categories. Which features stay fixed?
2. What happened to attended? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Charge callback time and unused rooms. Which people cannot accept a released appointment on short notice?

## If you get stuck
Use All settings to check lines 2 and 10, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect appointments.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
