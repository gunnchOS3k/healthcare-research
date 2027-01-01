# A05 • How much does a common payroll assumption matter?

**Private robustness audit, 27 December 2026.** This is a conditional test using the existing fictional [HF-01 terms](../../../finance/HF-01/inputs.json) and [384-scenario extension](../../../finance/results/HF-01.csv). No new measurements. The [earlier audit](../README.md) solves for purchase uptake at fixed cash conversion. This analysis tests a different decision. If a decision maker must pick one option before learning the rollout path or how much freed time actually reduces paid overtime, which choice minimizes the largest opportunity loss?

## What changes

Read each row as a test of two separate authorizations. The **floor** is the hypothesized minimum fraction of released hours that can actually displace paid overtime, before limiting the offset to annual paid hours. The upper bound throughout is 75%, the high conversion in the existing grid. Neither endpoint has been validated. Uptake and downtime separately determine how many hours are released.

| Capital | Gross annual limit | Feasible beyond manual | Switch if conversion shared | Switch if conversion varies by offer |
| ---: | ---: | --- | ---: | ---: |
| $70,000 | $30,000 | None | None | None |
| $70,000 | $35,000 | Subscription | 26.7090% | 26.7090% |
| $90,000 | $30,000 | Purchase | 27.9719% | 27.9719% |
| $90,000 | $35,000 | Both | 22.4265% to subscription | 48.4930% to subscription |

At or below an exact crossover manual wins under the stated tie rule. Above it the indicated offer minimizes worst regret. Use the [exact interval endpoints](results/regions.csv), not a rounded percentage, for ties. Purchase can have the best NPV in particular scenarios yet never minimize the worst opportunity loss when both offers qualify and all 24 purchase implementation paths remain possible.

### Audit case at a 35% floor

With $90,000 capital and $35,000 annual authority the model permits all three options. In the shared set, worst regret is $74,552.31 for manual, $38,591.01 for subscription and $61,513.91 for purchase. The common conversion rule makes subscription the minimax choice even though subscription can itself lose money.

Allowing different fractions makes a new adverse pairing possible. Subscription at 35% has a value of −$38,591.01. Purchase with immediate launch, 50% initial uptake, 80% subsequent uptake, no downtime and 75% conversion has value $74,552.31. Subscription then forgoes $113,143.32. The separate-set worst loss is $74,552.31 for manual and $123,817.72 for purchase. Choosing subscription on the shared assumption instead of the separate-set minimizer raises worst regret by **$38,591.01**. This is an opportunity-loss difference across decision rules. It is neither a forecast nor a bill.

At a 55% floor both assumptions select subscription, yet its worst loss increases from $12,248.49 to $55,941.71. A stable choice can conceal a larger downside. See [each adverse state](results/witnesses.csv) and the [cross-assumption comparison](results/penalties.csv).

## Reconstruction

1. Check [frozen design](design.md), [pre-run hashes](freeze.sha256) and [local time record](frozen.txt). The earlier grid and crossover were known. This is a local exploratory freeze. There is no independent registration or prospective validation.
2. Start with zero incremental manual value. Exclude each contract exceeding capital or gross annual authority before comparing options. Training is included in the first year's authorization. The simulation uses five end-of-year periods and 5% discounting.
3. Use 1,800 potential hours per year. For purchase multiply the first year's hours by active months divided by twelve, initial uptake and uptime. Later years use steady uptake and uptime. Subscription uses 50% uptake in year one and 80% thereafter, with full availability. Multiply released hours by conversion and cap at 1,000 paid hours annually. Value only those hours at $50 each. Subtract annual fees and first-year training. Discount annual amounts, then subtract inception capital.
4. For each action, evaluate the difference between the best feasible value in each state and that action's value in the same state. Maximize the difference over the scenario set and then minimize over actions. The best informed alternative is an upper benchmark. There is no ability to switch contracts midstream. Neither case is weighted by frequency.
5. Under a shared conversion, every pairwise difference is linear between overtime caps. Its maximum over an interval occurs at an endpoint, so score the floor, upper bound and intervening caps. Under separate conversion each offer is nondecreasing in its own fraction. A distinct rival's maximum advantage uses the rival's highest conversion and the chosen contract's lowest. Comparing a contract to itself always yields zero.
6. As the floor varies between neighboring caps these candidate losses are affine. Keep the upper envelope for each action. Split at envelope changes and at crossings among action regrets. This captures all changes of ordering, including intersections of actions that do not win. [Implementation](run.py) uses rational arithmetic for the decision. The first binding steady-hour cap for full uptime at 80% uptake is 1,000 / 1,440 = 25/36.

In regions.csv each row gives capital, annual authority, conversion structure, exact and decimal bounds, decisions at each endpoint and on the open interval, and worst losses in USD at the endpoints. Interpolate losses within one row only. Display rounding may obscure ties. In witnesses.csv chosen is the fixed decision and oracle a most adverse informed alternative. The rates apply to the indicated options and have no effect on manual value. Implementation fields always describe purchase, even when neither option is purchase. One witness suffices when several tie. In penalties.csv transferred_max_usd evaluates the shared choice under separate conversions. Excess is its difference from the separate minimax loss.

## Checks and limits

From this directory use a fresh output location.

```sh
shasum -a 256 -c freeze.sha256
python3 -B -m unittest discover -v
python3 -B run.py --output /tmp/a05_thresholds_fresh
diff -r results /tmp/a05_thresholds_fresh
shasum -a 256 -c proof.sha256
```

All 384 prior grid values for both contracts matched within half a cent, with exact permission and prior rounded-choice agreement. The [independent computation in the tests](test_regret.py) uses yearly floating-point ledgers and the full Cartesian product of contract vertices where applicable. It checks endpoints and three interior points per interval, all witnesses and penalties, a rational tie and a change just above it, permitted boundaries, invalid inputs and regenerated files. [Six checks passed](checks.txt). The same AI system designed and ran both calculations. Independent human reconstruction is pending.

The adverse pairing is deliberately conservative. A common staffing calendar could make it impossible, while an omitted adverse implementation path could make the analysis optimistic. The upper conversion bound and complete set of allowed pairings need justification. The five-year rates are fixed over time. Acquisition debt, sequential learning, staggered implementation expenses, residual value, variable renewals, cancellation, cash lags and staffing protections are outside the model. Regret can favor a contract with negative value in some states. A budget owner requiring nonnegative value in every state would need a separate criterion.

Require shift-level paid overtime and released-hour evidence by role and contract, actual rollout timing, signed terms and budget rules, local price year and appropriate permission for any real records. Check whether an admissible joint set can be supported and whether the owner accepts worst-regret loss. No purchasing advice, empirical validation, submission eligibility, author contribution, independent human approval or release is established. OpenAI Codex GPT-6 assisted analysis design, coding and checks on 27 December 2026. Preserve the [A05 review record](../../dossiers/A05.md) and review disclosure history before any publication work.
