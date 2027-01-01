# HW-02 · Paid breaks, equal minutes and unfinished work

Local exploratory decision exercise. The original HW-02, its memo, the earlier 48 worker-minute settings and the G03 assessment were available before this additional design. No hidden or independently sampled data. Record every feasible timing and retain any reversals.

## Choice and feasible set

For each of West and East keep one core position per role across 12 open hours and fund exactly one additional four-hour RN block and two additional four-hour PCT blocks per day. Compare all 9 possible RN starts and all 45 unordered PCT start pairs including repeat starts, each integer 1 to 9. This fixes 960 RN and 1,200 PCT paid minutes per department-day, costing $640 plus $400. No overtime, borrowing between departments, extra duty, role substitution or carry of unused capacity.

Every core position has one 30-minute paid break starting on the hour at 5, 6, 7 or 8, covering the first half of that hour. The position must have extra coverage of its own role for the entire break. The two roles use one shared break space per department so cannot break together. Additional four-hour blocks are uninterrupted here. The decision is one template used unchanged across days and both departments. These artificial constraints concern positions only. There are no named workers or assumptions about actual shifts or wages. Screen all six original plans for paid role minutes and then all possible break pairs. Preserve any ineligible plans and reasons.

## Clock, scenarios and observation units

Use the frozen 14 daily sequences in supplied order, evaluating days 1–7 and 8–14 as two separate seven-day exercises. Each block starts empty. Carry unmet tasks between consecutive days within a block without charging closed hours. Stop at hour 12 of day seven of each block. Report remaining tasks and minutes explicitly. Do not transfer work from day 7 to 8 or interpret a last-day residual as completed.

Use original arrivals and the original late wave adding two to each role in each of hours 11 and 12 daily. Use the extension’s repeating 10, 15 and 20 minute service cycle, restarted at the first arrival of each day within department and role. Also evaluate fixed 15-minute service as sensitivity. At each hour start append arrivals behind carried work. In 12 successive five-minute slots each available position serves at most one distinct task. Always take the oldest unfinished tasks first. A paused task can resume in the next slot with another same-role position. No simultaneous work on a single task. Record unfinished task counts after each hour, including partially processed tasks and the final boundary. These deferrals are measured in task-hours. They count open-hour boundaries crossed, excluding within-hour waiting and closed time.

## Decision rules and reporting

Choose templates only on days 1–7 under cycling durations. For each demand condition divide all deferrals in a group by all new tasks in that group. Compare exact fractions. The group comprises one department and one role. The pooled ratio uses the same numerator and denominator pooled across all four groups. Zero arrivals in any evaluated group invalidate the comparison. There are no exclusions or missing-value imputations.

1. **Aggregate** minimizes the larger pooled ratio across the two demand conditions, breaking ties by the largest group ratio over both conditions.
2. **Group** minimizes that largest group ratio, breaking ties by the larger pooled ratio.
3. **Middle** fixes the original middle block starts and chooses the best feasible breaks by the group rule. If no pair qualifies, report the failed constraint.

Resolve remaining ties by the sum of terminal unfinished minutes over both conditions, then ascending RN start, two PCT starts, RN break and PCT break. Freeze choices before processing days 8–14. Apply them unchanged to both periods, arrival conditions and duration modes. Save full selection scores, selected group and daily ledgers, paired differences and all scheduled payroll. Report held-period outcomes descriptively. No selection on the later period, sampling inference, wage extrapolation or operational use. An open design limitation is that deferring a job near the final cutoff may count less than deferring it early.

## Verification

Recreate the previous original daily results through close and the prior supplementary no-overtime scenarios as separate controls under their own pooling assumptions. Check break feasibility by explicit coverage, validate examples by hand and use an independently implemented queue to check selected daily traces. Test conservation of work, paid time and tasks, common budgets, corner cases, deterministic tie handling, no overlap between selection and later data, and byte-for-byte output regeneration. Review outstanding operational assumptions with qualified humans before adapting this fictional demonstration.
