# SC-01 / G01 · When both suppliers stay late

Private simulated inventory exercise, 1 January 2027. All quantities and prices are fictional. The [prior sensitivity](../../extensions/ops/README.md) gave both options the same spending ceiling, yet 40-unit split orders at equal prices committed $425 more on average under independent delays. Here the two options place exactly the same orders on the same dates for **$11,479 each on average**. Both cost $10 per unit. Costs for carrying stock remain separate.

## How the comparison changes

Use 100 starting units, daily demand of 12–28 units over 60 days and a $12,000 purchase cap. Issue a 40-unit order when starting stock plus previous commitments minus cumulative requests falls to 70 or less through day 58. This planning balance counts every request. Unmet demand is still lost. This replaces the earlier trigger based on actual inventory plus open orders. It prevents today's shortage from changing one arm's future order calendar. It can also leave inventory unused. Earlier and current effect sizes cannot isolate the effect of spending alone.

Order all 40 units from A or 20 each from A and B. Normal and delayed arrivals take two and six days. On a fresh draw each supplier has a 25% chance of delay. B copies A with probability c and otherwise draws independently. With probability h a later order instead retains the preceding pair of outcomes. Persistence is measured in order steps. Even with c = 0, the pair shares a refresh decision. Simultaneous delay at a given order has probability 0.0625 + 0.1875c.

| Copy c | Retain h | Split minus A shortage days [limits] | Difference in lost units | Split pooled fill |
|---:|---:|---:|---:|---:|
| 0 | 0 | −0.948 [−1.065, −0.830] | −16.22 | 98.38% |
| 0 | 0.5 | −0.948 [−1.093, −0.804] | −20.28 | 97.98% |
| 0 | 0.9 | −0.477 [−0.667, −0.287] | −16.10 | 98.58% |
| 0.5 | 0 | −0.402 [−0.500, −0.303] | −6.93 | 97.61% |
| 0.5 | 0.5 | −0.383 [−0.498, −0.267] | −7.77 | 96.94% |
| 0.5 | 0.9 | −0.135 [−0.278, +0.008] | −6.85 | 97.81% |
| 1 | All three | 0 [0, 0] | 0 | Same as A |

At c = 0 the [paired change](results/change.csv) from no retention to 90% retention is +0.471 shortage days [0.259, 0.683]. The corresponding change in units lost is +0.113 [−2.359, 2.584]. With both parameters zero, the split option's pooled 98.38% fill coexists with **400 of 1,200 runs below 98%**. Its mean holding expense is $104.29 versus $130.01 for A. Repricing unchanged split orders at the original $11 for B would exceed the purchase cap in 724 of 1,200 calendars. This price comparison tests affordability only.

## Why the metrics can disagree

A [post-run mathematical check](prefix_check.py) independently reconstructs all 10,800 paired paths. Total lost units through each day equal the largest positive cumulative deficit so far, with zero as a floor. Deficit is cumulative requests minus opening stock and cumulative receipts. At each day the split deficit is the average of the all-A and all-B deficits under fixed orders. A maximum of averages cannot exceed the corresponding average of maxima. Split losses are therefore bounded by the average of both single-source losses. This leaves room to do worse than the better source. Counting days on which the maximum rises has no such guarantee. [Replication 17](prefix.csv) at c = h = 0 loses 18 units over four split shortage days, versus 38 and 47 over three days each. The bound relies on unchanged order dates, no backlog and exact half lots.

## Verification

[Design](design.md) and [prior inputs](freeze.sha256) were frozen locally before execution. [The simulator](joint.py) reproduced 400 original paths and [18 earlier comparisons](results/controls.csv). [Nine checks](checks.txt) include byte reproduction and independent ledger arithmetic. [Summary](results/summary.csv), [paired runs](results/pairs.csv), [first-run ledgers](results/first.csv), [delay diagnostics](results/delays.csv), [lesson](learn.md) and [answers](answers.md) retain the supporting work. Each setting uses the same 1,200 replication IDs. Limits use 3.26077 paired standard errors over 45 planned contrasts and reflect simulation variation only.

From here on Python 3.14.7, standard library only, use the following. Last two commands export to new paths.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B joint.py fresh
python3 -B prefix_check.py fresh-prefix.csv
```

The second calculation checks the archived pair table. These simulated order shocks omit lead-time histories, capacity, fees, calendar outages, spoilage and uncertainty about local prices. Human review, permission, local calibration and a choice of service objective remain open. No procurement recommendation follows.
