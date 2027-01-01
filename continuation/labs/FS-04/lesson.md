# Lighting combinations
1. Explore. Compare the most expensive area with the area running longest.
2. Explain. Garage saves 80 × 35 watts or 2.8 kW. Over 4500 hours this saves 12600 kWh.
3. Reproduce. From energy run `python3 -B run.py lights-copy` and match FS-04.csv.
4. Guided rebuild. Encode each subset by summing its unique power-of-two IDs. Compute cost and energy independently. Filter by cost then sort. If totals look high check watts versus kilowatts.
5. Alone. Rebuild all four usage paths and three budgets.
6. Extend. Add a fixed mobilization fee for each nonempty set and compare feasibility.
7. Defend. What would evidence of lower utilization change?

Check yourself. What wins at 6500 with full hours? What if only garage hours halve? Are avoided charges net benefits?

## First practice session · read a comparison
Open Experiment. Select setting = 3500 garage/1 entry/1. Choose Keep for comparison. Find kWh saved. Write down the reading and what one row represents.
Select setting = 6500 garage/1 entry/1. Read the labels as printed, keeping any numeric codes as text. Both cases use full garage and entry hours. The reading represents annual energy saved in kWh.

1. Identify the change in capital ceiling. Give both values and the units or categories. Which features stay fixed?
2. What happened to kWh_saved? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include upfront capital. Which area receives no improvement while another generates most savings?

## If you get stuck
Use All settings to check lines 2 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect lighting.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
