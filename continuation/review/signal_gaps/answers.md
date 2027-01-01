# Reconstruction key

## WR-01

The smallest admissible pointwise path is 10, 7, 4, 7, 10. The largest is 10, 13, 16, 13, 10. Both satisfy the two observations. The peak can exceed 14 but need not. Assuming the hidden segment must be flat because the visible endpoints match would miss the second possibility.

For the pulse example, the largest retained magnitude is 20.82777 degrees per second. Sample 100 is 20 ticks from retained sample 120. The right ceiling there is 20.82777 + 20 × 45 = 920.82777. The left ceiling at sample 100 is slightly larger. The highest feasible ceiling across the entire gap is 920.82777. The visible-slope alternative uses approximately 0.36625 per tick and lowers the upper endpoint to 28.15273. The intact synthetic sampled peak of 421.12398 contradicts the visible-slope assumption. The bound describes speeds at original sample positions only.

## HI-03

The retained sequence IDs are 0, 1, 3, 5, 6, 7, 8 and 9. Sequence 7 is the sixth retained entry, index 5 when counting from zero. The two receiver views are identical. Eight positions agree in the first history and seven in the second. Checking only IDs 0, 1, 3 and 5 misses the disagreement. Checking all eight distinguishes them under the assumed perfect reference.

The first four checks leave four possible positions unverified. Four times 45 times 48 equals 8,640 false releases under the deliberate one-position-at-a-time test. This figure assigns each position a test case and contains no evidence of where a real discrepancy occurs. Both histories deliver the same approved unit, so inspecting that label alone cannot expose the difference.
