# Seasonal capacity

1. Compare both staffing plans without closures.
2. On day one, 12 staffed minus eight occupied leaves four places.
3. Place all three requests. Check census.csv for closing 11.
4. Create a release calendar. Add a release only after admission. If free places become negative record excess occupants separately.
5. Reconstruct the peak ledger independently.
6. Shift closure by ten days and repeat.
7. Defend why blocked inventory and unplaced requests need separate reporting.

Checks. How many spaces remain physically open during closure? Is an unplaced request carried? Can occupancy exceed the limit?

## First practice session · read a comparison
Open Experiment. Select setting = 12-0. Choose Keep for comparison. Find blocked bed days. Write down the reading and what one row represents.
Select setting = 12-6. Read the labels as printed, keeping any numeric codes as text. Both cases use 12 staffed spaces and 16 physical spaces before closure. The reading represents blocked bed-days.

1. Identify the change in physical spaces closed on days 51–60. Give both values and the units or categories. Which features stay fixed?
2. What happened to blocked_bed_days? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include each blocked day in the capacity budget. Which waiting requests are displaced by longer stays?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect schedule.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
