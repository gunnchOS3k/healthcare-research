# 113–115 · Allocation, simultaneous requests and shared capacity

[Independent practice ZIP](Practice.zip) · [Seven stages per project](learn.md) · [Worked answers](answers.md) · [Exploratory plan](design.md)

Private AI-assisted exercises built on the separate fictional [preparedness pilots](../../preparedness/README.md). Only the choices and accounting within each exercise can be compared. No real populations, clinical priorities, actual reservations or operational recommendations.

## CP-05 · Allocation fairness report

[36 decisions](results/CP-05.csv) · [720 area records](results/areas.csv) · [Distribution map](results/distribution.svg)

At a ceiling of 95, ordinary opening fees and a possible extra four requests from any one area, holding four kits cuts the largest possible shortage **from 11 to 9**. This comes at the expense of five ordinary deliveries. East receives just one of its ten ordinary kits when the shock happens elsewhere.

| Objective | Held | Ordinary deliveries W, N, E, S | Spent | Largest gap | Highest unmet share |
|---|---:|---|---:|---:|---:|
| Count | 0 | 5, 8, 3, 3 | 95 | 11 | 78.57% |
| Count | 2 | 4, 7, 2, 3 | 93 | 10 | 80% |
| Count | 4 | 3, 6, 1, 4 | 94 | 9 | 90% |
| Fraction | 4 | 3, 5, 3, 2 | 94 | 10 | 75% |

![Map of East surge allocations with zero or four held](results/distribution.svg)

Select cap, East fee multiplier, reserve and objective. A reserve costs five units per kit and can only reach an area already receiving ordinary delivery. Each decision accounts for all four single-area increases and an ordinary state. The area ledger repeats each state's unused stock for convenience. Count this once per state. Highest fraction and highest gap can come from different states. The frequency of increases and local views on loss remain unknown.

## OR-04 · Simultaneous requests and response distributions

[18 station comparisons](results/OR-04.csv) · [672 order summaries](results/orders.csv) · [6,048 response records](results/responses.csv) · [Coverage map](results/coverage.svg)

With North+South and ordinary drives, releasing every 20 minutes instead of immediately moves the highest zone mean over allowable orderings from **31⅔ to 52⅓ minutes**. Total holding time rises from zero to 80 minutes across nine calls. The largest total queue falls from 147 to 136 minutes. Measuring only the queue hides the time before calls are released.

![Base-to-zone travel matrix and worst zone means across release windows](results/coverage.svg)

Select ordered base pair, drive multiplier and release interval in minutes. Zero means exact release. The sequence in the witness column is the first ordering producing the highest zone mean. Its three area means share that ordering. Other extremes may involve different orders. The pooled p90 uses rank nine for nine calls, so each ordering's p90 equals its maximum. The sets of four, twelve or 96 sequences are exhaustive for the respective release rules. They are neither independent samples nor measured probabilities. This schematic omits actual response requirements and geographic, staffing and priority constraints.

## OR-05 · Shared capacity simulator and network dashboard

[72 matched decisions](results/OR-05.csv) · [720 request histories](results/slots.csv) · [Dashboard](results/network.svg) · [Offline simulation](run.py)

For B open at zero, two hours of travel and six hours of reporting lag, checking before committing reduces total wait by **one hour**. Origin A waits five hours more while origin B waits six hours less. Both are compared against the same all-local baseline.

| Rule | A wait | B wait | Total hours | Saved hours | Transfers | Non-improving transfers |
|---|---:|---:|---:|---:|---:|---:|
| Local | 35 | 1 | 36 | 0 | 0 | 0 |
| Report | 14 | 16 | 30 | 6 | 2 | 1 |
| Check | 19 | 10 | 29 | 7 | 1 | 0 |

![Network dashboard showing total and origin-specific waits for four trip durations](results/network.svg)

Select B opening hour, one-way travel, report lag and rule. All times are hours. Origin shifts equal policy minus local. Savings use the opposite sign for the network. Each row in the history records the local start available at that decision. Report, prediction and actual remote columns show alternatives for A only. Blank departures indicate no move. A non-improving transfer reaches service no earlier than that decision's local alternative. Checks take zero time. An immediate check prevents those transfers while leaving future requests unseen. With four-hour travel it still produces six extra waiting hours against all-local here.

The timing exercise isolates delayed knowledge of prior reservations. G10 still needs common disruption, resource and recovery measures. G18 would require distinct measures of report meaning, missing capacity definitions and observed communication costs. These exercises cannot show that a service is suitable, available in practice or equitable.

## Restart and verification

From this folder with standard Python 3.9 or later, retain the adjacent original pilots. Use a new directory for each export.

```
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py fresh-output
```

The replay first matches [474 earlier rows](results/controls.csv) at their stored precision. The [independent checks](test_distribution_network.py) enumerate the five allocation states directly, rebuild token assignments minute by minute, derive bookings from confirmed history, test deadline ties and compare every generated file and practice ZIP byte for byte. [Check log](checks.txt) · [Frozen inputs](inputs.sha256) · [Output hashes](proof.sha256). Only the reconstruction prompts and original input tables enter the ZIP. Human reconstruction and validation are outstanding.
