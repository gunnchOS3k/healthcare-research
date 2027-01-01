# WR-03 · Synthetic repeatability worksheet

**Question.** With the underlying script fixed, can moving a short missing segment change an apparent omission? Preserve all 240 source traces. A comparison unit is a pair of masked views of the same trace. Each nominal pace group contains 30 complete and 30 omitted scripts.

1. Start with WR-03/signals.csv from [the blind kit](Practice.zip). Verify a zero-based, consecutive sample index for each opaque ID. Keep the order of samples. Avoid using the ID, length or pace to estimate count.
2. Replay every trace at 100%, 80% and 65% of recorded amplitude. For each, delete zero, one or two values per ten. In view A delete from position 0 and in view B from position 5 in each group of ten. Keep missingness explicit.
3. Treat only observed values strictly above 0.5 as high. Count each uninterrupted high run. Compare splitting at every gap to bridging at most two consecutive missing indices between observed high endpoints. Neither method may join across a measured low reading. Never extrapolate at either boundary.
4. Freeze both raw counts before opening the separate [key](scoring_key.csv). A count of nine declares an omission and ten declares completion. Every other count is unresolved. Score by project and opaque ID. Limit group labels to post-processing.
5. For each setting count paired outcomes in four exhaustive classes. Both counts equal truth, one equals truth, equal counts both wrong, or different counts both wrong. Verify these sum to 60 in every reported pace group. Count the first plus third classes to measure exact agreement. Average the absolute difference in counts across the same 60 pairs.
6. Check unresolvable cases and false or missed omissions per view separately. A script can be unresolved in both views even when the raw counts differ. Include such pairs in the denominator. Report both-correct separately for known ten and nine.
7. As a negative control verify that width zero leaves the two views identical. As a challenge inspect pairs that agree with each other and disagree with truth. Repeat on another pace without changing the method.

**Worked boundary.** A high, a missing sample and another high give two runs when split and one when bridged. Replace the missing sample by a measured 0.5 and both methods yield two. The method depends on the presence of a recorded missingness flag.

**Scope.** The [original controls](../../movement/results/WR-03.csv) compare template count and two pace measures at full amplitude. An arbitrary target of ten gives the counting method prior information. The extension measures robustness to one synthetic recording process. It cannot estimate reliability across people, settings or independent sessions. A future study would require unseen recordings with independent labels, a collection protocol, justified outcomes and human oversight.
