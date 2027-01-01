# Worked answers · Service recovery

For each stage verify the underlying record or reasoning as well as the total. Save an original attempt before comparing. A separate human reviewer should check the reconstruction and listen to the defense. No assessment of a person has taken place.

## 91 · HC-01

1. A burst can concentrate losses within one report. A spread can affect several reports. Partial thresholds can lead to a different ordering.
2. Only four retained readings constitute a complete report. With three lost readings the [pilot](../../transport/results/curves.csv) gives mean complete counts of 1.5 under Burst and 1 under Spread. Preserve the alignment weights because each nominal start is part of the design.
3. Original final positions are 3, 7 and 11. With twelve grace ticks, deadlines are 15, 19 and 23. Losing positions 1, 2, 3 and 4 leaves R3 intact. R1 needs three retries, R2 needs one.
4. Oldest uses ticks 12 and 13 on positions 1 and 2. Only R3 is complete. Finish sends position 4 at tick 12 and leaves tick 13 unused. R2 finishes five ticks after its original last position. Two reports are complete. [Replay table](results/frames.csv)
5. [168 summaries](results/HC-01.csv) cover 2,016 alignments. For four burst losses with full retention and twelve grace ticks, the twelve starts give 15 initially complete reports. Oldest rescues six and finish rescues nine. Divide 21 and 24 by twelve for means 1.75 and 2.00. Worst counts are one and two. The [curves](results/completeness.svg) show that the distinction depends on loss count.
6. With eight grace ticks R1 is due at tick 11, before the first retry. With twelve the position can be recovered at tick 12. Keeping just the last eight positions leaves 0 outside retention. At six every-second losses there are only two distinct masks across twelve starts. Each occurs six times.
7. Across the twelve four-loss burst cases delay sums rise from 49 to 56 ticks while rescues rise from six to nine. Mean delay per rescued report therefore falls from about 8.17 to 6.22 ticks. Different deadlines, successful retry assumptions or incomplete knowledge of losses could change the comparison.

## 92 · HC-02

1. Queue length records remaining work. It does not reveal which items have waited longest. Equal final totals can hide different service paths.
2. Midday generates 30 initial corrections in a 30-minute outage. Shift change generates 60. Their first-hour scoring cohorts contain 90 and 120 corrections respectively, because six ten-item batches arrive. The last counted batch opens at minute 50.
3. Shift-change front relief supplies 15 + 10 − 5 = 20 places in block one. There are 60 + 10 − 20 = 50 pending. Back relief supplies 15 − 5 = 10 and leaves 60 pending.
4. With oldest first, front relief produces closing counts 50, 35, 20, 15, 10, 5 and 0. Back relief produces 60, 55, 50, 35, 20, 5 and 0. Both clear at minute 70. Oldest-first front relief serves the first twenty initial corrections at minute 10. They were created at minutes −30 through −21, so all twenty exceed 30 minutes. At minute 20 another twenty exceed the target. The last fifteen original items also exceed it at minute 30.
5. [The 96 comparisons](results/HC-02.csv) report 55 late outage and zero late new requests for front relief versus 60 and 20 for back relief. Maximum age changes from 40 to 50 minutes. Total cohort ages are 3,480 and 4,380 minutes. Check the [individual correction log](results/corrections.csv) before equating repeated snapshot counts with distinct people or events.
6. Serving the current batch first under front relief raises the maximum age to 73 minutes. It yields 60 late at 30 minutes and ten late at 60 minutes, compared with 55 and zero under oldest first. When ongoing service equals new inflow, a positive starting queue cannot decline. The pilot records −1 for nonclearance.
7. A useful account pairs time to zero with the complete age distribution and any errors requiring additional review. The invented calendar has no direct evidence of accuracy, staff burden, competing duties or cost.

## 93 · HC-03

1. A repeated revision may seem redundant, but the first site and slot also carry a second revision. Dropping fields can merge distinct events. Leading zeros matter.
2. There are four catalog keys. Two share site A and slot 09. The revision distinguishes them. A conflict concerns two actions for the very same three-field key.
3. Full rows occupy five bytes apiece. For the original four rows the full payload is 20 bytes. Each added copy costs another five. VA uses two bytes per row. The key catalog itself and row boundaries are excluded from this arithmetic.
4. With every key required and four deliveries, each key must appear exactly once. Three revision-one reservations and one revision-two cancellation imply four known actions even without site and slot. With one absence permitted, six additional explanations omit one of three revision-one keys and repeat another. The revision-two key alone is certain.
5. [128 scenarios](results/HC-03.csv) cross two coverage assumptions, two copy switches, two conflict switches and sixteen projections. Under all with no conflict, VA is minimum for the supplied four-row case. Under optional without extra copies, SLVA is required. When a duplicate is actually present and there is no conflict, VA suffices here under either assumption because the five observed rows and duplicate bound constrain the possible sources. Do not generalize from this particular batch.
6. Under all with the opposing action added and no duplicate, the complete row resolves three keys and identifies the conflict. Dropping site, slot or revision resolves only two and leaves two uncertain. Dropping action leaves all four uncertain. Reversing row order makes no difference. [Field-by-field table](message.md)
7. SLVA is the only tested fixed field subset with exact dispositions across all tested conditions. VA relies on stronger side information in the original batch. Whether catalog contents are current, whether distinct deliveries may be missing and whether duplicate counts are bounded require independent evidence. A known conflict still cannot choose which request should prevail.
