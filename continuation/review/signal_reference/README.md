# C01 · When a gyroscope turns relative to its mount

Private numerical exercise, 1 January 2027. This work checks published **nonhuman instrument calibration summaries** and then studies hypothetical transfers on fictional angular-rate traces. No ring, person, clinical measurement or new physical instrument was tested.

![Two simulated sources of peak error](results/comparison.svg)

[Practice inputs only](results/inputs.zip) · [Seven stages](learn.md) · [Worked key](answers.md) · [Frozen design](design.md) · [Venue and literature checks](review.md)

## 1 · Can the published summaries be reproduced?

Zhao and colleagues reported two turntable calibrations for each of three navigation systems. We transcribed six gyroscope installation matrices from Table 3 and kept the 24 norm targets from Tables 4 and 5 separate. The coefficients and targets are derived summaries. Raw turntable readings and a new measurement reference for WR-01 are unavailable here. [Original paper, equations 8–21 and section 4.1](https://www.mdpi.com/2072-666X/14/3/697) [Attribution and license](inputs/credit.txt)

|Prespecified interpretation|Within 0.00001 milliradians|Largest absolute difference, milliradians|
|---|---:|---:|
|Right polar factors with small-angle extraction, primary|0 of 24|0.00625746|
|First-order symmetric and skew split|22 of 24|0.00003200|
|Right polar factors with rotation logarithm|0 of 24|0.00625746|

[All 72 comparisons](results/benchmark.csv) · [Coefficients](inputs/coefficients.csv) · [Printed targets](targets.csv) · [Calculation](factors.py)

The primary calculation did not reproduce any target at this strict tolerance. The first-order split was closer, with both remaining differences in system 3's second misalignment result. Its largest absolute component is 11.960368 milliradians from the printed matrix versus 11.960400 in Table 4. Different rounding, intermediate coefficients or conventions remain possible. A separate Gram-matrix calculation reproduced the local polar factors. The difference establishes neither how the authors implemented their method nor an error in the paper. The three calculations reuse the same six matrices. Their comparison gives no estimate of physical accuracy.

## 2 · What survives a changed calibration?

The [12 transfer calculations](results/transfer.csv) assume calibration two defines the ideal instrument mapping. Applying calibration one's rotation alone preserves the same magnitude error bound as leaving readings uncorrected. The rotation can still improve directional agreement. For system 3 the largest fractional magnitude error is about 0.1091% for both methods and about 0.00204% when applying the entire previous matrix. These are algebraic worst cases for assumed linear maps. They cannot be transferred as accuracy specifications to wearable hardware.

## 3 · What if the mount itself turns?

[720 simulated cases](results/C01.csv) · [24 indistinguishable pairs](results/twins.csv) · [492 original gyroscope controls](results/controls.csv)

Select motion, system, mount, correction and gap. Each trace lasts four seconds with samples every 20 ms. The rapid relative turn covers 90° in 0.4 s. Even with perfect coordinate alignment and the current calibration, the instrument registers that added angular rate. Tracked uses the simulator's true motion of the mount to remove it. This is an ideal comparison.

|Fixed settings|Change|Reported peak in °/s|What changed|
|---|---|---:|---|
|Cycle, system 3, fast, intact|Current to tracked|353.43 → 171.55|Removing relative turn corrects the false crossing of 200.|
|Pulse, system 3, aligned, current|Intact to center gap|421.12 → 20.83|Forty missing observations hide the peak.|
|Cycle, system 3, aligned, intact|Raw to rotation only|171.41 → 171.41|Vector error falls from 1.484 to 0.151 °/s despite the unchanged peak.|

A stationary body with a moving mount and a turning body with a fixed aligned mount can yield identical three-axis observations. The rapid motion example admits body peaks of zero and 353.43 °/s even before any data loss. That ambiguity follows from the measurement equation. It is separate from the [C02 timing exercise](../movement_tasks/README.md), which asks whether different frequencies fit the retained observations. The [earlier gap exercise](../signal_gaps/README.md) asks what can be said about unsampled peaks. Neither a turntable matrix nor the tracked control establishes a real speed-change bound for those gaps.

### Reading the columns

Peaks, root mean square magnitudes and vector errors are in degrees per second. True peak uses the intact body trace. Retained peak uses the same body's available samples. Estimated peak comes from the modeled sensor and correction. Loss, mount and calibration terms add to total peak error in the specified order. They need not be separately identifiable in an actual recording. Vector RMSE is the root mean squared length of the three-component error over available samples. Above means strictly above 200 °/s, an arbitrary classroom threshold. Wrong side compares with the complete body trace. Small numerical residuals below 5 × 10⁻¹¹ are displayed as zero.

## Reproduction and limitations

Use Python 3.10 or later, standard library only. Run in this directory with a destination that does not yet exist.

```sh
shasum -a 256 -c freeze.sha256
python3 -B run.py --output fresh
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
```

[Nine checks](checks.log) cover the independent series solution, Jacobi spectral limits, exact decimal example, all earlier gyroscope and 123 native controls, angular-rate derivative, retained-vector identities, paired signals and byte reproduction including the archive. [Test methods](test_signal_reference.py) · [Offline runner](run.py)

The transfer is hypothetical. Calibrations from navigation systems do not measure finger mounting, bandwidth, drift, slippage, signal timing or saturation. Earlier paper and fixture values were visible. The alternatives were fixed before executing this analysis. A real bench evaluation needs synchronized independent body and mount references, known motion over several axes and rates, repeated mountings, separate calibration and evaluation runs, and tolerance and uncertainty rules set before collection. No clinical interpretation or external validation follows.
