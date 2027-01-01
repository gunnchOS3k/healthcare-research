# A02 · The same error rate can favor different staffing choices

**Knowing the error count alone does not settle whether a 15-minute check reduces average waiting compared with acting on a display.** Under the earlier equal-chance assumption the check reduces the average by 5.94 seconds. Keeping the count fixed within each of two opening conditions, a different placement of the errors can make the check 35.70 seconds faster or 23.82 seconds slower. These are constructed limits for the same simulated days. Neither extreme was observed at a hospital.

[Change the assumptions](index.html) · [Try a four-day version](learn.md) · [Answer key](answers.md) · [Locked question](design.md) · [Reporting review](reporting.md) · [Sources and journal limits](routes.md)

## What counts as an error?

On a rush opening, six existing requests move to minute zero. Six bays normally operate. Three or six may already be occupied until minute 60. For a true count above zero, an incorrect display reports zero. The incorrect display triggers the choice at issue. A zero that was true in the first place is not a display error.

- **Fixed.** Add a seventh bay at opening.
- **Immediate action.** If a rush and a reported zero coincide, use the extra worker at a desk after a ten-minute handoff. Otherwise open the seventh bay immediately.
- **Check first.** On the same trigger spend 15 minutes checking opening occupancy. If truly empty the extra desk becomes available at minute 25. If occupied the seventh bay opens at minute 15. This check is perfect in the present exercise.

Each paired draw has six alternatives formed by two arrival patterns and three opening occupancies. The choice is unaffected by the display in the three non-rush states. In the rush state with no occupied bays, a truthful zero always triggers. Only the two occupied rush states have variable mistakes. In the primary test 512 of 1,024 displays are wrong in each of these two strata. The 50% is conditional on these openings. All six alternatives contribute to the final average.

## What the same totals permit

Negative means checking is faster. Each interval concerns **daily mean wait with checking minus daily mean wait with immediate action**, in seconds. Use the [full results](results/bounds.csv) at percent 50 and objective vs_direct_mean_min. The file stores minutes.

| Restriction on the 1,024 false zeros | Lowest difference | Highest difference |
|---|---:|---:|
| Same 512 draw IDs in both occupied states | −35.27 | +23.39 |
| Any 512 IDs in each occupied state | −35.70 | +23.82 |
| Any combination across both occupied states | −36.33 | +24.45 |

The upper and lower limits use different error assignments. A scheduler cannot know later waits at opening. These are sensitivity checks for a missing relationship between errors and the rest of a day. They cannot be used as a staffing policy. No probability or statistical confidence is attached to these limits.

**Keep the comparator visible.** Under separate quotas the check saves 4.40 to 4.66 seconds relative to the fixed bay, regardless of allocation. Its share waiting over an hour is 0.21805 percentage points higher than with the fixed bay in every allocation in this sample. Under immediate action the relative mean can change sign. Only read jointly attainable values from a single output row. Separately optimizing two columns can combine incompatible days.

## Which fact would narrow the decision?

A service would need evidence on when a display is wrong, true occupancy at that moment, later demand, verification errors and actual paid time. The true system may behave differently. This exercise assumes complete service, unbounded waiting areas, known opening times and one direction of reporting error. A verification failure has a [separate analysis](../queue_implementation/sensitivity.md).

The [post hoc probability check](followup.md) imposes a hypothetical limit on how far each occupied rush opening's probability of a false zero may differ from 50%. With separate quotas and every probability in 45–55%, checking still saves at least 2.96 seconds **in expectation**. The worst expected mean difference reaches zero at a deviation of approximately 9.98 percentage points. A 40–60% range just crosses that boundary, by only 0.013 second. This is not a meaningful operational margin. The same-draw restriction moves the crossing to 10.13 points. See [the probability table](results/probabilities.csv). This additional calculation was selected after seeing the limits.

## Reproduce the arithmetic

In this folder run `python3 -B rank.py`, `python3 -B tipping.py`, `python3 -B display.py` and `python3 -B -m unittest discover`. Read-only checks use the saved study inputs and the original random request generator. The two-stage queue and ranking calculations are separate implementations. [Controls](results/controls.csv) include 3,072 fixed rush cases, 6,144 draw-level endpoints, 45 grid comparisons and a paired simulation standard error. [The nine tests](test_rank.py) include enumeration for one to four draws, impossible allocations, the exact 60-minute boundary and byte agreement.

**Decode the [patterns file](results/patterns.csv).** Each metric is the potential increment if a false zero replaces an accurate report, even for a row marked 0. Only sum rows marked 1 for one endpoint. Add the result divided by 6,144 to the average of the corresponding accurate-report baseline in [primary.csv](../queue_implementation/results/primary.csv). For the main outcome use vs_direct_p0. The two sets of 512 are exclusive alternatives to their complements. [Ties](results/ties.csv) records the lower middle only. [Cutoffs](results/cutoffs.csv) gives both adjacent values, ranks 512 and 513, and identifies the one selected on each side. No boundary tie occurred for this outcome.
