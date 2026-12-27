# Which queue deserves the next resource?

**Decision memo for the fictional same-day unit director**

HA-01 · Synthetic exercise · No request for real staffing or capital approval

**Advance the extra observation bay to a cost and feasibility review in the base scenario.** If the service handles mainly short observation visits, review an extra intake station first. Verify the mix before discussing a budget.

## Why the front desk is misleading

Opening a third desk brings the average wait there down from 13.13 to 1.88 minutes. The burst of faster transfers raises the bay wait from 21.89 to 30.22 minutes. Only 2.93 minutes of the front-end gain reach the visitor across both queues.

| Usual demand | Intake wait | Bay wait | Total wait | Visits still present at close | Time past close to finish turnover |
|---|---:|---:|---:|---:|---:|
| Current | 13.13 | 21.89 | 35.02 | 2.04 | 29.05 |
| Extra intake station | 1.88 | 30.22 | 32.10 | 1.89 | 27.37 |
| Extra staffed bay | 13.13 | 7.16 | 20.29 | 0.57 | 8.37 |
| Both | 1.88 | 13.92 | 15.80 | 0.47 | 6.94 |

Times in minutes, averaged across 500 synthetic days. Queue waits are per visit within a day. “Both” exceeds the one-addition constraint. [Evidence table](results/summary.csv)

## What could change the decision?

- **A quiet day.** The extra bay beat extra intake on 458 of 500 usual-demand days. On day 1 the extra intake station won by 0.13 minute per visit. A single observation can lead to a different decision. [Daily comparisons](results/daily.csv)
- **A different service mix.** For a fictional population requiring 15–45 minutes in a bay, the intake option wins 2.87 to 13.14 minutes. This sensitivity test describes a different workload. It gives no basis for shortening anyone's care. [Case mix](results/case_mix.csv)
- **A demand surge.** With 25% higher arrival rates and the original stay distribution, the extra bay still leaves 45.95 minutes in queues and an average of 3.76 visitors present at close. Neither single addition restores baseline performance. [Scenario means](results/summary.csv)
- **A binding budget.** The two resources may cost very different amounts. Against current capacity, the extra bay saves 647.57 person-minutes of waiting per usual day and extra intake saves 121.89. If the only objective were minutes saved per dollar, the bay would win below roughly **5.31 times** the daily incremental cost of intake. This crossover assumes positive, comparable costs and consistent staffing. No wage, revenue or cash savings were estimated.

## What the director should request next in this exercise

1. Ask operations to test a mix of short and long visits, including days when a bay closes or a scheduled break reduces capacity.
2. Ask finance to price each option on the same daily basis, including equipment, space, relief coverage and turnover. Report waiting time and cost separately.
3. Ask the review team to challenge the assumed unlimited waiting area, the absence of priority rules and the lack of information about unequal delays. Defer any real-world use pending authorization, appropriate evaluation and local validation.

## The near-tie to take to the board

At 80% of the original observation durations with usual arrivals, the average difference was under a quarter of a minute in two runs and favored different options. The extra bay had fewer waits over an hour in both. Decide in advance whether to prioritize average minutes or long waits. Request local evidence before using either model result. [Comparison](results/frontier.csv) and [repeat](results/recheck.csv).
