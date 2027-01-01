# Can a rounded visit log support a one-hour waiting flag?

**PE-02 and G06 • private timing exercise.** [Try one visit](exercise.md) · [Answer key](key.md) · [Design](design.md) · [Sources](sources.md) · [Venue checks](routes.md)

Use a separate count for uncertain flags when times are stored in blocks. In this simulation a 15-minute log supports the direction of the overall improvement after removing a second desk stop. For visits without the additional form the same log does not establish a direction. Keep the individual stage identifiers even when two timestamps coincide.

## Start with exact visits

Two reviewers handle 60 requests on each of 60 fictional days. Compare clustered appointments before and after eliminating repeat registration. The eight-minute form stays where required. Long means strictly over 60 total queue minutes. Among the same 3,600 visits the count falls from 1,579 to 325 (43.86% to 9.03%). The mean of 60 paired daily rate changes is −34.83 percentage points, with an approximate Monte Carlo interval from −38.87 to −30.80. Queue time falls by 28.04 minutes per visit on average and elapsed time by 30.22. A uniform additional 30.22 minutes of hypothetical pre-arrival work per visit would approximately erase that elapsed advantage if nothing else changed. No preparation or satisfaction data were collected.

[Daily paired counts and sums](days.csv) give equal weight to each day in the uncertainty calculation, mean ± 1.96 times the standard error of 60 daily contrasts. The form subgroup sizes vary by day. A whole-batch percentage therefore need not match a mean of daily percentages. The simulation assumptions, assignment and endpoint definitions are fixed.

## What if only the blocks remain?

| At 15 minutes | Visits | Exact change in long visits | Lowest count change allowed by separate bounds | Highest |
|---|---:|---:|---:|---:|
| All | 3,600 | −1,254 | −1,998 | −292 |
| No extra form | 1,848 | −213 | −664 | +253 |
| Extra form | 1,752 | −1,041 | −1,334 | −545 |

The first arm has 873 ambiguous flags and the second 833. Straight subtraction from block labels gives 74 false flags and misses 120 in the first arm. In the second it gives 103 false flags and misses 66. At 30-minute resolution even the full-group interval crosses zero. These are outer limits from recorded detail. They are separate from variation across simulated days. A range crossing zero means the check is inconclusive. It does not establish that an opposite allocation is feasible with all other visits sharing the servers.

[All 96 settings and groups](resolution.csv) include counts, wait and elapsed sums in minutes, and whole-batch percentages. Group 1 needs the extra form. The two starts lost to naive deduplication are actual reentries. [All 48 comparisons](paired.csv) give after minus before, with daily contrast means, approximate limits and separate count bounds. [Visit-level check](visits.csv) keeps benchmark times alongside block estimates. For a skipped return stage, the benchmark repeats the readiness time as a placeholder. The bound calculation omits this artificial stage.

## Reconstruct the bounds

A stored stamp b at resolution w denotes the integer interval from b through b + w − 1. Subtract work already done from each interval. Within one uninterrupted task all shifted times must coincide, so intersect those intervals, including the immediate form when relevant. Between activities the shifted clock can only increase by waiting. Scan from left to right and reject a visit if the largest lower limit so far exceeds the next upper limit. The maximum queue time is the last upper limit less the first lower limit. The minimum is the positive part of the largest lower limit less the smallest upper limit. It is attained by starting at the smallest upper limit and raising the shifted clock only as required. Count definite long waits from the minimum and possible long waits from the maximum. Subtract opposite ends for the count changes.

Run `python3 -B -m unittest discover -v` here. The tests include a second reconstruction for all 7,200 rows at 15 minutes, small exhaustive schedules and capacity checks. An initial test wrongly rejected a one-minute task at 14–15. Adjacent blocks permit it. The corrected impossible case places its end two blocks later. All 480 day-one paths and eight sets of earlier exact means match. Run `python3 -B clocks.py` to compare stored results or `python3 -B clocks.py --write` in a clean copy without the four output CSVs.
