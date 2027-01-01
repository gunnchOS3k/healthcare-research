# Timing and task reconstruction · Private exploratory protocol

All source pilot tables were already available. Preserve the original results. Recalculate the three original tables and all three corresponding per-trace logs following the existing synthetic pilot rules. Use only their existing dimensionless fictional signals and labels. Predictions must never use identifiers, their order, source labels or source pace/range groups as features. Group and score after processing. No real device, observed person, clinical interpretation, fatigue measure, accessibility finding or authorization to act.

## 79 · WR-02 · Equal retained counts, different timestamps

Each of 40 traces contains 320 readings at 80 samples per second. Select four seconds at a nominal 8, 16 or 40 readings per second. Base index for reading j is j × 80 / rate with j starting at zero. In regular sampling keep that index. In stagger sampling use one original tick later for odd j. In sparse sampling shift only positions j equal to 2 modulo 4 one tick later. All choices remain inside the original array.

Use no loss, retain even j only, or remove the central two nominal seconds. Never renumber after a gap. For identical retained values compare projecting at actual selected times with incorrectly using their original regular slots. Search the same quarter-Hz grid from 0.25 through 19.75 in every case, deliberately allowing unresolved aliases at slow rates. Subtract the retained mean and square the absolute complex projection. Round to eight decimals before finding all maximizing bins. For control projections only, retain the original narrower nominal grid and earliest tie rule.

Report unique recoveries within 0.25 Hz inclusive, unique errors and tied maxima as mutually exclusive outcomes. Also report whether a tie contains a candidate in tolerance. Compare both the original smaller-frequency tie break and an explicit abstention on any tie. Preserve every candidate list and retained count. Plot frequencies and coverage. A unique maximum under these artificial time grids does not establish uniqueness of a physical signal.

## 80 · WR-03 · Can two repeats agree and still both fail?

The same 240 scripted 20 Hz traces are replayed twice. Multiply every sample by a fixed gain of 1, 0.8 or 0.65. Drop consecutive positions of width 0, 1 or 2 in each ten-sample block. Repeat A starts its loss at offset zero and B at offset five. Keep the missing mask distinct from amplitude. The script's speed and event count are unchanged. Neither replay is an independent acquisition.

Count contiguous high runs strictly above 0.5. Split treats a missing reading as a break. Bridge joins two high neighbors only across one or two missing samples, with no measured low sample in between. No extrapolation beyond observed endpoints. Report ten runs as complete, nine as omission and every other count as unresolved. Preserve false omissions and missed omissions separately from unresolved. Count recovery means the reported count exactly matches truth.

Within each speed stratum report both counts correct, exactly one correct, both wrong with equal counts, both wrong with differing counts, agreement on exact counts, absolute count difference, and per-replay classifications for the same 60 scripts. Report both-correct out of all scripts and by known complete or omitted status. No filtering of adverse or unresolved cases. Compare split with bridge on identical masks. Provide a repeatability protocol and per-trace audit.

## 81 · WR-04 · Finite confirmation window

Use all 240 40-sample windows at 50 milliseconds per sample. The first sample at or above threshold 0.45 or 0.75 opens a confirmation attempt. Compare response windows of 350, 500 or 700 milliseconds measured from this sample, inclusive and truncated at the last retained reading. Allow a single attempt per trace, no late restart. Compare repeat, hold3, hold5, either3 and either5. Repeat requires another high following at least two consecutive low samples. Hold requires three or five uninterrupted high readings beginning at the first crossing. A broken initial hold cannot restart. Either accepts the first qualifying path. No automatic confirmation from an elapsed timer.

Within each amplitude range tabulate intended activations, missed intended windows, idle activations, correctly inactive windows, no attempt, unresolved attempts, and accepted path. Report average latency on successful intended traces from sample five only. Count above-threshold readings through a decision or cutoff and new high runs as exposure proxies across all intended traces, including misses. Undefined successful latency is −1. Compare with the original unbounded confirmation controls separately. A local step-through prototype may simulate the same logic, allow cancel and a separate non-gesture rehearsal, and issue no external commands. No real user experience measured.

## Verification and boundaries

Freeze this design and input digests before extension calculations. Verify pilot controls and compare new results against independent projections, direct run counting, boundary tests and a separate browser-logic replay. Retain input-only exercises with opaque reordered IDs. Preserve the mapping and answers outside the learner archive. Verify exact regeneration. Any empirical study or new collection would require separate evidence, human review and authorization.
