# How fragile are the implied household counts?

**Exploratory adversarial check only.** Four published counts can vary within tract-specific bands subject to nonnegative cell counts. Any locally feasible table can be paired with any other locally feasible table. No probability, survey independence or confidence level attaches to such combinations. The [frozen protocol](protocol.md) defines the perturbations using the scale of the published Census margins. These are deliberately broad restrictions. The exercise has no information on covariance or the plausibility of coordinated changes. Additional survey lines, editing rules and control totals may shrink the set. See [data and provenance](../README.md).

## Decision consequences

The point calculations recover 13,269 estimated households with neither resource. Under the quarter-margin stress the aggregate count could be as low as 1,576 or as high as 19,598 **within the chosen set only**. Even at this width no area must appear in every count-based top ten. Lake 117 alone must appear in every fraction-based top ten, with attainable best and worst ranks of 1 and 6. Relative to the original fixed two-rate shortlist the fraction-based list can retain anywhere between two and ten at the extremes. A required overlap of two with a fixed list does not imply two particular IDs must remain.

At half a margin all 201 tracts can individually enter either list. Only ten can be selected at once. At full width the total ranges from 0 to 29,372. A real survey design may rule out coordinated shifts that these bands allow. Wide bounds indicate inadequate restrictions for robust selection. They do not show the estimates are unreliable or that any observed choice is wrong. Avoid basing irreversible service allocation on this exercise. Seek valid covariance information and additional table constraints before narrowing the result.

## Why the bounds are attainable

Write lowercase l and h subscripts as lower and upper integer endpoints. The four counts are N households, D with no computer, G with broadband, C with both computer and broadband. Let Q = D + C. The four cells C, N − Q, G − C and Q − G must be nonnegative. Thus Q ranges from max(Dl + Cl, Gl) to min(Dh + min(Ch, Gh), Nh), assuming Cl ≤ Gh and a nonempty interval. At any feasible Q choose C = max(Cl, Q − Dh), D = Q − C and N ≥ max(Nl, Q). Feasible G runs from max(Gl, C) to min(Gh, Q).

For X = Q − G take the smallest Q and largest feasible G to minimize X. Choosing Nh minimizes the fraction X/N at that point. For a fixed Q the largest X is min(Q − max(Gl, Cl), Dh). Its fraction with denominator max(Nl, Q) is nondecreasing until the numerator reaches Dh and nonincreasing thereafter. Choose the smaller of the upper Q limit and Dh + max(Gl, Cl). This attains both upper endpoints. Endpoints are sharp for this declared four-count set.

For each ID separately, maximize its score while minimizing every competitor for best rank. Reverse the choices for worst rank. For a fixed comparison list, moving all its members up and all outsiders down maximizes retained IDs. Reverse for the minimum. Ascending GEO_ID resolves ties. These attainable endpoints need not hold simultaneously across objectives.

## Checks

From this folder use `python3 -B run.py --output replay` and `python3 -B -m unittest discover -v`. Python 3.9+ with standard library suffices. The [summary](summary.csv) repeats total count bounds for both metrics. Fixed_joint compares to the original point minimum-ratio list, own to the corresponding derived point list. The [tract table](support.csv) gives exact fractions, counts and rank limits. Tests exhaust 6,000 small boxes, evaluate ties and list retention, and check deterministic reproduction. Human statistical review remains outstanding.
