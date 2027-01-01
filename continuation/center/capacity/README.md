# When the relief coordinator also covers the research desk

**Private administrative simulation · version 1.** Moving a two-hour relief block from 16:00 to 19:00 reduced combined placement waiting in all 20 distinct comparisons. The reduction ranged from 1,110 to 4,545 minutes across a whole fictional queue. The later start left one to four additional files unaudited at hour 48 in 14 comparisons. The other six had the same audit gap. Ten comparisons avoided a third paid day. All of these counts exclude the four repeated zero-duty comparisons. The two supplied request sequences give no estimate of how often any outcome would occur elsewhere.

**Decision exercise.** If both objectives matter, specify how many unfinished audits the office may carry and how it will fund the remaining work before choosing a relief time. Here the operating day counter stops when posting is complete. A smaller total bill can reflect less academic work delivered. No amount has been set aside to clear outstanding audits.

## Trace one room through a change of schedule

Take 16 early requests, four late requests, no outage and the first 30 minutes of relief protected for the research desk. Compare `16-16-first-30-0` and `16-19-first-30-0`. Both policies fund ten office hours per day and share a single terminal.

| Measure | Relief at 16:00 | Relief at 19:00 | Later minus earlier |
|---|---:|---:|---:|
| Early group waiting, minutes | 10,125 | 7,335 | −2,790 |
| Late group waiting, minutes | 4,980 | 3,810 | −1,170 |
| All new requests waiting, minutes | 15,105 | 11,145 | −3,960 |
| Requests unplaced at first midnight | 12 | 8 | −4 |
| Unposted records at 48 hours | 7 | 0 | −7 |
| Unaudited records at 48 hours | 12 | 15 | +3 |
| Teaching sessions at 48 hours | 2 | 2 | 0 |
| Spending through 48 hours | $2,227 | $2,208 | −$19 |
| Paid days | 3 | 2 | −1 |
| Audits by stop | 28 | 13 | −15 |
| Spending by stop | $3,265 | $2,208 | −$1,057 |
| Maximum interim cash need | $1,465 | $408 | −$1,057 |

1. Filter [episodes](results/episodes.csv) to room 6. The initial record I06 finishes cleaning at minute 1,080, exactly 18:00. With the earlier schedule there is no time to post before close. Posting ends at 1,935, or 08:15 the next day. E09 arrives at minute 780, takes room 6 at 1,935 and waits 1,155 minutes.
2. Filter [office work](results/office.csv) to the later start. Desk duty occupies minutes 1,140–1,170. E02 and E03 post before I06, whose posting ends at 1,215. E09 can enter at 20:15. Its wait falls to 435 minutes. A different request, E07, waits 180 minutes longer because its placement moves from 1,005 to 1,185. The aggregate conceals this loss.
3. On the later schedule, the first [paid day](results/daily.csv) uses 180 minutes for posts, 150 for audits, 60 for teaching, 30 for desk duty, 30 for break and 150 for idle time. These sum to 600. Cleaning has a separate 960 paid minutes and consumes 630 on 14 jobs.
4. Use the [group account](results/groups.csv). On that later schedule $176 initial, $128 early and $20 late sum to $324 in direct charges. Add two days of $897 shared charges and $90 once for $2,208. With $1,800 opening cash, $408 is needed before the $1,200 and $1,600 receipts on days 30 and 31. Settled cash is $2,392. The model never adds a fictional loan to cash.
5. Explain the $1,057 difference. Through hour 48 the later schedule uses one extra kit and three fewer audit fees, giving $5 − $24 = −$19. The earlier schedule then incurs $1,038 on day three. On that day alone it also delivers 12 audits, one teaching session and 30 minutes of desk duty. The two final bills buy different amounts of work.

## Reconstruct a deadline independently

Hide the answer below. Keep the [rules](design.md) open. Both cases use nine early arrivals, relief at 16:00, 30 desk minutes and no outage. Move desk duty from the first to the last half hour.

1. Draw a line from 2,400 to 2,520, the second day's relief block. Mark each 15-minute boundary. Shade the reserved half hour in each version.
2. The last file L20 is clean at 2,475. In both versions an uninterrupted audit runs from 2,460 to 2,490. All prior posts are complete at 2,490. Mark the earliest possible post for L20, including a new day if necessary. The regular office opens at 08:00.
3. Predict how many more paid days the second version will use. Decide whether a posting delay must change total placement waiting if every arrival has already entered.
4. Use the daily records to reconstruct the third day's cost and the net change in total costs. Compare your calculations against the row for contrast `last` and setting `9-16-last-30-0` in [differences](results/differences.csv).
5. Give a one-minute defense of a schedule choice. Explain why hourly pay alone cannot settle it. State what administrative evidence or permission you would need before testing the scenario outside this exercise.

<details>
<summary>Check your reasoning</summary>

With desk duty first, posting runs 2,490–2,505. With desk duty last, the terminal is reserved from 2,490 through close. Posting resumes at 3,360 and ends at 3,375. That is 870 minutes later. Both queues have already placed everyone and record 5,790 waiting minutes. Only the second case needs a third paid day. It consumes $897 shared costs, four $8 audit fees, one $40 teaching fee and no kits, or $969. The first two days differ by another $8 from an additional audit. Total spending rises from $2,197 to $3,174. A defensible explanation identifies the extra delivered work, the stopping rule and the assumed availability of the coordinator. Local checks would need authorized, appropriately governed timing observations, actual wage rules and agreement about duty deadlines. No such validation or permission is recorded here.

</details>

## Reproduce and inspect

From this folder use Python 3.9 or later with the standard library. Use a new or empty directory for separate output.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py /path/to/new/output
shasum -a 256 -c proof.sha256
```

[Design](design.md), [freeze time](frozen.txt) and [input fingerprints](inputs.sha256) precede this run. [Checks](checks.txt) include exact comparison to four inherited reference paths, equivalence of duplicate orders, an independent quarter-hour priority reconstruction, earliest placement and cleaning, accounts, invalid settings, rejection of changed files and byte-for-byte replay. The earlier 256 and 32 cases stay separate. The inherited post rule is a fictional administrative dependency. No real service standard, patient outcome or safety conclusion follows from this simulation.

| File | Unit and interpretation |
|---|---|
| [Scenarios](results/scenarios.csv) | 48 rows. Split setting at hyphens into early count, relief hour, desk order, desk minutes per day and second-day outage minutes. Select only first order at zero burden to retain 40 distinct scenarios. |
| [Differences](results/differences.csv) | 72 rows, each setting minus comparator. Later means 19:00 minus 16:00. Last means desk last minus first at positive burden. Burden means positive minutes minus zero at the same order. |
| [Episodes](results/episodes.csv) | 1,176 visits. Times are absolute minutes from the opening midnight. Start and clean mark the cleaning interval. Release equals completed post. |
| [Office](results/office.csv) | 2,239 tasks. Empty visit denotes desk duty. End is exclusive. Fees also appear in direct totals. |
| [Days](results/daily.csv) | 116 paid days numbered from zero. Receipt day equals posting day plus 30. Nonworking time on the clock includes break, outage and idle minutes. |
| [Groups](results/groups.csv) | 144 rows. Initial, early and late refer to arrival timing. Costs include only kit, teaching and audit charges attributable by visit. The groups give no demographic information. |

In the scenario table `desk_min` and `terminal_min` accumulate across paid days. The latter includes the desk. `academic_gap_at48` counts all visits without an audit at 48 hours including those awaiting posting. `authorization_hold_min` is the sum of release minus clean over all visits. These minutes need not equal the total waiting time of new arrivals. The charge fields use whole fictional dollars. All totals without a 48-hour suffix run to the end of the final paid day except subsequent receipts and settled cash.
