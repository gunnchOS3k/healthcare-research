# Can the share list lose to the count list?

Under the stated quarter-margin test, **yes in Marion County**. With 100 arbitrary draws per tract, the count list can beat the share list there by up to 11.98 expected joint-gap units. In the northwest, the share list retains at least a 13.41-unit advantage over that particular competitor. Other competitors can still beat it.

These are extrema in a chosen set of feasible aggregate counts. They give no probability of a reversal. The earlier [point comparison](README.md) was known before fixing the [stress design](stress-design.md). The new computation is exploratory and uses the same source release.

### Compare the same two lists throughout

| Frame | Estimate only | Vary component counts | Also vary total households |
|---|---:|---:|---:|
| Northwest | −69.89 | −111.18 to −23.43 | −117.29 to −13.41 |
| Marion | −33.38 | −70.33 to 4.11 | −76.18 to 11.98 |

Each entry is the count list's expected units minus the share list's expected units. The lists are frozen at their point choices. The five common tracts in each region cancel. For the upper endpoint put count-only tracts at their feasible highs and share-only tracts at their lows. Reverse the choices for the lower endpoint. With independent feasible sets by tract, all these endpoints are simultaneously attainable in the model. [Exact differences](stress/contrast.csv)

### Compare against the best ten choices in hindsight

For every selected tract put its score at the feasible low, and for every other tract at the high. This maximizes shortfall for every possible rival simultaneously. Take the ten highest resulting scores and subtract the score of the fixed list. Minimizing this worst loss over choices of ten is a different problem from comparing two fixed lists. See the [threshold argument](../robust/methods.md) and [all four rules](stress/risk.csv).

| With variable N | Share worst loss | Minimax worst loss | Swaps from share | Expected units given up at point estimates |
|---|---:|---:|---:|---:|
| Northwest | 47.53 | 45.81 | 1 | 0.6302 |
| Marion | 54.55 | 53.87 | 1 | 0.0114 |

A small modeled improvement cannot establish whether changing the list is worthwhile. Real costs, geographic coverage, the ability to review a unit and the value of avoiding errors are unresolved. A simultaneous extreme across tracts could be implausible. Fixed membership excludes tracts with zero estimated households even if a population could be present. No regional total, response model, covariance or contact frame is supplied. Rates in very small tracts require particular care.

### Rebuild and defend

1. Check inputs with `shasum -a 256 -c stress-inputs.sha256`. Run `python3 -B stress.py /tmp/d01-uncertainty` and `python3 -B -m unittest test_stress -v` from this folder.
2. Use integer radii equal to each published component margin divided by four and rounded down. In the variable case repeat the [nested constraints](../robust/methods.md) at every positive integer N in the shared total band, discarding infeasible totals. Conditional on N, the expected score increases with X. Evaluate both X endpoints at that same N. Compare exact fractions across N. Using the smallest N with the largest X from some other N can produce an impossible configuration.
3. Read the [endpoint witnesses](stress/endpoints.csv). Each includes an attaining household count and an attaining joint-gap count. Repeat with fixed N and check all 453 bounds against the earlier audit. Tests independently enumerate small six-cell tables and subscription splits, all tract subsets and all endpoint assignments for a six-tract example, then reload and reproduce the tables.
4. Without looking at the key, explain how the northwest share list can always beat the count list but still have a worst loss of 47.53. Would collecting better denominators alone eliminate uncertainty in Marion?

**Self-check.** The count list is just one rival. An adaptive rival can choose ten different tracts after seeing the counts. For Marion even the component-only interval includes positive differences. Household totals alone cannot resolve this stress comparison. A fuller assessment would examine dependence, frame uncertainty and fixed geographic coverage requirements. Independent human and survey-methods review remain open.
