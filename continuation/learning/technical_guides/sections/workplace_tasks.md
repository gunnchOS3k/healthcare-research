## RotationTime · HW-05 · Balanced assignments

Read HW-05/work.csv as 32 consecutive 15-minute blocks. Two workers share two distinct queues. In each productive block one schedules and the other reviews. Start with worker one scheduling. Each worker must schedule exactly 14 productive blocks. An exchange occurs at the start of a productive block after the first. It changes both roles and costs both workers the chosen number of minutes in that block. A break uses no service time, stops an assignment streak and does not change the assigned worker. Swapping after a break still counts as an exchange.

Start both queues empty. Add both arrival counts before service in every block, including breaks. Each task takes one minute. Each productive queue completes the lesser of waiting tasks and 15 minus any exchange loss. Carry the rest. An assignment run sums available scheduling minutes including idle time until a break or exchange. The longest such run is assigned_run_min. Actual scheduling work starts immediately after any handoff, ends when scheduling empties and stops at any idle time, break or exchange. Count actual work separately from assignment.

Try exactly 1 through 6 exchanges and losses of 0, 2 or 5 minutes per worker. Enumerate all balanced plans. Throughput minimizes final combined pending tasks then assigned_run_min. Short_run reverses those priorities. Further ties prefer the smaller absolute difference in completed scheduling tasks by worker, then the lexicographically earliest list of exchange block numbers.

### Seven stages
1. **Predict.** Decide whether balanced assignment counts also guarantee balanced completed tasks. Give one reason.
2. **Explain.** Label an arrival, available minute, assigned minute and completed task on a blank block ledger.
3. **Trace.** Hand-simulate through the first break with one exchange in block four and two lost minutes. Record both backlogs and the longest assignment so far.
4. **Compare.** Require six exchanges and two minutes lost per worker. Compare A throughput with B short_run on assigned_run_min. Report the selected block numbers, final queues and total labor minutes consumed by handoffs.
5. **Rebuild.** Choose exchange positions among productive blocks after the first. Discard unbalanced assignments. Rank the rest for each objective and check the winners by replaying the block rows.
6. **Stress.** Set the loss to zero, then five minutes. Identify which ranking condition decides a tie and check that both workers still meet the assignment constraint.
7. **Defend.** Explain when an assignment measure and actual task effort differ. Identify information you would need before applying a calendar to a real workplace.

## ResumeTask · EX-03 · An interrupted correction

Use EX-03/entries.csv in file order over the full year. Baseline is the sum of manual_s. An entry is intended for the alternative when draw is at most the uptake percent. Outside uptake or during outage use manual_s only. Otherwise charge hands_free_s plus verify_s. For a mismatch add a repair of the selected duration. Number these actual mismatches globally from one after uptake and outage screening. Interrupt none, every second or every fifth. An interruption occurs halfway through repair. Keep the elapsed half.

Under checkpoint with text access, pay eight navigation seconds, finish the remaining half and repeat verify_s. Without text, leave the draft held. Under restart with voice access, discard the draft and add hands_free_s, verify_s and a whole repair. If restart has only text, add manual_s instead. With neither access mode, hold. Never interrupt recovery again. Recovery access has no effect on ordinary entries. Distinguish held, recovered and completed counts.

Vary uptake over 50 or 100 percent, repair duration over 20, 60 or 180 seconds, all three interruption patterns, both policies and access both, text, voice or none. If any entry is held, leave comparative net values undefined. Otherwise subtract the alternative time and one four-hour training cost when any alternative entry was used from baseline. Divide by 60 to obtain net_min. Price positive savings at half of $36 per hour, extra work at the full rate and subtract $300 once. Keep time in seconds until the final calculation.

### Seven stages
1. **Predict.** Which elapsed steps survive an interrupted correction? List each component before assigning a cost.
2. **Explain.** Identify how an entry enters the mismatch sequence. Mark three different paths on paper.
3. **Trace.** At full uptake follow the first two actual mismatches through a 60-second correction with every second interruption. Write each recovery component separately.
4. **Compare.** Keep these settings and both access modes. Compare A checkpoint with B restart on net_min, completed entries, interruptions and net dollars.
5. **Rebuild.** For every setting count completed and held work. Reconstruct total time independently as fixed seconds plus a coefficient times repair duration.
6. **Stress.** Remove one access mode at a time. Where all work completes, solve for a nonnegative repair duration giving zero time savings and separately one covering the fee. Mark unattainable thresholds explicitly.
7. **Defend.** Explain why finishing a task, saving time and freeing paid labor require different evidence.
