# Seven-stage independent reconstruction

Use the [five inputs](results/inputs.zip) with the [design](design.md). Leave the results, target summaries and answer key closed until you have saved your first calculations. The published measurements concern instruments on a turntable. The motion traces are fictional. Keep them on separate pages.

## 1 · Explain what is being measured

Draw a box for a rigid body and a disk that can turn on the box. Draw a sensor on the disk. First rotate only the box and then only the disk through the same angle in the same time. Predict which instrument reading could distinguish the two. Write down the units for angular position, angular velocity and a fractional error.

## 2 · Inspect and reconstruct the inputs

1. Find three motions, 200 increasing indices per motion and 20 ms between adjacent samples. Work only with wx, wy and wz.
2. Use the rotation file as three rows of a coordinate transformation. Apply it starting at the specified index. Leave earlier samples untouched.
3. Check one intact mask and 40 loss masks with 40 missing indices apiece. Do not renumber the surviving samples.
4. Read the coefficient file by system and calibration. Build the matrix with diagonal ones, row one containing xy and xz, row two yx and yz and row three zx and zy. Keep the six inputs separate.

## 3 · Work a numerical example

For system 3, calibration 2, take the absolute difference of yx and xy, divide by two and multiply by 1,000. Explain the conversion to milliradians. Repeat for the other two pairs. Use the largest absolute component and the square root of the sum of their squares. Repeat the exercise with sums in place of differences. Predict whether the symmetric or skew part could change a vector's magnitude at first order.

## 4 · Rebuild the two calculations

**External arithmetic.** Start the rotation estimate at the printed matrix with diagonal ones. Average it with its inverse transpose until successive entries change by less than 10⁻¹⁵. Compute the symmetric factor by premultiplying the input by the transpose of the rotation. Verify the rotation times its transpose gives identity and the product of both factors recovers the input. Apply the three interpretations in the design for all six matrices. Save your 72 numbers before checking the published summary values.

**Local control.** Take the square root of the sum of the three squared gyro readings at each retained sample. Record the largest such value and the root mean square of those lengths. Also compute x-axis RMS and RMS length of vector differences between surviving immediate neighbors only. Check the feature counts against WR-01 only after producing your own table.

## 5 · Introduce a moving mount

1. Center the turn at 2 seconds. Use the design's clipped time fraction and angle formula for slow and fast turns. Differentiate the angle analytically. Verify the rate by a centered finite difference at the midpoint.
2. Rotate the body velocity into sensor coordinates. Add the relative turn rate to z. Generate a reading using the inverse of calibration two.
3. Apply identity, calibration one's rotation, calibration one in full, and calibration two in full. In a fifth comparison use calibration two and subtract the known relative rate from z. Rotate back before measuring vector error.
4. Keep the same motion and compare intact data with missing indices 0–39, 80–119, or every fifth index starting at zero. Record the signed contribution of missing observations, mount motion and calibration to each reported peak.

## 6 · Start again from a blank file

Build the 720 cases from the five inputs alone. For the current calibration, independently verify the predicted magnitude using the unchanged transverse squared length and the shifted z component. Compare a stationary body with a moving mount against a moving body with a fixed mount. Derive the second angular velocity from a cosine centered at two seconds with integral 90°. Report the maximum three-axis difference on every sample and on the retained samples. Keep source calculations, failed comparisons and any changes you made.

## 7 · Give a two-minute defense

Explain why a static correction can improve vector error without changing the estimated peak. Show a case where a fully calibrated sensor still reports the mount's motion. Explain why knowing the exact relative angular rate in the simulation is an important advantage. Propose independent synchronized measurements that could challenge the model. Then explain why the frequency recovery question belongs to C02.

[Check the worked answers](answers.md) when your own attempt is saved. A separate reviewer must assess any evidence of independent learning.
