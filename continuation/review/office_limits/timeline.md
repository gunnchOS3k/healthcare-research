# RA-01 · A 30-day startup board

Use the [decision table](results/RA-01.csv) with active versions, zero use-scope delay, target order, no day-9 closure and an extra seat from day 7. Each entry below is one staffed six-hour shift. A dash denotes available but unused time. A blank means no staffed shift. An asterisk marks version two. Read across one block at a time.

| Coordinator | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Permanent | – | – | P01 | P01 | P04 | P04 | P04 | P04 | P02 | P07 |
| Extra | | | | | | | P05 | P03 | P03 | P09 |

| Coordinator | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Permanent | P07 | P07 | – | P01* | P01* | P06* | P06* | P02* | P02* | P02* |
| Extra | P09 | P08 | P08 | – | | | | | | |

| Coordinator | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 |
|---|---|---|---|---|---|---|---|---|---|---|
| Permanent | P10 | P10 | P10 | P10 | P11* | P11* | P11* | P12 | P12 | – |
| Extra | | | | | | | | | | |

## Build each column

1. At opening, replace any changed version. Release its old assignment and retain the old time record. P02 version one gets a single shift on day 9 before replacement on day 10. All three shifts of version two are later required.
2. Check the current copy, use-scope record and routing note together with the original worksheet. A zero document date prevents entry. A file becomes ready on the latest required date.
3. Retain continuing assignments. For each free seat in order, choose the earliest deadline among unassigned ready files, then the smallest packet ID. A temporary seat can take only an entire setup fitting its remaining open shifts. On day 14 only one temporary shift remains. Longer work cannot use it.
4. Record an occupied or idle shift. If the office is closed on day 9 under an alternative setting, pause work and reassess versions on reopening. Record a packet-day of waiting for every eligible version still unassigned, even on the closure day. A closure during ongoing work is an interruption instead.
5. At each original deadline, freeze the current state for that packet. At day 30 separately reconcile the latest version of each packet. A zero finish indicates unfinished, unstarted or retired before completion. Inspect worked shifts and retirement date to distinguish them.

## Balance the work

The permanent worker occupies 26 shifts and the temporary worker seven. Together they use 198 hours, leaving 30 of 228 available hours idle. Retired work includes two shifts on P01, one on P02, four on P04 and two on P09. That accounts for 54 hours. The remaining 144 hours support ten current completions.

P01, P04, P05, P07, P08 and P09 finish on time at their original deadlines. P04 and P09 later lose document readiness on their revised versions. P06 lacks a use-scope record at deadline but its second version completes on day 17. Use [version histories](results/setups.csv) to trace this distinction and [shifts](results/shifts.csv) to check the actual work.
