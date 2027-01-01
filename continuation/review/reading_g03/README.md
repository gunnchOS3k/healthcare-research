# G03 • What happens when a job must finish before a break?

Private research checks · 1 January 2027 UTC · fictional HW-02 operations

[Source appraisal and published number check](sources.md) · [Search and exclusions](search.md) · [Venue and authorship checks](routes.md) · [Local design](design.md) · [Paired comparisons](results/comparison.csv)

**An earlier relief start can reduce the count of unfinished tasks at hour ends while leaving more work at close. Whether it does so depends on what can be handed over.** This conditional result comes from the same two seven-day arrival sequences used to select and test the [earlier templates](../relief_roster/README.md). It is an exploratory sensitivity check. The later sequence was already visible. There are no new observations or independent replications.

## Read one matched comparison

In days 8–14 with the late wave and cycling durations, 1,756 tasks require 26,265 work minutes. Both templates supply 30,240 paid minutes including 840 paid break minutes at a fictional cost of $14,560. Shift the start of the four-hour RN relief block in both departments from hour 6 to 5. Leave PCT hours, both core breaks, pay and roles fixed. No overtime. Signs below use hour 5 minus hour 6.

| Rule | Unfinished task counts summed over hour ends, 6 → 5 | Change | Final minutes outstanding, 6 → 5 | Change | Completed tasks, change |
|---|---:|---:|---:|---:|---:|
| Split jobs can resume in the same role | 2,255 → 2,207 | −48 | 635 → 655 | +20 | −1 |
| Finish without interruption, oldest first | 2,562 → 2,393 | −169 | 755 → 715 | −40 | +3 |
| Finish without interruption, oldest fitting job | 2,349 → 2,257 | −92 | 675 → 675 | 0 | 0 |

A task may appear at multiple hour ends. The count omits delays that end within an hour and time while closed. It cannot be interpreted as elapsed waiting or people. A final count of minutes should include only the last closing balance in each queue.

**Where the change occurs.** Under strict uninterrupted service, [West RN](results/groups.csv) contributes 1,857 − 2,125 = −268 deferrals, East RN contributes 376 − 277 = +99 and neither PCT stream changes. West work required is 6,995 minutes. Its 6,720 paid minutes less 210 break minutes leave a shortfall of at least 485 minutes. Add 115 or 55 idle minutes to recover 600 or 540 unfinished minutes. East adds 20 unfinished minutes after moving relief, yielding −60 + 20 = −40 overall. Even the better balance cannot clear the week. Idle time on a different role or earlier shift cannot be banked.

**Why the rule matters.** With 15 minutes left and waiting jobs of 20 then 15 minutes, the strict rule leaves both waiting. The fitting rule completes the second, registering one bypass. In the matched week this rule records 12 then 15 such starts, counting each dispatch once even if it passes several jobs. It assumes exact durations known at dispatch. A lower aggregate burden may conceal skipped work. No clinical order, priority, maximum wait or safety criterion was assessed.

**Check the opposite case.** In the first late week with cycling service the earlier relief block changes the deferral count by +13 for split jobs, −106 for strict uninterrupted service and −26 when bypasses are allowed. For uniform 15-minute jobs the three methods coincide throughout all tested schedules. Uniform durations align with the half-hour break edges and hour starts. Results across settings share inputs, with no probability weights or inference to a population.

## Scope of one decision

| Linked evidence | Identifier, horizon and budget | What can be combined |
|---|---|---|
| [Original HW-02](../../../projects/HW-02/results/daily.csv) and [arrival inputs](../../../projects/HW-02/arrivals.csv) | Department, day, hour and role identify demand after assigning the role column. Original daily rows also identify scenario and roster. Each department schedules $1,040 per day with after-close overtime priced separately. | Demand is reused. The later [relief comparison](../relief_roster/results/choices.csv) carries work across open days within a week and protects breaks. Original overtime amounts and daily resets cannot be added to its weekly balances. No individual worker ID. |
| [G02 ward links](../shared_ward/results/links.csv) | A single ward scenario includes reserve, discharge task change and cleaning minutes. Lines 294, 295 and 297 track successive settings. Arrival-to-placement waiting and turnover work have separate clocks. | No recurring RN or PCT worker key. Room-ready minutes cannot directly buy HW-02 coverage. |
| [Related A01 operations](../../center/payment_close/results/operations.csv), [visits](../../center/payment_close/results/events.csv) and [receipts](../../center/payment_close/results/receipts.csv) | Gate, operating plan and seed identify a stream. Day identifies operating counts, visit identifies events and term distinguishes settlement alternatives. Charges cover six operating days. Cash continues through the last receipt. | No proven mapping to these 14 HW-02 department-days per department or their role-specific positions. A relief label or day number is insufficient. Any shared-crew comparison requires a separate explicit schedule and one ledger. |

Keep G03 conditional on fixed coverage after capacity selection. The [existing assessment](../dossiers/G03.md) and [comparison studies](sources.md) already put budgeted staffing, staggered shifts, simulation and meal relief in scope of prior work. The remaining question here concerns the joint effect of interruption and task order on distribution and the closing balance. Novelty is unresolved. A reviewer must decide whether it warrants separation from A01 and G02. No shared savings, real staffing claims, journal clearance or publication status follows.

## Rebuild and audit

Run in this folder of the private tree using standard Python 3.9 or newer. [Frozen inputs](inputs.sha256) include [design](design.md) and [route checks](routes.md). The [time record](frozen.txt) documents the local sequence before new calculations. File checks identify versions only.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B shift.py replay
diff -r results replay
shasum -a 256 -c audit.sha256
~~~

[Computation](shift.py) rebuilds [2,016 daily records](results/daily.csv), [288 group records](results/groups.csv), [72 weekly settings](results/totals.csv), [24 contrasts](results/comparison.csv), [three control summaries](results/controls.csv) and [six checks on published arithmetic](results/external.csv). The split rules recover every shared field of 672 earlier daily, 96 group and 24 total rows. [Tests](test_g03.py) independently reserve continuous worker intervals minute by minute and count end times for all 1,344 uninterrupted daily rows. They check the short example, rollups, fixed-duration equality, printed denominators and byte reproduction. [Local verification](verification.txt).

**Open human checks.** Confirm interruptions, transfer costs, role boundaries, allowable breaks, unknown durations, overtime rules and any fairness constraint with authorized subject experts before a new design. Verify each source, original notices and license. Resolve prior distribution, individual contributions, manuscript history and journal rules with the intended authors. No manuscript work or external action here.
