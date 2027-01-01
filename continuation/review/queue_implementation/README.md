# A02 · Is it worth checking an empty status display?

Private administrative queue experiment · 1 January 2027 UTC. [Rebuild one day](learn.md) · [Answer key](answers.md) · [Protocol](design.md) · [Follow-up sensitivity](sensitivity.md) · [Evidence and publisher checks](sources.md).

**A 15-minute check beats direct action on mean wait in the primary case. A 30-minute check cannot beat both alternatives for any stale-display probability in the same setting.** Neither result validates a staffing decision. Even the favorable 15-minute case has more long waits than the fixed bay. Keep that fixed assignment as a comparator and measure what actually delays activation before drawing practical conclusions.

## What the earlier rule costs to implement

The [earlier A02 exercise](../reading_a02/README.md) chose a third intake desk only during a six-arrival opening rush with a displayed zero occupied bays. Otherwise it kept a seventh bay. Its immediate-action mean advantage over the fixed bay vanished at 76.24% stale displays. The present comparison retains that rule, the four request regimes, the same 1,024 draws and equally weighted six states. Nothing is retrained. A stale display reads zero. A correct one shows the actual opening occupancy of 0, 3 or 6, with old occupants releasing at minute 60.

All plans have two desks and six bays from opening. A $600 flat commitment covers a single flexible position through the last reset. The fixed plan activates a bay immediately. On a trigger, direct action requires ten paid minutes to switch to the extra desk. Verification holds the position unavailable for 15 minutes and checks the **opening** count. A true zero then needs ten more minutes to open the desk. An occupied result opens a bay at minute 15. Work proceeds on the base resources throughout. No handoff is added a second time to measured queue waits. The hypothetical fee covers verification, handoff and work after closing. Equal cost is assumed.

## Where the mean changes sign

With usual demand and shortened uniform duration, a ten-minute handoff moves direct action's crossing against fixed from **76.24% to 44.04%** stale displays. Let p denote the probability of an always-zero reading in place of the true report. For a given handoff and check time the signed expectation is linear in p because the same draws are evaluated under both display endpoints. The table uses strict comparisons of estimated means. Ties are excluded. No interpolation between delay settings is assumed.

| Check after a reported zero, ten-minute handoff | Check beats direct | Check beats fixed | Beats both |
| --- | --- | --- | --- |
| 5 minutes | Above 9.81% | All p | Above 9.81% |
| 15 minutes | Above 24.62% | All p | Above 24.62% |
| 30 minutes | Above 48.57% | Below 23.02% | Never |

A five-minute delay in opening a bay costs time but cannot delay the first bay assignment here. Every intake takes at least 12 minutes. At 30 minutes, some arrivals can already be waiting for a bay. Forgetting that lag after a false report would favor checking. See [all 96 time combinations and intersections](results/thresholds.csv).

### Primary decision at 50% stale

All changes are first minus second. The extra unavailable time is measured per day. The queue measures are daily means per request and daily shares in percentage points. Positive entries mean larger values.

| Contrast | Intake wait, min | Bay wait, min | Combined, min | Share over 60 min, pp | Extra unavailable min/day |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct − fixed | −3.485 | +3.508 | +0.024 | +0.469 | +3.333 |
| Verify − fixed | −1.652 | +1.577 | −0.075 | +0.218 | +6.667 |
| Verify − direct | +1.833 | −1.932 | −0.099 | −0.251 | +3.333 |

Compute contrasts before rounding. Verification saves **5.94 seconds** on average against direct action, with a paired Monte Carlo SE of 0.02291 minute and approximate 95% simulation interval −0.14391 to −0.05409 minute. The daily average reset overrun is 0.17031 minute lower than direct. The mean change comes from a reduction in bay waiting that exceeds the added intake delay. None approaches the earlier three-minute teaching band in this primary case. At 25% stale the mean advantage over direct is only 0.00150 minute, and the pointwise upper bound is above zero. At 50%, 75% and 100% on the tested grid, verification's pointwise upper bounds are below zero against each alternative. These are simulation estimates for this model, without adjustment for multiple comparisons.

**The choice fails to transfer.** Hold the ten-minute handoff, 15-minute check and 50% stale probability fixed. Verification increases the mean relative to the fixed bay by 1.501 minutes with longer usual-demand stays, 0.456 with higher demand and short uniform stays, and 0.227 with higher demand and the two-point stay distribution. It still outperforms direct action on that mean. A comparison against the weaker alternative alone would mislead.

### What if the check misses the error?

This [additional test](failure.csv) was designed after viewing the perfect-check results and frozen separately before calculation. A check that misses an occupied false zero still uses 15 minutes, then opens the desk at minute 25. With 50% stale reports in the primary setting, checking beats both means only while it misses **less than 35.97%** of the occupied false zeros it encounters. If it misses half, the mean is 0.02944 minute above fixed. At 25% stale the conditional miss boundary is just 1.43%. This sensitivity assumes no erroneous rejection of a true zero and constant miss probability across occupied states. Neither probability has been measured.

## Reproduce and audit

Use standard Python 3.10 or later in this directory. The [initial lock](inputs.sha256) and [timestamp](frozen.txt) precede the main calculation. The later [sensitivity lock](sensitivity.sha256) and [timestamp](sensitivity_frozen.txt) preserve all v1 files used by the additional check. These are local records.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit_queue.py
shasum -a 256 -c sensitivity.sha256
python3 -B missed.py
python3 -B -m unittest discover -v
shasum -a 256 -c checks.sha256
```

[Main calculation](audit_queue.py) · [Missed checks](missed.py) · [Independent calendar](test_dispatch.py) · [Missed-check tests](test_missed.py) · [Nine test results](tests.txt). The [replay](results/controls.csv) matches both arms of 24,576 historical state-days and 4,096 paired rows to within 3 × 10⁻¹⁴ in the stored units, as well as both historic endpoint summaries per regime within 10⁻⁹. The event calendar checks all primary draws independently of the earliest-available-time calculation, plus individual clocks at every tested activation time on selected draws. The checks share the same demand engine, verify delayed activation, and regenerate the tables byte for byte.

[480 grid rows](results/decisions.csv) start with regime, handoff minutes, verification minutes and stale percentage. Direct and verify columns are changes versus fixed. The vs_direct columns are verification minus direct. For a matched contrast at unchanged price compare usual_short, 10, 15, 50 with usual_short, 10, 30, 50. [Thresholds](results/thresholds.csv) use p from 0 to 1. Blank crossings have no zero on that interval. An open parenthesis excludes a tie. Grid columns list percentages whose individual 1.96-SE upper bounds are negative. [Daily primary endpoints](results/primary.csv) retain the six-state mean per draw before estimating uncertainty. The single [practice input](results/exercise.csv) contains the first draw rounded to 12 decimals. It has no answer columns.

**Limits.** Error probabilities are averaged analytically within each draw. The reported SE omits the extra variation from random display failures in actual use. States, repeated draws across regimes and an old training result are not new observations. Fixed prices, exact opening counts when checked, unrestricted space between stages, identical skill after handoff and a guaranteed flexible worker are assumptions. Obtain independent evidence on these conditions, timestamp accuracy, room availability and the distribution of conditional false zeros before a fresh evaluation. No external validation, care recommendation or publication clearance.
