# EX-01 · Independent reconstruction

Start with [arrivals.csv](arrivals.csv), [assumptions.json](assumptions.json) and a blank file. Save a dated prediction about the best addition to a fictional same-day unit before running calculations. The task is to decide whether linking room turnover to a worker schedule changes the preferred plan.

## Fixed design

- One day opens empty. Each demand, day, visit triple occurs once. Arrival is minutes from opening. Intake and observation are positive durations in minutes. Reset the system between days. Never combine demand groups. Appended surge visits may be out of chronological order.
- Use the base roster or add exactly one staffed desk, staffed bay or reset worker. Prices and counts are in roles. Pay each shift once. Add one kit to tracked expenses per visit. Apply the cap only to scheduled payroll.
- Assign each arrival to the earliest free intake desk. Break arrival ties by numeric visit ID, resource ties by lowest number. Feed observation in intake completion order, breaking ties by visit ID. Unlimited waiting space, no abandonment. Count a departure exactly at planned close as done.
- In the split model start a reset on every departure. In the linked model assign tasks in departure order, breaking ties by bay number, to the earliest free worker. The empty bay is unavailable until its reset ends. A worker can take a new task at the instant another ends. Use a constant duration per scenario. Finish all resets even when nobody remains.
- A visit’s wait includes both queues and excludes service and the final reset. Preserve day-level means. Average across days equally. Choose the feasible plan with smallest mean, breaking exact ties by lower payroll. Evaluate the split choice minus the linked choice under the linked model on paired days. Calculate the standard error of this difference using the sample standard deviation of paired differences divided by the square root of the number of days.

## Submit a reproducible folder

1. A four-visit test, all arrivals at zero, two desks, two bays and one reset worker. Intake takes 1 minute, observation 10 and reset 5. Derive both schedules by hand. Identify the first conflict and show when the final bay reopens.
2. A day-one event table for the usual-demand extra-bay plan at 15 minutes, both models, with numeric identifiers, starts, ends and waiting times. Find a visit for which reset start differs.
3. A daily audit across every demand group, reset setting, model and roster. Check visit IDs, completed plus remaining counts, peak simultaneous resets, costs and resource overlaps. Deliberately introduce a duplicate and verify that your check stops the run.
4. A comparison of selected plans, paired differences, standard errors and days helped or harmed. Include elapsed minutes beyond planned close until the final bay reopens. Explain which costs the budget omits.
5. A new scenario. Predict the effect of a $3,500 scheduled payroll limit, rerun and explain one reversal. Then choose an untested duration between 10 and 15 minutes. State what a result at one adjacent point cannot establish.

Save your first version, instructions, discrepancy log and a one-page recommendation. Include one alternative explanation and one test on fresh days that you would require before using a similar model in practice. State which parts you completed independently.
