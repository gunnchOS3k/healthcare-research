# Partnership coverage

1. Explore. At 750 compare the two end cutoffs.
2. Explain. The interval 17 to 20 contains three one-hour slots starting at 17, 18 and 19.
3. Reproduce. From planning run `python3 -B run.py --output replay`. Look up Bridge+East in offers.csv.
4. Guided rebuild. Draw columns by hour and rows by weekday and zone. Mark existing hours, then each offered slot. Count only previously empty cells once across partners. Compare the priority subtotal.
5. Independent. Rebuild from both input files without seeing the key.
6. Extend. Remove the final two hours and inspect the priority map.
7. Defend. Write a rule for excluding unconfirmed coverage. Explain who verifies transport.

## Self-check
1. How many new East hours at end 21?
2. Why does Bridge+East add fewer than their gross hours?
3. Does adding West matter under both cutoffs?

## First practice session · read a comparison
Open Experiment. Select setting = End 21 USD 240 Total pick Bridge. Choose Keep for comparison. Find priority hours. Write down the reading and what one row represents.
Select setting = End 20 USD 240 Total pick Bridge. Read the labels as printed, keeping any numeric codes as text. Both cases use $240 cap, total-hours objective and Bridge plan. The reading represents priority hours.

1. Identify the change in closing time. Give both values and the units or categories. Which features stay fixed?
2. What happened to priority_hours? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price travel and setup at each site. Does the most productive schedule leave one area without a session?

## If you get stuck
Use All settings to check lines 2 and 10, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect calendar.csv, partners.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
