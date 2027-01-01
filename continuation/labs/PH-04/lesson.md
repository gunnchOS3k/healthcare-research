# Divide the week

1. Explore. Set forty hours and zero unresolved inclusion. Move from population alone to equal weights.
2. Explain. West accounts for half of residents and one fifth of documented need. Its blended share is 35%.
3. Reproduce. Run `python3 -B run.py --output replay` in outreach. Examine area_map.csv for the forty-hour case.
4. Guided rebuild. Compute two sets of shares, each summing to one. Blend them before multiplying by twenty blocks. Round down all quotas, then distribute residual blocks. Check total hours.
5. Independent. Use areas.csv and the assignment alone. Save each transfer.
6. Extend. Reverse the tie order. Identify areas sensitive to rounding.
7. Defend. Explain whether low recorded need could reflect poor access to reporting.

## Self-check
1. What does West receive under the half-weight setting?
2. How many hours does East gain?
3. What if every unresolved record counts?

## First practice session · read a comparison
Open Experiment. Select setting = Hours 40 need 0% unresolved 0%. Choose Keep for comparison. Find west h. Write down the reading and what one row represents.
Select setting = Hours 40 need 25% unresolved 0%. Read the labels as printed, keeping any numeric codes as text. Both cases use 40 hours and zero unresolved cases counted. The reading represents hours assigned to West.

1. Identify the change in need weight. Give both values and the units or categories. Which features stay fixed?
2. What happened to west_h? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price the hours moved between service areas. Which neighborhood loses its only convenient time?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect areas.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
