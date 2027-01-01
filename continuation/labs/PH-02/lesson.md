# PH-02 • What if the regional comparison changes?

1. **Explore.** In the benchmark view choose ten sites. Predict whether raising both references changes the above-both count and the selected list in the same way.
2. **Explain.** In tracts.csv keep GEO_ID as text. For tract 101 in Lake, 1,813 households include 95 without a computing device. Subtract 1,554 subscribers from 1,813 to find 259 without broadband. Their intersection with the 95 is unknown.
3. **Reproduce.** From community run `python3 -B run.py --output check`. Open check/benchmarks.csv. Divide summed counts by summed households. Rates are percents and margins are percentage points.
4. **Guided rebuild.** In replicates.csv filter on B28001 line 1 and sum Var_Rep1. Repeat for line 11. Divide the latter sum by the former. Repeat for each of the eighty columns. Subtract the original device rate as a fraction, square each difference, sum, divide by 20, take the square root, then multiply by 164.5. For B28002 subtract line 4 from line 1 before dividing. If answers disagree, check line numbers, percent units and denominator equality across tables.
5. **Alone.** Close the guide. Use the assignment and two inputs in a fresh folder.
6. **Extend.** Change the size to five and twenty. Check the small-tract exclusion separately.
7. **Defend.** Show two scenarios using one slide each. Recommend a verification step and explain why a stable top ten could coexist with uncertain need.

Check yourself. What does zero denominator mean? Which variable moves here? Does retaining ten imply confidence?

## First practice session · read a comparison
Open Experiment. Select setting = 10 sites, device central, broadband central, floor 1. Choose Keep for comparison. Find retained. Write down the reading and what one row represents.
Select setting = 10 sites, device central, broadband central, floor 500. Read the labels as printed, keeping any numeric codes as text. Both cases use 10 sites with central device and broadband estimates. The reading represents tracts retained from the reference ten.

1. Identify the change in minimum tract size. Give both values and the units or categories. Which features stay fixed?
2. What happened to retained? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. With the same ten outreach slots, which smaller areas drop off when the benchmark moves? Price the next address verification.

## If you get stuck
Use All settings to check lines 2 and 11, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect replicates.csv, tracts.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
