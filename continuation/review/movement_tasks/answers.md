# Worked key · Movement scripts

Compare each stage with a saved trace, calculation or oral explanation. Reproduce any missed stage with a different setting before seeking a separate human assessment. The trace names below refer to the masked practice files. Join on project and trace together.

## 79 · WR-02

1. At regular times j/8 the angles for frequencies 3 and 5 sum to 2πj. Cosines match and sines have opposite sign. Squared projection lengths match even on the same noisy observed values.
2. First six original indices at nominal 8 Hz are 0, 10, 20, 30, 40, 50 for regular timing, 0, 11, 20, 31, 40, 51 for stagger and 0, 10, 21, 30, 40, 50 for sparse.
3. Full selection has 32 readings. Central deletion removes j from 8 through 23 inclusive. Alternating loss keeps even j only. Each has 16 retained readings. Actual times differ from regular slots by 1/80 second only where a shift survives.
4. T022 has known frequency 3 Hz. Regular sampling gives maxima at 3, 5, 11, 13 and 19 Hz. Choosing the lowest happens to recover the label while hiding four alternatives. Keep all maxima when deciding whether to report a unique frequency.
5. [54 decisions](results/WR-02.csv) combine three rates, three patterns, three masks and two clocks. With staggered 8 Hz data and no loss the actual clock gives 40 unique correct estimates. The nominal clock gives 40 ties, eight correct if forced to the smallest frequency. The readings in each pair are identical.
6. The central gap leaves shifted and unshifted samples and retains 40 unique correct results. Alternating loss removes every shifted position and gives 40 ties. With sparse shifts and no loss there are 32 unique errors. For example T008 has true frequency 3 Hz but the only largest candidate is 13 Hz.
7. Report the actual selected times and the candidate list before any point estimate. These noisy scripts use single programmed oscillations. They do not establish general recovery, sensor validity or a clinical interpretation.

## 80 · WR-03

1. A missing reading inside a high run may split a single pulse into two counts. The same gap between pulses may make no difference.
2. At width two A misses 0, 1, 10, 11 and so on. B misses 5, 6, 15, 16 and so on. The A and B rows use the same stored waveform and gain. There are no independent sessions.
3. Two highs separated only by missingness can be bridged. A measured 0.5 is low and prevents bridging. At a trace boundary no pair of observed high endpoints is available.
4. T150 has ten true pulses at usual pace. At full gain and width two the split method produces 20 and 20. Exact agreement is one, the absolute difference is zero and neither count identifies the correct class.
5. The [paired table](results/WR-03.csv) has 72 settings with 60 scripts each. Under that split setting 57 pairs agree incorrectly and three disagree with both counts wrong. Both views are unresolved on all 60. With bridging all 30 complete and 30 omitted scripts recover in both views.
6. At usual pace, 65% gain and width two the bridge has 52 both correct, five with one correct and three with equal wrong counts. At fast pace it has 56 both correct and four with one correct. T065 has ten pulses with A reporting ten and B nine. With loss width zero the masks coincide at every gain.
7. Shorter pulses provide fewer samples in which an above-threshold reading can survive. Independent acquisitions and separate timing labels would be needed to estimate repeatability outside the stored scripts. The exercise cannot score rehabilitation progress.

## 81 · WR-04

1. Requiring another high after a quiet interval can suppress isolated idle peaks but can also miss a single intended pulse.
2. A first high at sample 5 opens cutoffs at indices 12, 15 and 19 for windows of 350, 500 and 700 ms. Stop earlier if the trace ends. A value exactly at threshold counts as high.
3. A high, two lows and another high qualifies as repeat. Only one low does not. A high, low and three highs in a row cannot satisfy the initial hold. Another rise after the deadline cannot open a second attempt.
4. For T102 at 0.45 the first high is at 5, the first three readings of that run are high and the second run starts at 15. Repeat expires at 350 ms but succeeds at the inclusive 500 ms limit. Either3 confirms at index 7, for latency 100 ms from sample five.
5. [60 settings](results/WR-04.csv) each have 60 intended and 60 idle traces. With smaller amplitudes, threshold 0.45 and 500 ms repeat gives 40 activations, 20 misses, seven idle activations and 53 correct inactive windows. Either3 gives 51, nine, 23 and 37 respectively. Intended successes average 492.5 ms and 164.705882 ms. These means use 40 and 51 successes.
6. At threshold 0.75 no smaller-amplitude intended trace activates in the 500 ms comparison, so average latency is undefined and coded −1. A manual confirmation path needs its own testing. Use [the prototype](prototype.html) to check cancel, reset and separate button rehearsal.
7. The additional hold path changes intended high-sample counts from 248 to 166 and high runs from 102 to 70 in the smaller-amplitude comparison. Earlier stopping can produce lower totals. No voluntary effort, access needs, user preference, safety or real command behavior can be inferred.
