# The academic center after hour 48

**Private synthetic case.** A short shift can cost more than a long one when it forces the team to return another day. The [offline comparison](finish.html) follows the work remaining at hour 48 until all the same visits have both a posted record and a completed administrative audit. Its two-day starting point is the [desk timing study](../desk_window/README.md). No hospital data, patient recommendations, claims or real audit findings are involved.

## A choice at hour 48

Start with 16 early requests, four late arrivals, 16:00 relief on both days, 60 minutes of protected work starting 60 minutes into each relief period and no outage. The eight original stays count toward posting and audit work, so 28 records are due. The desk has completed 15 audits, 19 records are posted, and L20 is still waiting for a room. These are overlapping groups.

| Daily office | Extra days | Last audit, hours from start | Extra spending | Full cost | Advance with 30-day lag |
|---|---:|---:|---:|---:|---:|
| 4 hours | 3 | 105 | $1,088 | $3,307 | $1,507 |
| 8 hours | 2 | 81.5 | $1,191 | $3,410 | $1,610 |
| 10 hours | 1 | 65.25 | $1,006 | $3,225 | $1,425 |

The ten-hour shift is the least expensive finish here and the only one to meet hour 72. It cannot undo the missed two-day placement requirement. The last waiting arrival enters room 4 after the E11 posting at minute 3,375. That adds 495 minutes to the wait known at hour 48. The late group's final total is 6,030 minutes and all 20 requests accumulate 17,400 minutes. L20 departs at minute 3,695. The clean ends at 3,740 and the post completes at 3,765. The final audit runs from 3,885 to 3,915. [Event log](results/events.csv)

The first two days cost $2,219. The third day adds $352 in office wages, a $25 terminal, $480 in cleaning wages, $40 for carts, one $5 kit and 13 audit fees of $8. The ten-hour day includes a paid 30-minute break, nine 15-minute posts, 13 half-hour audits and 45 idle minutes. Charge cleaning only on days that still require it. Final cash is $1,800 + 28 × $100 − $3,225 = $1,375. With same-day receipts no external cash is needed in this model. A 30-day wait requires a $1,425 advance before settlement. The advance is a funding requirement and does not enter expenses twice. [Daily ledger](results/daily.csv)

## When does a choice exist?

Select the lowest total cost within each inherited schedule and deadline. Break ties by earlier finish then name. No new arrivals or teaching sessions enter the extension. The following counts describe constructed schedules with no probability weights.

| Early requests | Deadline | 4 hours | 8 hours | 10 hours | No eligible option |
|---|---:|---:|---:|---:|---:|
| 9 | 72 or 96 hours | 148 | 148 | 0 | 0 |
| 16 | 72 hours | 0 | 47 | 148 | 101 |
| 16 | 96 hours | 39 | 148 | 109 | 0 |
| 16 | None | 140 | 47 | 109 | 0 |

The four schedules with unplaced requests at hour 48 all extend waiting. The other 588 have finished placements. At the larger workload, the seven schedules with the smallest recorded first-two-day spend ($2,168) all fail the 72-hour close. Only 48 of the 296 schedules at each workload repeat exactly the same desk start. At 16 early arrivals and hour 72, 17 of those 48 have no feasible close. [Comparison settings](results/options.csv) · [Conditional decisions](results/choices.csv) · [Summary with fixed starts](results/summary.csv)

## Decide before the outage

The first cost table mixes different disruptions and desk obligations. A manager cannot choose an outage. In a separately documented [exploratory check](planning.md), hold those obligations fixed and choose both desk starts before learning the outage. Require all placements by hour 48, mean waiting of at most 600 minutes across new requests and 13 audits in both states. Only then choose a finishing shift at hour 48. Minimize the greater total cost over the two states among eligible plans.

Only one of eight workload, relief and duty combinations admits a plan. With nine early requests, 16:00 relief and 30 minutes of protected work, five of 49 offset pairs survive both states. A 16:00 start on day one and 17:30 on day two costs $2,390 with short follow-up when there is no outage or $2,518 with regular follow-up after the two-hour outage. Requiring identical starts leaves a single solution at 17:30 both days with the same worst cost. Both deadlines give these results. The stronger two-day rule requiring all posts and a late-group average of at most 1,000 minutes has no eligible plan across both states. [Contingency table](results/plans.csv)

A shock to either day, new arrivals, inability to hire a short shift, variable posting times, relief handoff overhead or unavailable cash could change this result. The model buys complete daily shifts and ignores the cost of advances. Report late-group delay separately even when the mean passes. A named deadline is a classroom assumption. Before operational use, verify demand, qualification, handoff, observed turnaround, staffing terms, payment authority and group-specific consequences with independent reviewers.

## Reproduce

From this folder use Python 3 with an unused output folder. The first command checks the input digests. The tests include a separate event calendar, full post-cutoff dispatch comparison, cost and cash reconstruction, cutoff checks, contingency enumeration and byte regeneration. The second script uses the frozen local options as its input.

    shasum -a 256 -c inputs.sha256
    shasum -a 256 -c planning.sha256
    python3 -B closeout.py /tmp/center-close
    python3 -B plan.py /tmp/center-close
    python3 -B report.py
    python3 -B -m unittest discover -v

[Design](design.md) · [Seven stages](learn.md) · [Worked key](answers.md) · [Decision memo](memo.md)

[Download the hour-48 practice packet](Closeout-practice.zip). It contains the cutoff state, the opening accounts and instructions. Store your two cash ledgers before opening the worked key.
