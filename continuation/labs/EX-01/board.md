# EX-01 • Board discussion · Synthetic exercise
## 1. Decision
Connect a patient flow model to staffing and payroll. Test whether sharing a room turnaround crew changes which capacity investment you recommend.
## 2. Evidence
# Decision memo · Test the turnaround schedule before expanding

**For a fictional hospital operations committee.** At the assumed 15-minute reset, carry forward a second turnaround worker for the next simulation. Preserve an extra staffed bay as the alternative. No real hiring decision follows from this exercise.

## What changes the decision

The separate flow model assumes every room can be prepared immediately upon departure. On the first day a worker was already busy when another room emptied. That room had to wait 7.39 minutes before preparation could start. At usual demand the extra-bay plan required overlapping turnaround tasks on all 40 simulated days.

| Usual demand, 15-minute resets | Extra staffed bay | Extra worker |
| --- | --- | --- |
| Scheduled payroll | $3,600 | $3,400 |
| Mean wait with staff limits | 75.58 min | 55.38 min |
| Average elapsed overrun | 149.25 min | 72.74 min |

The worker option reduced mean wait by 20.20 minutes per visit in matched simulations. It did worse on two days. At 10-minute resets the extra bay instead had the shorter mean wait, 35.66 versus 43.46 minutes.

## Conditions for another decision

The payroll limit excludes kits, unpriced overtime and physical expansion costs. All 1,920 daily audits balanced, including schedules with impossible overlaps. A cost check alone cannot establish feasibility.

Before any local evaluation, define departure, reset start and readiness separately. Test fresh simulated days with varied turnaround, relief shifts and overtime prices. Compare average and long waits alongside overrun. A move toward a live model would require authorized operational data, independent validation and a clear process for challenging recommendations.


## Evidence to put on the board
Read gap_min from lines 2 and 3 of comparison.csv. The values are 10.072836 and 33.222189. Change reset time from 10 minutes to 15 minutes. Read as mean wait difference in minutes, linked minus parallel. This is a practice contrast.

## Cost, distribution and next measurement
Charge the shared worker once. Would a second bay still help visitors arriving near close if the reset queue grew?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Emerging healthcare research • Executive. Intended deliverable — Integrated hospital scenario runner and reconciliation report. The current exercise is reference + stress test. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.