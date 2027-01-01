# Desk start times inside a fixed relief shift

This private exploratory comparison follows the [existing capacity exercise](../capacity/design.md). Its first and last reservations were visible. The local rules below precede the interior timing runs. They are fictional classroom constraints, never service standards.

## Decisions and horizon

Retain the eight initial visits, nine or sixteen early requests plus four late requests. Retain one 120-minute daily relief shift starting at 16:00 or 19:00, a 30- or 60-minute continuous research desk duty inside it, and zero or 120 minutes of terminal outage on the second morning. Use every possible desk start on a quarter-hour grid from shift opening through the last start that fits. The five or seven allowable offsets define 96 fixed schedules when both days use the same offset. Also inspect all 592 ordered start pairs, including those 96 repeated starts. Both times are fixed before the fictional first day. No reoptimization using observed day-one performance.

Keep every inherited dispatch rule, tie break and cost up to hour 48. Observe exactly two days irrespective of unfinished work. Store states at 24 and 48 hours after completed events. No third day, inferred receipts or estimates of future delays. Compare within a stratum of early arrivals, relief start, duty length and outage. No averaging across different workloads. Include both initial visits and new requests in posting and academic denominators. Only new requests contribute placement wait.

## Outcomes and tests of the decision

The primary pair of requirements is average accumulated placement waiting at most 600 minutes per new request with nobody still unplaced at 48 hours, and at least 13 distinct records audited by hour 48. The audit minimum is borrowed from the private committee exercise. The waiting limit is a deliberately invented, round comparison point. Compare feasible counts with the two fixed endpoints, all fixed starts and all ordered pairs. Record separately whether the mean for four late requests is at most 1,000 minutes, and whether all posts are finished. A stricter rule requires both in addition to the primary pair. Include ties at every threshold.

For each stratum and each schedule set report the minimum waiting with the audit floor, the maximum audits with the waiting cap, the minimum waiting with both, and the eligible and stricter counts. Retain blank values if a constrained set is empty. For a feasible representative choose minimum total wait, then fewest unposted files, then most audits and then earliest offset pair. Preserve all nondominated choices for the vector of total wait, late wait, unfinished posts and academic gap, separately among fixed starts and all pairs. A schedule dominates only when no component is worse and at least one improves.

Keep per-group waiting totals and maxima, placement backlog, active visits, departed but not cleaned, clean but not posted, completed posts, audits and teaching, with costs through the cutoff. At each snapshot the first four unfinished categories sum to unposted. Audit gap includes all unposted files and posted files awaiting audit. Explicitly preserve the overlap to avoid double-counting unfinished work. Daily shared charges and visit-linked costs use the preceding model's units.

## Checks

Compare all 32 positive-duty endpoint schedules with the frozen capacity records through hour 48. Inspect individual placement and turnover times, posting, audits, desk, teaching and paid-minute accounts. Require independent verification of the interior timing grid, job eligibility and priority, timing boundaries, subgroup totals, threshold ties, decision counts, dominance and byte reproduction. Reject source drift. This is a deterministic administrative replay, without external evidence or inference about actual operations.
