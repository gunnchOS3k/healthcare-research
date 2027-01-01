# WR-01 • Board discussion · Synthetic exercise
## 1. Decision
Rotate simulated ring sensors and remove parts of the signal. Find which motion measurements still describe the same movement.
## 2. Evidence
# WR-01 · Memo for a simulated motion research team

**Decision.** Retain vector RMS as an intensity summary for the next bench comparison. Pair it with peak, timing and coverage information. Keep raw axes whenever direction matters. Review the signal gap locations before interpreting a short movement.

A quarter turn changed the cycle's angular velocity x RMS by 25% while vector RMS remained unchanged. A brief pulse exposed a different weakness. At equal coverage of 160 out of 200 samples, the maximum peak change was 1.48% with scattered gaps and 94.90% with a single burst. Both median peak changes were zero.

| Pulse angular velocity under a quarter turn | Largest burst change |
| --- | ---: |
| Vector RMS | 79.52% |
| X RMS | 84.64% |
| Peak | 94.90% |
| Step RMS | 99.44% |

Even the smallest of these worst changes is large. If a peak matters, the team needs evidence about whether recording covered the event. An 80% coverage label alone cannot provide it. An abrupt mid-pulse frame change also inflated step RMS by 286.28% with no lost samples.

**Next check.** Recreate the timing with an independent bench reference, inspect raw vectors at frame transitions and compare against the [limits card](../../../projects/WR-01/limits.md). All figures describe simulated movement. No person or commercial sensor was assessed.

[Feature comparison](../../../projects/WR-01/results/stability.csv) · [Methods](../../../projects/WR-01/C01.md)


## Evidence to put on the board
Read vector_rms_dps from lines 2 and 4 of comparison.csv. The values are 108.62780491 and 93.02866099. Change sample retention from intact to phase-dependent loss. Read as vector RMS in degrees per second. This is a practice contrast.

## Cost, distribution and next measurement
Compare storage per trace at the same duration. Which movement loses detail when a long gap covers its peak?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Edge I/O biomedical and physiological research • Biomedical. Intended deliverable — Synthetic inertial traces, feature notebook and sensor limits card. The current exercise is reference + stress test. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.