# CP-01 • Concentration or volume?

1. **Explore.** Pick equal rates and then affected counts. Follow the first ID. Predict whether small areas lose rank.
2. **Explain.** Open tracts.csv and vehicles.csv. Match the full GEO_ID exactly. Lake tract 101 has 95, 259 and 121 households in the device, subscription and vehicle gaps. The average affected count is 475/3. Divide it by 1,813 for an average fraction of about 8.73%.
3. **Reproduce.** Run `python3 -B run.py --output check` from community. Filter check/ranks.csv to Point and Equal rates. Verify the example using its rounded percentage.
4. **Guided rebuild.** Create one column per gap. Use B28001_E011, B28002_E001 minus B28002_E004 and B08201_E002. Check the three totals ending E001 agree. Skip zero denominators. Rank descending first by the average of the three shares, then by the average count. Compare full IDs. If the columns appear identical check that you divided by each local denominator. The third view weights each share by the corresponding regional affected count divided by all three regional counts combined.
5. **Alone.** Rebuild the ten-site choices from the two inputs without using the ranking file.
6. **Extend.** Use the margin stress rules in the methods guide. Test a smaller invitation budget.
7. **Defend.** Propose a rule before seeing the preferred locations. State how you would include smaller communities.

Check yourself. Why is 475 unsafe as a count of unique households? Which rule gives size greater influence? Why use full IDs?
