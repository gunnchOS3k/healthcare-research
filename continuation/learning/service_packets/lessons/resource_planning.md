## OR-02 · Which clock should start the queue?

1. **Predict.** Draw two clocks on one timeline. Predict whether an earlier release and shorter measured elapsed time always go together.
2. **Read.** Use OR-02 requests.csv only. Each day starts empty. IDs 1–10 form the first hourly block starting at minute zero. For ID i use the quotient and remainder of i minus one divided by ten as block and position. Origin is 60 times block plus jitter. Service columns are uninterrupted minutes.
3. **Trace.** Work the first three requests of day one in readiness order. Compare release spacing zero and six. After reception assign the first processing server available, then queue for final review. At each stage sort by ready time and numeric ID.
4. **Rebuild the comparison.** Use each spacing above with no extra server and one extra permanent server at each stage separately. For this control begin elapsed time at release. Record daily p95, mean, and mean wait and service per stage for the same four longest requests. Compare each day against batch releases with no extra staffing.
5. **Work independently.** Replace extra permanent staffing with the protected blocks in design.md. For each stage enforce nondecreasing service starts in queue order. Recompute both elapsed clocks, tail membership and matched day contrasts. Calculate the standard error as the sample standard deviation of paired differences divided by the square root of 60. Apply the specified adjusted quantile.
6. **Challenge.** Put one job exactly at a block's last permissible start, then lengthen it by one minute. Check that no shorter job overtakes it. Verify each elapsed difference within a request against the release delay.
7. **Defend.** Use the two clocks and a tail-membership table to explain what evidence is still missing about workload and cost.

## OR-03 · When can a replacement be processed?

1. **Predict.** Mark a Monday appointment and its notice deadline. Where could a reply wait across a weekend?
2. **Read.** Use OR-03 requests.csv only. A booking is absent if absence_draw is at most the tested percentage number. A reachable flag of 1 and a positive lead no longer than window_h are both required for an absent booking to reply. Keep all bookings.
3. **Trace.** Choose a day-one absence. Mark appointment, send, reply, deadline, desk start and finish. Use a signed clock that allows receipt before the first Monday. Count review even when notice is already too short.
4. **Rebuild the comparison.** Cross the three absence and notice thresholds with leads 0, 24, 48, 72 and 168 hours. Use instant processing and no lag. Count all absent replies as releases. Fill at most three qualifying openings per day in ID order. Compare empty slots with the zero-lead policy.
5. **Work independently.** Add the full leads, lag and calendars from design.md. Keep the same desk across days. Set cutoff to appointment minus notice, then count late reply before checking late processing or the cap. Choose a lead within each fixed scenario. Report Monday and Friday separately.
6. **Challenge.** Test equality at cutoff and a fourth eligible release in one day. Reconcile all absences to unreachable, reachable without reply, reply late, desk late, above cap and replaced.
7. **Defend.** Explain why receipt, timely processing and a replacement each deserve their own count. Identify a constraint this empty-desk model omits.
