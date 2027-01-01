## HA-02 · Which relief block fits the work?

1. **Predict.** Draw a four-hour bar. Predict whether moving a start and changing the time per task will affect the two queues alike.
2. **Read.** Each class in days.csv contains eight space-separated counts for hours 0 through 7. Give each task a day, arrival minute, class and sequence number. Clear both queues between days.
3. **Trace.** On day one add two priority tasks at hour four. Log both desks with relief starting at hour three. Mark starts, finishes, queues and the last permissible start for a 75-minute relief job.
4. **Rebuild the comparison.** Use the original hourly model with no burst or a burst at hour four, priority first, no relief or a four-hour block starting 0 through 4. Both desks take 60 minutes. Report waits in hours for this control. Pool by class for nearest-rank p95 and compare each day's mean with its no-relief counterpart.
5. **Work independently.** Use minutes for the detailed design. Test all bursts, lengths, timing and promotion alternatives. Compute p95 at the ceiling of 0.95 times group size in ascending order. Compare the five paid start choices separately from the no-relief reference. Save class tails and the worst-case timing decisions.
6. **Challenge.** Test one completion exactly at close and a remaining interval shorter than the next job. Reconcile all arrivals with service logs. Compare starts at or after closing with unfinished work at closing.
7. **Defend.** Explain the case for each priority order. State which operating assumptions could invalidate the comparison.

## HA-05 · What does a pooled recovery count constrain?

1. **Predict.** Explain what remains unknown if an audit gives only one total of timely records recovered.
2. **Read.** In units.csv the simple and complex columns give full denominators including unknown records. Verify positive bases, nonnegative counts and timely plus unknown no greater than total in every cell.
3. **Trace.** On week one compute the raw observed percentage for each unit. Recompute by giving the two class percentages equal weight. Show both numerators and denominators.
4. **Rebuild the comparison.** Use all weeks, week one, then omit each week separately. Sum counts before division. Compare pooled and standardized rates at the three design weights. Drop unknowns from the observed denominator or treat all as late or timely at full denominator. For A minus B test opposite extreme assignments. Sort higher percentages first then alphabetical ID.
5. **Work independently.** On all weeks assign integer timely recoveries from zero to the unknown count per included cell. Retain allocations summing to K. Calculate both standardized rates including all records, compare exact gaps and save attaining allocations by class. Repeat with and without C in the report.
6. **Challenge.** Test both endpoints of K and a report admitting several allocations. Search exact ties separately from checking whether zero lies between extrema.
7. **Defend.** State when a strict comparison is defensible and which breakdown you would request to narrow the interval.
