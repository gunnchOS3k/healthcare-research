# Who receives the first kit?
1. Explore. Mark the most expensive delivery and largest demand on a coordinate grid.
2. Explain. Two East kits at ordinary fees cost eight once plus five twice. Eight unmet means an 80 percent gap.
3. Reproduce. From preparedness run `python3 -B run.py district-copy` and compare CP-05.csv.
4. Guided rebuild. Generate a list of valid counts per area. Form all combinations. Drop unaffordable plans before applying tie rules. If empty neighborhoods look expensive, check fixed fees.
5. Alone. Derive all eighteen winners and one geographic display from the kit.
6. Extend. Require each area to get at least one delivery and identify impossible budgets.
7. Defend. Explain which populations absolute unmet counts can hide.

Check yourself. At 95 and ordinary fees why is a worst gap of six impossible? How many kits does volume optimization deliver? Who gets none then?

## First practice session · read a comparison
Open Experiment. Select setting = East x1 cap 45 gap. Choose Keep for comparison. Find largest gap. Write down the reading and what one row represents.
Select setting = East x1 cap 45 ratio. Read the labels as printed, keeping any numeric codes as text. Both cases use ordinary East fee and 45 budget units. The reading represents largest unmet kit count.

1. Identify the change in allocation objective. Give both values and the units or categories. Which features stay fixed?
2. What happened to largest_gap? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Cost the next coverage increment. Which area has the lowest fraction served after the largest gap is reduced?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect areas.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
