# HW-02 · Independent roster review

Start with an empty script or workbook and only arrivals.csv, rosters.csv and this brief. Create an analysis a second person could reproduce. The exercise uses entirely fictional task counts and prices.

## Operating assumptions

West and East each have 14 synthetic days of 12 hourly blocks. Each row gives new, separate task counts for RN (registered nurse) and PCT (patient care technician) queues. Require one record for every department, day and hour. Reject negative counts or missing, duplicate or out-of-range hours. Each task enters one queue only. No transfer between departments or roles is allowed.

For each role, one worker is available every regular hour. In rosters.csv, each space-separated number starts four additional consecutive hours of coverage for one worker, including the starting hour. Allow starts 1–9. Repeated starts add multiple workers. Blank means no additional coverage. Pay $40 per RN hour and $20 per PCT hour. Every roster must match $1,040 in scheduled cost per department per day. This is aggregate availability without individual assignments.

## Model

1. Start both queues empty every day. For each hour add new arrivals to older waiting tasks, then finish as many as possible, older tasks first. Each worker provides four slots per hour. Unused slots expire immediately. Record capacity, entering queue, new work, finished work and closing queue after each hour.
2. Count uncovered work as the excess of new tasks over that hour's slots, or zero if none, divided by four. Measure deferral separately. Every task still waiting at an hour boundary contributes one task-hour. Work completed in its arrival hour has zero measured deferral.
3. Record the backlog after hour 12. Clear each queue separately, four tasks per overtime hour with one additional worker in that role if necessary. Add no arrivals after close. Count remaining tasks at each new boundary until empty. Charge each started overtime hour at 1.5 times the role rate.
4. Replay identical days for each plan. Compare the supplied base counts with a late wave adding two tasks to each role during each of hours 11 and 12.

## Outputs and checks

Produce a timeline for day 1 and a daily ledger per department, scenario, roster and role. Report by role and in combination the average daily arrivals, uncovered hours, completed tasks by close, closing backlog, scheduled pay, overtime hours, overtime pay and total cost. Report the percentage completed by close and minutes of deferral per task using summed counts across days. Produce a 12-column heatmap of average uncovered hours by role. Check that every arrival either finishes during ordinary hours or remains at close. Verify that unused capacity cannot pay down another role's queue.

Prepare a 150-word recommendation for a fictional committee. Explain which objective defines your choice, what that sacrifices and why an actual staffing plan would require separate evidence and review.

## New assignment

Add a seventh plan with one additional RN block starting at hour 4 and two additional PCT blocks starting at hours 4 and 8. Predict the effect before computing. Re-evaluate each department under each demand scenario. Does the lowest-wait choice among the original six survive? Does the new plan save overtime in West under both scenarios? Show the arithmetic for one unexpected result.

## Independent sign-off

Save your input copies, formulas or code, charts, memo and discrepancy log. Aim for exact counts and matching unrounded decisions, within 0.01 for displayed minutes and costs. Identify one additional assumption to test and record all outside assistance before comparing with reference work.
