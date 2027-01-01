# Independent practice · Two clocks, separate worksheets

Save predictions before looking at the [answer key](answers.md). Each study has its own inputs, timing assumptions and unit of analysis.

## OR-02 · Rebuild the full waiting clock

1. **Predict.** Sketch request, release, reception, processing, review and completion. If every tenth job is held for 54 minutes, which clock includes that wait?
2. **Create two schedules.** Use the [day-one jobs](../../queues/OR-02/inputs/requests.csv). Group IDs 1–10 together, 11–20 together and so on. Original time is 60 times the zero-based group plus jitter. Add zero or six times the within-group zero-based position to obtain release. Verify job 4 by hand.
3. **Dispatch.** Use one reception server, two processing servers and one reviewer. At each stage order by availability then ID. Assign the earliest possible start. Prefer the lower-numbered server on ties. Pass each finish time to the next stage. Preserve original ID.
4. **Measure both clocks.** Subtract original request and release separately from final completion. Sort 80 values for each clock. Select position 76 counting from one. Separately pick the four longest request times, with smaller ID first on ties. Compare membership across policies.
5. **Place relief.** Add one processing server from minute 180 through minute 300. A 15-minute job starting at 285 fits exactly. If the next request cannot fit on the temporary server, do not let a later job start before it. Sum busy minutes on this server and verify at most 120.
6. **Rebuild all days.** Pair each day's request percentile with the no-relief, no-spacing setting. Average the 60 differences. Divide the sample standard deviation by the square root of 60. Recheck [the daily table](results/lab_days.csv). Count individual jobs made slower.
7. **Defend.** Explain why the difference in two P95 values need not equal the mean hold. State what evidence would establish the correct clock origin and whether one temporary server at different stages carries comparable cost.

## OR-03 · Reconstruct a notice deadline

1. **Predict.** Assume 48 hours of required standby notice and a 48-hour reminder. If replies are immediate, how much time is available for administrative verification?
2. **Build service dates.** Use [the bookings](../../queues/OR-03/inputs/requests.csv). Day 1 is Monday. Skip weekends between the 12 weeks. Appointments start at 09:00 plus 12 minutes times (ID − 1). Find day 2, booking 2. Use Monday midnight as zero.
3. **Find responses.** Mark absence when the draw is at most 20. A positive lead no greater than the stated window can elicit a response only for a reachable absent booking. Keep the original appointment fixed. Calculate reply and cutoff times at 72 hours of lead and no reply delay.
4. **Run a desk.** Use Monday–Friday coverage, 09:00–17:00. For each response find the earliest 15-minute interval after receipt and after the previous review ends. Include the preceding week. A completion at the cutoff qualifies. Keep every response in the queue, even if already too late.
5. **Reconcile one policy.** Within each service day offer standby replacements to at most three qualifying slots in booking order. Count unreachable absences, reachable absences without a response, late replies, delays from verification and openings above the cap. Confirm these groups sum to empty slots.
6. **Change the roster.** Repeat with Sunday–Thursday coverage, then six-hour replies. Compare all eight leads, including zero. Minimize total empty bookings then lead hours. Check [the grid](results/OR-03.csv). Do not attach probabilities to the policy rankings.
7. **Defend.** Explain how shifting the same weekly coverage changes which service days have usable notice. Identify the evidence missing for channel access, response timing and actual replacement attendance. Distinguish a modeled slot release from an attended visit.
