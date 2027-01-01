# CP-01 • Concentration or volume?

1. **Explore.** Pick equal rates and then affected counts. Follow the first ID. Predict whether small areas lose rank.
2. **Explain.** Open tracts.csv and vehicles.csv. Match the full GEO_ID exactly. Lake tract 101 has 95, 259 and 121 households in the device, subscription and vehicle gaps. The average affected count is 475/3. Divide it by 1,813 for an average fraction of about 8.73%.
3. **Reproduce.** Run `python3 -B run.py --output check` from community. Filter check/ranks.csv to Point and Equal rates. Verify the example using its rounded percentage.
4. **Guided rebuild.** Create one column per gap. Use B28001_E011, B28002_E001 minus B28002_E004 and B08201_E002. Check the three totals ending E001 agree. Skip zero denominators. Rank descending first by the average of the three shares, then by the average count. Compare full IDs. If the columns appear identical check that you divided by each local denominator. The third view weights each share by the corresponding regional affected count divided by all three regional counts combined.
5. **Alone.** Rebuild the ten-site choices from the two inputs without using the ranking file.
6. **Extend.** Use the margin stress rules in the methods guide. Test a smaller invitation budget.
7. **Defend.** Propose a rule before seeing the preferred locations. State how you would include smaller communities.

Check yourself. Why is 475 unsafe as a count of unique households? Which rule gives size greater influence? Why use full IDs?

## First practice session · read a comparison
Open Experiment. Select setting = Point · Equal rates. Choose Keep for comparison. Find retained. Write down the reading and what one row represents.
Select setting = Point · Affected counts. Read the labels as printed, keeping any numeric codes as text. Both cases use point estimates and ten selections. The reading represents tracts retained from the original ten.

1. Identify the change in indicator basis. Give both values and the units or categories. Which features stay fixed?
2. What happened to retained? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price outreach per catchment before changing weights. Which lower-population areas disappear under household weighting?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect tracts.csv, vehicles.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
