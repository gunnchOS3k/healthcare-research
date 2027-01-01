# When did the evidence become available?

[Answer-free practice kit](Practice.zip) · [Seven steps per study](lesson.md) · [Worked key](answers.md) · [Design](design.md)

Three private, AI-assisted exercises use the original fictional administrative inputs. HI-01 checks whether a scheduled slot has support in the encounter feed. AI-02 examines information available at each forecast. AI-03 tests whether apparently different forecast errors survive a change in comparison days. None supplies a clinical assessment, evidence of individual fairness or a basis for operational use.

## 61 · HI-01 · Correct totals can hide wrong records

[Encounter model and lineage diagram](lineage.md) · [72 reports](results/HI-01.csv) · [432 source traces](results/lineage.csv)

On May 2, 2026 at 14:01 UTC, s1 and s2 can exchange references without changing a single report total. The frozen source comparison catches both changed assignments. In a separate timing test delaying the intact feed by one minute leaves v3 unobserved at the same cutoff. The report must distinguish this pending link from a blank claim.

| Feed at 14:01 UTC | Supported slots out of 4 | Traced minutes | Pending slots | Potential documented count | Wrong supported assignments |
|---|---:|---:|---:|---:|---:|
| Original | 3 | 51 | 0 | 3 | 0 |
| References swapped | 3 | 51 | 0 | 3 | 2 |
| Original, delayed one minute | 2 | 50 | 1 | 2–3 | 0 |
| Two claims on v1 | 2 | 31 | 2 | 2–3 | 0 |

Use the first three controls to match each report to its six slot traces. The four booked slots stay in every denominator. Unresolved rows receive no positive credit. The upper bound adds one per unresolved key, assuming identifiers stay fixed. The linked point applies a local uniqueness and timing check. Withhold it if any claimed key remains unresolved. The retrospective source comparison is separate and can expose a wrong assignment even when this first check passes.

The original slot mapping is an educational reference. The exercise cannot resolve a wrong source mapping, links to multiple encounters or real attendance. The next evidence needed includes authoritative identifiers, correction history, expected arrival times and a review process for unmatched rows. The [B02](../dossiers/B02.md) and [E03](../dossiers/E03.md) questions need independent evidence beyond this fixture.

## 62 · AI-02 · When should a missing label stay unknown?

[40 comparisons](results/AI-02.csv) · [280 training windows](results/fits.csv) · [672 fitted groups](results/weights.csv) · [112 calibration bins](results/calibration.csv)

For the 700 late departures, refit every seven days and release each event label after 31 days. The negative control using a later reconciliation flag appears to reduce squared prediction error by about 59%. That flag is unavailable for every departure at scoring. A different error, treating unresolved outcomes as zero, worsens the shortfall in average forecast share from 6.28 to 13.80 percentage points.

| Procedure | Eligible in this timing exercise | Mean squared error | Forecast minus observed, points | Training issue or information loss |
|---|---|---:|---:|---|
| Latest 90 mature days | Yes | 0.19749 | −6.28 | Older training period |
| Drop pending rows from previous 90 days | Yes | 0.19756 | −6.17 | 3,300 pending exposures excluded |
| Enter pending as zero | No | 0.21432 | −13.80 | 3,300 pending exposures treated as negatives |
| Read final outcomes early | No | 0.19623 | −5.25 | 3,300 premature training exposures |
| Add future flag at scoring | No | 0.08066 | −4.38 | 700 unavailable scoring features |

![Calibration by procedure for two time windows](results/calibration.svg)

The first four controls are evaluation epoch, refit interval, event-label delay and procedure. A refit stays in force until the next scheduled refit. Day 228's weekly fit contributes predictions to both windows. Training exposures count each applicable fit once per epoch, so never add those counts as distinct records. The weights ledger uses flag −1 to mark grouping by band alone. Signed gap and weighted absolute bin gap are fractions. Convert to percentage points by multiplying by 100. The validity field evaluates this replay's timing and label definition only.

The event is a simulated repeat administrative record within 30 days. The later reconciliation flag was generated using that event. These controls illustrate timing errors on purpose. Independent evaluation needs the actual event definition, feature availability times, label release and correction history, and untouched periods for testing. This exercise cannot estimate readmission risk or support use with real people.

## 63 · AI-03 · Does the weekday mix change the gap?

[Subgroup dashboard](results/areas.svg) · [128 area intervals](results/area_intervals.csv) · [192 paired comparisons](results/AI-03.csv) · [384 scoring weeks](results/weeks.csv)

In weeks 5–16, forecast each open day from the prior four matching weekdays. Atlas misses 43 of 84 days and Cove misses 13 of 24. Restrict both to the only weekday open in every area. The observed direction **reverses**. Both paired ranges still contain zero.

| Days scored | Atlas | Cove | Atlas minus Cove | Two-week resampling range | Range omitting one scoring week |
|---|---:|---:|---:|---:|---:|
| All open days | 51.19% | 54.17% | −2.98 points | −18.45 to +13.10 | −7.14 to +0.65 |
| Shared weekday | 50.00% | 41.67% | +8.33 points | −33.33 to +50.00 | 0 to +18.18 |

![Open-day and common-day errors for four synthetic service areas](results/areas.svg)

The first six paired controls supply history length, evaluation start week, scoring calendar, block length and the two area names. Strict underestimates count once per scored day. Shortage sums only positive differences in demand units. A larger gap in miss frequency need not imply more volume. The common-day comparison changes both the question and the number of observations. Weekday mix, service access and sample size cannot be separated here.

The exact conditional resampling uses whole nonoverlapping blocks and the same block order for both areas. Take nearest-rank 2.5th and 97.5th percentiles of the paired differences. Never subtract separate area limits. Longer blocks leave as few as three distinct blocks. Neither the synthetic origin nor the block choice warrants a coverage guarantee. The [B05](../dossiers/B05.md) question remains open. Further evaluation needs comparable calendars, actual reporting times, independent periods and a defensible definition of the consequence of a miss. The [fixed-ticket experiment](../forecast_holdout/README.md) uses different areas and a different outcome.

## Verification and restart

From this folder, use standard Python 3.9 or newer. Choose an unused destination for replay. To attempt reconstruction independently, extract [Practice.zip](Practice.zip) in a new private folder and open lesson.md there. The kit contains four synthetic tables, the rules and exercise prompts.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

The [local freeze](frozen.txt) and [fingerprints](inputs.sha256) record the design after pilot review. [Five comparisons](results/controls.csv) matched all 769 original relevant rows, including the original seeded resampling. That audit covers HI-01 only in the shared report and both AI pilots. The new [tests](checks.txt) compare hand-normalized clocks, separately fitted frequencies, embargo perturbations, independent probability distributions and direct enumeration of all 46,656 ordered two-week draws in the Atlas–Cove example. Every result and the blind kit is rebuilt and compared byte by byte. Human verification, independent reconstruction and authorship review remain open.
