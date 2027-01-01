# When should stock move?
1. Explore. Highlight the busiest hour separately for each site.
2. Explain. With twelve available and 14 versus eight requested, gap-first sends six to A to equalize, then three each.
3. Reproduce. From energy run `python3 -B run.py supply-copy`. Match EX-05.csv.
4. Guided rebuild. Create opening stock plus receipts, new demands plus backlog and two site ledgers of cumulative issues. Reset receipt limits hourly. Subtract issues from stock and demand. If delayed stock disappears, check hour three.
5. Alone. Reconstruct twelve paths and compare the two rules.
6. Extend. Add one receipt slot to B at its peak and retest all paths.
7. Defend. Can the rule that best balances current needs worsen a later peak?

Check yourself. Which rule wins with usual deliveries and no reserve? Is cumulative burden lower? What happens with delayed delivery and twelve extra?

## First practice session · read a comparison
Open Experiment. Select setting = equal 0 usual. Choose Keep for comparison. Find peak gap. Write down the reading and what one row represents.
Select setting = equal 0 delay. Read the labels as printed, keeping any numeric codes as text. Both cases use equal allocation rule and zero starting inventory. The reading represents largest site gap in kits.

1. Identify the change in delivery pattern. Give both values and the units or categories. Which features stay fixed?
2. What happened to peak_gap? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include the cost of moving a kit. Which site absorbs the highest shortfall after rebalancing?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect shocks.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
