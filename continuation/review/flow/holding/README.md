# Who waits when the intake desk stays occupied?

Private HA-01 teaching experiment • A02 evidence supplement • 1 January 2027 UTC. All requests, service times and costs are synthetic. The [original](../../../operations/HA-01/) and [opening comparison](../validation/README.md) remain intact. [Prior research and venue limits](evidence.md) constrain any use beyond teaching.

**No material choice in the primary case.** With no separate waiting area, the extra-bay contract has a 1.05-minute longer average wait but a 0.57 percentage point smaller share waiting over an hour compared with the extra desk. The entire interval for the mean lies within the preselected three-minute range. The endpoints answer different questions. Neither supports declaring a universal winner.

## Two queues, one clock

The $600 incremental daily contract buys either a third desk with six bays or a seventh bay with two desks, through the last reset. Each arrival waits for intake, finishes intake, and reaches a bay. If all waiting places between those stages are occupied, the arrival retains a desk. Time holding a desk is part of the delay before bay entry. Count that part once. At zero places no one can leave the desk before bay entry. With unlimited places every desk is released immediately after intake.

| Setting | Extra bay minus extra desk, daily mean minutes | Difference in daily share over 60 minutes, percentage points |
|---|---:|---:|
| Primary, no waiting places | +1.05 [0.66, 1.43] | −0.57 [−1.03, −0.11] |
| Primary, unlimited | +0.16 [−0.35, 0.68] | −1.39 [−2.06, −0.73] |
| Higher demand, two-point stay, no places | +1.26 [0.26, 2.27] | +0.13 [−0.98, 1.25] |
| Higher demand, two-point stay, unlimited | −2.19 [−3.50, −0.88] | −3.39 [−4.84, −1.94] |
| Usual demand, full uniform stay, no places | −7.71 [−8.47, −6.94] | −7.52 [−8.57, −6.47] |

Brackets show conservative approximate simultaneous simulation limits over 72 comparisons. For the primary cell, 900 paired days at normal demand with uniform observation times scaled to 80%, mean waits are 13.49 minutes for the desk and 14.53 for the bay. Compute differences before rounding. The bay increases pre-intake waiting by 5.30 minutes but decreases desk holding by 4.25. The change in relative wait from unlimited to zero places is +0.88 [0.66, 1.11], paired on the same simulated days. With higher demand and a two-point stay the corresponding change is +3.45 [2.94, 3.96]. A change between settings can be substantial without either setting individually establishing a material advantage. Do not apply the three-minute decision boundary to a shift between settings.

## How to verify it

- [Design and pre-run scope](design.md). [Four controls](results/controls.csv) matched all 3,600 prior empty-start paired comparisons. The earlier results were known. Every new day uses the same requests and time requirements for each comparison within its cell. Reused random seeds across cells do not give independent evidence.
- [20 levels](results/levels.csv) and [16 changes](results/changes.csv). Each setting takes the unweighted mean of 900 daily differences. Each daily tail is a percentage of that day's arrivals. [36,000 daily arm rows](results/days.csv) include completions by minute 600, remaining visits, overrun through reset and resource minutes. These rows do not represent independent observations.
- [Worked day](results/trace.csv). In order of intake completion, call the time visitor j reaches a bay B(j). With k waiting places, the desk becomes free at the later of intake completion and B(j−k), treating nonpositive indices as time zero. With k = 0 the desk remains blocked until that person's own bay entry. This works because both completion order and the corresponding assigned entry times are monotone in this queue. It would require revision for priority changes or abandonment.
- The independent test instead processes arrivals, completions and resets on an event calendar with separate blocked and seated queues. It matches all 900 days for both resource options at every waiting limit in the primary cell and every ninth day starting at day one in the others, 12,000 arm-days overall. Additional checks cover ties, empty days, exact 60-minute waits, end-of-day accounting, decision boundaries, paired statistics and byte regeneration.

From this directory, run `shasum -a 256 -c input.sha256`, `python3 -B -m unittest discover -v` and `python3 -B experiment.py /tmp/intake-extension` with a fresh output directory. Python 3 standard library suffices. [Reporting crosswalk](reporting.md) · [Reconstruction](learn.md) · [Answer key](answers.md).

**Before any practical use.** Measure whether intake is physically occupied, whether the same employee is required during the hold, waiting capacity, handoff timing, staffing costs and reasons for early departure. Compare against independently held days and a different setting. Different opening loads, priority rules, correlated times or the ability to move between service areas could change the result. The model provides no medical or personnel recommendation.
