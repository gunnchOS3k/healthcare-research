# The rural backup decision

1. Explore. Compare both profiles by hour.
2. Explain. A message at time zero waits three hours if first delivered at hour three.
3. Reproduce. In continuity run `python3 -B run.py --output replay` and compare profiles.
4. Guided rebuild. Tally message-hours by batch, pairing each scenario with the same primary service. Credit only newly timely messages. Charge all hours.
5. Independent. Rebuild the cost grid from demand.csv.
6. Extend. Introduce a restoration delay and revisit final-batch credit.
7. Defend. Identify the assumption most likely to change value for a remote site.

## Self-check
1. Which flat batch is timely without backup in three hours?
2. At rate eight with no lag, how many extra arrive in time?
3. What value exactly offsets a USD 20 hourly price plus setup?

## First practice session · read a comparison
Open Experiment. Select setting = flat hours 3 rate 8 lag 0 fee 5 value 3. Choose Keep for comparison. Find net usd. Write down the reading and what one row represents.
Select setting = flat hours 3 rate 8 lag 0 fee 20 value 3. Read the labels as printed, keeping any numeric codes as text. Both cases use flat three-hour outage, eight messages per hour, no startup lag and $3 per extra message. The reading represents net USD.

1. Identify the change in hourly fee. Give both values and the units or categories. Which features stay fixed?
2. What happened to net_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include the backup subscription in quiet periods. Which remote sites still miss the deadline if both links fail?

## If you get stuck
Use All settings to check lines 74 and 77, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect demand.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
