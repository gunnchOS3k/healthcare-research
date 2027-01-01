# Assessor key · Which part of a stored signal should you request?

1. Report each slot explicitly. Moving a single omission from slot 4 to slot 3 preserves the count but changes the answer. All indices below start at zero. A held record is unresolved.
2. The pooled missing intervals are empty, [20, 60), [20, 60) and [34, 74) respectively. For T150 in the first case either view supplies exactly the readings missing from the other, despite both views individually losing 40.
3. T150 with separate gaps gives 9, 9 and 10 runs. The first gap deletes the complete high run at indices 23–36, while the second deletes 63–76. The pooled vector is `1111111111`. Acting on either individual count as if it proved an omission would be wrong. With shared gaps the runs are 8, 8, 8 for T150 and 7, 7, 7 for both T175 and T206. Counts alone do not force the same recovery choice.
4. For widths 12, 20, 28 the core indices within the slot are 3–8, 5–14, 7–20 inclusive. The possible regions are 2–9, 3–16, 4–23. For T150 with shared loss, unresolved slots 1 and 2 have cores 25–34 and 45–54. A read must start no later than 34 and finish no earlier than 45. No ten-sample contiguous request can do both.
5. Use the following decisions. The cost of holding is zero readings in this exercise.

| Case using trusted cues | Unresolved slots | Shortest read | Budget decision |
| --- | --- | --- | --- |
| T150, separate | none | no read | Release all ten occupied at 0. |
| T150, shared | 1, 2 | [34, 46), 12 samples | Hold at 10. At 12, samples 34 and 45 are 0.870941 and 0.882036. Release all ten occupied. |
| T175, shared | 2, 3, 4 | [32, 52), 20 samples | Hold at 12. At 20 the request hits the three cores at 32, 39–44 and 51. Release all ten occupied. |
| T206, shared | 2, 3 | [48, 60), 12 samples | Hold at 1. At 12, indices 48 and 59 measured 0.649018 and 0.642272. Release `1111011111`, with slot 4 quiet. |

6. T206 has 200 readings under either clock. Under the unguarded uniform assumption, the inferred slot 3 has a retained low core position at index 74, and the inferred slot 4 catches highs from 96 onward. Only inferred slot 2 remains unresolved. A read of [45, 46) returns 0.866693. The result is `1110111111`. Nine is still the correct total. The omission has shifted to slot 3. With the guard restored, the recorded high at index 2 is outside the possible uniform region 3–16. Hold before spending a sample.
7. The T150 shared read leaves 28 readings unavailable. Its value depends on a noisily drawn but tightly bounded waveform, exact cue timings, correct scaling, alignment and verified archive access. A change in scale can make every high disappear and a damaged archive can invalidate the recovery. Independent, time-stamped human or instrument annotations on genuinely separate sequences would be needed for transfer beyond the generator. A corrected digital record cannot establish performance of a real task.

For oral assessment require the learner to name which assumption justifies a low core observation, to prove the two-endpoint minimum and to distinguish held, wrong and exact decisions. A count-only answer on T206 misses the main failure.
