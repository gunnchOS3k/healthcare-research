# DH-01 / F01 · Can shorter pauses protect both deadlines?

Private administrative exercise, 1 January 2027. No personal records or actual monitoring. The comparison extends the [earlier logger and workload test](../../extensions/tech/README.md) with a deadline for competing work and a single-reviewer time limit. The packet cutoff stays at 95% and all missing windows remain in the denominator.

**With 120-second competing assignments, two-minute reviews can meet both deadlines in every scripted phase if assignments can pause every 30 seconds and each restart takes five seconds.** The worst competing completion then has just five seconds of margin. At a 15-second restart, the review results look unchanged while 18 competing assignments miss their deadline.

## Timing and burden

A review batch becomes available at its last minute endpoint and releases all its slots together. Each held slot must finish within 180 seconds of its own endpoint. Each competing assignment arrives every six minutes from minute 6 to minute 60 and is due 360 seconds later. Every scenario accepts an hour of arrivals, drains by second 3960 to pass and has a separate 3600-second ceiling on active work. One reviewer preserves order in each queue. Review priority chooses available batches before the next competing fragment. Only interrupted assignments incur a restart. All clean batches are processed.

Each row below covers 60 circular phases of the same mixed loss trace. The denominators are 720 held minutes and 600 competing assignments per row. Times are seconds. Maxima need not occur together. These are deterministic counts with no sampling interpretation.

| Width, minutes | Rule for 120-second assignments | Phases meeting all limits | Late held minutes | Late assignments | Worst held delay | Worst assignment delay | Most active time |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Original arrival order | 60 | 0 | 0 | 170 | 150 | 2700 |
| 2 | Original arrival order | 0 | 310 | 0 | 255 | 120 | 2250 |
| 2 | Review priority, no pauses | 10 | 90 | 0 | 210 | 195 | 2250 |
| 2 | Review priority, 60-second checks, 5-second restart | 50 | 18 | 0 | 185 | 275 | 2260 |
| 2 | Review priority, 30-second checks, 5-second restart | 60 | 0 | 0 | 160 | 355 | 2270 |
| 2 | Review priority, 30-second checks, 15-second restart | 50 | 0 | 18 | 160 | 375 | 2340 |

Taking 2270 active seconds against the one-minute arrival-order comparator's 2700 leaves at least 430 seconds less active work in this particular grid. It also increases the longest observed delay on competing work from 150 to 355 seconds. An elapsed clock, paid hours, task quality and actual adoption are different outcomes. In the one-minute priority case, 30-second checkpoints with five-second restart leave 36 assignments late despite meeting every held deadline. More interruption opportunities can disadvantage other work.

## Which failures could a different order fix?

The [perfect-foresight calculation](results/oracle.csv) retains both within-type orders and permits deliberate waiting. With no restart cost, the earliest feasible finish after i review batches and j task fragments is sufficient. To extend a prefix, wait for the next job's release, add its work and reject any completion beyond its deadline. Of the two possible predecessors keep the earlier valid finish. An earlier state can wait to match a later one. Include the active budget separately since work is fixed when restarts cost zero.

With two-minute reviews and 120-second indivisible tasks, just 30 of 60 phases have any feasible ordering. With 60-second checkpoints the ideal bound rises to 60 of 60, yet the simple priority rule with zero restart passes 50. That gap is a scheduling question. An ideal order may depend on unseen future arrivals. No tested four-minute policy passes all phases. A held first slot in a full four-minute batch already waits 180 seconds before any service.

**At 240 seconds per competing task, none of the three review widths can meet all obligations in any phase.** For two-minute batches, total initial active time is 3450 seconds, below the hour budget. Local overload still prevents timely completion. At phase zero, task 5 requires 240 seconds between seconds 1800 and 2160. Reviews 16 and 17 are released at 1920 and 2040 and due by 2040 and 2160. Each needs 75 seconds. Together the three obligations require 390 seconds inside 360 seconds. No reordering or free interruption can supply the missing 30 seconds.

[Additional interval check](demand_windows.csv) was developed after examining the grid. [The diagnostic](capacity.py) searches candidate windows from release and deadline endpoints. It counts only work released at or after the start and due at or before the end. A positive excess proves an overload even if all work is divisible and either order can change. For the two-minute 240-second case the largest such excess per phase ranges from 10 to 105 seconds. Every phase at every width in the heavier case has a positive witness. A nonpositive result does not certify the more constrained schedule.

## Evidence and replication

- [Frozen plan](design.md), [input hashes](freeze.sha256) and [local timestamp](frozen.txt) precede execution. The freeze is local. Earlier evidence was known. The post-run interval check is a separate explanation.
- [Simulator](timing.py) independently reconstructs all 180 selected no-contention mixed reference sessions and reproduces the [27 earlier aggregate rows](results/controls.csv) byte for byte. True times drive the new comparisons. No correction for measured clock drift was attempted.
- [All 48 summaries](results/summary.csv) and [2,880 phase records](results/phases.csv) include assignment and review breaches, drain and labor. The checkpoint equals task length for indivisible work. The oracle column always assumes zero restart cost. [Four phase-zero traces](results/examples.csv) give one record per review or fragment. Start precedes any restart charge. The review deadline is the earliest held deadline or the final drain target for a clean batch. Task fragments share their assignment deadline.
- [Nine automated checks](checks.txt) include per-phase clock accounting, tiny exhaustive merges, a reverse latest-start calculation for all 1,080 ideal bounds, interval overload checks and byte reproduction. [Test code](test_timing.py), [reconstruction exercise](learn.md) and [answer key](answers.md) support an independent human attempt. No such attempt is claimed.

Run from this folder using the Python standard library. Local version 3.14.7. The final two commands are optional exports to new paths.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B timing.py fresh
python3 -B capacity.py fresh-windows.csv
```

## What remains unknown

The two deadlines, restart costs and ability to suspend tasks at precise checkpoints are assumptions. No test establishes that interruption is permissible, preserves accuracy or fits real schedules. The repeated trace omits simultaneous streams, unrelated interruptions, variable setup, recovery from errors, protected breaks, handoffs and next-hour carryover. Before a real implementation, obtain appropriate approvals, validate independent clocks and expected slots, observe actual service and restart times, and have staff assess interruption safety, task completion quality and missed obligations in both queues. The earlier human review, publication and authorship requirements remain open.
