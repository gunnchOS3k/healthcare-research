# Distinguish faster delivery from more stock

1. Explore seven days of delay. Before adding B, predict the first affected order.
2. Day 1 begins with 20 plus 70 received. Serving ten leaves 80.
3. Find the first shock at day 8. Shift only A’s amount to day 15 and sum all arrivals on that date.
4. Build separate columns for each supplier and a calendar of due dates. Close each day at stock plus receipts less units served. Never carry missed demand. If totals differ, check shipments due after day 84.
5. Rebuild the full calendar using challenge.md and orders.csv.
6. Find the largest fixed surcharge for B that fits the stated ceiling when ordering 20 per shipment.
7. Defend why a backup drawing from the same upstream route may not protect access.

Checks. What is day-one closing stock? How many B shipments are priced if B supplies 20? Do shared delays improve coverage?

## First practice session · read a comparison
Open Experiment. Select setting = 7-0-0. Choose Keep for comparison. Find shortage days. Write down the reading and what one row represents.
Select setting = 7-0-20. Read the labels as printed, keeping any numeric codes as text. Both cases use 70-unit order, seven-day A disruption and no shared delay. The reading represents days of shortage.

1. Identify the change in units assigned to B. Give both values and the units or categories. Which features stay fixed?
2. What happened to shortage_days? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include the expedited order cost. Which unit still lacks stock on a day with no delivery?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect orders.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
