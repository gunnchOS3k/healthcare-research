# HW-02 · Worked checks and troubleshooting

## Roster and hand example

Core coverage costs 12 × ($40 + $20) = $720. Middle adds 4 RN hours and 8 technician hours, another $320. The two focus schedules add either eight RN hours or sixteen technician hours. Both also cost $1,040 before overtime.

For the two-hour example, backlogs after each boundary are 3, 9, 5, 1 and 0. Total waiting equals 18 task-hours over 17 arrivals, or 63.53 minutes per task. Nine remain at the scheduled close. Three paid overtime hours cost $180. Counting the closing queue again at the start of overtime would overstate waiting.

## West, day 1, base demand, early RN queue

New work is 4, 3, 5, 5, 7, 9, 9, 7, 3, 4, 3, 3. Capacity is eight slots for the first four hours and four thereafter. In hour 6 there are 3 waiting plus 9 new tasks. Four finish, leaving 8. The regular-hour queues are 0, 0, 0, 0, 3, 8, 13, 16, 15, 15, 14, 13. Of 62 arrivals, 49 finish by close. The next queues are 9, 5, 1 and 0. Total waiting is 112 task-hours, or 108.39 minutes per task. The overtime bill is $240. Uncovered new work totals four labor hours.

## Compare the plans

West's lowest base aggregate deferral among the six plans is 14.53 minutes with middle overlap. Late and split tie on overtime at $25.71 per day. Middle needs $32.14. East's late plan averages 2.78 minutes, and every task finishes by close in the base scenario. A closing count of zero does not imply nobody waited earlier.

## Seventh plan

| Department | Scenario | Deferral minutes per task | Overtime per day |
| --- | --- | ---: | ---: |
| West | Base | 11.15 | $34.29 |
| West | Late wave | 14.32 | $115.71 |
| East | Base | 15.66 | $145.71 |
| East | Late wave | 24.50 | $235.71 |

The extra plan beats middle on West deferral under both scenarios. In West base demand, it adds $2.14 per day in overtime relative to middle using unrounded totals. Under the late wave it saves $2.14. East's late roster still has the lowest deferral. A winner among six schedules need not be optimal over all possibilities.

## Debugging

If core-only hours vanish, treat blanks as no extra coverage. If the technician focus plan fails the budget, preserve both starts at hour 5. If the two-role average payroll is $520, check whether you divided by 28 role-days instead of 14 days. If uncovered hours grow during a quiet hour, check whether you included older backlog in new demand. If a day appears to get extra capacity after a quiet morning, remove carryover of unused slots.

[Reference implementation](run.py) · [Tests](test_staffing.py) · [Day-one records](results/day_one.csv) · [Decision memo](memo.md)
