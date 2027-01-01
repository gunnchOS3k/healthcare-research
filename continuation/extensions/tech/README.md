# Four baseline checks and new stress tests

Read the [locked protocol](design.md) before inspecting results. The original data and scripts remain at [projects](../../../projects). All inputs are simulated. Codex generated these tests and this technical interpretation. No article text changed, real-world evidence acquired or human review completed. No independent researcher has replicated this work.

From this directory run the following with Python 3.9+ and no additional libraries. Use a new output name each time.

```sh
shasum -a 256 -c design.sha256 -c outputs.sha256
python3 -B run.py fresh
diff -r results fresh
python3 -B -m unittest -v
```

No stochastic draws. The named settings uniquely identify conditions. Rows sharing a source or intervention must not be counted as independent observations. Each claim below links to its complete table, and run.py holds the calculation. High and low values across settings describe sensitivity. They do not estimate population uncertainty.

## Review workload • F01

[DH-01 input](../../../projects/DH-01/results/sessions.csv) and [extension](results/DH-01.csv). The independent queue matches the original mixed-pattern workload and delays in 180 corresponding phase-by-width checks. Work seconds are per hour of new arrivals even if clearance takes longer. Late counts pool 720 held minutes from 60 phase shifts. Under batch1 task120s the largest true held delay is 170 seconds. A logger losing one second per minute falsely counts 164 delays over 180 seconds. Check the clock before interpreting throughput. B03 studies incoming faults separately. Collect independently timed task records and competing-work observations before an implementation claim.

## Forecast transport • B05

[AI-01 history](../../../projects/AI-01/demand.csv) and [forward scores](results/AI-01.csv). The reconstruction checks all 28 original summary rows. Each 56-day scenario compares 224 area-days. Under low_step, lag7 has the smallest overall mean absolute error (1.067 arrivals). Under high_pulse, weekday4 has the smallest value (3.455), while neighbors3 has the smallest shortfall share (5.711%). Shortfall is positive demand minus forecast, summed before dividing by arrivals. Bias reverses that sign and includes every day. Explanation points count rule complexity. No staff comprehension was tested. The repeated-week generator favors some simple rules. Use a separate dated calendar for external assessment. AI-03 tests small denominators and AI-05 tests review routes independently.

## Motion reference • C01

[WR-01 definitions](../../../projects/WR-01/run.py) and [independent waveforms](results/WR-01.csv). RMS uses retained samples. Step RMS uses adjacent retained pairs only. At 1 Hz switching orientation partway through raises intact step RMS from 2.669 to 11.634 deg/s, although intact vector RMS stays at 108.628 deg/s. Phase loss lowers the native peak by 11.459 deg/s. No real mounting, vibration or physiological validity was measured. Test synchronized bench references before any hardware interpretation. B01 requires separate component integration.

## Message validity • B03

[HI-03 clean input](../../../projects/HI-03/clean.csv) and [held-out edit types](results/HI-03.csv). This extension runs the original receiver checks on new interventions. Each rule faces 192 faulted and 144 clean minutes. Reconcile flags 48 correctly converted minutes because the new label is unfamiliar. Expanding accepted units removes those false alarms but misses 48 incorrect scalings. The expanded checker has no independent value reference. Require such evidence to assess semantic accuracy. A correct label alone is insufficient. E02 concerns communications and F01 concerns review effort. Do not pool their fixtures with this one.
