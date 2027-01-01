# A04 · Which departures count when the survey misses staff?

**Decision for the fictional committee.** Use all eligible baseline staff to report voluntary departures. Keep total separations, survey participation and the yes/no exhaustion item on separate lines. If only respondent departures or all-cause exits are available, the direction of the voluntary comparison may be unknowable. This evidence cannot justify changing schedules.

[Design before calculation](design.md) · [Research and public data locations](sources.md) · [Venue restrictions](routes.md) · [Scenarios](results/scenarios.csv) · [Checks](checks.txt)

## Start with the original denominator

The [four HW-01 groups](../../../projects/HW-01/cohorts.csv) contain 1,000 fictional staff, 65 voluntary departures within 90 days and 775 answers to one baseline item. No individual link exists. Exits total 39/500 in the 5+ hour overtime band and 26/500 in the 0–4 band, a higher-minus-lower difference of **+2.6 percentage points**. North is overrepresented in the higher band. Compare both bands at 50% North and 50% South and the voluntary difference is **−1 point** (6% versus 7%).

[Independent controls](results/prior.csv) match the original four tables, including all 363 composition scenarios, all 76 missing-answer margins and the subsequent 27 item-selection scenarios, plus selected [workforce](../workforce/README.md), [transfer](../retention_overlap/README.md) and [person-time](../reading_g14/README.md) controls. These earlier analyses asked about unobserved yes answers, overlaps, moves and exposure. This test asks what happens when both the departure reason and survey participation determine which exits appear in a dashboard.

## Two small changes that alter the interpretation

Assume a voluntary departure leaves the employer. Add 20 other, mutually exclusive employer exits, two per 100 in each original group. Exclude internal moves. Hold the total of ten extra exits within each unit fixed. Then shift just one of those exits per unit from the lower to the higher band. Every voluntary count and both unit totals stay fixed.

| Standardized difference in points | Proportional extras | Shift one per unit |
|---|---:|---:|
| Voluntary departures among all staff | −1.000 | −1.000 |
| All departures among all staff | −1.000 | +0.250 |
| All departures among respondents, target risk ratio 2 | −0.952 | −0.810 |

The third line assumes that nonrespondents have about twice the overall departure risk of respondents in each group. Whole counts make the realized ratios differ. [Exact margins](results/margins.csv) show each ratio. Read controls 2, 0, 2 and 2, 1, 2 in the first three columns. Only the shift changes. A historical US [public comparison](sources.md) independently shows how quits and total separations can move in opposite directions. The public figures play no part in the fictional calculation.

## Can complete all-cause totals rescue a respondent-only report?

Start again with 20 proportional extras. Even if the following all-cause counts by survey participation were known exactly, voluntary departures among respondents could look quite different. The two rightmost columns are feasible alternatives with **the same first five columns**. In both, require nonrespondent voluntary risk to be between one and three times respondent voluntary risk separately within every cell.

| Unit and weekly hours | Respondents | Respondent exits, all reasons | Nonrespondent exits, all reasons | Voluntary exits, all staff | Respondent voluntary, case A | Respondent voluntary, case B |
|---|---:|---:|---:|---:|---:|---:|
| North 0–4 | 75 | 7 | 5 | 10 | 7 | 5 |
| North 5+ | 280 | 24 | 20 | 36 | 16 | 24 |
| South 0–4 | 350 | 19 | 5 | 16 | 14 | 12 |
| South 5+ | 70 | 3 | 2 | 3 | 2 | 2 |

The respondent-only voluntary gap is **−2.381 points in A and +0.667 in B**. Both fit the same fictional survey and employer totals. [Witness cells](results/witnesses.csv) include both reasons and both survey groups.

- With no additional voluntary risk restriction, 486 assignments span −3.381 to +1.524 points. With the restriction, [81 remain](results/main_assignments.csv), with 70 negative, one tied and ten positive. The 81 are a subset.
- Remove the target of exactly two before rounding. Instead require both realized risk ratios, all departures and voluntary, to fall between one and three. Of [220 distinct all-cause reports](results/ratio_envelope.csv), 128 allow opposite signs, four allow a tie at one endpoint, and 88 establish a negative respondent-only difference. Each row holds one report fixed while varying reasons. Every report shares the full-cohort voluntary difference of −1.
- NL, NH, SL and SH mean North lower, North higher, South lower and South higher. They count nonrespondent **voluntary** departures in the assignment file and nonrespondent **all-cause** departures in the report file. The scenarios file contains 125 settings under two restrictions. Of those 250 rows, 55 have no feasible voluntary allocation under the added constraint. Blanks mark those cases. None of these counts estimates probability.

## Keep the survey question separate

The item has 271 known yes answers and 225 missing answers. Without further assumptions, the standardized whole-staff yes difference spans **−13.125 to +35.625 points**. The original pooled limits concern a different mix. Now suppose within each group and each later all-cause exit status, respondents and nonrespondents have the same expected yes proportion. Even under this unverified assumption the exit-by-answer table among respondents is missing. Allocating known answers across respondent leavers and stayers gives **+10.366 to +13.840 points** in the main case. These are conditional expectations. Selecting on departure risk alone cannot establish this assumption, diagnose burnout, predict exits or identify a scheduling effect.

## Rehearse the decision

1. Hide the final two columns. North lower has twelve exits, ten voluntary. If five exits occur among nonrespondents, how many must be voluntary? How many could be?
2. For case B, average 24/280 and 2/70, then subtract the average of 5/75 and 12/350. Explain why the answer cannot replace the full-cohort contrast.
3. Decide which additional aggregate a reviewer needs before reporting voluntary departures and which uncertainty would remain about the survey.

**Key.** Only two of the five can be other exits, so three through five are voluntary. The case B averages give 5.714% and 5.048%, separated by two thirds of a point before rounding. The denominator excludes nonrespondents. An authorized, reason-coded employer count for each original group and a verified baseline roster resolve the full-cohort descriptive contrast. To diagnose selection one would additionally need aggregate reason by response status. Neither resolves what nonrespondents would have answered.

## Rebuild without network access

Run from this folder with the surrounding private tree intact and an unused output name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit.py replay
diff -r results replay
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

The seven tests include separate enumeration from respondent-side counts, all 8,288 feasible allocations across the 220 reports, checks on both item extremes, impossible scenarios and byte reconstruction. The [public data check](results/external.csv) uses published aggregate inputs only. No operational decision, employer boundary, instrument, individual link or recruitment cost was validated. A04 stays a measurement exercise. G14's billing question remains separate pending a human decision about consolidation. No manuscript work or external action.
