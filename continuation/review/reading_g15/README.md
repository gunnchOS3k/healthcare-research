# Who had a chance to activate an account?

**G15 • private methods exercise • 1 January 2027 UTC.** [Independent practice](Practice.zip) · [source locations](sources.md) · [design](design.md) · [venue checks](routes.md) · [answer key](answer.md)

A login gap can survive uncertainty about geography while its interpretation changes completely when opportunity is unknown. The question for an administrator is whether to measure reach, first use or continued use. None can substitute for all three.

## Follow the denominator

In the [published DC neurology data, Tables 1–4](https://www.jmir.org/2026/1/e98695/), ward 3 had the highest median income and ward 8 the lowest. The activation gap was 29.92 percentage points across the assigned patients. Assign all 216 unplaced residents, respecting the number with active accounts, in the directions most favorable or unfavorable to that contrast. The difference still ranges from +25.13 to +32.50 points. The other [27 comparisons](pairs.csv) include five in which the higher-income ward had a lower crude rate. Only two pairs' assignment ranges include zero. Each interval addresses a single pair.

Now keep the original assignments. For each group let A denote recorded activation, O an unobserved usable opportunity including self-service and N all patients. Suppose A ≤ O ≤ N and at least a specified percentage in each ward had an opportunity. To minimize the difference in A/O, take the largest O in ward 3 and smallest O in ward 8. Reverse for the maximum. These endpoints are attainable by treating any required additional inactive individuals as having had an opportunity. No invitation or availability counts were collected for this calculation.

| Assumed minimum in each ward | Smallest O in ward 8 | Lowest gap in points | Highest gap in points |
|---|---:|---:|---:|
| 62% | 1,650 | −1.17 | +49.21 |
| 63% | 1,676 | +0.10 | +49.21 |

The first whole-percent floor preserving direction for this comparison is 63%. This is a hypothetical threshold. Even with a hypothetical floor of 80%, only 15 of the 28 pair directions are fixed. [All 2,828 comparisons](curves.csv) contain the two lower counts, both endpoints and the guaranteed sign, where zero means unresolved. Assignment and opportunity exercises change different assumptions. These are arithmetic ranges, without sampling, misclassification, time-at-risk or causal uncertainty.

## Two checks against overinterpretation

- [Chicago, Table 1](https://www.mdpi.com/2227-9032/12/15/1505) records 9,435 people with no information. This gives 23.10% of all patients and 35.11% of those without activation. The prose appears to mix those denominators. Excluding this category moves the crude proportion active from 34.23% to 44.50%. It cannot establish acceptance after an offer.
- In the [randomized email study](https://doi.org/10.1093/jamiaopen/ooag064), 590 of 3,340 assigned emails failed at validation or delivery. The 2,750 remaining represent 82.34% of that arm and 54.90% of all randomized patients. Preserve assignment for the intervention comparison. Delivery does not establish that the message was read. [Count audit](denominators.csv).

## Keep G15 separate from D01 only with new evidence

The lead already tests geographic disparities. A separate G15 paper needs direct eligibility, opportunity and later engagement evidence and a defensible distinct question. Neither the [Indiana household resource check](../reading_d01/README.md) nor this reuse of published margins identifies a person's income, an invitation effect or post-activation activity. Do not merge the two places because both happen to have an analysis with 201 tracts. A next design would count unique eligible people from a common starting point, identify prior accounts, distinguish self-service, record first offers and delivery failures, retain unknowns and count dated first and repeat use over identical windows. Establish governance and independent checks before any collection. All human review and release decisions remain open.

## Reproduce

The input and method lock is private commit 22c4cc88. Run `python3 -B -m unittest discover -v` from this directory. The tests compare files in memory, enumerate small allocations and possible opportunity counts, check every threshold independently, and verify the exercise archive. To rebuild locally run `python3 -B compare.py` and `python3 -B packet.py`. No network or third-party packages are needed.
