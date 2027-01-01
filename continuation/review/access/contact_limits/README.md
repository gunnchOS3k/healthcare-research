# How many households can a team review in each tract?

D01 / PH-02 · Private exploratory calculation · 1 January 2027 UTC

Suppose ten tracts each receive 100 opportunities to review a household, with equal chances inside each tract and no advance knowledge of its equipment. Ranking by the share lacking both a computing device and a broadband subscription attains the largest expected number of such units reviewed in both Indiana frames. Ranking by their total count loses about 70 expected units in northwest Indiana and 33 in Marion County. A different answer follows when the team can cover entire tracts.

| Per-tract cap | Lake, LaPorte and Porter together | Marion County |
|---|---:|---:|
| Share ranking is optimal | 1–103 | 1–1,089 |
| Neither share nor count attains the optimum | 104–2,636 | 1,090–2,633 |
| Count ranking is optimal | 2,637 and up | 2,634 and up |
| Distinct optimal memberships through saturation | 10 | 9 |

**Reason for the change.** For N estimated households with X in the joint gap, the expected score is the smaller of X and c times X/N. A small tract can run out of opportunities for useful reviews. In the northwest share list one tract has N = 40 and X = 17. At 100 its expected contribution is 17, leaving 60 slots unused. That still beats the best available replacement. By 104 another tract displaces it. Pooling all 1,000 opportunities and reassigning them by highest rate on the same ten tracts yields 388.19 expected units instead of 247.56. This is a different, potentially much more concentrated distribution of effort. It holds the tract list fixed. No fairness or travel cost constraint has been imposed.

| At c = 100 | NW expected | NW lost | Marion expected | Marion lost |
|---|---:|---:|---:|---:|
| Optimal and share | 247.56 | 0 | 143.87 | 0 |
| Total X | 177.67 | 69.89 | 110.49 | 33.38 |
| Original marginal rule | 240.82 | 6.74 | 122.99 | 20.89 |
| Targeted rule under uniform review | 194.56 | 53.01 | 81.61 | 62.27 |

The last row selects by min(c, X) and breaks ties by geographic ID. Many tracts attain the cap under perfect advance targeting. Its loss here belongs to that specific tie rule and the switch to random review. The original marginal rule addresses a separate prioritization goal. A lower expected number here cannot discredit a different goal.

## Reproduce and challenge

Use the [frozen question](design.md) and [ACS 2020–24 extraction and line definitions](../robust/methods.md). On 453 positive denominators the algebraic cross-check and the nested point audit agree, with [six explicit exclusions](results/omitted.csv). The [six prior point totals](results/replay.csv) are unchanged. Both regions use the same survey vintage.

For a fixed cap, any selected tract with smaller expected score than an omitted tract can be exchanged to increase the sum. Select the largest ten, using ascending geographic ID for ties. At each integer cap divide tracts into N at most c and N above c. Within the first group the order is X, within the other it is X/N. A tract outside either group's top ten has ten predecessors and cannot enter. Merge both shortlists using exact fractions. A prefix and suffix in order of N allow one sweep. After the maximum N, all scores equal X. For pooled budgets, moving one opportunity from a lower rate to an unfilled higher rate cannot decrease the total. Repeat until the budget or available units run out.

From this directory use Python 3, with no downloads.

    shasum -a 256 -c freeze.sha256
    python3 -B -m unittest discover -v
    python3 -B outreach.py /tmp/d01-cap-review

The tests sort the entire frame at membership interval endpoints and midpoints, check all fixed scenarios against full-sort totals, enumerate tiny subsets and allocations, check ties and reproduce the five files byte for byte. Read [ranges](results/ranges.csv), [membership intervals](results/intervals.csv) and [landmarks](results/landmarks.csv). In the latter, changed counts replacements, unused counts opportunities and exact fields retain the fractions underlying eight-place displays. Differences use unrounded scores.

## Boundaries

No screening, contact, household identification or enrollment took place. The score conditions on fixed estimates and equal review chances. Survey sampling error, coverage, unequal response, outreach costs, language, privacy, geography and local preferences could reverse rankings. The prior [uncertainty analysis](../robust/README.md) targets another objective. It cannot certify these boundaries. Before proposing a pilot, test their stability to joint count and denominator error, compare geographic coverage constraints, and seek separately authorized resident review, survey expertise and institutional decisions. No address list is part of this package.

[Seven exercises](learn.md) · [Answer key](answers.md) · [Literature and venue audit](evidence.md)

## Can uncertainty reverse the comparison?

The [simultaneous sensitivity study](sensitivity.md) tests the decision at 100 again with variable denominators. The preference between the two fixed lists can reverse in Marion. The share list stays ahead of the count list in the northwest within the tested set, even though a different list can do better. The point breakpoints above apply only to the fixed estimates.

[Compare minimum representation across counties](county.md) at the same cap, including the cost of adding a Porter tract.
