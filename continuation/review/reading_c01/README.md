# C01 · When a 5 mm slide changes the peak

**Private synthetic experiment, 1 January 2027.** For a fixed offset, knowing where the sensor sits and how the lever rotates is enough in this model. During a slide the sensor also moves relative to the lever. Even a perfect position measurement used only to correct radius left 14 of 18 sliding cases outside a two-part accuracy screen.

[Design](design.md) · [Public benchmark and limitations](sources.md) · [Journal restrictions](routes.md) · [All 189 comparisons](results/decisions.csv) · [Rebuild checks](checks.txt)

![A synthetic pulse peaks at 2.00 seconds at the reference point and at 2.04 seconds on the sliding mount. The lower panel compares residual errors for synchronized, delayed and rounded position tracks.](results/pulse.svg)

## Read the controlled example

The [original WR-01 data](../../../projects/WR-01/traces.csv) specify motion at a point 50 mm from the axis. Here a simulated sensor slides outward from 50 to 55 mm between 1.90 and 2.10 seconds. It stays in the same orientation. No readings are lost. Use [the pulse trace](results/pulse.csv) or select pulse, +5 mm and 200 ms in the decision table. The intact reference peaks at 2.701 m/s². Ignoring the slide yields 3.295 m/s², 40 ms later.

At the midpoint the position offset is 2.5 mm and the radial velocity is 0.046875 m/s. The lever rotates at 7.35 rad/s. The added tangential acceleration is twice their product, **0.6890625 m/s²**, even though both radial acceleration of the slide and angular acceleration are momentarily zero. Correcting the distance alone removes the extra inward term of −0.13505625 m/s². It misses that tangential term.

| Same outward pulse slide | Peak error | Normalized vector error |
|---|---:|---:|
| Ignore translation | 22.00% | 22.95% |
| Correct radius alone | 14.10% | 20.80% |
| Estimate motion from synchronized positions | 0.0023% | 1.64% |
| Shift those positions one 20 ms tick late | 14.90% | 10.99% |

The first error compares peak magnitudes. The second divides the root mean square of pointwise vector differences by the reference vector RMS across all 200 samples. A peak can appear correct even if the time series is wrong.

## Matched results

Compare the three original four-second motions. For each, use slides in both directions over 0.2, 0.4 or 0.8 seconds. The illustrative rule requires each error to be at most 5%. Each row below evaluates the **same 18 slides**.

| Correction | Both errors within 5% | Peak passes but vector error exceeds 5% |
|---|---:|---:|
| None | 0 | 6 |
| Exact position and rotation, omit relative movement | 4 | 8 |
| Exact position, velocity, acceleration and rotation | 18 | 0 |
| Synchronized samples, 20 ms half-width | 18 | 0 |
| Position delayed by 20 ms | 12 | 2 |
| Round position to 0.1 mm | 4 | 10 |
| Same rounding, 40 ms derivative half-width | 18 | 0 |

[Summary with nine fixed controls](results/summary.csv). The exact calculation has access to simulation truth. The sampled alternatives estimate angular acceleration from the signed gyroscope trace and relative motion from centered changes in a hypothetical external position track. Wider intervals reduce the amplification of small rounding steps in these smooth cases. They also require more future samples. Their advantage may disappear with abrupt movements or timing errors. These are matched scenarios without prevalence weights. No live sensor rate, resolution or tolerance has been established.

**A useful counterexample.** Use mixed, +5 mm, 800 ms. With positions rounded to 0.1 mm, widening the derivative half-width from 20 to 40 ms leaves peak error at 0.119% while normalized trace error falls from 10.944% to 2.355%. A peak-only test would miss the change in quality.

## What the reference establishes

- [Control reconciliation](results/controls.csv) checks every signed input component across 600 original samples, then 984 feature rows, 3,936 matched comparisons and 288 stability summaries across both channels. [Analytic reference](results/reference.csv) provides angles, rates and accelerations. The functions are a reconstruction of the original generator. They are not readings from a second instrument.
- [A published physical calibration](sources.md) provides a separate comparison of amplitudes and scale, with an unresolved ambiguity about angular excursion and radial amplitude. The reported sensitivity extremes relative to the batch mean would mimic −0.177 to +0.426 mm of apparent radius change on a purely rotational 50 mm component. That thought experiment isolates scale. It does not transfer calibration between instruments.
- The [earlier gyroscope study](../signal_reference/README.md) turned a mount. This experiment keeps orientation fixed and changes its distance from the axis. It tests reconstruction at a chosen point. B01 instead asks what can be inferred from a reduced report. The issue here exists even with every original sample retained.

## Practice and defense

1. Write the four quantities needed to compute the added tangential term for a moving mount. Reproduce the midpoint calculation above. Why is there an error when the angular acceleration is zero?
2. Use the mixed example to decide whether to accept the rounded, narrow-interval trace. Re-evaluate after widening. Which observation would be unavailable at the instant being estimated?
3. Explain how an independent laboratory test could distinguish a timing error from a changing radius. Identify one claim this analysis cannot make.

**Check your reasoning.** Tangential change equals offset × angular acceleration plus twice radial velocity × angular velocity. A moving point can have nonzero radial velocity at zero angular acceleration. Only the wider rounded case meets both limits in the mixed example. A centered difference uses a future sample, 40 ms later for the wide version. An independent bench comparison would need synchronized position and shaft-angle records, a measured fixed-radius reference and known relative offsets, including uncertainty and held-out slide shapes. No wearer, tissue, gravity, measurement noise distribution, hardware drift, clipping or external physical validation is modeled. Avoid medical, body movement or device performance claims.

## Rebuild offline

From this directory, with the surrounding private tree intact, use an unused destination.

```sh
shasum -a 256 -c inputs.sha256
python3 -B replay.py replayed
diff -r results replayed
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

Seven checks include a Cartesian second-difference calculation at all 5,400 placement samples, independent angular integrals, public bench arithmetic, chart points, screen boundaries and byte reconstruction. The numeric tolerances and analytical paths are in [the tests](test_replay.py). The explanatory plot was added after the numerical calculation and uses only its prespecified worked case. Both publication routes remain on hold.
