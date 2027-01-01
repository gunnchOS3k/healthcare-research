# A02 · Is an opening count worth acting on?

Private technical design recorded before generating new scenarios, 1 January 2027 UTC. Prior observations and signs in the [training summaries](../flow/validation/results/levels.csv) are known. No trial registration, independent site, external hospital information or patient data. The earlier [opening experiment](../flow/validation/design.md) and [equal price exercise](../../operations/HA-01/memo.md) remain separate. Both additions cost an assumed $600 a day through completion. The option is booked after a count at opening and available immediately. Ignore contracting delays, cross-training and switching fees. Without those assumptions a same-day switch may be infeasible.

## Fixed rules

Compare a third desk with six bays and a seventh staffed bay with two desks. At opening the first six requests have either all been moved to time zero or follow normal times. Exactly zero, three or six bays are blocked until minute 60. Assign each of these six states equal weight as a teaching distribution. A state is visible before assigning capacity. A day is one complete draw of requests reused across all six counterfactual states. A visit is not an independent day.

Use only the previously archived 900 days of the usual-arrival uniform 80% regime to choose the option with the smaller daily mean wait. The primary contrast is **using rush and occupied bays versus a single fixed option**, averaged over the six states on fresh days in the same regime. Also train separate decisions on rush alone and occupied count alone. Tie to bay. Retain the selected options unchanged for every stress test. Report fixed bay, fixed desk and a hindsight choice based on each day's realized wait for context only. The hindsight option is inaccessible at opening.

Primary outcome is daily average of waiting for intake plus waiting for a bay, in minutes. Secondary outcomes are daily percentage waiting over 60 minutes, time after minute 600 until all bays reset, frequency of switching from the fixed policy and frequency of a strict deterioration in daily mean within a matched state. Sign is rule minus fixed. The previous three-minute band is retained for context only. No claims about saving money, patient benefit or population prevalence.

## Reliability and transfer

Use 1,024 independent draw positions, 1 to 1,024 inclusive, in the existing opening generator at synthetic day numbers 1,000,001 to 1,001,024. Four separate Random streams per position with seed 2027010100 + 4 × day number + stream index. Use matching seed positions across all four existing regimes and all decisions. Replay every arm via both the existing calendar and a separate two-stage earliest-free-time calculation. Compare all visit clocks before summarizing. Independent implementation checks queue arithmetic only. The synthetic draw engine and its assumptions are shared.

Transfer the primary and other frozen rules to usual arrivals with full uniform duration and 125% arrival rate with either uniform or mixture durations at 80%. Treat these as hypothetical shifts. Do not tune, omit or resample after scoring. All state comparisons report paired Monte Carlo standard errors across 1,024 whole days, after averaging the six matched states within each draw. Give a normal 95% simulation interval on the primary contrast. Other comparisons are descriptive. Monte Carlo uncertainty is conditional on the design.

For an error sensitivity, assume a stale display showing zero occupied bays with probability p, independently of the calendar, otherwise showing the true count. The rush flag stays correct. Compute endpoint contrasts at p=0 and p=1. Interpolate their paired daily effects analytically at 0.25, 0.5 and 0.75. Report a break-even p only when endpoints straddle zero. It describes these simulations and this error model. The probabilities are illustrative. A daywise best result and an average gain are not operational evidence.

## External check

In the separate published five-facility forecast evaluation, reconstruct how many ten-minute observation times fit the stated site-periods. Identify what that denominator can and cannot tell an analyst about effective sample size. Do not import any external values into this simulator or equate predictive accuracy with the value of a resource decision.
