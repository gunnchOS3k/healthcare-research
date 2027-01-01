# C01 · Worked arithmetic and oral defense

1. At 10⁹ nrad per radian and 10⁶ nrad per milliradian, 0.000000001 rad and 0.000001 mrad are each 1 nrad. Targets 11.960400 and 12.088289 mrad are 11,960,400 and 12,088,289 nrad. Keeping the trailing zeros states the display assumption.
2. System 3, second calibration gives η in nrad as follows.

|Axis|First value|Second value|Half difference|Step for six significant digits|
|---|---:|---:|---:|---:|
|x|−1,673,174|360,389|−1,016,781.5|10|
|y|−1,462,344|1,395,436|−1,428,890|10|
|z|12,748,961|−11,171,775|11,960,368|100|

The maximum is 11,960,368 nrad. The Euclidean length is approximately 12,088,257.688611 nrad. These differ from the reported centers by 32 and about 31.311389 nrad.

3. Opposite coefficient shifts can change a difference by 1 nrad. Dividing by two caps the change at 0.5. Moving all three η magnitudes upward gives (1,016,782, 1,428,890.5, 11,960,368.5). Their maximum and length are 11,960,368.5 and approximately 12,088,258.284480296 nrad. Subtracting these upper endpoints from 11,960,399.5 and 12,088,288.5 leaves 31 and about 30.215519704 nrad. Neither interval reaches the displayed target.
4. Final-only rounding to a 100 nrad step gives 11.960400 and 12.088300 mrad. The component-first vector is (−1,016,780, −1,428,890, 11,960,400) nrad. Its length is about 12,088,289.223894 nrad. The two displays are 11.960400 and 12.088289 mrad. Neither result needs a tie rule here.
5. The underlying moves must be +0.55 and +0.05 nrad. The first exceeds 0.5. Checking two component shifts separately can accept an impossible source pair. For an actual shared example see [system 3, calibration 2 in the witness table](results/witness.csv). Its first pair −1,673,173.75 and 360,389 nrad yields μ = −656,392.375 and η = −1,016,781.375 nrad before intermediate rounding. Both source values are strictly inside their printed cells.
6. System 1, calibration 2 has η_z = (−4,803,553 − 3,820,589)/2 = −4,312,071 nrad. The reported magnitude is 4,312,070. The closest admissible magnitude is 4,312,070.5 if the coefficient values are exactly −4,803,552.5 and 3,820,588.5. Ties-away restores both printed inputs but gives 4,312,071. Ties-to-even gives the reported output but changes both printed inputs to even magnitudes. A boundary contact is weaker than a strict match.
7. **Defense.** Display rounding alone leaves a gap. Intermediate component precision can account for both discrepancies under one arithmetic convention. A successful reconstruction does not identify what was done. Request independent access to documented intermediate precision and rounding rules before making any attribution. No physical validation follows.
