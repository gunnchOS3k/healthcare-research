# WR-01 · Worked checks

## Hand and spreadsheet checks

The vector (3, 4, 0) has length √25 = 5. A quarter turn gives (−4, 3, 0) with the same length. For the starter's three-vector trace after deleting index 1, the two retained lengths are both five. The x RMS is √(9/2) = 2.12132. Peak and vector RMS are five. No adjacent pairs remain, so step RMS is undefined.

For the full cycle gyro trace the native x RMS is 97.23416 degrees per second. After the quarter turn it becomes 72.92562. The absolute change is 25%. Both frames give vector RMS 121.54270, peak 171.54816 and step RMS 15.22536 degrees per second. There are 200 samples and 199 steps. The sampled peak falls a little below the continuous peak because of the sample times.

Seed 6113 removes indices 82 through 121. The remaining two uninterrupted runs have 82 and 78 samples, hence 81 + 77 = 158 adjacent pairs. Pulse gyro peak falls from 421.12398 to 21.47758 degrees per second. The change is 94.89994%. Vector RMS falls from 98.01425 to 20.07528 and step RMS from 11.23134 to 0.06294.

## Grid and rankings

Three motions times two channels times four frames times 41 masks yields 984 feature rows. Multiplying by four gives 3,936 feature comparisons. Combining masks leaves three loss groups, making 288 summary rows. Among twenty sorted changes the median averages positions ten and eleven. The 90th percentile is position eighteen.

For the pulse gyro with quarter turn and burst loss, the median ranking from smallest to largest change is peak 0%, vector RMS 11.33%, step RMS 12.23% and x RMS 16.50%. By worst change it becomes vector RMS 79.52%, x RMS 84.64%, peak 94.90% and step RMS 99.44%. The median peak masks five losses that include the peak index.

With an intact pulse, the frame switch increases gyro step RMS to 43.38423 compared with 11.23134. The difference crosses two frames. The intact cycle happens to be at zero angular speed at the switch. A changing frame can affect these traces differently.

## Transfer solution

Native squared lengths are 25, 25, 144 and 25. The three step lengths are 0, 13 and 13. The turned final vector is (−4, 3, 0). After deletion, only indices 0 and 1 form a valid pair.

| Feature | Original | After change | Absolute change |
| --- | ---: | ---: | ---: |
| X RMS | √(27/4) | √(34/3) | 29.58% |
| Vector RMS | √(219/4) | 5 | 32.43% |
| Peak | 12 | 5 | 58.33% |
| Step RMS | √(338/3) | 0 | 100% |

Joining indices 1 and 3 creates a spurious squared step of 50. Averaging that with the genuine zero squared step gives an incorrect step RMS of five. Retaining only indices 0 and 3 leaves no valid step, so both step RMS and its percentage comparison are undefined. This test cannot identify actual finger movement, joint angles or clinical status.

## Debugging

- If vector length changes after a fixed rotation, inspect the signs and matrix row order.
- If burst seed 6113 has 159 pairs, check whether surviving rows were renumbered.
- If x RMS never changes after rotation, compare with the original native axes.
- If a missing sample appears as zero, inspect the denominator. A measured zero remains in the mean. A deleted sample does not.
- If your upper percentile differs, check the nearest-rank definition before using a spreadsheet's interpolated percentile function.

[Reference implementation](../../../projects/WR-01/run.py) · [Notebook](../../../projects/WR-01/features.ipynb) · [Tests](../../../projects/WR-01/test_features.py)

## Comparison check
1. Change sample retention from intact to phase-dependent loss. Keep 1 Hz signal and 0° mounting.
2. vector_rms_dps on lines 2 and 4 — 93.02866099 − (108.62780491) = -15.59914392. Interpret as vector RMS in degrees per second.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.