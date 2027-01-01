# HW-02 · Can moving one block protect the busiest queue?

Private decision exercise for a fictional operation. Holding paid minutes and protected breaks fixed, moving the four-hour RN relief block one hour earlier reduced the largest department-role deferral burden in both seven-day periods. The total across all four queues moved in opposite directions across periods. West benefited and East absorbed additional delay in the later period. Neither schedule had enough West RN working minutes to finish the late-wave workload there.

## Which choice survives the comparison?

All choices fund 30,240 minutes, including 840 paid break minutes, across two departments for seven days at a combined $14,560. Both PCT relief blocks in the first two choices start at hours 6 and 9. The core RN position breaks in the first half of hour 8 and the core PCT position in the first half of hour 7. The only timing difference between those choices is the RN start.

| Decision rule | RN start | PCT starts | RN and PCT break hours | First period pooled deferrals per arrival | First period largest group ratio |
|---|---:|---|---|---:|---:|
| Minimize pooled ratio | 6 | 6 and 9 | 8 and 7 | 0.754662 | 2.098468 |
| Minimize largest group ratio | 5 | 6 and 9 | 8 and 7 | 0.762238 | 1.853392 |
| Original middle blocks, best covered breaks under group rule | 5 | 3 and 7 | 8 and 5 | 0.914336 | 1.853392 |

Each selection score takes its maximum over usual and late arrivals with cycling durations. For the largest group ratio it also takes the maximum across department and role. A deferred task-hour counts an unfinished task at one open-hour boundary. A task can contribute several times. No within-hour waiting or closed time is measured.

The [choice file](results/choices.csv) fixes these results from days 1–7. Days 8–14 start empty and reuse the same templates. Under the late wave, two extra tasks enter each role and department during each of hours 11 and 12 daily. Durations cycle through 10, 15 and 20 minutes.

| Period and rule | New tasks | Deferred task-hours | Highest ratio, West RN | Tasks unfinished at end | Work unfinished, minutes |
|---|---:|---:|---:|---:|---:|
| First, pooled | 1,716 | 1,295 | 2.098468 | 32 | 455 |
| First, group | 1,716 | 1,308 | 1.853392 | 34 | 485 |
| Second, pooled | 1,756 | 2,255 | 3.914530 | 43 | 635 |
| Second, group | 1,756 | 2,207 | 3.662393 | 44 | 655 |
| Second, middle | 1,756 | 2,422 | 3.662393 | 54 | 810 |

**Decision boundary.** Moving the start from 6 to 5 in the late wave added 13 deferred task-hours in the first period. In the second it removed 48, at the price of 20 more minutes of unfinished work. If the fictional exercise gave priority to minimizing the largest ratio, the earlier start is the selected choice. A requirement to finish every task would disqualify both. With fixed 15-minute durations the same change saved 41 deferred task-hours and left 15 additional minutes of work in the second late wave. With usual arrivals and cycling durations it saved 38 and left 20 additional minutes during that period. No probability is attached to any case.

## Follow the loss to another queue

Filter the [group ledger](results/groups.csv) to second, late and cycle. Moving the start earlier changes West RN deferrals from 1,832 to 1,714 across 468 arrivals. East RN rises from 277 to 347 across 368 arrivals. Both PCT streams are unchanged. The combined reduction is 118 − 70 = 48. West closes with 33 RN tasks under either plan. East closes with seven RN tasks under the earlier plan and six under the later one. A better maximum does not guarantee each group benefits.

The [original roster screen](results/screen.csv) explains why the earlier recommendation cannot simply be repeated. All six plans cost $1,040 per department-day. The two role-focused plans buy different minutes by role. Early and late leave no RN coverage for a core break in hours 5–8. Split leaves no PCT coverage in that interval. Middle supports 12 ordered break pairs. The expansion of possible starts gives 405 block combinations and 12 ordered break pairs per combination. Only 1,440 of those 4,860 templates maintain same-role coverage at both distinct breaks.

## Rebuild the boundary by hand

1. Take a new empty day. Give the RN relief position a block beginning at hour 5. Put all seven new 15-minute tasks at the start of hour 8 and none in other hours. The core position breaks for the first half of hour 8. How many jobs finish that hour? How many deferrals and unfinished jobs remain by close?
2. Now move the relief block to hour 9 and keep the break fixed. Decide whether to calculate a competing score.
3. Return to the second-period West RN late wave with cycling durations. The ledger shows 6,995 work minutes required. Compute a lower bound on unfinished minutes from paid minutes and breaks alone. Reconcile the observed 490 minutes. Could 1,125 idle East RN minutes under the group choice clear this gap under the stated rules?
4. Defend the earlier start in one minute. Explain separately what would make the committee prefer the later start or decline both.

<details>
<summary>Answer key</summary>

The first half hour supplies 30 position-minutes and the second supplies 60. Six jobs finish. One crosses into hour 9 and then finishes, giving one deferred task-hour and zero jobs left by close. A relief start at hour 9 cannot cover the hour 8 break. Exclude that timing before scoring.

West has 7 × 960 paid RN minutes and 7 × 30 minutes of protected breaks. At most 6,510 working minutes are available. Even perfect use leaves 6,995 − 6,510 = 485 minutes outstanding. The five idle minutes on day 8 raise the actual remainder to 490. East cannot transfer positions or bank earlier idle minutes under this design. The earlier start helps the highest-burden queue. A committee focused on the last-day balance could prefer the later start. A zero-backlog condition conflicts with the available West capacity across every admissible template.

</details>

## Reproduce and challenge

Read the [frozen rules](design.md), [freeze time](frozen.txt), [original HW-02](../../../projects/HW-02/README.md) and [earlier pooled-minute extension](../../extensions/ops/README.md). This extension serves separate tasks in five-minute steps, allows interrupted tasks to resume within role and carries unfinished work between days inside each period. No overtime is funded. These changes make direct effect claims against earlier models inappropriate.

* [All feasible choices](results/selection.csv) retain exact selection ratios. The five template numbers give RN start, both PCT starts, RN break and PCT break.
* [Totals](results/totals.csv), [daily paths](results/daily.csv) and [paired differences](results/differences.csv) retain both periods, demand conditions and duration modes. Differences subtract the aggregate rule within identical conditions. Closing is the final unfinished count. Summing daily closing balances would repeatedly count carried tasks.
* [Seven checks](checks.txt) reconstruct the 672 original daily rows and the 24 prior no-overtime settings under their separate definitions. A second task-index implementation checks every candidate score and all selected daily paths. It shares the same synthetic inputs and developer. No independent human validation is implied.

From this folder use Python 3.9 or newer with the standard library. Choose a new output directory.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

The split was designed after earlier simulations were visible. These two synthetic weeks, repeated cycle, identical department templates, simple handoffs and activity proxy cannot establish actual working conditions or safe staffing. Calendar order and the final cutoff influence the result. Human review of the objective, timing, task assumptions and authorized observations remains outstanding.
