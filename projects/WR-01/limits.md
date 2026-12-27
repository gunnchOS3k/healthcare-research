# WR-01 · Sensor limits card

**Scope.** This fixture describes numerical features of fictional input vectors. It supplies no reading from a person, physical sensor, joint or care setting.

| Feature | What it preserves | What can mislead |
| --- | --- | --- |
| X RMS | Energy along one named axis, expressed as root mean square amplitude | A change of axes can redistribute the same motion across coordinates. The sign is lost. |
| Vector RMS | Overall magnitude across retained samples, independent of fixed axis rotation | Direction disappears. Missing quiet or busy periods change the weighting. |
| Peak | Largest retained vector length | One lost event or one extreme noise spike can dominate. |
| Step RMS | Typical change between samples still 20 ms apart | A frame switch can imitate a jump. Missing intervals remove adjacent pairs. |

**Record with every feature.** Include channel, units, time span, sample rate, coordinate definition, count expected, count retained, valid adjacent pair count, missing intervals and any known frame change. A missing record is different from a measured zero. Mark a step feature undefined when no adjacent pairs survive.

**Outside the fixture.** The ideal lever excludes gravity, sensor bias, hardware saturation, irregular clocks, actual fit, skin movement, joint geometry and movement-linked signal loss. Frequencies above the sampling system's usable range could be misrepresented. Four seconds of synthetic data cannot establish device accuracy, joint range, clinical status or a treatment effect.

**Suggested bench check.** Start with a stationary fixture. Apply known rotations and repeated motions with an independent timing reference. Compare sensor and reference traces before and after deliberate gaps. Check scale, clipping, coordinate changes and timing independently. Freeze acceptance criteria for a defined engineering use before inspecting additional trials.

[Study methods](C01.md) · [Reconstruction guide](learn.md)
