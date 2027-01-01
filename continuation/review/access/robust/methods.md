# Reconstructing the D01 decision test

Internal derivation and worked checks • 1 January 2027 UTC

## Rebuild the household table

The Census 2020–24 ACS five-year table-based summary files for [B28001](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b28001.dat), [B28002](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b28002.dat) and [B28003](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b28003.dat) were read on 1 January 2027 UTC. The respective national file sizes were 51,500,223, 58,063,218 and 33,574,046 bytes. The first two hashes match the [community release log](../../../community/acquisition.log) and the third matches the [earlier B28003 check](../check.py). In [acquire.py](acquire.py), select geographic level 140, state 18 and counties 089, 091, 127 or 097. Join public tables by unique full tract GEO_ID, preserving each household estimate E and associated margin M needed for this test and reconciliation. The full-release hashes lock the geography frame. No household-level records are involved.

| Symbols | Verified Census field definitions |
| --- | --- |
| N, D | [B28001 dictionary](https://api.census.gov/data/2024/acs/acs5/groups/B28001.html) lines 1 and 11 give all households and those without a computer. Device categories include smartphones. |
| Q, G, V, H | [B28002 dictionary](https://api.census.gov/data/2024/acs/acs5/groups/B28002.html) line 3 gives dial-up only, line 4 broadband of any type, and lines 12 plus 13 give access without a subscription plus no internet access. H = N − G = Q + V. |
| T, W, C, Z | [B28003 dictionary](https://api.census.gov/data/2024/acs/acs5/groups/B28003.html) line 2 gives computer households. Lines 3, 4 and 5 partition them into dial-up only, broadband subscription and no internet subscription. Line 6 must equal D. |

A broadband subscription can include mobile service. A no-subscription household might have internet access. The analysis requires category comparability after survey processing. Equality and feasibility checks can flag conflicts without proving comparability. Treat X as a derived area estimate.

| | Broadband subscription | No broadband subscription |
| --- | ---: | ---: |
| Has device | C | A = W + Z |
| No device | G − C | X = D + C − G = H − A |

### Hand calculation for Lake tract 101

Open the [input](tract_counts.csv) at GEO_ID 1400000US18089010100. N = 1,813, D = 95, G = 1,554 and C = 1,544. The no-device households with broadband number 10 by subtraction. Thus X = 95 − 10 = 85. Independently, H = 7 + 33 + 219 = 259 and A = 7 + 167 = 174, giving X = 259 − 174 = 85.

At the quarter width, D ranges from 76 to 114, since its 76-household margin gives a radius of 19. G is 1,496–1,612 and C is 1,485–1,603. Both Q and W are 5–9. V is 211–293 by summing [26,40] and [185,253]. Z is 139–195. Since W ≤ Q, X ≥ 211 − 195 = 16. Also X ≤ D ≤ 114. Both limits can be attained.

| X | D | G | C | Q | V split | W | Z |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 76 | 1,597 | 1,537 | 5 | 26 + 185 | 5 | 195 |
| 114 | 114 | 1,555 | 1,555 | 5 | 33 + 220 | 5 | 139 |

Check that D + W + C + Z = 1,813, G + Q + V = 1,813 and T = 1,813 − D lies in [1,658, 1,778]. This recovers the nested quarter-width row in [bounds](tables/bounds.csv).

## Compute every tract's endpoints

Keep N fixed. For each named component use the point count plus or minus the floor of width times the component margin. Constrain every component to [0,N]. Use lower and upper endpoint suffixes L and U. The basic set constrains D, G and C. The nested set also intersects D with line 6 and N minus line 2 of B28003 and restricts Q, V, W, Z. Because V combines two integer intervals, all integer totals between the summed endpoints are attainable. This is a deterministic identity for the declared set. It implies no sampling independence.

1. Loop over integers A satisfying the D and C bands through D + C = N − A. In the nested case A must also lie in the sum of the W and Z intervals. Given A, intersect the D band with [N − A − CU, N − A − CL]. Skip an empty intersection. Call its upper bound dmax.
2. Start H in [N − GU, N − GL]. In the nested case, W must fall within [max(WL, A − ZU, A − VU), min(WU, A − ZL, QU)]. This enforces Z = A − W, W ≤ Q and Z ≤ V. Skip an empty range.
3. For a feasible W the smallest allowed Q + V is max(W, QL) + max(A − W, VL). This function cannot increase as W moves toward QL from below, and cannot decrease past QL. Use QL clipped to the feasible W range. The largest Q + V is always QU + VU. Every intermediate integer is attained at this same W. Intersect this interval with the H range.
4. At A, X can range from max(0, HL − A) to min(HU − A, dmax). Any such X admits D equal to the larger of its current lower endpoint and X. This makes G − C = D − X nonnegative. Take the extreme feasible endpoints over A. Drop no inconsistent tracts silently.

No regional control totals or sampling covariances constrain these stress combinations. Fixing N and imposing category restrictions can understate other sources of uncertainty. Allowing simultaneous adverse component shifts across tracts may overstate plausible variation. Neither direction has a calibrated probability.

## Select ten tracts

Interval minimax-regret selection is established optimization work. See [Conde, Mathematical Programming 100, 345–353 (2004)](https://link.springer.com/article/10.1007/s10107-003-0474-7). Its publisher abstract describes fixed-size interval-return selection. This note derives a direct threshold scan for transparent checking. It makes no claim of algorithmic novelty or matching the published running time.

For selected set S and competing set B, the difference in totals cancels shared tracts. Setting every selected tract to its minimum L and all outsiders to their maxima U simultaneously maximizes the difference for **every** B. These endpoints can coexist by the product-set assumption. Take the k largest adverse values and subtract the sum of L over S. For capped values apply the cap to both endpoints first.

To minimize this regret exactly, write the top-k sum of values z as the minimum over thresholds t of

```
k * t + sum(max(z_i - t, 0))
```

Any t bounds the sum from above since each selected contribution is at most t plus its positive excess. Equality holds at the kth largest z. The possible thresholds therefore include a minimizer among the observed lower and upper endpoints. At fixed t, start from all outsiders at U. For each member of S the change to the expression including the selected-sum subtraction is

```
max(L_i - t, 0) - max(U_i - t, 0) - L_i
```

Take k smallest changes. Break ties by higher point objective then ascending GEO_ID. Minimize the resulting value over thresholds, then prefer a larger point total and lexicographically earlier sorted IDs. The thresholds and selections are both finite, so minimizing over either first yields the same minimum. This argument requires equal slot cost. It cannot justify a variable-cost allocation.

### Check an adverse list by hand

Filter [primary_witness.csv](tables/primary_witness.csv) to NW and minimax. The two lists share tract 18089042401 at its lower endpoint of 321. Cancel it. The remaining nine selected values sum to 100 + 179 + 125 + 142 + 149 + 171 + 160 + 152 + 164 = 1,342. The nine competing values sum to 215 + 205 + 197 + 228 + 196 + 226 + 207 + 231 + 208 = 1,913. Regret is 1,913 − 1,342 = 571 households. Add the shared 321 back to recover a selected minimum of 1,663 and an adverse competing total of 2,234. Comparing two different lists' maximum regrets does not mean they face the same adverse scenario.

The [tests](test_decision.py) compare local endpoints with direct enumeration in 3,000 deterministic small cases, allowing empty sets, and examine 180 small interval problems for every feasible budget, every selection and all integer scenarios within each test problem. They also check invalid inputs, ties, a real tract, all stored tables and all primary adverse totals. A separate human reconstruction remains open.
