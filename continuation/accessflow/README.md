# Administrative workload pilots

Run `python3 -B run.py --output replay` and `python3 -B -m unittest discover -v` here. Python 3.9+ standard library, deterministic. [Protocol](protocol.md) and [digest record](freeze.txt) precede the first run. Both synthetic extensions retain the original [small exercises](../models/flow.py). Neither models clinical priorities, observed performance or patient outcomes. No human review or training achievement is recorded.

## HA-02

[Daily requests](HA-02/inputs/days.csv) give hourly priority and routine arrival counts as eight space-separated integers from hour zero. One desk fills one service start per hour. [Events](results/events.csv) identifies dispatch order within day, classes 0 priority and 1 routine, arrival and start hours, desk 0 base or 1 relief, and wait in hours. [Daily comparisons](results/days.csv) show total wait and reduction per request relative to the same day without relief. [Studio table](results/HA-02.csv) summarizes groups p and r with pooled mean, nearest-rank P95, maximum and counts waiting over two hours. Daily reductions weight days equally. Cost covers paid relief, used hours count relief starts. Saved per paid hour is zero by convention without relief. A one in the final columns marks the chosen shift for each tail criterion.

[Wait chart](results/tails.svg) • [Decision](HA-02/memo.md) • [Guide](HA-02/learn.md) • [Challenge](HA-02/challenge.md) • [Key](HA-02/answers.md)

This isolates shift timing for A02. It cannot price overtime or determine safe staffing. Check against the HA-01 simulator only after harmonizing the arrival clock, task distribution and resource definition.

## HA-05

[Input](HA-05/inputs/units.csv) contains class totals, within-class timely counts and unresolved outcomes per unit-week. [Scorecard](results/HA-05.csv) compares raw workload and three common mixtures. Known excludes unknowns. Late and Timely assign all unresolved records accordingly. Rates are percentages. Gap and extreme assignments are percentage points. Rank 1 leads. Order changed and AB reversal flags compare each setting with its own raw order. Missing-outcome extremes permit opposite assignments, independent of the chosen reporting view.

[Decision](HA-05/memo.md) • [Guide](HA-05/learn.md) • [Challenge](HA-05/challenge.md) • [Key](HA-05/answers.md)

G03 can use the exercise to question unadjusted comparisons. Unit output is separate from scheduling logs. No causal attribution or payroll linkage is supported. Both pilots require independent reconstruction and real-world calibration.
