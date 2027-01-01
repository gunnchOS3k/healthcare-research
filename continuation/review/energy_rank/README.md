# FS-04 • Lighting upgrades under a capital cap

**Private synthetic exercise • 1 January 2027 UTC**

[Open the offline comparison](results/comparison.html) · [Get the independent exercise](results/practice.zip) · [Read the worked key](answers.md) · [Review the frozen design](design.md)

## Decision brief

With $6,500 available, full hours and no shared fee, garage and records use $6,400 capital. If both start immediately, lighting falls from **76,660 to 58,960 kWh**. The fictional annual charge falls from **$11,499 to $8,844**. Starting records two quarters later leaves the same jobs in first place, but the year ends at 61,510 kWh and $9,226.50. The capital budget has $100 left either way. No annual charge is netted against that cap.

Changing hours can change the decision. Halving only garage hours in the simultaneous case gives entry and hall first place. Committing before hours are known yields a different question. At the same cap and zero fee, office and hall guarantee 15,000 kWh of savings across the four assumed paths if activated together. The modeled guarantee falls to 12,000 kWh if hall starts now and office two quarters later. These minima apply only to this grid.

**What commissioning adds.** At a $9,500 cap, no fee and starts two quarters apart, both full-hours optimization and worst-case protection select garage and hall for $7,950. Garage first saves 17,100 kWh at full hours and at least 10,800 kWh across paths. Hall first saves 15,300 at full hours and at least 12,150 across paths. Its largest shortfall against a planner who knew the hours falls from 2,200 to 1,800 kWh. Recording only the selected jobs would conceal the decision.

Across 36 matched known-hours settings, one-quarter spacing changes one selected set relative to simultaneous activation. Two-quarter spacing changes 15. **Twelve** of the 15 strictly improve first-year savings over retaining and optimally reordering the earlier set. Three exclude a paid third job that cannot contribute during year one and win on capital. These are counts over a deliberately constructed grid. They do not estimate prevalence in facilities.

## Use the evidence

| File | Rows | How to read it |
|---|---:|---|
| [Known-hours ranks](results/ranked.csv) | 3,456 | Filter cap, fee, spacing, garage and entry. Each setting has all 32 masks. Across settings there are 1,320 consecutive feasible ranks and 2,136 excluded alternatives with blank rank. |
| [Area ledger](results/areas.csv) | 1,975 | Match **budget** to exactly five lines. Sum before, after and saved energy and cents independently. Add charged_fee once to the sum of job_capital. The same physical ledger can serve different caps, fees or rules. |
| [Fixed-order rankings](results/strategies.csv) | 990 | Filter cap, fee, spacing and rule. Every feasible mask has one best sequence for that rule across the four paths. |
| [Fixed-order winners](results/decisions.csv) | 81 | One choice for each cap, fee, spacing and rule. Compare spacing 0 and 2 at cap 9500, fee 0, then compare nominal and floor at spacing 2. |
| [Realized fixed orders](results/outcomes.csv) | 324 | Four paths per fixed winner. **path_best** is the known-path mask. **regret** is best_saved_kWh less saved_kWh. Each budget links to the area ledger. |
| [Offline report](results/comparison.html) | 108 panels | Choose a cap and fee. Each group shows fixed winners and the four known-hours paths under three activation schedules. Open a panel to see the five-area winner ledger and all feasible ranks. |

**Conventions.** Capital, fee, charged_fee and headroom use whole fictional dollars. Energy bills use integer cents at 15¢ per kWh. The fee field is the scenario’s price. Only charged_fee enters the budget. Negative headroom means excluded. Garage and entry are divisors, 1 for full and 2 for half hours. Spacing counts quarters between starts. Mask sums area IDs. Sequence lists them in start order. For simultaneous jobs, ascending IDs are a tie convention. In the area ledger, position zero means unselected. Positive position with zero active quarters indicates a commitment deferred beyond year one. Deferred kWh compare against that same selected set fully active from day one. Ties count masks sharing a primary score before capital and ID breaks.

## Audit and reuse

The [source fixture](../../energy/FS-04/inputs/lighting.csv), [original brief](../../energy/FS-04/challenge.md), [source code](../../energy/run.py) and [fee-study calculator](../continuity_costs/run.py) stay in place. The [freeze](freeze.sha256) covers the design, inputs, calculators and historical comparison files. The independent [rebuild](solve.py) calculates old and new energy explicitly and requires integral quantities on these inputs. It does not call either prior calculator. The earlier whole-number watt-hour divisions are exact here. A changed fixture would require a fresh precision check.

[Tests](test_energy.py) match all fields in the [384 original alternatives](../../energy/results/FS-04-trace.csv), [12 winners](../../energy/results/FS-04.csv), their [lab copy](../../labs/FS-04/comparison.csv), [1,152 fee scenarios](../continuity_costs/results/projects.csv), [27 prior fixed choices](../continuity_costs/results/FS-04.csv) and [108 realizations](../continuity_costs/results/paths.csv) at zero spacing. Other checks reconstruct known-path ranks by assigning the largest reductions to the earliest starts, test fixed commitments by direct reductions, reconcile every linked ledger and regenerate seven artifacts byte for byte. [Recorded test output](checks.txt) and [local hashes](audit.sha256) accompany the bundle.

From this folder, use Python 3.9 or newer with the standard library. Supply a fresh directory name for each optional rebuild.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
python3 -B solve.py replay
```

The optional [browser check](browser.cjs) uses an existing Playwright installation and local macOS Chrome. The viewer itself needs only a browser. The [practice kit](results/practice.zip) includes [seven stages](learn.md) and the unmodified lamp input without completed tables.

## Limits and review

All five areas, tariffs, fees, hours and starts are fictional. There is no whole-building energy estimate, installed equipment validation, safety assessment, investment return, work authorization or procurement recommendation. The timing model assumes uniform use within the year, equal lighting service and no downtime. The two-quarter case intentionally allows a selected third job to earn zero in year one. A longer evaluation could change its ranking. Before drawing facility conclusions, human reviewers would need equivalent illumination and installation feasibility checks, seasonal meter and schedule evidence, actual tariffs and demand charges, equipment life, labor, maintenance and financing costs. No such review is represented.
