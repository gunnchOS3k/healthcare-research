# Worked lesson • Check a cutoff before trusting a rank

Start with [the digital access counts and denominators](../../community/tracts.csv) and [the vehicle table](../../community/vehicles.csv). Match the full GEO_ID, check identical household totals and exclude zero denominators. Compute the three shares with full precision. Do not sum the indicators as distinct households.

**Worked starting example.** For Lake tract 101 the denominator is 1,813. The no-device count is 95. Subtract 1,554 broadband subscriptions from 1,813 to get 259. There are 121 households without a vehicle. The equal score is 100 × (95 + 259 + 121) / (3 × 1,813), about 8.73 percentage points. The weighted average describes a tract. It is not a count of people.

## Try independently

1. For Lake 109, use 305 total households and gap counts 62, 64 and 83. For Lake 118, use 669 and counts 131, 224 and 96. Calculate each equal score and their difference in percentage points. Use raw shares without rounding.
2. Keep device weight at 1/3. Add t to broadband and subtract t from vehicle. Derive how fast the first tract's lead shrinks. Find the t where the scores tie. Decide who wins at equality given IDs 1400000US18089010900 and 1400000US18089011800.
3. Try t = 0.015. Rebuild the ranking over all 201 eligible tracts. Why is the hand calculation alone insufficient to certify the first switch in every possible direction?
4. For a ten-place equal-rate list containing nine Lake tracts and one LaPorte tract, give every county at least one place. The highest Porter score is from tract 504.07 with 1,229 households and gaps 122, 166 and 46. Calculate the change in summed and mean score.
5. Open [comparison.csv](results/comparison.csv) and filter Point, 10. Compare equal with two_domains. Identify which weights are administrative choices, and explain why area counts cannot reveal community preferences.

**Oral defense.** Would the weight triangle's area tell you the chance that residents would choose a particular tract? What extra evidence would you need before interpreting the administrative score as a community priority?
