# PH-02 • What if the regional comparison changes?

1. **Explore.** In the benchmark view choose ten sites. Predict whether raising both references changes the above-both count and the selected list in the same way.
2. **Explain.** In tracts.csv keep GEO_ID as text. For tract 101 in Lake, 1,813 households include 95 without a computing device. Subtract 1,554 subscribers from 1,813 to find 259 without broadband. Their intersection with the 95 is unknown.
3. **Reproduce.** From community run `python3 -B run.py --output check`. Open check/benchmarks.csv. Divide summed counts by summed households. Rates are percents and margins are percentage points.
4. **Guided rebuild.** In replicates.csv filter on B28001 line 1 and sum Var_Rep1. Repeat for line 11. Divide the latter sum by the former. Repeat for each of the eighty columns. Subtract the original device rate as a fraction, square each difference, sum, divide by 20, take the square root, then multiply by 164.5. For B28002 subtract line 4 from line 1 before dividing. If answers disagree, check line numbers, percent units and denominator equality across tables.
5. **Alone.** Close the guide. Use the assignment and two inputs in a fresh folder.
6. **Extend.** Change the size to five and twenty. Check the small-tract exclusion separately.
7. **Defend.** Show two scenarios using one slide each. Recommend a verification step and explain why a stable top ten could coexist with uncertain need.

Check yourself. What does zero denominator mean? Which variable moves here? Does retaining ten imply confidence?
