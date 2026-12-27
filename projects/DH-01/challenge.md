# DH-01 · Independent review schedule assignment

Start from a blank sheet or script and the supplied inputs. Keep your initial prediction. Do not inspect the solution until you have recorded an auditable result.

## First rebuild the original experiments

Use [the 12 one-minute windows](windows.csv) to compare one- and four-minute reviews with zero processing time. A window passes if received packets meet or exceed the stated percentage of its expected count. Keep missing readings separate from valid zeros. Record which minutes are held, review count and mean and worst delays at 90% and 95%.

For the hour-long exercise start with 60 expected packets in each minute. Create five separate traces with the following changes.

- Clean. No losses.
- Scattered. Remove minutes 1, 11, 21, 31, 41 and 51.
- Burst. Remove minutes 1 through 6.
- Partial. Keep 55 packets in each scattered minute, all rows present.
- Mixed. Apply the burst and keep 55 packets in minutes 31 through 36.

Rotate each pattern through all 60 possible shifts with wraparound. Compare review groups of 1, 2 and 4 minutes, 90% and 95% thresholds, and setup times of 0, 15 and 45 seconds. Restore absent windows as empty. Each batch takes setup plus 5 seconds per scheduled minute and 25 extra seconds per held minute. Apply the single-reviewer timing rules below. Compare active work, mean lag, maximum held lag, fraction of held windows delayed over 180 seconds, and time past session end. Report an undefined fraction for groups without holds. Save the unshifted burst timeline at 95% and 45 seconds of setup for all widths.

## Apply the method to a new seven-minute session

A fictional research team ends a trial after seven minutes. It expects 60 packets per minute. Its inbound log contains only the following records. A missing row represents a lost whole window.

| Minute ending | Received |
| --- | ---: |
| 1 | 60 |
| 2 | 55 |
| 4 | 57 |
| 5 | 56 |
| 6 | 60 |
| 7 | 0 |

At least 95% of packets must arrive. Compare widths of one, two and three minutes. A single reviewer spends 20 seconds opening a batch, five seconds per expected minute in it and 25 extra seconds per held minute. Work cannot begin before the last expected window of a batch closes or the previous batch finishes. Close a partial final batch at session end. All windows in a batch finish together.

Choose the least active work that completes every held review within **120 seconds** of its minute end. The target is hypothetical. Count an exact tie with the deadline as on time.

## Hand in

1. A full minute-by-minute input ledger. Show the difference between a missing row and a row containing zero packets. Explain why each has the same disposition here.
2. For every policy, provide a batch timeline, individual delays, total active seconds, number of reviews, worst held delay, late count and post-session overrun.
3. Repeat the decision at a 110-second deadline. Predict the effect of a 90% completeness rule separately. Which trade-off would you discuss with a data steward?
4. Write a 150-word memo and a test that would catch a missing final partial batch. Explain one situation in which the lowest event count would mislead the team.

For an extension, double the setup time while leaving the 120-second deadline fixed. Identify where a queue first forms and why this can change the recommendation. Save all versions, including any failed checks.
