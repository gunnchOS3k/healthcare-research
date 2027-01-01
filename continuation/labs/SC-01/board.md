# SC-01 • Board discussion · Synthetic exercise
## 1. Decision
Test reorder rules when two suppliers deliver late together. Balance the cost of extra stock against the risk of leaving requests unfilled.
## 2. Evidence
# SC-01 · Review supplier dependence before pricing a buffer

**Decision for an inventory planning exercise** At a $12,000 purchase limit and 98% pooled unit fill, shortlist split orders at 90 units for a low holding-cost strategy only if the modeled supplier delays are independent. With shared delays that policy delivers 97.58% fill and misses the requirement. Reorder points are based on stock plus outstanding orders.

| Delay pattern and objective | Policy | Fill | Mean shortage days | Mean holding |
| --- | --- | --- | --- | --- |
| Independent, lowest holding | Split at 90 | 98.94% | 1.34 | $120.57 |
| Independent, fewest days | Split at 110 | 99.23% | 0.72 | $160.99 |
| Shared, lowest holding | Split at 110 | 98.88% | 1.36 | $162.93 |
| Shared, fewest days | Single at 110 | 99.48% | 0.76 | $168.03 |

**Cost of the tradeoff** With shared shocks, the split policy saves $5.10 in average holding cost over 60 days at point 110. It loses 7.23 more units on average. At $420 per order the cap funds only 28 split lots, compared with 30 single lots at $400. Lower holding can reflect blocked orders. At $11,000 no tested policy meets 98%.

**What a real review would need** Check order and receipt timestamps, evidence of shared upstream supply, storage capacity, expiry, substitution rules and unmet requests that never appear in issue records. Define acceptable shortages with the responsible clinical and operations teams before considering a trial. Test on a held-out period and inspect the worst individual runs as well as the average. All figures here come from a hypothetical simulation.

[Decision table](../../../projects/SC-01/results/decisions.csv) · [Paired simulations](../../../projects/SC-01/results/paired.csv) · [Full methods](../../../projects/SC-01/G01.md)


## Evidence to put on the board
Read difference_days from lines 2 and 4 of comparison.csv. The values are -1.087500 and -3.382500. Change order lot size from 20 units to 40 units. Read as average shortage days, split minus single. This is a practice contrast.

## Cost, distribution and next measurement
How much backup stock fits under the cash ceiling? Check which unit loses supply if both vendors fail together.
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Supply chain and procurement • Executive. Intended deliverable — Inventory simulator and reorder policy chart. The current exercise is reference + stress test. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.