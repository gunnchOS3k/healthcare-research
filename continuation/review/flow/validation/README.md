# HA-01 / A02 · Can the opening change the capacity choice?

Private exploratory extension, 1 January 2027. All visitors, opening conditions, service durations and prices are fictional. This exercise addresses a validity question in the [reporting audit](../../../benchmark/STRESS.md). It preserves the original study, the [equal-cost experiment](../../../operations/protocol.md) and the [weighting audit](../README.md). No manuscript text, real staffing decision or human validation.

**At usual demand and 80% uniform observation duration, all six opening conditions stayed inside the three-minute teaching band.** At higher demand the opening could change which decision category applied. In the original primary setting, usual demand with full uniform observation duration, the bay option cleared the margin at every tested opening.

## What changed at higher demand?

These six rows use 125% demand and a two-point stay of 32 minutes with probability 0.8 or 112 minutes otherwise. Each row uses the same 900 synthetic days. A rush moves the first six requests to opening with service needs unchanged. Occupied bays first become available at minute 60. The extra bay is always available at opening. Negative differences favor the bay. The two options cost the same hypothetical $600 through final reset.

| Rush | Occupied | Daily mean wait difference, minutes [limits] | Change from empty opening [limits] | Screen |
|---|---:|---:|---:|---|
| No | 0 | −2.09 [−3.37, −0.80] | Reference | Unresolved |
| No | 3 | −2.57 [−3.88, −1.25] | −0.48 [−0.63, −0.33] | Unresolved |
| No | 6 | −5.22 [−6.67, −3.77] | −3.13 [−3.62, −2.64] | Bay |
| Yes | 0 | −0.01 [−1.20, 1.17] | +2.08 [1.63, 2.52] | Within band |
| Yes | 3 | −2.29 [−3.55, −1.03] | −0.20 [−0.62, 0.22] | Unresolved |
| Yes | 6 | −5.84 [−7.30, −4.38] | −3.76 [−4.43, −3.08] | Bay |

A rush can give the faster intake arm more opportunity to help. Occupied bays can leave that arm unable to move visitors forward. The [six-visitor exercise](learn.md) shows the two mechanisms and their limits. Moving requests also creates a gap later in the day. It does not model a new backlog added to the usual arrivals. Concentrating all carry-in releases at one time strongly favors early access to a free bay. Any application would need joint observations of arrival clusters, starting occupancy, remaining stays, cleaning capacity and actual contract terms, with appropriate permissions.

## Read the complete evidence

- [Levels](results/levels.csv) gives all 24 conditions. Eleven favor a bay, eight lie within the band and five remain unresolved. None favors a desk by the full interval rule. None trips the opposing long-wait screen. A zero warning leaves the possibility of harm open. The 24 rows share random draws and have no frequency interpretation.
- At usual demand and 80% uniform duration the point difference ranges from −2.11 to +1.46 minutes. A rush alone raises the difference by 1.58 minutes. With that rush the mean favors the desk by 1.46 minutes while the fraction waiting over 60 minutes favors the bay by 1.58 percentage points. A single average conceals this trade-off.
- At usual full uniform duration the six mean differences range from −14.23 to −7.84 minutes. At high demand with 80% uniform duration the empty opening is unresolved and a six-bay carry-in alone produces −7.18 [−8.29, −6.06] minutes.
- [Changes](results/changes.csv) reports the 20 nonreference openings after subtracting each matched empty-opening contrast within day. Every row uses bay minus desk for total wait across both queues and the daily percentage waiting strictly over 60 minutes. Overrun in the levels file is elapsed time from minute 600 to last reset, floored at zero. It cannot price labor.
- [Daily contrasts](results/daily.csv) contains 21,600 condition-day pairs. Each case uses 900 days including any empty days, weighted equally. The usual and high-demand stream totals were 36,022 and 45,055 arrivals per opening and duration case. The minimum day counts were 21 and 30. Across cases the day IDs reuse seeds, so 21,600 is not an independent sample size.
- Standard errors measure Monte Carlo variation in day-level paired differences. Limits use ±3.446365 standard errors, an approximate simultaneous normal screen at family error 0.05 for 88 contrasts. See the [frozen local design](design.md) for the full rules. These limits omit input and model uncertainty, and provide no empirical calibration.

## Verification and restart

The original simulation scheduled each station in turn. The [new implementation](opening.py) advances one event calendar with two explicit waiting lines. At equal times arrivals join first, then completed intakes join transfers, then clean bays release. Numeric request order breaks ties within each queue. Desks free immediately after intake. Assignment at the same instant consumes zero elapsed time. All in-progress resets drain before termination. Initial occupancy is represented by scheduled release events. No preceding-day system is simulated.

[Replay](results/replay.csv) matched all 7,200 historical arm-days in the four selected conditions. Visit, close-departure and outstanding counts matched exactly. Absolute errors in waits, percentages and overrun were under 0.0000005 against six-decimal data. The replay uses the documented historical draw order. Fresh days instead use separate streams for counts, arrival times, intake durations and stays. This checks implementation consistency and sensitivity to random draws. It cannot establish realism. The synthetic holdout assumptions were fixed after prior results were known.

Reporting follow-up addresses STRESS 2.4, 4.1–4.3 and 5.2–5.4. Independent replay still excludes eight other conditions and the unchanged-capacity arm. Exact-time tests leave measurement rounding, empirical dependence and independent-host reproduction outstanding. Human interpretation, appropriate data permissions, calibration and external review remain open.

From this folder on Python 3.14.7, Darwin 27.2.0 arm64, standard library only, run the commands below. The tests regenerate all four tables in a temporary directory and compare bytes. The optional final command writes to a new folder, refusing an existing one. Keep the ancestor directories for the frozen inputs. A failed hash requires investigating the change before interpretation. The local design and prior sources were fingerprinted before the experiment. The code and output manifest were made after testing.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c outputs.sha256
python3 -B -m unittest -v
python3 -B opening.py fresh-run
```

The [reconstruction guide](learn.md) and separate [answer key](answers.md) include a post-run analytical benchmark. Varying the release time there explains a mechanism. The 24 synthetic conditions all keep the predeclared release at minute 60. All results reproduced byte for byte after adding the benchmark.
