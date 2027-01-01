# When a second opportunity matters

[Interactive planning desk](dashboard.html) · [Practice kit](Practice.zip) · [Lesson](learn.md) · [Worked key](answers.md) · [Design](design.md) · [Earlier pilots](../../energy/README.md)

Four independent administrative simulations, 1 January 2027 UTC. These arbitrary grids have no probabilities. Identify the objective before ranking options. No cost, service priority or demand pattern was observed at a facility.

## 109 · Price the start as part of each hour

[108 schedules](results/EX-02.csv) · [648 hourly decisions](results/continuity.csv)

With the heat limits, 20 kWh and four permitted starts, the best point score falls from 34 to 27 when each start adds one kWh. Service-hours rise from six to seven and starts fall from four to three. The latter plan skips one service entirely. Measure startup energy and verify minimum service obligations before assigning point weights. An optimal weighted sum need not preserve coverage.

## 110 · Track orders through their second opportunity

[54 rules and reserve settings](results/EX-05.csv) · [Issues](results/issues.csv) · [Cohorts](results/cohorts.csv)

The gap and oldest rules tie at 39 second misses among 83 eligible requests on the delayed path, starting empty without reserves. In the usual path, oldest produces 23 misses against 19 for gap, both with 84 kit-hours. The deterministic tie rule and site limits matter. Raising the reserve from zero to eight in the delayed gap scenario increases second misses from 39 to 57 and ending stock from nine to seventeen. Verify arrival dates, site receipt capacity and distribution priorities before adopting a reserve. Oldest age is elapsed time, with zero both for a fresh queue and an empty one. Read the gap counts alongside it.

## 111 · Check the production line before adding a sweep

[72 batch plans](results/FS-03.csv) · [Daily totals](results/days.csv) · [Batch timing](results/batches.csv)

After a minute-60 lock and at one tray per minute with 24 minutes of setup, a repeat sweep 30 minutes later lowers unassigned final orders from 23 to 12. Late orders stay at 23 and discards at 33. Day two and day three finish after noon. A spare line, a different setup method or faster production could change the result. Confirm staffing, timing and waste costs separately. The dashboard reports locked batches on a hypothetical shared line. No meal service standard is asserted.

## 112 · Decide before the hours are known

[27 fixed choices](results/FS-04.csv) · [Path-specific outcomes](results/paths.csv) · [All eligible and ineligible sets](results/projects.csv)

At a 6,500 limit and no joint fee, the nominal choice costs 6,400. The minimum-regret choice costs 5,850. In the full-hours path the latter loses 2,700 kWh in savings. Across all four paths its largest shortfall is 2,700 instead of 5,600 kWh. That choice also maximizes the minimum saving here. Measure actual hours and project interactions before treating either rule as a ranking. This model omits lifetime and financing.

## Reproduce

[576 earlier decisions and detail rows](results/controls.csv) match. Reconciliation identified a different ordering of the 32 lighting sets in the old export. Only the historical comparison restores that order. [Checks](checks.txt) include alternate schedule optimization, cohort accounting, manifest boundaries, independent set enumeration, offline archive and plot scales. The dashboard's original upper scale of six was too low for a regular seven-kWh block. Seven is used throughout. The [browser check](../../audit/costs.cjs) verifies every configuration at three widths, invalid input, reset and saved table downloads.

From this directory use Python 3 with fresh output names.

```sh
shasum -a 256 -c frozen.sha256
python3 -B run.py fresh
diff -r results fresh
python3 -B publish_local.py inputs-copy.zip page-copy.html
cmp Practice.zip inputs-copy.zip
cmp dashboard.html page-copy.html
python3 -B -m unittest -v
```
