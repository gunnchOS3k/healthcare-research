# EX-01 · Hospital simulation and resource reconciliation

A hospital board has $3,600 for scheduled shifts. Should its next staffed resource be an intake station, an observation bay or a worker who prepares bays for reuse? Find out how a separate flow calculation can recommend an impossible schedule even when payroll adds up.

Start with the [learning guide](learn.md). Try the [independent assignment](challenge.md) on a fresh day. After saving your attempts, check the [answers](answers.md), [decision memo](memo.md) and [A01 draft](A01.md).

## Reproduce the experiment

Use Python 3.9 or newer in this folder. No libraries, accounts or downloads are needed.

```sh
python3 -B -m unittest discover -v
python3 run.py --output my-results
python3 run.py --cap 3500 --output lower-budget
```

The first command checks hand calculations, reconciliation failures and exact output reproduction. The second recreates four CSVs. The third limits payroll to $3,500 while preserving the reference tables. Use a new output folder for each change. The [starter](starter.py) stops at the next exercise until you supply the missing methods.

## Input dictionary

- [arrivals.csv](arrivals.csv) has a row per simulated request. The combination of demand, day and visit identifies a row. Arrival is a minute since opening. Intake and observation are service durations in minutes. The surge rows append extra visits to the usual stream. Sort numerically by arrival before allocating a station.
- [assumptions.json](assumptions.json) holds starting counts and shift prices by role, scheduled payroll cap, kit price, planned close and reset durations. A bay price includes its staffed shift. Reset workers perform turnaround tasks only. The common budget concerns scheduled pay. Kits and elapsed overrun appear separately.
- [generate.py](generate.py) reproduces the first 40 usual and surge days of HA-01 with seed 271828, increasing by 2 per day. Surge adds the next seed at quarter intensity. The file is frozen for convenient reuse. Run the generator only in a copy if you want to replace it.

## Result dictionary

| File | Row and key | Reading the measures |
| --- | --- | --- |
| [Daily audit](results/daily.csv) | Demand × reset minutes × model × plan × day | Visits partition into done by minute 600 and remaining. Wait is the daily average per visit. Overrun ends when all bays are ready. Peak resets is maximum concurrency. Short day equals 1 if concurrent resets exceed the roster. Payroll, tracked costs and discrepancies use USD. |
| [Summary](results/summary.csv) | Same key without day | Mean of daily means, average number remaining, average overrun, average tracked cost, fixed payroll, eligibility and total days of conflict. |
| [Choices](results/decisions.csv) | Demand × reset minutes | Selected options, mean minutes saved under linked replay, paired standard error, days lower or higher with the linked choice. Ties within 0.0000001 minute are omitted from both counts. |
| [Example ledger](results/ledger.csv) | Day 1 at 15 minutes, both demand levels and models, bay and reset plans, one row per visit | Visit times, assigned desk, bay, reset worker and wait. Ready includes the final reset. Parallel denotes unlimited simultaneous resets. |

[Analysis](run.py) and [tests](test_twin.py) use the supplied local inputs. Daily totals price each shift once and each kit once. Every run audits event chronology, role conflicts, identifiers and arithmetic. The split model reports excess reset concurrency and deliberately allows it. A linked run must have no conflicts. Only the example ledger is retained at visit level.

## Scope

This AI-assisted teaching model has no current hospital connection. It does not estimate real staffing needs, paid overtime, a hospital budget or clinical outcomes. The [National Academies report](https://www.nationalacademies.org/read/26894/chapter/2) explains the role of dynamic information exchange in a digital twin. [Monks and colleagues](https://bura.brunel.ac.uk/handle/2438/17183) discuss reporting simulation experiments. Neither source supplies the synthetic assumptions.
