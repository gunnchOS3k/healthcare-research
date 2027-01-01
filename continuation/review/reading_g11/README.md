# G11 • A lighting target can crowd out lighter packaging

**Private decision exercise.** At a shared $11,500 ceiling, raising the guaranteed lighting savings from 14,100 to 15,000 kWh increases the smallest attainable worst-case packaging mass by **15,850 grams**. Both plans fully fund all 97 lots and retain on-time delivery under the assumed disruptions. The first cap that buys the higher lighting target while preserving the lower packaging mass is **$12,025**, or $525 above the ceiling.

[Design](design.md) · [Sources and unit checks](sources.md) · [Venue limits](routes.md) · [Verification](verification.txt)

## Rebuild the comparison

The [SC-05 packaging exercise](../../supplies/SC-05/inputs/packages.csv) and [one-loss study](../facility_plans/design.md) supplied five fictional goods. The [FS-04 lighting data](../../energy/FS-04/inputs/lighting.csv) and [earlier energy analysis](../energy_rank/design.md) supplied five independent lighting jobs. This exercise pools purchasing and capital commitments for a single hypothetical year. The original work did not establish a common ledger.

Choose whole lighting areas and one fixed lighter-pack vector before learning supply losses or lighting hours. Use four 23-lot orders and five extra standard lots in the final quarter. In that quarter allow no interruption, one affected item or any pair of affected items. Replace all canceled lighter lots at standard price plus $35 each. Four replacements can arrive on time. Require zero delayed lots for the main comparison. Size the budget to the highest bill, even if another state produces the most packaging. Minimize worst annual packaging, then prefer higher guaranteed electricity savings and resolve further ties as in the design.

| Decision | Lower target | Higher target |
|---|---:|---:|
| Annual savings floor | 14,100 kWh | 15,000 kWh |
| Installation | Records and hall | Office and hall |
| Capital | $5,150 | $5,850 |
| Lighter lots per order A through E | 2, 2, 2, 2, 2 | 0, 0, 0, 1, 1 |
| Feasible pairs of mix and lighting plan | 341 | 31 |
| Peak purchase bill | $6,175 | $5,631 |
| Peak total commitment | $11,325 | $11,481 |
| Worst local packaging | 92,360 g | 108,210 g |
| Minimum fourth-quarter lots on time | 28 of 28 | 28 of 28 |

**Check the losses.** In [states.csv](results/states.csv), at the lower target no disruption costs $6,067 in annual purchases and produces 87,180 g. Losing B and D adds 2 × (58 + 35 − 63) + 2 × (48 + 35 − 59) = $108. Losing D and E adds 2 × (1,080 − 360) + 2 × (2,400 − 530) = 5,180 g. The worst cost and mass occur in different states. The higher target requires at least $5,850 for lighting. The least purchase reserve consistent with 92,360 g remains $6,175, so the [joint minimum](results/thresholds.csv) is $12,025. Merely funding 15,000 kWh and full service requires $11,285.

## Which assumptions change the choice?

* **Service.** Keep the lower target and relax only the allowed delays from zero to two. Worst annual mass falls to 87,600 g, a 4,760 g reduction, but as few as 26 of 28 fourth-quarter lots arrive on time. All late lots are still charged and counted. At the higher target the relaxation changes nothing. Preserving zero delay while increasing on-time replacement capacity from four to nine lowers the lower-target figure to 86,720 g. The model assigns no extra cost to securing this larger capacity.
* **Demand.** At $11,000 and 15,000 kWh the 92-lot guarantee leaves $2 unused. Adding five standard lots costs $287. The 97-lot guarantee therefore fails by $285. No mass or energy credit is assigned to this infeasible option.
* **Transferred packaging.** Add differential supplier packaging per delivered light lot. At 249 g the lower-target mix still uses two B lots per order. At 250 g B loses its local advantage of 1,200 − 950 g per lot. Three vectors tie on worst mass and the tie rules remove B. At 251 g the winner is unique. The higher-target mix first changes at 720 g. At 1,870 g both targets select all standard packs, tied on mass with lighter alternatives. The lower target also switches to the office and hall because savings break the tie before cost. These are mathematical thresholds under a common surcharge, without evidence of actual supplier waste.

## Files and checks

[comparison.csv](results/comparison.csv) has 384 rows keyed by `cap_usd, floor_kwh, extra_per_item, rush_capacity, late_limit, supplier_g`. The last key is additional grams per **delivered light lot**. The 84 unfunded rows show minimum funding and gaps with empty choice fields. The mask sums selected lighting IDs. Energy uses unchanged lighting hours within each comparison and guarantees the smallest modeled saving across four paths. `peak_local_g` is the worst local total. `local_at_peak_g` and `supplier_at_peak_g` belong to the state maximizing the combined total. Loss columns give the first maximizing state. [bands.csv](results/bands.csv) condenses 4,002 integer cases into 16 inclusive intervals, splitting where an optimal vector or its tie count changes. [controls.csv](results/controls.csv) shows the historical checks.

[Separate source arithmetic](results/published.csv) reproduces two published instrument totals and two lighting percentages. The annual kWh scale in the [US DOE lighting report](https://www.energy.gov/sites/prod/files/2017/08/f36/2017_gateway_swedish-tuning-led_0.pdf#page=21) could not be reconciled with its stated power and hours. No public quantity calibrates the simulation. See [source notes](sources.md) for the arithmetic and limitations.

From this folder with the original private tree and standard Python 3 available, run the following offline.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
```

The tests compare every candidate pairing using separate before-and-after wattage and worst-two-loss arithmetic, rebill quarter by quarter, verify all integer thresholds and rebuild six CSV files byte for byte in a temporary folder. For an optional separate export run `python3 -B run_g11.py replay` then `diff -r results replay` in a working copy. The [local timestamp](frozen.txt) and hashes document the design and inputs used. They cannot validate the assumptions.

**Oral defense.** Why is the higher electricity target compatible with worse packaging? The additional capital constrains the available mix. Fixed demand and universal fallback stop the solver from counting unfilled orders as avoided packaging. Why stop short of an environmental recommendation? A human review needs equivalent protection and service, supplier and cancellation evidence, quoted fallback terms, surge timing, measured disposal and upstream quantities, verified lighting performance and metered hours, installation effects and authority to pool accounts. Packaging grams, electricity and carbon are different quantities. The exercise establishes no real-world safety, return, emissions reduction or institutional policy.
