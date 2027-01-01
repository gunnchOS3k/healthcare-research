# A02 · Should opening counts change who works today?

[Attempt the decision](Practice.zip) · [Study design](design.md) · [Locked choices](locked.csv) · [Score table](scores.csv) · [Source and route checks](sources.md) · [Worked key](answers.md)

**Keep the additional staffed bay as the comparator for the next simulation.** A simple opening rule delivered a small mean gain at the assumed short observation times but raised the fraction waiting more than one hour. Its improvement in the mean did not carry across any of the three alternate settings. There is no basis here for real staffing or procurement.

## What could the manager know?

Two desks and six bays are available. Choose either a third desk or a seventh bay for an assumed $600 a day, including work after close. The manager can see a six-request opening rush and whether zero, three or six bays are occupied. Old occupants release bays at minute 60. Future demand is hidden. The training table came from 900 previous simulated days. A choice based on both signals added the desk only for a rush with no occupied bays. The single fixed choice always added a bay. The files were frozen at 74fff3d2 with a filename adjustment at 022cb57f before scoring.

## On the new days

For each regime, the same 1,024 fresh draw positions supplied every policy. Each position contributes the equally weighted average of six opening states. Positive changes mean a larger outcome with the two-signal policy. All percentages for waiting over an hour are **daily shares**, averaged over states and draws. Changes are in percentage points.

| Demand and observation | Mean wait change in minutes | Simulation SE | Change in share waiting over an hour | Change in reset overrun in minutes |
|---|---:|---:|---:|---:|
| Usual, 80% uniform · primary | −0.263 | 0.021 | +0.214 | +0.157 |
| Usual, 100% uniform | +1.277 | 0.041 | +1.501 | +2.393 |
| 125%, 80% uniform | +0.259 | 0.034 | +0.613 | +1.256 |
| 125%, 80% two-point | +0.011 | 0.055 | +0.371 | +1.472 |

In the primary setting the fixed choice averaged 14.617 minutes, compared with 14.355 under the rule. The paired simulation interval for the change was −0.304 to −0.221 minutes, about 13 to 18 seconds less. The magnitude stays well inside the earlier three-minute teaching band. One in six opening states switched to a desk, and **3.92% of all matched state-days** had a higher daily mean wait. This percentage includes the many unchanged choices. It does not measure the fraction of patients harmed. The two-point transfer estimate is smaller than its simulation standard error. Its sign is uncertain.

Using occupancy alone reached 14.355 minutes after rounding, but changed capacity in twice as many opening states. Knowing the rush alone never changed the fixed choice. Picking the faster option after seeing the whole day would average 13.190 minutes. That last number measures a hindsight advantage and is unavailable at the time of decision.

## When the display is wrong

Suppose an outdated display reads zero occupied even when bays are full. If it always does so, the primary mean change reverses to +0.082 minute. At 50% stale reads the paired mean change is −0.090 minute. The [two endpoint means](sensitivity.csv) cross zero near 76.24% stale reads. This is an interpolation under a particular error process. It does not establish an acceptable error rate, a real break-even cost or an operating threshold. The standard error at intermediate values concerns the conditional expectation after averaging over display error, not the realized variation from one noisy reading.

## What the published evidence supports

[Hoot and colleagues](https://pubmed.ncbi.nlm.nih.gov/18387699/) already evaluated time-separated crowding forecasts. Their [multicenter study](https://pubmed.ncbi.nlm.nih.gov/19716629/) highlights site and outcome variation. The [Gokalp study](https://purehost.bath.ac.uk/ws/portalfiles/portal/227014119/Gokalp_IJIETAP_Proofread_combined_clean.pdf) directly addresses dynamic assignment at different queues. It makes a general novelty claim for flexible deployment untenable. The [reading record](sources.md) checks table values and separates forecasting, reassignment and this single decision. We reproduced arithmetic from published aggregates. We did not rerun a published study or infer an institutional effect.

**Next check.** Obtain authorized opening-load distributions and operating rules, realistic switching lead times and priced capacity. Specify the value of a long wait and the subgroup measures before analysis. Repeat on later observations without retuning and validate at a separate location. The assumed mix, initial six arrivals, absence of balking or acuity, short-run price equivalence and perfect staff availability limit transfer. These simulated paths have complete data by construction. No external missingness mechanism or subgroup analysis is available.

## Reproduce

Run `python3 -B -m unittest discover -v` here. The tests recompute selections directly from the historical daily inputs and regenerate 24,576 paired state-days, checking each visit by two queue implementations. The first uses an event calendar. The second assigns the earliest free desk then sorts by intake completion for bay assignment. Both use the same random inputs. Whole-day comparisons and their standard errors are also recalculated with independent formulas.

[Paths](paths.csv) contain a row per regime, draw, rush and occupancy, with arm means in minutes, daily shares over 60 in percent and final reset overrun in minutes. [Paired data](paired.csv) average states before computing dispersion. A blank interval means no primary interval was specified. A blank sensitivity crossing means no interior crossing. `python3 -B score.py` checks the locked results, `python3 -B reference.py` checks the published-number arithmetic, and `python3 -B pack.py` checks the teaching archive. No program may overwrite the selection in place.
