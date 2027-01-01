## Read the tract records

The U.S. Census Bureau ACS five-year 2020–2024 public estimates describe households. Use the retained table-based summary extract in inputs/tract_counts.csv. Read GEO_ID as text, keep the full identifier and require unique rows. County characters 10–14, counted from one, are 18089 Lake, 18091 LaPorte, 18127 Porter and 18097 Marion. Analyze the first three together as Northwest Indiana and Marion separately. Keep zero totals in the audit and omit those rows from scoring. Treat missing, negative or contradictory input as a failure. Use exact arithmetic for decisions. Rank high to low, with ascending full GEO_ID breaking ties.

A field such as B28001_E011 is table B28001, estimate, line 11. Its M companion is the published 90% count margin. Use these variables and ignore extra fields except for source reconciliation.

| Symbol | Table and line | Measure |
|---|---|---|
| N | 1 in all three tables | Total households, which must agree |
| D | B28001 line 11 and B28003 line 6 | No computer |
| T | B28003 line 2 | Has computer |
| G | B28002 line 4 | Broadband subscription, any type |
| Q, I, J | B28002 lines 3, 12, 13 | Dial-up only, access without subscription, no internet access |
| W, C, Z | B28003 lines 3, 4, 5 | Computer households with dial-up only, broadband subscription, or no subscription |

Require T + D = N, Q + G + I + J = N, W + C + Z = T, W ≤ Q and Z ≤ I + J. Define H = N − G. The target X is the estimated count with neither computer nor broadband subscription, using aligned computer categories. Require nonnegative cells X, C, G − C and T − C. Check X = D + C − G against X = H − W − Z. Rates use N in the same tract. The original score takes the smaller of D/N divided by the frame-wide D share and H/N divided by the frame-wide H share. Use ratios of totals for the frame shares.

## Joint constraints and decision loss

A stress width w permits each specified estimate E to take any integer within floor(w × M) of its own published value, clipped to [0,N] for component counts. In the nested version require a common N, all listed component bands and all identities simultaneously, including agreement of both D fields. Combine I and J by adding their respective lower and upper bounds. Keep the reported point observations at width zero. Different tracts may vary independently. A stress width gives no joint confidence statement.

For a list of k distinct tracts its regret under one admissible scenario is the best total attainable by selecting k tracts in that same scenario minus its own total. Maximum regret ranges over all admitted scenarios. The minimax list minimizes that maximum. Break an optimization tie by higher point total, then lexicographically earliest sorted tuple of full IDs. For a tract with an interval of values the worst comparison can be checked by considering the lowest selected values and the highest unselected values together. Justify this rule for the objective you use. No household records, actual participation, identity linkage or contacting anyone is part of this exercise.
