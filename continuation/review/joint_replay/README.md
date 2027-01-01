# G20 • When two correct totals leave a decision open

Private technical exercise • 1 January 2027 UTC • J1

**Keep the records that establish which outcomes happened together.** In three of six payroll comparisons the published local totals permit both a pass and a failure under the same teaching rule. For the receiver example, keeping error counts by intervention resolves an ambiguity left by pooled results. Both examples preserve the exported point values.

[Standalone exercise](practice.zip) · [Seven steps](practice.md) · [Answer key](answers.md) · [Frozen design](design.md) · [Outlet checks](routes.md) · [Earlier G20 assessment](../reading_g20/README.md)

## EX-01 • Which days exceed the cap under both plans?

Compare an extra bay with an extra reset worker on the same 100 seeded days for each setting. A day breaches when planned pay plus actual simulated overtime exceeds $3,600. For the worker option to merit further budget study, it must restore coverage on at least a quarter of the bay breach days and introduce at most five new breaches per 100 days. These are illustrative limits. The worker costs $3,400 before overtime and the bay $3,600. Kits are excluded.

| Demand | Reset minutes | Breaches, bay / worker | Both possible from totals | Both paired | Restored / bay breaches | New / 100 | Totals alone | Paired |
|---|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 10 | 35 / 15 | 0–15 | 15 | 20 / 35 | 0 | Open | Pass |
| 1 | 15 | 90 / 25 | 15–25 | 25 | 65 / 90 | 0 | Open | Pass |
| 1 | 20 | 100 / 51 | 51 | 51 | 49 / 100 | 0 | Pass | Pass |
| 1.25 | 10 | 79 / 57 | 36–57 | 57 | 22 / 79 | 0 | Open | Pass |
| 1.25 | 15 | 100 / 76 | 76 | 76 | 24 / 100 | 0 | Fail | Fail |
| 1.25 | 20 | 100 / 91 | 91 | 91 | 9 / 100 | 0 | Fail | Fail |

At factor 1 and ten minutes, nine shared breaches would imply six new worker-only breaches. Ten shared breaches imply five. The decision changes between those two tables even though each option retains its own wait, cost and breach summaries. In the actual matched replay every worker breach occurs on a bay breach day. Budget recovery alone cannot settle the staffing decision. For this setting the worker has the longer mean daily wait, 33.43 versus 26.38 minutes. The replay does not let anyone choose a plan with advance knowledge of that day's outcomes.

[18 screens](results/EX-01.csv) · [156 possible count tables](results/budget_tables.csv) · [2,400 daily rows](results/days.csv) · [24 original linked controls](results/payroll_controls.csv)

The extension used 100 days per setting, a different experiment from the earlier [40-day reserve comparison](../shift_budget/README.md). [Independent event code](evidence.py) uses a chronological event list and a queue of available bays. It reproduces each linked daily-mean wait and overtime summary to its printed precision and all scheduled pay and breach counts exactly. There are 96 plan-days exactly on the cap, all correctly included within budget. No additional visit streams were introduced. The split model and its uncertainty intervals are outside this audit.

## HI-03 • Can two individually possible limits hold at once?

Suppose every disagreement goes to review. Keep common errors separate. Among 144 clean windows, strict and reconcile flag 68 and 48 respectively. Neither misses a fault among 192 faulty windows. If y is the shared false count, **review workload is 116 − 2y**. From pooled counts y can be any integer from 0 to 48.

| Evidence or decision | Consequence |
|---|---|
| Pooled counts, at most 42 reviews and 48 shared false alarms | Some tables pass and others fail. At least 37 false alarms must be shared to meet the review limit. |
| Tighten the shared false cap to 36 | Each condition is separately attainable. Together they are impossible. At 36 the smallest feasible workload is 44. |
| Retain intervention-specific counts | Both rules flag all 48 valid conversions. Reconcile flags no other clean cases. Therefore y = 48. The keyed replay agrees, with 20 disagreements and no shared misses. |
| Raise capacity to 112, retain 48 shared false limit | Reconcile with expanded now also passes, with 96 disagreements and no shared errors. Strict with expanded needs 116 reviews. |

[36 screens](results/HI-03.csv) · [180 possible error tables](results/error_tables.csv) · [336 matched records](results/alerts.csv) · [32 original receiver controls](results/receiver_controls.csv)

The 336 records reuse 48 fictional device-minutes seven times. This test uses [the seven extension variants](../../extensions/tech/design.md), separate from the historical drift and gap interventions. Classes describe the known edits. No reviewed case is presumed corrected. Low disagreement can coincide with many shared errors. This is no estimate of operational accuracy or workload.

## What the checks establish

* With margins a and b in n records, the four cells x, a−x, b−x, n−a−b+x must be nonnegative. Every permitted integer x constructs a table. The bounds are sharp for the stated margins alone. Alternative pairings do not claim to obey the event generator. For separate transformation cells, sums of consecutive integer ranges contain every integer between their summed endpoints. Review counts may still skip values because shared errors subtract twice.
* [Calculation](joint.py) evaluates all constraints on the **same** table. Forced pass means all admissible intersections pass. Forced fail means none pass. Unresolved means both decisions are possible. Counts of possible tables are neither probabilities nor independent experiments. An incomplete keyed reconstruction stops before results are emitted.
* Unlike the [600 earlier controls](../reconstruction/README.md), the challenge needs no altered source rows. Removing pair identity from the disclosure leaves the original point summaries intact. Original setup and tables were known before the screens were designed. This automated, AI-assisted work gives no blinded learning result, independent human replication or novelty determination. Reserve an unseen case for any future approved study. Obtain appropriate oversight before any participation or logging.

## Rebuild offline

Use standard Python 3.10+ from this folder. [18 frozen files](inputs.sha256) include the [protocol](design.md), prior material and local source records. [Freeze record](frozen.txt) records the manifest digest before new computations.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B joint.py
python3 -B kit.py
```

The first two commands verify the source records and compare rebuilt files in a temporary directory. The final two regenerate only this supplement's result CSVs and practice archive. [Eleven tests](test_joint_replay.py) include small-set enumeration, direct daily exposure checks, exact boundaries, intervention-specific alarm checks, incomplete keys, class and denominator errors, order invariance, byte regeneration and archive contents. Monetary decisions precede display rounding. Daily continuous outputs retain nine decimal places. The practice archive intentionally contains the two local summary reports, source inputs and instructions. It excludes the joint answers and analysis code.
