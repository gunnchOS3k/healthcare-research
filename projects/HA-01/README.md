# HA-01 · Patient flow and throughput optimization

**Which queue deserves the next resource?** In a fictional hospital's same-day unit, visitors wait first for intake, then for an observation bay. The director can study one extra staffed station or one extra staffed bay. A shorter line at the front desk can hide a longer line down the hall.

| Start here | What you can do |
|---|---|
| [Executive memo](memo.md) | Make a one-resource choice and identify a reason to reverse it. |
| [Learning lab](learn.md) | Reconstruct a day with a pencil or a spreadsheet, then design a test. |
| [Working manuscript A02](A02.md) | Inspect the method, effect estimates, sources and remaining research gaps. |
| [Reference implementation](run.py) · [Tests](test_flow.py) | Reproduce the eight evidence files below with Python. |

New to simulations? Start with the [rebuild guide](learn.md), [blank challenge](challenge.md) and [answer key](answers.md). Work on a copy of [the starter](starter.py) with [the arrival file](results/visits.csv) next to it.

All inputs are invented. This AI-assisted reference exercise contains no patient, employee or hospital records. The work is unvalidated and the proposed byline still requires review. Keep any personal analysis and evidence of independent work separate.

## First comparison

Mean queue minutes per visit, giving each of 500 simulated days equal weight. Every policy sees the same requests within a day.

| Policy | Stations | Bays | Usual demand | 25% higher arrival rates |
|---|---:|---:|---:|---:|
| Current | 2 | 6 | 35.02 | 73.29 |
| Extra intake | 3 | 6 | 32.10 | 69.72 |
| Extra bay | 2 | 7 | **20.29** | **45.95** |
| Both additions | 3 | 7 | 15.80 | 39.94 |

Among single additions, the extra bay shortens waits more on average. The opposite happens when a different mix of visits requires less bay time. [See the four comparisons](results/case_mix.csv).

## Reproduce it locally

From this directory, using Python 3.9 or newer with its standard library, run the tests **before** regenerating the outputs. They rerun the model into a temporary folder and check the saved CSVs. No installation, network connection or input file is needed.

```sh
python3 -m unittest -v
python3 run.py
```

The second command rewrites the eight reference files deterministically. To test a new random stream without changing them, use a new output directory.

```sh
python3 run.py --days 1000 --seed 90000 --output private/repeat
```

Compare the sign and magnitude of the paired differences. Exact matches are expected only with the original inputs. Record the command, Python version, code revision and any edited assumptions alongside personal analysis.

## Reading the evidence

| File | Unit and interpretation |
|---|---|
| [day_one.csv](results/day_one.csv) | One synthetic visit per demand level and policy on day 1. Times are minutes from opening. Follow `arrival` → `intake_start` → `intake_end` → `bay_start` → `departure` → `bay_ready`. The final timestamp includes turnover. `visit` links the same generated request across policies. |
| [daily.csv](results/daily.csv) | One day under one policy and demand level. `visits` counts arrivals. `intake_min` and `bay_min` are mean waits per visit. Their sum is `total_min`. `person_min` sums waiting over all visits. `departed_by_close` counts departures through minute 600. `remaining` counts everyone still there. `overrun_min` measures time beyond minute 600 until the last bay is ready. |
| [summary.csv](results/summary.csv) | Mean of each daily field across `days`, with starting `seed`. For a visit-weighted estimate divide the sum of `person_min` by the sum of `visits` across days within one scenario. |
| [paired.csv](results/paired.csv) | Mean difference in daily `total_min`, policy minus comparator. Negative favors the policy. `mcse_min` measures Monte Carlo error. `lower_min` and `upper_min` give an approximate 95% interval for that mean difference. Better, tied and worse day counts use a tolerance of 0.000001 minute. |
| [case_mix.csv](results/case_mix.csv) | Total wait by policy and the bay-minus-intake comparison when observation duration is multiplied by `stay_scale`. This file includes the alternate mix. The other files cover the base mix. |
| [visits.csv](results/visits.csv) | Usual demand on day 1. Visit number, arrival from opening, intake duration and observation duration in minutes, before resource assignment. |
| [frontier.csv](results/frontier.csv) | Case mix as percent of baseline duration, total visits, mean daily wait and count/percent waiting over 60 minutes by alternative, plus the paired contrast. Better days favor the extra bay. |
| [recheck.csv](results/recheck.csv) | Same fields for a new 1,000-day run at three selected percentages, seed 90000. This extra table is generated only by the default run. |

For the full experiment design and limitations, see [A02](A02.md). The code keeps unrounded values for comparisons and writes floating-point results to six decimals, so displayed sums can differ in the final place.
