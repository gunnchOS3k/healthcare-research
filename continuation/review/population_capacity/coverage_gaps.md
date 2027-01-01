# SP-04 · Who loses the late shift?

[Scenario table](results/SP-04.csv) · [Task log](results/tasks.csv) · [Fictional source schedule](../../populations/SP-04/inputs/schedule.csv)

Use the 84-day schedule with listed absences and no added documentation. Each shift has its own workers. All tasks are administrative, indivisible and processed in original ID order within a list. The pilot drops unmatched tasks at the end of each shift. The two handoff policies instead allow unassigned early tasks to compete for late capacity at ten extra minutes per accepted transfer. Unsuccessful attempts cost zero in this exercise.

| Scheduled early / late | Late desk order | Days with gaps | Early gaps | Late gaps | Total gaps | Uncovered task minutes |
|---|---|---:|---:|---:|---:|---:|
| 3 / 1 | No handoff | 70 | 45 | 159 | 204 | 8,745 |
| 3 / 1 | Transfers first | 70 | 22 | 186 | 208 | 8,825 |
| 3 / 1 | Late list first | 70 | 44 | 159 | 203 | 8,715 |
| 2 / 2 | No handoff | 71 | 123 | 66 | 189 | 8,425 |
| 2 / 2 | Transfers first | 67 | 36 | 142 | 178 | 8,020 |
| 2 / 2 | Late list first | 70 | 106 | 66 | 172 | 7,890 |

Scheduling four people each day does not guarantee identical time after absences. In the 3/1 roster a second late absence cannot remove a second worker from that shift. The listed reductions leave 25,470 minutes under 3/1 and 24,930 under 2/2. Compare handoff priorities within a roster to hold actual minutes fixed.

## Audit day 2 in the 2/2 roster

Two early workers and one late worker remain. Early tasks require 60, 30, 20, 60 and 30 minutes. The most-free rule gives task 1 to worker 1 and tasks 2 and 3 to worker 2. The balances are 30 and 40 minutes. Neither can take task 4. Task 5 goes to worker 2. The late list requires 30, 60 and 60 minutes.

| Task | No handoff | Early work first | Late work first |
|---|---|---|---|
| Early 4 | Gap | Late worker 1 for 70 minutes | Gap |
| Late 1 | Late worker 1 | Displaced | Late worker 1 |
| Late 2 | Late worker 1 | Displaced | Late worker 1 |
| Late 3 | Gap | Gap | Gap |

A successful handoff can cost two original late assignments. Day 14 also illustrates a new late assignment. With early work first, 40 and 30 minutes cover two transferred tasks, leaving 20 for late task 3. Without handoff the late list starts with 30 and 45 minutes. The remaining 15 cannot fit late task 3.

## Balance all 669 tasks

Under 2/2 and transfers first, 87 early tasks gain an assignment, 77 late tasks lose one and one previously unmatched late task gains one. The resulting gap count is 189 − 87 + 77 − 1 = **178**. The desk uses 18,215 task minutes, 870 receiving minutes and leaves 5,845 unused, totaling 24,930. Unused time can occur in the wrong shift or in intervals too small for the next indivisible task.

With the late list first, only 17 early tasks gain a place. All original late assignments survive. The gap count is 189 − 17 = **172**. Time splits into 18,345 task minutes, 170 receiving minutes and 6,415 unused. If receiving effort increases to 20 minutes, transfers first leaves 206 gaps, exceeding the no-transfer count of 189. Late list first leaves 181.

In the log, filter the five scenario controls, then filter desk equal to gap to recover the exact exceptions. Owner zero denotes an unassigned task. Worker numbers are local to a shift. The change field records differences in whether a task got an owner, so a reassigned worker can still be labeled same. Missing minutes include required documentation and exclude hypothetical receiving costs for unmatched tasks. Ask for evidence that the listed support work can be deferred and completed before drawing any service conclusions.
