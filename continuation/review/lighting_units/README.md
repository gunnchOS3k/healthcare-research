# G11 • Can the reported lighting savings count toward an annual target?

**Keep the public kWh out of the planning ledger.** The [DOE report, printed pp. 14–15](https://www.energy.gov/sites/prod/files/2017/08/f36/2017_gateway_swedish-tuning-led_0.pdf#page=21) gives a 56,500 difference between equally numerous fixed and tunable downlights. Counting that as annual kWh would clear both fictional G11 targets. At the stated fixed wattage, even running the 34 original lights continuously through a leap year and replacing them with zero load would save at most **7,167.744 kWh**. The original annual scale remains unresolved.

[Practice first](challenge.md) · [Answer key](answers.md) · [Evidence and policy checks](sources.md) · [Frozen plan](design.md) · [Earlier G11 comparison](../reading_g11/README.md)

## Why dividing by 30 is unsafe

The fixed systems have identical wattage and operating time per lamp. The first reported amount must therefore equal twice the second under any exact common multiplier. It falls outside that identity by **500**. If the absolute error in each printed value is at most e, the largest tolerable gap is 3e. The smallest possible e is 166⅔ in printed units.

[The scale audit](scales.tsv) shows what changes under a hypothetical nearest-500 convention. The allowed 34-lamp total is 138,250–138,500 after intersecting the two fixed ranges. At 365 days, divide by the modeled 4,616.52 kWh to get **29.9468–30.0010**. Both 29.97 and 30 can fit all three printed amounts and both reported changes. Under 366 days the interval becomes **29.8650–29.9190**. There is no whole multiplier in that interval. The published report supplies no such rounding rule. The arithmetic cannot establish a 30-year horizon, a particular conversion error or a corrected annual total.

## A second test that cancels the unknown scale

Let x be the ratio of tunable energy to the full fixed baseline. The other fixed baseline has half as many fixtures, so its ratio is 2x. The [agency summary](https://www.energy.gov/sites/prod/files/2017/08/f36/2017_gateway_swedish-tuning-led-brief.pdf#page=2) repeats the 41% decrease and 19% increase. Those directions depend on the comparator. The smaller baseline was designed for a different lighting purpose.

The [four active periods](table4.tsv) assign 19% + 55% = 74% of tunable energy to six hours. Under the report's 15.5-hour schedule, a 24 W fixed lamp uses 372 Wh per day. A tunable lamp's mean input in a period of h hours with fractional energy share s is **372 × x × s ÷ h** watts, averaged across the lamps. No common scale or year length remains.

| Input assumption | Implied x | Mean W per lamp, 10:00–14:00 |
|---|---:|---:|
| Three amounts with ±250 tolerance | 0.590253–0.594937 | 29.917–30.708 |
| Two relative changes with ±0.5 percentage point | 0.592500–0.595000 | 30.031–30.711 |
| Both assumptions together | 0.592500–0.594937 | 30.031–30.708 |

All rows allow half a percentage point either side of the 55% share. The percentage route assumes rounding from underlying energies. It offers no independent evidence if someone computed those changes from displayed amounts. [Power calculations](power.tsv) include all four bands. Witness columns show daily shares in clock order attaining each endpoint under closed tolerances. Each bound is marginal. Adding all lower or upper endpoints would violate the daily total. Rounding ties follow the closed error allowance, without presuming how the original display handled ties.

The four-hour mean fits below the 32 W nominal rating. It exceeds **29.75 W** even in the most permissive row. This challenges a proposal to impose a [different DOE laboratory test's full-intensity maximum](https://www.energy.gov/sites/prod/files/2018/09/f55/caliper_23_white-tunable-led-luminaires_0.pdf#page=42) as a hard ceiling, with 0.05 W added for display precision. No match to the installed unit or unpublished power curve is established. Even the fixed power assumption matters. A reduction from 24 W to about 23.78 W would remove the lower-bound conflict in the percentage test. The last column in the power table gives the exact calculation to display precision while holding the ratio range fixed. It does not estimate the actual fixed draw.

## What remains usable

[The decision check](decision.tsv) reconstructs the two existing fictional choices directly from [FS-04 jobs](../../energy/FS-04/inputs/lighting.csv). At a shared $11,500 ceiling, records and hall reduce 23,160 modeled annual kWh to 9,060. Office and hall reduce 25,500 to 10,500. Those differences of **14,100 and 15,000 kWh** remain internally reproducible. Neither uses DOE quantities. Only these two energy amounts and their capital are checked here. No packaging reoptimization, actual operating benefit, treatment effect, monetary return or procurement recommendation follows.

Before any external use, a human reviewer needs the source energy worksheet or an authoritative correction, its calendar and unit conventions, the exact luminaire and control-to-watt mapping, comparable service and metering evidence. [Source register](sources.md) records search scope and open venue restrictions.

## Offline verification

From this folder in the private tree with standard Python 3, run the commands below. They only check existing files. The [local freeze](frozen.txt) binds the [plan and inputs](inputs.sha256). [Recorded checks](checks.txt) include byte comparisons, independent ratio and daypart bounds, two distinct compatible factors and rejection of corrupted clock and source entries.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit.py
python3 -B -m unittest discover -v
```

To regenerate the three local results explicitly, run `python3 -B audit.py --save` in a working copy. The calculations use rational numbers until display. Local fingerprints show which files were used. They do not validate the external record.
