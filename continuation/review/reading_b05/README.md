# B05 | Which forecast wins when shortage has a different cost in smaller services?

Private technical reading v1 • 1 January 2027 UTC • [question](../dossiers/B05.md) · [evidence and exclusions](sources.md) · [route checks](routes.md) · [pre-run design](design.md)

**Three different rules win as the weight changes.** In the existing fictional demand shift, with delayed reporting and 100% of the daily budget, a fixed eight-week schedule wins at equal weight. Three matches wins at 1.5. Four prior weekdays wins at 2, narrowly enough that removing one of 32 paths reverses that comparison. These are conditional planning results. No observed preferences or individual outcomes establish the right weight.

## Reconstruct the decision

Use one rule for all four areas throughout each of the existing 84-day cases. All five actions in a case receive the same ticket budget every day. No tickets move after allocation. L counts all unmet units in Meadow and Harbor, H those in Central and Market. Charge w per unit of L and one per unit of H. Lower H + wL wins. A changed weight only scores the five allocations already made.

| Forecast rule | L | H | Loss at 1 | Loss at 1.5 | Loss at 2 | Worst regret for w from 1 to 2 |
|---|---:|---:|---:|---:|---:|---:|
| Frozen eight weekdays | 11,571 | 6,959 | 18,530 | 24,315.5 | 30,101 | 905 |
| Prior week | 13,654 | 7,735 | 21,389 | 28,216 | 35,043 | 5,847 |
| Recent seven days | 12,977 | 7,230 | 20,207 | 26,695.5 | 33,184 | 3,988 |
| Four prior weekdays | 9,286 | 10,624 | 19,910 | 24,553 | 29,196 | 1,380 |
| Three matches | 10,408 | 8,434 | 18,842 | 24,046 | 29,250 | 312 |

1. Three matches exchanges 1,163 fewer low-volume shortages for 1,475 more high-volume shortages than frozen. Its advantage begins above 1,475 / 1,163 or **1.268272**. Four prior weekdays then overtakes three matches above 2,190 / 1,122 or **1.951872**. Adjacent choices tie at each exact fraction. The [whole comparison](results/envelope.csv) rules out both remaining actions across w ≥ 1. The earlier [two-model illustration](../forecast_holdout/README.md) gave only the second switch.
2. With w = 2, the 54-unit difference equals 1.6875 units per trajectory on average. Three matches beats four prior weekdays on 14 paths, ties on two and loses on 16. [Path 4102](../forecast_holdout/tables/seeds.csv) alone contributes +58 to the difference. Removing that path gives −4 and changes the winner. Keep it in the main comparison. Omitting a path is a stability diagnostic.
3. If the only guidance is 1 ≤ w ≤ 2, regret is the cost above the best of five at the given weight. It is the maximum of straight-line differences, so its maximum on an interval occurs at an endpoint. The [smallest worst regret](results/regret.csv) is 312 weighted units for three matches. Under an illustrative limit of one structural explanation point, that option is excluded. At 1.5 the best remaining rule is frozen and costs 269.5 more. The rubric describes formula structure. It has no measured relationship to comprehension.
4. Weighting the **two group rates** equally amounts to w = 294,772 / 41,270, about 7.14, by multiplying both rate terms by the high-volume demand. That changes the choice to four prior weekdays. The denominators are realized totals and cannot serve as advance knowledge.
5. The [perfect-information bound](results/ranking.csv) is 7,282 weighted units in this setting. On any given day the full budget could first cover all low-volume demand. Each remaining unavoidable shortage unit could therefore fall in the other group. This is a lower bound with foresight, separate from regret against the five feasible forecasting rules. It does not assign actual service responsibility for shortages.

At weight 2 alone, a 90% budget on the same shifted delayed case favors three matches. With 100% and final reports the recent seven-day mean wins. With stable demand, the lagged feed and 100% budget the frozen rule wins. The [choice table](results/choices.csv) keeps all scenarios and periods. The artificial stable path was constructed around the frozen schedule, giving it a structural advantage.

## What could have been selected at the time?

Re-score the preceding 28-day block on each trajectory at days 28 and 56. Under the lagged feed, only its first 21 days are final. An alternative scores all 28 using provisional low-volume counts for the latest seven days. A diagnostic lets those seven days use unseen final demand. These choices concern the previous block's **allocations**. The forecasts themselves always use only information available when issued.

| Selector | Weighted shortage at 1 | Weighted shortage at 2 |
|---|---:|---:|
| Previous block, 21 finalized days | 15,555 | 27,233 |
| Previous block, 28 as visible | 15,513 | 27,147 |
| Previous block with unavailable final counts | 15,626 | 27,025 |
| Fixed three matches | 13,532 | 22,073 |
| Fixed four prior weekdays | 14,503 | 21,525 |

These [totals](results/next_block.csv) cover days 29–84 only, two choices for each of 32 trajectories. Neither fixed rule was chosen prospectively from these outcomes. Choosing using all visible days differs from the unavailable control six times at weight 1, twice at weight 2. At weight 2 both differences occur after the temporary demand shift. For [seed 4118](results/timing.csv) the visible rule chooses the seven-day mean and costs 295 versus 241 for the unavailable choice of four prior weekdays. Seed 4127 accounts for the remaining 68 of the 122-unit difference. Final reports about the past do not guarantee a better decision about the future.

## Reproduce or challenge

Run here using standard Python 3. [Code](compare.py) · [tests](test_weights.py) · [test receipt](tests.txt) · [historical controls](results/controls.csv). The calculation rebuilds the 1,792 original forecasts and 9,600 earlier seed, group and overall records from the same frozen calendar and path inputs. Independent arithmetic checks all pair crossings, endpoints, ties, the weighted lower bound on small budgets, withheld outcomes, selection examples and deterministic rebuilding.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B compare.py
shasum -a 256 -c checks.sha256
~~~

* Filter path, feed, pct and block to shift, lag7low, 100 and all. Values in choices for minimum, maximum, total and wins/ties/losses describe **three matches minus four prior weekdays**. Best compares all five. In ranking, paths_best includes ties and omissions_best counts qualifying one-path omissions. An empty upper endpoint in envelope means unbounded. Both adjacent intervals include a tied endpoint.
* For an independent exercise, draw the five lines using only L and H. Test whether every pair crossing changes the cheapest action. Then change the decision clock and show why waiting for final revisions uses less recent evidence. State which assumption you would challenge first.
* These paths overlap the [earlier prediction study](../forecast_choice/README.md) through the original training calendar. Its positive forecast errors versus excess predictions serve a different objective. The [original forward paths](../forecast_holdout/design.md) are reused as cases, without new empirical observations. [B04](../dossiers/B04.md) concerns review and appeal, a separate endpoint. No additional sample size, service equity, employee performance or denied visits can be inferred here.

A human reviewer must verify source versions, transfer and capacity constraints, reporting vintages, service weights, the explanatory rubric, the decision horizon and demand observed when tickets run out. Independent chronology, calibration and validation remain open.
