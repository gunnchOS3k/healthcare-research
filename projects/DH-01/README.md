# DH-01 · When should someone review motion data?

**Implementation pilot · Synthetic telemetry only.** Decide how a research coordinator should review data quality after a fictional Edge I/O session. There is no connection to a device, patient record or alert service.

## Read the trace

[Each row](windows.csv) ends one minute of a 12-minute session. A mock transmitter expects 60 packets per minute. The final column is the mean absolute angular speed for a single axis over received packets, in degrees per second. Packet cadence is a teaching choice, not a sensor specification. Zero is a recorded value. A blank at minute 7 means no measurements arrived.

**Procedure.** Expect all twelve slots even if empty. Accept a slot when at least 95% of its packets arrived. Otherwise hold it for investigation, retaining the reason and original counts. Review each slot immediately at close or review in groups of four at minutes 4, 8 and 12. Lag equals review time minus slot end, excluding staff processing. Run `python3 scripts/pilots.py` from the root to reproduce [both thresholds](results.csv).

| Mode at 95% | Reviews | Held minutes | Mean lag | Worst lag, any slot | Worst lag, held slots |
|---|---:|---|---:|---:|---:|
| Immediate | 12 | 4, 7, 8, 12 | 0 | 0 | 0 |
| Four at once | 3 | 4, 7, 8, 12 | 1.5 min | 3 min | 1 min |

**Recommendation for the mock lab.** Batch retrospective reviews only if a three-minute worst case is acceptable. At 90%, minutes 8 and 12 now pass even though no new packets arrived. Retain a separate missing-data log. Fewer review events do not establish lower staff time. This trace says nothing about clinical response or movement disorders.

**Implementation handoff.** An engineer verifies sequence counts and timestamps, a coordinator reviews held windows, and the analyst reports exclusions alongside retained data. Stop the mock import for impossible counts or an absent time slot. Keep the exercise offline. No auto-filled zeros or export to an EHR. Review [Bosch motion capabilities](https://www.bosch-sensortec.com/en/products/motion-sensors/imus/bmi270) and [HL7 Observation missing values](https://www.hl7.org/fhir/R4/observation-definitions.html) before WR-01 and HI-05. The CSV is not a FHIR implementation or a hardware validation.

**Independent exercise.** Move the lost window from minute 7 to minute 5 by swapping packet counts and values. What happens to the worst delay for held data? Verify in a copy. Sketch the message you would show a coordinator and name one reason a seemingly complete window might still be unreliable.

## F01 · Proposed protocol, unreviewed

Compare review counts, detection lag and retained windows under one-, two- and four-minute batches. Predefine random and burst gaps, out-of-order arrivals, clock drift and missing whole windows. Hold the same trace across modes. Report loss by time and failure type. Include a sensitivity grid over thresholds and review costs. A later usability study would require a separate design, appropriate review and consent. No claim of feasibility in practice follows from this trace.
