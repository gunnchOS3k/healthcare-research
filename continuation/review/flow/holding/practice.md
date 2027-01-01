# A02 · Private independent reconstruction

[Open the blind practice packet](A02-practice.zip). Give the learner that archive alone and start at START.md after extraction. The archive contains the original [design](design.md), a new self-contained [guide](practice_start.md), four cell definitions and complete synthetic input streams for the earlier control replay and new experiment. There are no resulting clocks, outcome summaries, answer files or executable programs in it. A common set of unscaled times within each rate is shared across the appropriate conditions. Apply the selected duration scale once.

## Instructor checks

The [packet generator](practice.py) draws original synthetic inputs independently of the stored results. The [separate audit](audit_practice.py) reconstructs queues directly from the archive. It integrates the number waiting, number holding desks, number seated and number of busy resources across successive event intervals. It checks the two arms separately for every new day and compares paired control differences with the earlier stream. It never imports the study simulation or its event oracle.

| Comparison | Checked | Maximum absolute error |
|---|---:|---:|
| Earlier unlimited control contrasts and overruns | 3,600 paired days | 1.28 × 10⁻¹³ |
| New daily input, occupancy and outcome totals | 36,000 arm-days | 5.46 × 10⁻¹² |
| Levels, component differences and screening | 20 rows | 3.55 × 10⁻¹⁵ |
| Paired changes from unlimited | 16 rows | 8.88 × 10⁻¹⁶ |

Differences are within the 10⁻⁹ numeric tolerance. [Five checks](test_practice.py) also verify the input schema, clock bounds, tied service, strict threshold, close and reset, archive segregation and byte regeneration. The [record](practice_checks.txt) covers this additional audit only. Earlier source and output checks remain separate. Numerical agreement under these invented inputs supplies no validation of physical constraints or human performance.

Use Python 3 with its standard library in this directory. The optional last command requires a fresh filename. Retain the [worked answers](answers.md) until after an independent attempt.

```sh
shasum -a 256 -c practice.sha256
python3 -B -m unittest -v test_practice
python3 -B audit_practice.py
python3 -B practice.py copy.zip
```
