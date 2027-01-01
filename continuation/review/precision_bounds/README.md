# C01 · Can the printed digits explain the two mismatches?

**Ordinary rounding at the displayed precision is insufficient.** In system 3, calibration 2, the smallest remaining discrepancies are 31.000000000 nanoradians for the largest absolute η component and 30.215519704 nanoradians for its Euclidean length. These are distances between two intervals after allowing rounding on both sides.

**An intermediate precision choice can reproduce both reported values.** Rounding the three signed η components to six significant digits before taking the norms reproduces both, even at the printed coefficients. This is a possible arithmetic path. The published tables do not establish which operations, data or precision produced them.

[Zhao et al., Micromachines 2023, Eqs. 19–22 and Tables 3–5](https://www.mdpi.com/2072-666X/14/3/697) · [Extracts, rights and locators](source.md) · [Design fixed before computation](design.md) · [Journal and human review holds](routes.md)

## The two original exceptions

The [earlier gyroscope run](../signal_reference/results/benchmark.csv) compared first-order values to a fixed 0.000010 mrad tolerance. All 24 values reproduce to the saved precision and 22 pass that tolerance. A tolerance test and a last-digit check answer different questions. Keep the prior polar-factor comparison separate.

|System 3, second calibration|Printed norm in mrad|Direct first-order result in mrad|Attainable range in nrad at ±0.5 nrad per coefficient|Reported interval in nrad|
|---|---:|---:|---:|---:|
|Largest absolute η|11.960400|11.960368000000|11960367.500 to 11960368.500|11960399.500 to 11960400.500|
|Euclidean length of η|12.088289|12.088257688611|12088257.092742 to 12088258.284480|12088288.500 to 12088289.500|

Even allowing an entire last digit on each coefficient and each norm leaves both intervals disjoint. Rounding only the final norms to six significant digits yields 11.960400 and **12.088300** mrad. The latter cannot display 12.088289 on a 100 nrad grid. Rounding the components first yields **11.960400 and 12.088289** mrad. The [worked check](answers.md) shows the signs and units.

## All printed entries

There are two sensor columns, each with three systems, two calibrations and four norm cells per calibration. These are related values in one paper. Counts describe arithmetic agreement, without any inference about accuracy or frequency of use.

|Assumption|Gyroscope, out of 24|Accelerometer, out of 24|
|---|---:|---:|
|Exact printed inputs, output ±0.5 nrad|7 inside, 4 edge, 13 outside|3 inside, 6 edge, 15 outside|
|Inputs and output each ±0.5 nrad|15 inside, 1 edge, 8 outside|12 inside, 0 edge, 12 outside|
|Inputs and output each ±1 nrad|17 inside, 1 edge, 6 outside|14 inside, 0 edge, 10 outside|
|Six significant digits on final norms only, printed inputs|14 matches with either tie rule|12 matches with either tie rule|
|Six significant digits on components first, printed inputs|21 ties-to-even, 20 ties-away|20 ties-to-even, 20 ties-away|
|Six significant digits on components first, common underlying inputs strictly within ±0.5 nrad|6 of 6 matrices admit all four norms together|6 of 6 matrices admit all four norms together|

The first three rows test each norm separately. “Inside” means overlap away from an endpoint, “edge” means only boundary contact and “outside” means disjoint. The lone gyroscope edge with half-unit bands requires different tie treatment at input and output. Neither uniform ties-to-even nor uniform ties-away works for that cell. No ties are needed for any matrix in the last row.

The eight gyroscope exclusions at half-unit bands are both η norms in systems 1, 2 and 3 at first calibration plus both in system 3 at second calibration. Six of these eight passed the earlier 10 nrad rule. No μ norm is excluded by those bands individually. See [cell decisions](results/bounds.csv) and [counts](results/summary.csv).

## How to check compatibility

1. A radian equals 10⁹ nrad. A milliradian equals 10⁶ nrad. For each ordered off-diagonal pair a,b from Equation 21, μ = (a+b)/2 and η = (a−b)/2. The three pairs are zy,yz then xz,zx then yx,xy. See [signed components](results/components.csv).
2. Each component can shift by at most the input radius r. For one vector at a time the pairs use disjoint inputs. The smallest possible absolute component is max(0, |v|−r) and the largest is |v|+r. Taking maxima or Euclidean lengths of the respective triples gives attainable closed endpoints. Decisions use exact squared fractions. The displayed extra output allowance is the gap between the closed intervals in nrad, rounded to nine places. A positive allowance only gets the intervals to touch.
3. Intermediate rounding couples μ and η. For shifts u and v their two source entries must move by u+v and u−v. The larger absolute move is |u|+|v|. For each signed component enumerate nearby grid cells with step 10 raised to its decimal order minus five. The order is constant across each actual input band. For each pair, the sum of distances from the centers to the two grid cells must be less than 0.5 nrad for a strict interior solution.
4. Combine the three axes and test all four norm displays at once. [Joint counts](results/joint.csv) count **distinct rounded triples of pairs**, without probability weights. Closed candidates include potential endpoint contacts. The edge-only column counts contacts matching all four closed output bands with at least one boundary and does not certify a consistent tie convention. [One arithmetic example per matrix](results/witness.csv) gives six hypothetical coefficients and the rounded components, each strictly inside the corresponding intervals. The examples are constructed values, never measurements or inferred missing digits.

## Reproduce offline

Use standard Python 3.10 or newer from this directory. The adjacent signal_reference directory supplies the original controls. Choose an unused name for the new results directory.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B precision.py fresh
diff -r results fresh
shasum -a 256 -c proof.sha256
```

[Runner](precision.py) · [Independent tests](test_precision.py) · [Dated checks](checks.txt) · [Learner exercise](learn.md) · [Answer key](answers.md). The tests recalculate the 64 vertices of each nonzero-width input box using decimal arithmetic, check signed rounding and original tolerances, evaluate all strict examples, compare the strict counts with a separate coefficient sweep in 1/40 nrad steps and regenerate all five tables byte for byte. The sweep is a cross-check. The interval construction establishes feasibility.

## What remains unresolved

The component rule was motivated by visible trailing zeros and checked on the same tables. Its success cannot identify an implementation. Other computations can land in the same display bands. The coefficients are calibration summaries. No raw traces, parameter covariance, physical residuals, uncertainty budget or original internal precision are available here. A human reviewer would need documented intermediate values, rounding sequence and independent higher-precision calculations to attribute the differences. The exercise does not validate a wearable, mounting choice or measurement method. Keep interpretation, authorship and release on hold.
