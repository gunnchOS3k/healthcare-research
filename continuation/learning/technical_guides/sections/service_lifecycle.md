## Feed · DH-03 · Missing work after an outage

Repeat DH-03/week.csv three times in supplied order. Start empty. Each day first add generated reports. On offline days hold all reports without processing. From the first connected day onward serve the oldest visible reports. For each person compute whole slots by rounding down (240 minus other_minutes_per_person) divided by minutes per report. Two people work each connected day. Up to one extra person can work each of the first seven connected days.

Intact retains all reports. Unmatched and reconciled withhold every fourth report generated on each offline day, restarting the count daily. Withheld records remain outstanding. For reconciled only, return all withheld records at the start of the third connected day with their original dates. Each requires one additional clerical slot. Use capacity for all clerical work before reviewing any report from that day onward. Carry any uncompleted clerical work. No clerical slot closes a report. Record daily actual backlog as all generated minus all completed. The day 21 value is pending. Count days to first zero visible and actual close from the first connected day as day one. Record later positive closes separately.

Vary minutes per review over 5 and 6, initial outage over 2 and 4 days, all three feeds and exactly 0 through 7 relief shifts. For a fixed number of shifts enumerate the subsets of the first seven connected days. Choose least pending, then smallest sum of actual daily closing counts, then lexicographically earliest list of relief days.

### Seven stages
1. **Predict.** Draw two empty counters for visible and actual work. Predict when they could differ.
2. **Explain.** Identify the row that repeats on day eight. State why rounding a pooled daily staff total can differ from per-person rounding.
3. **Trace.** Use two offline days. Mark every fourth report by hand and process the first three connected days with six-minute reviews and relief. Keep a separate clerical column.
4. **Compare.** For six minutes, two offline days and seven relief shifts, compare A unmatched with B reconciled. Record pending, clerical slots and the first zero on each counter.
5. **Rebuild.** Start a new ledger for all settings. Verify each day's opening plus new work equals completed plus actual closing work. Audit one relief choice against every alternative of equal size.
6. **Stress.** Delay reconciliation one further day. Record whether the first visible zero, the final queue or both change.
7. **Defend.** Explain which counter should inform a staffing discussion and what source would establish missing work in a real setting.

## Owners · DH-05 · Work before a promised check

Start with DH-05/features.csv. Apply the ownership and verification batches in DH-05/changes.csv independently when enabled. Update only nonblank patch cells by ID. Eligibility requires an acceptance statement, a unique nonempty script, positive required count, all required tests passed, an owner and check_day from 1 through the chosen limit inclusive. Reject malformed counts. An eligible feature requires one further review unit per required test case.

All jobs are available at day one. Capacity per role renews at days 7, 14, 21 and 28. Work may split across checkpoints through the feature's own check day. Do not bank unused capacity. Data, Desk and Design have the same per-checkpoint capacity. Under owner, only the named role executes. Under pool, all three may execute and sign-off stays with the original owner. For each deadline, total units due cannot exceed the number of checkpoints reached times capacity, by owner or across all three. Maximize the count of fully scheduled features, then the sum of scheduled cases, then choose lexicographically earliest sorted IDs. Use earliest due then ID, filling available pooled roles alphabetically. The chosen feature count is scheduled.

Vary both batches off or on, limits 14 or 30, capacities 4, 6, 8 or 12, and both routing policies. Also find the smallest whole capacity per role that covers all eligible work.

### Seven stages
1. **Predict.** Decide whether a documented feature is sufficient evidence of available review time.
2. **Explain.** Separate the named owner, the person doing the work and the unit of capacity.
3. **Trace.** Apply both patches to a clean copy. Build a deadline column and a cumulative capacity column for each role.
4. **Compare.** Use both batches, limit 30 and capacity six. Compare A owner with B pool on scheduled. List the chosen feature IDs and due work.
5. **Rebuild.** Test every eligible subset, including empty, across all settings. Recheck the winning plans with a checkpoint-by-checkpoint ledger.
6. **Stress.** Move one check day just before a checkpoint. Keep the same capacity and report the first changed constraint.
7. **Defend.** State what evidence would be required before transferring execution to another team.

## Horizon · RA-05 · A dated packet for review

Combine RA-05/dossier.csv and RA-05/additions.csv by gate and review_day. Reject two entries for one gate on the same day. Consider meetings on days 15 through 90 inclusive. For each of G1 through G6 keep the latest record dated no later than meeting day minus lead days. Require a record ID, steward and verified result. Age is meeting day plus horizon minus review day. Age equal to the validity limit is permitted. A missing gate fails. No future renewal can enter a closed packet.

Vary validity over 30 and 60 days, lead over 0, 5 and 10 days, horizon over 0, 7 and 14 days, and cadence over 1, 7 and 14 days. Meetings start on day 15. Count days on the selected cadence where every gate passes as eligible_meetings. Keep continuous eligible dates separately. Use an explicit missing code when no first or last date exists.

### Seven stages
1. **Predict.** Sketch the difference between an eligible day and an available meeting date.
2. **Explain.** Draw the packet cutoff, meeting and end of the required horizon on one axis.
3. **Trace.** At meeting day 29, list the most recent available record and its age for each gate at zero lead. Repeat with seven days of lead.
4. **Compare.** With validity 30, zero lead and weekly cadence, compare A zero horizon with B seven days. Count eligible_meetings and list calendar dates.
5. **Rebuild.** Evaluate each day and then intersect with the meeting calendar. Cross-check one gate by marking its valid interval on paper.
6. **Stress.** Change a cutoff by one day around a renewal. Record when a packet can first use that renewal.
7. **Defend.** Explain which real approvals and evidence remain separate from a hypothetical opportunity to discuss the work.
