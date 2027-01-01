# Test a bid score before relying on it

1. Compare equal and double delivery weight for the full year at minimum 85.
2. A has the lowest price and gets 100 price points. It delivers 528 on time across 619 orders.
3. Average its price and delivery points. Confirm 92.65 after rounding in scorecard.csv.
4. Pool monthly counts before dividing. Compare actual delivery points to the minimum, then rank only eligible bids. If the winner differs, verify the minimum is applied to delivery alone.
5. Rebuild both periods from the raw file.
6. Test best-case punctuality for every unknown delivery.
7. Defend whether missing evidence should exclude a bid before opening prices.

Checks. Does doubling delivery give it two thirds of final weight? Which vendor has no unknown records? Does a 100-point minimum allow a winner?

## First practice session · read a comparison
Open Experiment. Select setting = 12-0-85-1. Choose Keep for comparison. Find eligible. Write down the reading and what one row represents.
Select setting = 12-0-95-1. Read the labels as printed, keeping any numeric codes as text. Both cases use 12 months, unknown deliveries included and equal price and delivery weights. The reading represents eligible suppliers.

1. Identify the change in minimum delivery score. Give both values and the units or categories. Which features stay fixed?
2. What happened to eligible? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price verification of mandatory vendor criteria. Which excluded bid would have won on score alone?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect bids.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
