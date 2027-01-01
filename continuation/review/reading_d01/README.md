# D01 • What can ten tract estimates support?

**Keep the original list for a planning discussion. Avoid promising that all ten areas have demonstrably higher gaps.** Among 201 northwest Indiana tracts with positive estimated household counts, 65 have higher point estimates than the three-county region on both indicators. Ten pass two local precision checks, and seven of those were on the original top-ten list. A more stringent screen across the entire set leaves none. An inconclusive result gives no basis to deny assistance.

[Check the original lead and its corrected author list](sources.md) · [Local protocol](design.md) · [Study atlas](../atlas_checks/results/index.html) · [Earlier regional stress test](../../community/PH-02/learn.md)

## Why the answer changed

Previously the regional benchmark moved while each local rate stayed fixed. Now recompute each tract's difference from the benchmark within the same Census table and replicate number. For the two indicators separately, calculate the variance of that difference. One check concerns the share without a computing device. The other concerns the share without a broadband subscription. A tract meets the ordinary screen when both lower endpoints exceed zero. These are marginal comparisons. They cannot establish how many of the same households have both gaps.

| Screen using the entire region as reference | Tracts passing both | Of the original ten | Shortfall if ten are required |
|---|---:|---:|---:|
| Point differences above zero | 65 | 10 | 0 |
| Both local differences clear 1.645 standard errors | 10 | 7 | 0 |
| Same rule and at least 500 estimated households | 8 | 5 | 2 |
| Both clear 3.664 standard errors, sensitivity across 402 comparisons | 0 | 0 | 10 |

The ordinary screen retains Lake 119, 117, 113, 301, 304, 206 and 123. Lake 303, Lake 424.04 and LaPorte 409 meet it outside the original list. LaPorte 426.02, Lake 106 and Lake 118 do not clear it. The 500-household restriction removes Lake 117 and 119 from the ten passing tracts. Compared with these effects, whether a tract is included in its regional reference made little difference here. Removing it, ignoring regional uncertainty or assuming zero covariance gives identical ordinary memberships. That agreement does not establish equal standard errors or justify ignoring covariance elsewhere.

**Worked check.** For LaPorte 426.02 the estimates for the two gaps are each 17 of 40 households. The no-device share of 42.5% exceeds the regional 5.347% by 37.153 percentage points. The estimated standard error of that difference is 40.326 points. Subtracting 1.645 times that standard error yields −29.18 points. A large point estimate can carry little precision. The normal approximation is especially questionable in such a small tract. Treat this as an invitation to verify the evidence locally.

**Quality flags.** Five tracts have no estimated households. Twelve have positive bases below 500. Two zero-device-gap percentages have flat replicates and were withheld from uncertainty decisions. No included replicate denominator was zero. One tract, Lake 421, has 16 negative broadband-gap replicate counts. They were retained for variance computation as instructed by Census. Each is reused in both benchmark specifications. None represents a negative number of actual households.

## Reproduce and challenge

Run `python3 -B -m unittest discover -v` here. Run `python3 -B assess.py new_tables` with a new directory to export results. The independent arithmetic in [the tests](test_precision.py) uses exact fractions for ratios and computes variance components and covariance separately. The code checks all four fields per tract against the earlier household frame and numbered denominators, with extraction provenance [documented here](../../community/README.md). The statistical interpretation still requires independent review.

1. Select a row in the [frame](results/frame.csv). Use the ID, preserving leading zeros, to find both [contrasts](results/contrasts.csv). The point gap count is gap, local and reference values are percentages and uncertainty columns are percentage points. Divide the squared replicate deviations by 20 before taking the square root. Never count the 80 columns as draws of a neighborhood's rank.
2. In [the tract decisions](results/decisions.csv), select inclusive and local. Recompute both lower endpoints. The label other means the joint screen failed. Unresolved marks inadequate variance evidence. Among successful rows order by the original point rank. Reconcile [the count and ID sets](results/summary.csv).
3. Before inspecting the strict row explain why checking hundreds of differences changes the question. A stringent common cutoff is a sensitivity test subject to approximation error. Neither the ordinary nor the stricter screen validates service need, individual eligibility or effectiveness of community outreach.

**Oral defense.** Would you replace the three original locations? Distinguish using the list to request better evidence from using it to make a public claim. State the consequences for excluded small tracts, identify a source of independent evidence and explain who should decide the cost of an avoidable exclusion. Preserve the original measures, alternative lists and unresolved cases for that discussion.

## Additional sensitivity after the first screen

The [threshold check](sensitivity.csv) is post hoc. Requiring both ordinary 95% lower endpoints to be positive (1.96 standard errors) leaves seven areas, six in the original top ten. Lake 301, 303 and 424.04 drop out of the ordinary 90% group. A one-sided sensitivity across 201 tract-level conjunctions uses the weaker of the two standardized differences within each tract. The threshold near 3.48 is still higher than every such statistic. This is a further diagnostic. It does not resolve normal approximation error. Always include county and the full geographic identifier in a merge. Both Lake and LaPorte have a tract labeled 426.02. Duplicate headers and ragged data rows are rejected before constructing the comparison.
