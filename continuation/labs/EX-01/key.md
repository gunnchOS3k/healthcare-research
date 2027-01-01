# EX-01 · Worked checks

## The four-visit schedule

All arrival times are zero. The second pair wait one minute at intake. Their first minute of service is excluded from waiting.

| Visit | Intake | Linked observation | Linked reset | Linked wait | Split wait |
| --- | --- | --- | --- | --- | --- |
| 1 | 0–1 | 1–11 | 11–16 | 0 | 0 |
| 2 | 0–1 | 1–11 | 16–21 | 0 | 0 |
| 3 | 1–2 | 16–26 | 26–31 | 15 | 15 |
| 4 | 1–2 | 21–31 | 31–36 | 20 | 15 |

The linked mean is 35/4 = 8.75 minutes. Both initial split resets run from 11 to 16, so both later visits finish observation at 26 and their parallel resets finish at 31. Split waiting averages 7.5 minutes. Its peak of two workers exceeds the single paid worker. The linked model finishes at 36. At a hypothetical close of 26, three linked visits have departed, one remains and overrun is 10 minutes. Scheduled pay for this miniature example is $1,600 and tracked costs are $1,632.

## Starter functions

Return the later time and that time plus duration. Compute visit wait separately from room delay. Place these lines in their respective functions, replacing the unfinished statements.

```python
start = max(departed, worker_free)
return start, start + duration
```

```python
return (intake_start - arrival) + (bay_start - intake_end)
```

```python
return 300 * stations + 400 * bays + 200 * workers + 8 * visits
```

## First day and full experiment

For the extra bay, usual day 1, 15-minute reset, the worker serves visit 2’s bay at 117.920127 and is occupied until 132.920127. Visit 1 departs at 125.533864. Its reset waits 7.386263 minutes, reopening the bay at 147.920127. All 28 visits finish by minute 600. Linked mean wait is 7.654428. The $3,600 payroll plus $224 in kits gives $3,824. Both visit and cost discrepancies are zero.

There are 2 demand levels × 40 days × 3 durations × 2 models × 4 plans = 1,920 audit rows. No linked schedule exceeds the assigned workers. At usual demand and 15 minutes the split wait for an added bay is 31.992278. Comparing that number directly with a linked result would change the scheduling assumption. Use linked bay 75.582224 and linked worker 55.379412. The unrounded mean difference is 20.202811 with standard error 2.369451. The worker helps on 38 days and hurts on two.

| Reset | Split choice | Linked choice | Usual minutes saved | Surge minutes saved |
| --- | --- | --- | --- | --- |
| 10 | Bay | Bay | 0.00 | 0.00 |
| 15 | Bay | Worker | 20.20 | 35.59 |
| 20 | Bay | Worker | 69.24 | 106.51 |

At $3,500 the extra bay cannot be funded. The split choice becomes intake and the linked choice becomes a worker in every setting. At usual demand and 10 minutes the linked comparison is 51.226936 minus 43.456842, a saving of 7.77 minutes.

At 12 minutes under the original cap, usual linked waits are 47.09 for a bay and 47.88 for a second worker. The bay minimizes waiting while the worker has lower mean overrun, 54.62 versus 64.38. Surge waits are 94.59 and 94.71 respectively. A single new point gives no precise crossover and does not establish performance on fresh days.

## Troubleshooting

- If every policy has the same labor charge, check whether you priced the new position. If costs grow by thousands per visit, move shift pricing outside the event loop.
- If the split model assigns a shorter wait to an extra reset worker than to the base, it is using a worker constraint somewhere. Split waiting ignores worker count.
- If a worker overlaps itself, check departure sorting and release-before-start handling at equal timestamps.
- If the last bay closes too early, drain the remaining resets. If surge waits look excessive, sort the appended stream by numeric arrival. Compare full precision before rounding.
- If the paired difference disagrees only in the last decimal, subtract unrounded values and round once.

## Comparison check
1. Change reset time from 10 minutes to 15 minutes. Keep demand 1× and base plan.
2. gap_min on lines 2 and 3 — 33.222189 − (10.072836) = 23.149353. Interpret as mean wait difference in minutes, linked minus parallel.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.