## Mount · WR-01 / C01 · Which frame rotates?

Use inputs/traces.csv for three scripted motions. The wx, wy and wz columns are angular-rate components in degrees per second in body coordinates. Samples 0 through 199 occur at time t = sample/50 seconds. Ignore acceleration. Use the six published coefficient rows in inputs/coefficients.csv. Keep the attribution in credit.txt with any local copy. These summary coefficients were measured on equipment separate from the fictional motion. They supply a numerical example only.

### Coordinate rule

Use column vectors. For each system and repeat k form Ck from rows (1, xy, xz), (yx, 1, yz), (zx, zy, 1). Use coefficients as printed. Matrix products act on the rightmost vector first. Transpose swaps rows and columns. For the rotation correction only, obtain Q1 by starting X = C1 and iterating Xnew = (X + transpose(inverse(X))) / 2 until the maximum absolute entry change is below 10⁻¹⁵. Stop after 20 steps and flag a failure if unconverged. Confirm Q1 transpose times Q1 is identity within 10⁻¹².

Aligned has angle zero and static has angle 90 degrees, each with relative rate r zero. Slow and fast rotate over durations d of 1.6 and 0.4 seconds respectively. Set u = (t−2)/d + 0.5 clipped to [0,1]. Use angle θ = 45(1−cos(πu)) degrees and r = 45π sin(πu)/d degrees per second when 0 < u < 1, zero rate elsewhere. Convert θ to radians for trigonometric functions. Set c = cos(θ) and s = sin(θ). The matrix U has rows (c,s,0), (−s,c,0), (0,0,1).

For each true body vector w calculate ideal sensor vector v = U w + (0,0,r). Solve C2 y = v for sensor reading y by linear equations. Recover a vector using U transpose times (K y − b). The raw, rotation, previous, current and tracked methods respectively choose K equal to identity, Q1, C1, C2 and C2. Use b = (0,0,r) only for tracked and zero otherwise. All methods receive the exact orientation. The tracked arm also receives the exact relative rate. There is no measured trajectory uncertainty here.

### Decision and grid

Intact retains all samples. Front drops indices 0 through 39, center 80 through 119 and spread every fifth sample starting at zero. For each method and gap take the maximum Euclidean length of the retained recovered vectors. The reference is always the maximum length over the intact original body samples for that motion. Assign wrong_side = 1 when the two strict tests of peak greater than 200 degrees per second differ and zero otherwise. Use unrounded values. Also compute root mean squared vector error over retained points, taking the square root of the mean of squared lengths of vector differences. Keep the unit and retained count.

Cross all motions, systems 1 through 3, four mount modes, five corrections and four masks. For each estimate separate peak error in order. First subtract intact body peak from retained body peak. Then subtract retained body peak from the peak of retained ideal sensor vectors, removing the relative rate first for tracked. Finally subtract that ideal comparison peak from estimated peak. Keep all three signed terms.

### Seven stages
1. **Predict.** Draw the body and sensor as separate axes. Identify an effect of changing orientation and an effect of actual relative motion.
2. **Explain.** Label units for the sample index, time, angle and rate. Write one coefficient matrix by hand. Check which repeat creates a reading.
3. **Trace.** Use the middle sample and one sample outside the fast turn. Evaluate u, θ, r, U and v. Check that rotation alone preserves vector length.
4. **Compare.** Use cycle, system 3, fast and intact. Compare A current with B tracked on wrong_side. Keep estimated peaks, their sample indices and the intact reference.
5. **Rebuild.** Enumerate the full grid. Verify the three signed terms sum to estimated minus intact peak within 10⁻⁹. Validate the matrix solve by multiplying the solution back.
6. **Stress.** Compare a stationary body with the fast mount to an aligned mount on a body rotating at that same z rate. Apply the same calibration and gaps. Identify what an additional reference would have to measure.
7. **Defend.** Explain why a threshold crossing on a simulated trajectory cannot validate a device, identify human activity or measure a clinical effect.
