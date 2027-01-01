# E04 | Does a backup hour arrive when it matters?

Private reading room • v1 • 1 January 2027 UTC • [decision question](../dossiers/E04.md) · [source review](sources.md) · [publisher and human holds](routes.md) · [frozen design](design.md)

**A positive return against no backup can disappear once a lower-cost alternative enters the comparison.** For these fictional offers, satellite with priority dispatch beats primary only in 180 of 720 assignments. It never beats priority relay at the assumed values. The assignment counts describe a constructed set without empirical probability weights. No site suitability, actual tariff, clinical value or deployment has been established.

## Hold even the overlap counts fixed

Each assignment gives a lost backup hour for each episode in order — flat 1, 3, 6 hours followed by surge 1, 3, 6 hours. Each digit appears once. Only swap hours 1 and 3 across the two six-hour episodes below. The other losses fall after restoration. Both schedules have 20 hours of primary downtime and six hours of standby loss across 36 monitored hours, including exactly two simultaneous failures, both before the final outage hour. Of 187 messages during primary downtime, 69 meet the deadline even without backup, including 26 priority items.

| Lost hours | Priority dispatch | Additional priority | Additional ordinary | Cost in USD | Cost per extra priority | Net vs primary in USD |
|---|---|---:|---:|---:|---:|---:|
| 651243 | Satellite | 37 | 38 | 490 | 13.24 | −43 |
| 653241 | Satellite | 43 | 38 | 490 | 11.40 | +11 |
| 651243 | Relay | 37 | 7 | 100 | 2.70 | +254 |
| 653241 | Relay | 40 | 6 | 100 | 2.50 | +278 |

Why the sign flips is visible in [episode detail](results/days.csv). The flat six-hour case gives up four priority messages either way. The surge episode has seven priority messages among 19 new items in hour 3 but only one among two in hour 1. Losing the quieter hour instead recovers six priority items with unchanged ordinary gains. The USD 54 difference equals six times the illustrative USD 9. The two examples attain the endpoints for all 64 schedules with these counts. This single-swap illustration was chosen after enumeration.

Compare the bundles directly. In 651243 satellite costs USD 390 more and delivers 31 more ordinary items. At USD 3 each that leaves USD 297 uncovered with zero added priority gain. In 653241 the extra expense after ordinary credit is USD 294 for three additional priority items, so parity is USD 98 per item. Over the whole priority comparison, 120 schedules give zero added priority items. In the other 600, parity spans USD 94–106. Only the third surge hour of the six-hour case can exceed relay priority capacity before restoration. Exactly 5! orders lose that hour in that case.

## Duration and dispatch matter separately

[Duration ranges](results/duration.csv) vary one lost hour across six possibilities. A one-hour outage never gives additional on-time deliveries because primary restoration is immediate at the end of the first hour. The ratio is undefined. For surge with priority dispatch the satellite cost per additional priority item versus primary spans USD 25–75 at three hours and USD 7.94–13.50 at six. The corresponding relay ranges are USD 5–15 and USD 2.14–3.00. Prefixes change demand, so these are case comparisons rather than a causal duration effect.

| Offer and rule | Additional priority range | Net range in USD | Uniform mean net in USD | Positive assignments |
|---|---:|---:|---:|---:|
| Satellite FIFO | 9–22 | −376 to −196 | −272 | 0/720 |
| Satellite priority | 31–47 | −115 to +59 | −22.50 | 180/720 |
| Relay FIFO | 6–12 | −28 to +44 | +10 | 456/720 |
| Relay priority | 31–44 | +194 to +314 | +255 | 720/720 |

The uniform means equal those obtained from independent uniform loss hours by linearity of expectation. Matching those means leaves the paired decision unresolved. [Changing dispatch alone](results/dispatch.csv) increases relay priority gains by 21–36 while sacrificing 1–6 timely ordinary messages. The rule changes both freshness and within-batch priority. This comparison cannot isolate their effects. Service fairness, restoration delays, startup, common equipment, missed acknowledgments, human rework and ordering constraints remain outside the calculation.

## Rebuild or challenge

Run from this directory with standard Python 3. The tests use an item-level comparator and a separate subset calculation for conditional bounds. They rebuild in a temporary directory and check the seven CSVs byte for byte.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B audit.py
shasum -a 256 -c checks.sha256
~~~

* [Control check](results/controls.csv) reconciles all 324 earlier scenarios, 96 backup cases and 320 hourly records. The [initial study](../../continuity/HC-04/challenge.md) sends only fresh items and the [second study](../backup_operations/costs.md) introduces a backlog, two contracts and priority. These are different policies.
* [Campaign](results/campaign.csv) has one row per loss order, link and dispatch. [Bounds](results/bounds.csv) reports both full and conditional support, with net witnesses. [Thresholds](results/thresholds.csv) compares satellite minus relay. All calculations use unrounded integers before ratios, displayed to six decimals in CSVs. Blank ratios have zero denominator. [Tests](test_outages.py) · [run record](tests.txt).
* To reproduce independently, start from [hourly arrivals](../../continuity/HC-04/inputs/demand.csv) and the [rules](design.md). First reconstruct 651243, suppress all final-hour gains, change only the two loss hours, then evaluate all permutations. Explain why total downtime and even shared downtime do not determine the gains.

## Decision boundary

This extends the [timing question](../primary/contrasts.md) using fixed episode fees and message deadlines. It does not estimate monthly vendor prices or completed appointments. [The regulator's duration classes and published rural experience](sources.md) cannot provide paired local timing. Require a feasible and independently priced terrestrial option, synchronized site-level service, power, demand and receipt logs with missing intervals and coverage recorded, startup and restoration tests, reviewed deadlines and valuations, and a held-out time period with a prespecified design. Shared losses for the two options are a comparison device, not an estimate of real link dependence.

Keep the [record reconciliation](../reading_e03/README.md), [workflow delay](../event_order/README.md) and [ownership](../dossiers/G08.md) questions separate. Delivery before a deadline proves neither correct contents, accepted work nor named responsibility. Neither the separate evidence streams nor this simulation establish a new publication claim. Human review and independent replication remain open.
