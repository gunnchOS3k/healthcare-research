# HW-02 · Where should an extra shift overlap?

Two fictional departments have the same scheduled payroll allowance. West's busiest nursing work arrives near midday. East's technician workload peaks later. Compare six choices while keeping a separate queue for each role. A schedule can clear work by closing time and still leave a long wait earlier in the day.

Start with [the learning guide](learn.md), [arrival counts](arrivals.csv) and [roster definitions](rosters.csv). Save your prediction before opening [the memo](memo.md) and [G03 manuscript](G03.md). Then try [a blank rebuild](challenge.md) before reading [the answer key](answers.md).

## Input dictionary

| File | Fields and interpretation |
| --- | --- |
| arrivals.csv | Department is West or East. Day runs from 1 to 14 in each department. Hour is an index from 1 to 12 within a day. RN and PCT are new role-specific task counts. Each task enters exactly one queue. |
| rosters.csv | Roster names a plan. The two block columns list start hours for additional registered nurse (RN) and patient care technician (PCT) coverage. Each listed number starts one four-hour block. Repeated starts add simultaneous staff. A blank means no extra blocks. |

Each role has one core worker per open hour. This is aggregate coverage, with no assigned individuals. Each staffed hour has four task slots. In the fictional exercise an RN hour costs $40 and a technician hour $20. Every roster costs $1,040 before overtime. After close one worker per nonempty role clears its own backlog at four tasks per hour. Each started overtime hour costs 1.5 times the base rate. No one changes roles. The late wave adds two new tasks to each role during each of hours 11 and 12.

## Reproduction

Open a terminal in this folder. Use Python 3.9 or later with its standard library. [The generator](generate.py) creates the original fictional arrivals using fixed hourly profiles and seed 27182. It overwrites arrivals.csv if run. The saved data are sufficient for analysis. [The model](run.py) accepts an alternate directory containing both input files.

```sh
python3 -B -m unittest discover -v
python3 run.py --output scratch
python3 run.py --input-dir . --output scratch/repeat
```

Without options run.py writes the four reference tables under results. [Tests](test_staffing.py) check the input generator, planned payroll, queue balance, overtime and every saved result.

| File | Contents |
| --- | --- |
| [Day-one trace](results/day_one.csv) | Hourly new tasks, workers, capacity slots, entering backlog, completed, waiting and uncovered new work for each role |
| [Daily ledger](results/daily.csv) | Arrivals, tasks completed during regular hours, backlog at close, deferred task-hours, uncovered workload hours and cost by role and day |
| [Coverage profile](results/coverage.csv) | Average hourly arrivals, uncovered hours and remaining tasks by role across 14 matched days. Use these values for a heatmap. |
| [Roster comparison](results/summary.csv) | Daily averages by role and both combined. Wait and completion percentages use totals over all tasks. Total cost adds scheduled and overtime dollars. |

Uncovered hours count new work beyond that hour's slots, converted to hours of labor. Waiting hours include backlog carried across later hours. They answer different questions. This simulation omits clinical duties, acuity, within-hour sequencing, breaks, individual schedules and real wages. It provides no staffing standard or clinical recommendation.
