# OR-01 · Worked checks and repairs

Compare your saved attempt one step at a time. Start with the first event where results disagree. Correcting a single early clock can fix every later row.

## List and first day

There are 200 lists and 1,023 bookings. The 56 lists of length four, 65 of length five and 79 of length six contribute 224, 325 and 474 bookings. With one bed, original recovery times and zero buffer, the first list reads as follows.

| Position | Plan | Candidate | Result | Transfer | Room free | Bed free |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0 | 0 | done | 104 | 114 | 282 |
| 2 | 80 | 114 | done | 282 | 292 | 424 |
| 3 | 160 | 292 | late | — | 292 | 424 |
| 4 | 240 | 292 | late | — | 292 | 424 |
| 5 | 320 | 320 | done | 424 | 434 | 512 |
| 6 | 400 | 434 | cutoff | — | 434 | 512 |

Case two finishes at 114 + 68 = 182. Blocking is 282 − 182 = 100 minutes. Case five finishes at 378 and waits 46 minutes. Blocking totals 146, delay totals 34 and overtime is zero. Recovery continues beyond 480, but room turnover finishes at 434. Three of six bookings complete.

## Full replay

With one bed and zero buffer there are 737 completions, 219 late cancellations and 67 cutoff cancellations. Total overtime is 1,153 minutes. The 7,322 delay minutes divided by 737 completions give 9.93 minutes.

With two beds and a 10-minute buffer, 15 late plus 80 cutoff cancellations give 95. The rate is 100 × 95 / 1,023 = 9.2864%. The score is (222 + 60 × 95) / 1,023 = 5.7889. Against zero buffer the numerator changes by (222 − 329) + 60 × (95 − 119) = −1,547. Dividing by 1,023 gives −1.5122. The approximate interval is −2.2457 to −0.7787.

| Pairing and beds | Best at 15 | Best at 60 | Best at 120 |
| --- | --- | --- | --- |
| Linked, 1 | 25 | 15 | 15 |
| Linked, 2 | 10 | 10 | 15 |
| Linked, 3 | 10 | 10 | 15 |
| Rotated, 1 | 25 | 20 | 20 |
| Rotated, 2 or 3 | 10 | 10 | 15 |

Entries are buffer minutes. For linked times with two beds, the 10-minute option dominates zero because 222 is below 329 and 95 is below 119. The 15-minute option saves another five cancellations but adds 553 overtime minutes. At 25 minutes the fifth scheduled start is 420, so 65 + 2 × 79 = 223 cancellations are unavoidable even before simulating durations.

## New assignment

The 12-minute addition produces 89 cancellations and 386 overtime minutes. Its score of (386 + 60 × 89) / 1,023 = 5.5973 leads the expanded two-bed grid. It beats the 15-minute option on both outcomes, saving one cancellation and 389 overtime minutes. Against 10 minutes it saves six cancellations and adds 164 overtime minutes. The latter pair has a trade-off. A grid winner can change when the grid changes.

## Common problems

- **Case three starts too early.** Turnover begins after transfer. Check whether bed availability entered the formula.
- **Cancellations seem to free a bed.** The original bed release persists until a later case takes that bed.
- **Case six is labeled late.** A start after 410 takes precedence over lateness.
- **The interval differs.** Pair by day, use total differences before dividing and use the sample standard deviation of residuals.
- **Rotation changes daily recovery totals.** Move times across all booked cases before simulating. Include cases that later cancel.

The [policy table](../../../projects/OR-01/results/frontier.csv) contains the original six buffers. The new 12-minute result belongs in your independent extension.

## Comparison check
1. Change schedule buffer from 0 minutes to 5 minutes. Keep one recovery bed and no carryover.
2. unresolved on lines 2 and 3 — 509 − (525) = -16. Interpret as unresolved original bookings.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.