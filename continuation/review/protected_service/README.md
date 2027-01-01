# A03 | What extra service fits around teaching and research?

Private exercise, 1 January 2027 UTC. The two fictional calendars share a single assumed workforce here. The joint experiment keeps 1,206 required service hours intact. “Visits” in the tables are **additional bookable slots**. The planning unit is a quarter of 13 weeks. A research block schedules four hours. No patients, demand, outcomes, funded projects, real workforce capacity or preferences were measured.

**First try the [seven stages](learn.md) with the [two input files](results/practice.zip)**. The [design](design.md) records the comparison rules before the joint calculation. The [key](answers.md) includes a hand proof of the central result.

## A matched comparison

Fix a weekly visit budget of 1,400 fictional dollars, at least one slot per district each week, 12 relief hours each week and no hour loss. The model maximizes visits, then schedules as much research as it can without reducing visits.

| Weekly teaching hours | Minimum quarter blocks | Slots | Blocks scheduled | Total closing backlog in block-weeks |
|---:|---:|---:|---:|---:|
| 0 | 0 | 143 | 61 | 39 |
| 0 | 64 | 140 | 64 | 20 |
| 8 | 0 | 137 | 39 | 175 |
| 8 | 32 | 137 | 39 | 175 |
| 8 | 64 | 65 | 64 | 20 |

With teaching protected, increasing the research minimum from 32 to 64 exchanges **72 slots for 25 additional scheduled blocks**. A minimum can be exceeded. Under this tie rule the same 39 blocks already fit with no research requirement. The district expenditure falls from 16,250 to 8,500. Relief costs an additional 7,020 in either case.

Relative to the top row, protecting both functions displaces 78 slots. Adding teaching first attributes 6 slots to teaching and then 72 to research. Reversing the order attributes 3 to research and then 75 to teaching. The interaction amounts to 69 slots. Neither order supplies a unique causal attribution.

The weekly restriction matters. With the same full protection and eight hours lost in weeks 4, 8 and 12, the district minimum fails first in week 4. Raising weekly relief to 20 hours makes 126 slots feasible in that disruption and 140 without disruption, at a quarterly relief cost of 11,700 each. Every schedule uses advance knowledge of its scenario. These are upper limits under perfect information.

## Read the tables

The five setting fields are `budget,teach_h,floor,relief_h,loss_h`. The loss applies only to the three specified weeks. The main decision tables add `target`, a minimum quarterly count. Slot-loss fields compare matched rows with teaching applied first. The two fields ending in `_loss` in the full grid reverse the order. Blank outcomes mean infeasibility. A quarter-level block failure has no single failure week.

| Table | Rows | What to check |
|---|---:|---|
| [Service comparison](results/service.csv) | 108 | Change one control at a time at budget 1,400. |
| [All decisions](results/grid.csv) | 1,152 | 288 feasible. First failures comprise 348 district time, 288 district budget, 144 teaching, 72 coverage and 12 research minimum cases. The grid frequencies have no probabilistic meaning. |
| [Weekly ledger](results/weeks.csv) | 3,744 | Add week to each successful decision key. Paid hours include relief and loss. Reconcile coverage, teaching, research, district time and slack. |
| [Exact counts](results/frontier.csv) | 24,960 | Use the five setting fields plus exact `blocks`. Of 6,440 feasible rows, 863 are undominated within their setting. |
| [Historical checks](results/controls.csv) | 2 | Replayed HF-05 and RA-03 scenarios and teaching copies. |

All 863 undominated count pairs maximize slots plus a nonnegative weight times blocks for at least one weight, counting ties. **616 have only a single supporting weight**, which leaves a tie with another plan. For the main teaching setting a weight of 4 ties every count from 53 to 64. A hard minimum can select a particular count that this linear score alone cannot uniquely select. The sweep found no undominated point wholly excluded by all linear weights. `price_min` and `price_max` are inclusive thresholds in slots per block. A zero weight can leave even a dominated count tied. No exchange rate here expresses community or faculty values.

## Reproduce and challenge

Use Python 3.10+ with its standard library, from this directory in the private tree. Use an unused directory name for each repeat. The program refuses to overwrite a prior run. The blind archive supports independent reconstruction with the guide. The automated history and integrity checks require the surrounding retained inputs.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
```

[History](history.py) checks the frozen material and compares 378 district allocations, 66 frontier rows, 48 pilot settings, 192 two-week settings, 12 original office settings and 156 weeks. It replays 108 later relief schedules for 1,404 weeks using preserved relief vectors. This last check verifies those vectors’ consequences only. [Solver](service.py) holds cumulative blocks fixed and optimizes slots. The [independent check](independent.py) fixes cumulative slots and optimizes blocks, verifies exact weight limits, checks failures and balances every published plan. [Tests](test_service.py) include unpruned two-week enumeration of secondary choices, analytical upper bounds, archive contents and byte-for-byte regeneration. The scripts share frozen inputs and were developed in one workflow. Independent human replication remains open. See [verification log](verification.txt).

Resolve the [measurement challenges](challenge.md) and [venue and AI restrictions](routes.md) before considering further use. In particular a real roster may permit teaching during service, require specific credentials, interrupt research time or divert it to administration. The hypothetical district minima cannot establish fairness. Grant selection, funding milestones and start deadlines remain separate under G13. Neither journal route is cleared. This folder contains private research and teaching material only.
