# Worked key · Mount and sensor

## 1 · Observation and reference

A sensor reports its own rotation. A single ideal gyroscope cannot distinguish a rotating support on a stationary body from a fixed support on a body rotating in the same way about the same axis. Angle uses degrees or radians. Angular speed uses degrees per second here. A fractional error is dimensionless. The external reference summaries use milliradians.

## 2 · Inventory and controls

There are 600 motion samples. Three motions × four coordinate settings × 41 original masks gives 492 gyroscope controls. The 123 native settings are a subset of these. For the intact native pulse there are 199 adjacent pairs, a vector RMS of 98.0142518 °/s and a peak of 421.1239794 °/s. The remount transformation changes coordinates from sample 100. It does not include a physical turn rate. That is the distinction explored here.

## 3 · One calculation by hand

For system 3, calibration 2, yx is 0.012748961 and xy is −0.011171775. Their half difference in milliradians is (0.012748961 + 0.011171775) × 500 = 11.960368. Their half sum is 0.788593 milliradians. This pair supplies the largest absolute component of both first-order vectors. The skew component rotates directions at first order. The symmetric component can change lengths at first order.

## 4 · A numerical discrepancy to retain

At 0.00001 milliradians of absolute tolerance the primary polar extraction is within tolerance for zero of 24 published norms. The first-order split is within tolerance for 22 and the rotation-log alternate for zero. The two first-order differences outside tolerance concern system 3's second misalignment vector. Its calculated maximum and Euclidean norm are 11.960368 and 12.08825769 milliradians. The printed summaries are 11.960400 and 12.088289. Record the differences explicitly. A better numerical match does not prove which method or rounding sequence generated the published results. [Article tables 3–5](https://www.mdpi.com/2072-666X/14/3/697)

The separate series check evaluates the square root and inverse square root of CᵀC from the binomial expansion about identity. It agrees with the local iterative polar calculation. Agreement on that calculation leaves the reference discrepancy open.

## 5 · Two contributions that calibration cannot remove

At the midpoint of a 0.4-second turn the sine factor is one. The added rate is 45π / 0.4 = 353.4291735 °/s. The 1.6-second turn reaches only 88.3572934 °/s. On the cycle trace with system 3, matching the instrument coefficients but retaining the fast turn gives a 353.4291735 °/s peak versus the true 171.5481581. There are no missing samples. The calibration term is zero. The mount term is +181.8810154 °/s because the two underlying peaks occur at different times.

For the aligned pulse with the same calibration and the center gap the loss term is −400.2962085 °/s. The original 421.1239794 becomes 20.8277710. Neither fixing the axes nor removing a known relative rate can recover a peak with no retained sample at that time.

## 6 · Independent identities

Three traces × three systems × four mount trajectories × five corrections × four mask choices gives 720 rows. The rotations about z leave x² + y² unchanged, so the squared magnitude for the current calibration is x² + y² + (z + r)². The tracked result instead uses z². The rotation-only correction preserves the raw vector length for every sample. For the aligned intact cycle and system 3 it changes vector RMSE from 1.48443 to 0.15087 °/s while both peaks stay at 171.40659 °/s.

The twin experiments span three matrices, two durations and four masks, giving 24 rows. A rotating mount produces exactly the same ideal z signal as a body whose angular speed follows (45π / duration) × cos(π(t − 2) / duration) during the turn. The maximum numerical discrepancy rounds to zero. The true fast body peaks differ by 353.42917 °/s. With the center gap both retained streams even lose the entire fast turn.

## 7 · Defense

The tracked result assumes perfect knowledge of orientation and relative movement. An independent body reference plus a separately observed mount trajectory would help distinguish the two. A credible bench procedure must measure timing alignment, drift and clipping, repeat mounting and reserve independent evaluation runs. The simulation's 200 °/s line is a teaching device. The three navigation systems cannot establish a wearable threshold or a population effect. The ambiguity here exists without any sampling gap. C02 addresses frequencies that can fit the same sampled record, a separate issue.
