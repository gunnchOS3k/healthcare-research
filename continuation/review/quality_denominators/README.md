# Quality indicators · What is actually counted?

[Seven-stage practice](lesson.md) · [Worked answers](answers.md) · [Design before execution](design.md)

These three exercises are separate. HQ-01 uses only the portfolio's cached public facility aggregates. HQ-02 and HQ-03 use unrelated synthetic inputs. No new source was downloaded. No anonymous facility row was linked to either simulation.

## 37 · HQ-01 · Who remains in the comparison?

[Facility scorecard](results/HQ-01.csv) · [Exclusion log](results/exclusions.csv) · [Local data and provenance](../../benchmark/README.md)

The [cached extract](../../benchmark/input.csv) covers 114 Indiana facilities with two measures per facility. The target is READM_30_HF for July 2023 through June 2025. The other 114 rows describe a different measure and window. Keep them out of the target coverage denominator. The original screen distinguishes insufficient volume, unavailable information and partial coverage before applying any added volume floor.

| Minimum denominator, partial periods excluded | Included out of 114 | Median score | Remaining after ten omissions | Possible median after those omissions |
|---|---:|---:|---:|---:|
| 1 | 84 | 21.00% | 74 | 20.90%–21.15% |
| 300 | 37 | 21.00% | 27 | 20.60%–21.50% |

The stricter filter removes 47 otherwise eligible facilities while leaving the median unchanged. At floor 300, omitting exactly ten more facilities can move the median over a 0.90-point range. At floor 1 that range is 0.25 points. This answers a deletion question. It supplies no confidence interval or evidence about an individual provider. None of the included rows has both published bounds. Withhold comparative rankings.

The 64 scorecard rows cross floor, partial flag and omission count. The 3,648 disposition records cover each actual source row once per floor and flag, before hypothetical omissions. No individual facility has been designated as omitted. The field retained_pct uses 114 as the denominator. Treat the published scores as reported percentages. Never multiply them by facility volumes to infer patient counts. The original source and its release date are documented in the linked provenance record. Current status and external reuse permissions were outside this exercise.

## 38 · HQ-02 · Who owns an exception after a failed confirmation?

[Dispatch workflow](workflow.md) · [72 outcomes](results/HQ-02.csv) · [Final ticket ownership](results/ownership.csv) · [Attempt log](results/attempts.csv)

With A returning at minute 90, early shared cover, a second desk opening at minute 230, and immediate confirmation, all ten reports have timely acknowledgments. Losing the first acknowledgment changes R10 from timely at minute 240 to late at 250. Both runs end with every report assigned. The failed ten-minute attempt still consumes capacity. An eventual owner cannot erase a missed deadline.

The first five fields give A's return, original cover flag, second desk opening, confirmation duration and whether the first confirmation fails. Every setting contains all ten reports, including any unassigned tickets. The denominator never shrinks when a reviewer is missing. The measured event is a received acknowledgment. No resolution, deployment, report content or verified staff behavior is represented.

## 39 · HQ-03 · Which missing records merit reconciliation?

[Cohort definition](cohort.md) · [Attrition](results/attrition.csv) · [16 packet combinations](results/packets.csv) · [94 budget decisions](results/HQ-03.csv) · [Sensitivity plot](results/sensitivity.svg)

At 24 workload points, minimizing the pooled gap width selects A phone, B phone and B web. Spending 22 points leaves a range from −5 to +12 percentage points. Minimizing the largest unresolved fraction within a program and channel instead selects A web alone. It reduces that fraction from 30% to 13.33%, while the pooled range widens from 17 to 22 points. Both ranges permit either sign. Even full reconciliation leaves seven unknown outcomes in A and two in B, and permits a tie.

![Possible gap bounds by allowed review workload](results/sensitivity.svg)

The packet effects are known here only because the source already specifies what reconciliation found. These are retrospective comparisons. The exercise cannot predict future yields, measure the value of contact methods or establish a program effect.

## Offline verification

The [timestamp](frozen.txt) and [fingerprints](inputs.sha256) precede execution. [Controls](results/controls.csv) recover all seven original tables, including the full assignment and exclusion logs. [Seven checks](checks.txt) cover deletion bounds, eligibility, exception attempts, cohort conservation, sensitivity endpoints, chart values and byte-identical reproduction. The code and checks share a developer and prior inputs. Human reconstruction, data quality review and authority for any external use remain outstanding.

From this directory use Python 3.9 or newer with its standard library. Choose a new folder for a retained copy.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```
