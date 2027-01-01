## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/ops/README.md for assumptions and units. The original rebuild assignment below remains separate.

# HW-02 · Build, test and defend a roster comparison

Allow three sessions of about 40 minutes and a separate independent attempt. Use a fresh folder containing [arrivals.csv](../../../projects/HW-02/arrivals.csv) and [rosters.csv](../../../projects/HW-02/rosters.csv). Use a spreadsheet first. Python makes the full comparison easier.

## 1 · Experience the choice

Choose between adding coverage near midday or near closing. Write down whether you care most about new work beyond hourly capacity, time spent waiting, finishing by close or overtime. Give an example where those goals might disagree. Both queues are fictional administrative exercises.

## 2 · Translate the roster

1. Import arrivals.csv into a tab called Raw. Preserve the order. Check for 336 department-day-hour combinations, 14 dates per department, 12 hours per date and no negative counts.
2. Open rosters.csv as text or import its two block columns as text. A number means an extra four-hour block. The middle roster starts an RN block at hour 5 and technician blocks at 3 and 7. A repeated start represents concurrent staff.
3. In a new tab place hours 1 through 12 down A2:A13. Use `=1+IF(AND(A2>=5,A2<9),1,0)` for the middle RN count. For the technician count add one to core coverage for each hour from 3 through 6 and again from 7 through 10. Fill down.
4. Sum each role's hours and multiply by $40 for RN and $20 for PCT. Every roster must cost exactly $1,040 before overtime. A zero in a block column would be an invalid start. A blank adds no blocks.

## 3 · Trace one queue by hand

Try two hours, a single RN each hour and 7 then 10 new tasks. Four can finish in hour 1. Three carry forward. In hour 2 there are 13 tasks before service, so 9 remain at close. One worker clears four per overtime hour. The remaining queue after each overtime hour is 5, then 1, then 0.

Every task carried to a later hour contributes one deferred task-hour for each boundary crossed. Add the queues left after all five hours, including the last regular hour once. The opening balance is zero. A task completed within its arrival hour has zero measured deferral even if it waited several minutes. Overtime is paid in whole hours, including the last partial hour of work.

## 4 · Calculate a complete day

In a new tab reconstruct West day 1, early roster, RN queue. Enter these headers and expressions. Fill rows 2 through 13 for the regular day. In row 2 enter 0 in D, then enter `=F2` in D3 and fill down. Verify that your first 12 Raw records are the correct department and day.

| Column | First entry | Meaning |
| --- | --- | --- |
| A | `=Raw!C2` | Hour |
| B | `=Raw!D2` | New RN tasks |
| C | `=4*(1+IF(A2<=4,1,0))` | Available slots |
| D | 0 at opening, previous F afterward | Entering backlog |
| E | `=MIN(B2+D2,C2)` | Tasks finished |
| F | `=B2+D2-E2` | Waiting after this hour |
| G | `=MAX(0,B2-C2)/4` | Uncovered hours of new work |

1. Check that total B equals total E plus F13. Keep F13 as the closing backlog. Calculate extra hours with `=ROUNDUP(F13/4,0)`. Multiply by $60 for RN overtime.
2. Extend F below the closing row with `=MAX(0,F13-4)`, copying until zero. Do not add new arrivals after close. Divide the sum of all F values, including overtime, by total B for the original day and multiply by 60 for minutes per task.
3. Repeat with Raw column E for PCT, using the appropriate technician blocks and $30 overtime cost. Never use free slots from one queue to drain the other.
4. Reconstruct a second day from zero backlog. To combine the roles and days, sum all deferred task-hours and divide by all arrivals before converting to minutes. A simple mean of daily averages overweights a small day.

## 5 · Rebuild the engine in Python

Place [starter.py](../../../projects/HW-02/starter.py) beside both inputs. Run `python3 starter.py`. Each unfinished checkpoint will say revisit. Complete the functions in this order.

1. For coverage, start with one worker per hour. For every block start s add one where `s <= hour < s+4`. Use `row["rn_blocks"].split()` and convert each string to an integer. An empty string produces an empty list. Keep duplicate starts.
2. Implement price from total hours. Reject a start outside 1–9 or a plan that fails the budget.
3. In queue, initialize backlog and cumulative waiting to zero. Iterate through arrivals and workers together. Add the new count, subtract no more than four times staffing, save the remaining queue and add it to cumulative waiting. Store the closing count before entering a loop that removes up to four tasks per overtime hour. Add each subsequent backlog to waiting too.
4. In averages convert aggregate waiting to minutes per arrival. Return a blank result if there are no tasks. Record scheduled pay and overtime separately. Try the two-hour example before using the full file.

## 6 · Compare matched scenarios

For each department and roster, replay the same 14 days. Run once on the base data and again after adding two tasks per role in hours 11 and 12. Always start from a fresh copy. Within each scenario keep a record for each role on every day. Use csv.DictWriter to save a header and the rows.

Group the 672 daily records by department, scenario, roster and role. Divide sums of arrivals, completed, closing, uncovered hours and costs by 14. For the combined view pool both roles but keep 14 as the day count. Compute completion share from total regular completions divided by total arrivals. Confirm equal demand across plans.

For the coverage heatmap compute the mean of G at each hour across days, separately by role. Apply the same color scale to both roles and show numbers. Averaging before taking the positive part can hide busy days. Compare with [the coverage profile](../../../projects/HW-02/results/coverage.csv) and [the day-one trace](../../../projects/HW-02/results/day_one.csv) after saving your own outputs.

## 7 · Defend and extend

Select one roster for each department and state the trade-off that might change the choice. Report a losing option too. Which plan is cheapest after close? Which yields the lowest wait? What unmeasured constraints stop this from being a real roster recommendation?

Close your working files, complete [the independent assignment](../../../projects/HW-02/challenge.md) in a new folder and save your evidence. Then check [worked answers](../../../projects/HW-02/answers.md), [the model](../../../projects/HW-02/run.py) and [the memo](../../../projects/HW-02/memo.md).

## First practice session · read a comparison
Open Experiment. Select setting = early-0-fixed-0. Choose Keep for comparison. Find deferred task hours. Write down the reading and what one row represents.
Select setting = early-0-fixed-2. Read the labels as printed, keeping any numeric codes as text. Both cases use early roster, no break and fixed 15-minute tasks. The reading represents deferred task-hours through each cap.

1. Identify the change in overtime cap per role. Give both values and the units or categories. Which features stay fixed?
2. What happened to deferred_task_hours? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include paid coverage for breaks. Which shift inherits unfinished tasks after the overtime limit binds?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect arrivals.csv, rosters.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
