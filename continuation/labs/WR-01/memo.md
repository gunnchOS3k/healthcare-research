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
