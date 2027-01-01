# HW-02 • Board discussion · Synthetic exercise
## 1. Decision
Move nurse and technician shifts around without increasing scheduled pay. Identify gaps that one role cannot cover for the other.
## 2. Evidence
# Staffing review · Compare overlap by department

**Decision for a fictional operations team.** Take middle overlap in West and late overlap in East into a second simulation if the main objective is to reduce time spent waiting across all tasks. Retain the split schedule for West as a lower overtime alternative. All scheduled budgets are identical. Actual modeled payroll changes with overtime.

| Department and plan | Deferral minutes per task | Finish by close | Daily overtime |
| --- | ---: | ---: | ---: |
| West, middle | 14.53 | 98.90% | $32.14 |
| West, split | 38.92 | 99.08% | $25.71 |
| East, middle | 17.14 | 89.92% | $154.29 |
| East, late | 2.78 | 100.00% | $0.00 |

West's two finalists trade about $6.43 per day against 24.39 minutes of deferral per task. A director focused only on the closing queue could miss the impact of delays earlier in the shift. In East the late plan still requires an average $30 per day above scheduled cost under the late-wave test.

**What to check next.** Ask a reviewer to compare the roles individually and rerun a new demand profile. Report backlogs and work displaced beyond close. Reassess if either role lacks capacity during a key hour. Do not transfer a task across roles simply to improve the score. The model counts fictional tasks deferred to later hours. It cannot determine actual waiting times, appropriate staffing or patient safety.

[Coverage by hour](../../../projects/HW-02/results/coverage.csv) · [Roster comparison](../../../projects/HW-02/results/summary.csv) · [Working draft](../../../projects/HW-02/G03.md)


## Evidence to put on the board
Read deferred_task_hours from lines 2 and 3 of comparison.csv. The values are 2274 and 2717. Change overtime cap per role from 0 hours to 2 hours. Read as deferred task-hours through each cap. This is a practice contrast.

## Cost, distribution and next measurement
Include paid coverage for breaks. Which shift inherits unfinished tasks after the overtime limit binds?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Healthcare workforce and organizational leadership • Executive. Intended deliverable — Role-specific coverage heatmap and roster comparison. The current exercise is reference + stress test. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.