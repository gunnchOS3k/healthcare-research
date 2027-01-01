# A second check • can the published totals be combined?

Use this example to audit the unit of observation. No treatment choice, duration target or real-world performance inference follows.

Placidi et al., Technical Innovations & Patient Support in Radiation Oncology, 2021, volume 17, pp. 32–39. [Publisher](https://www.sciencedirect.com/science/article/pii/S240563242100010X) and [PMC7937828](https://pmc.ncbi.nlm.nih.gov/articles/PMC7937828/) were checked against each other. The article carries a CC BY-NC-ND label. The local files contain selected numerical facts only. This analysis does not reproduce the article or claim access to the original records.

## Case identity

[Counts](printed.csv) · [Two partitions](results/partitions.csv) · [Percentage checks](results/rates.csv)

- **Abstract, Results** and **first two Results paragraphs in the main text** both sum to 500 plans for 290 people. Categories A, B and C denote the three listed levels in source order. The abstract places 53 in A and 39 outside the three levels. The body places 51 in A and 41 outside. The abstract's 53/500 is 10.6%, outside even a closed nearest-percentage-point band around 10%. Truncation would be a different convention.
- **Text around Figure 4** gives 406 and 53 selected plans across the two groups, supporting 459 selected plans as in the body. The abstract implies 461. Total agreement at 500 does not resolve the category assignment.
- **People versus plans.** Under a common denominator of 290 people with unweighted counts and nearest-tenth display, neither reported 33.2% nor 55.4% is possible. Even inclusive endpoint counts would need to fall within 96.135–96.425 and 160.515–160.805 respectively. The closest integer counts are 96 and 161. Denominator changes, weighting or reporting differences remain unresolved.

## Can reported subgroup means give the pooled means?

[Selected source facts](times.csv) · [Six checks](results/pooling.csv)

Assume that Table 2 pools the same two disjoint group samples in each category and uses a simple mean per plan. Group 1 is the first of the two subgroup blocks in that table, group 2 the second. Apply the main-text partition. Use both selected counts and selected counts excluding the four B and one C incomplete group 1 plans identified near Figure 4. The opening description and later completion statements leave the timing sample unclear.

Each printed two-decimal time in days can differ by 0.005 day from its underlying value. A weighted average of subgroup means carries at most 0.005 rounding uncertainty. Thus the weighted and printed pooled centers can differ by at most 0.010 day, including both rounding bands. The same bound applies when comparing a pooled minimum with the smaller group minimum or a pooled maximum with the larger group maximum.

| Category | Conditional check |
|---|---|
| A | The source footnote leaves group 2 empty. The pooled mean should therefore equal group 1's mean. The 0.24-day gap and the 0.25-day minimum gap both exceed rounding. |
| B | Using 215 and 34 plans gives 8.671406 days. Removing four from the first group gives 8.660816. Both miss the printed 8.65 after allowing rounding. The second discrepancy exceeds the combined tolerance by only about 0.000816 day. A different analysis subset matters. |
| C | Both subgroup means are 9.47, yet the printed pooled mean is 9.54. Changing positive subgroup weights alone cannot resolve this. The pooled maximum also exceeds both group maxima and the minimum is lower than either group minimum. |

**Disposition.** Hold the figures for quantitative use. An alternative sample definition, inconsistent labels or changed exclusions could matter. The calculation does not identify the correct numbers, assign fault or establish the actual computation. Requesting any clarification would need separate authorization. For G06, keep people, visits, form returns and timestamp rows on distinct denominators. No external values enter the fictional service experiment.
