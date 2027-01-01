# Independent reconstruction · SP-01, SP-02 and SP-04

Start with the [seven-stage exercises and input links](lesson.md). The [original pilot protocols](pilot.md) give the historical comparisons. Apply the [extension rules](design.md) in a separate working sheet. These details fix the time and counting conventions for both. Work offline with the supplied fictional records. No operational recommendation follows. Preserve the original input files, make decisions without looking up finished results and compare a second independent calculation against your own first attempt.

## SP-01 · Which way is north?

The north row has **y = 0**. Add the disruption to the named site times and to each positive alternative time on that row only. Zero means no alternate exists. Give the unlimited pilot the shorter travel time, choosing the session on ties. For the extension, first assign every usable alternative as specified in the design. Integrate demand counts across zones rather than averaging twelve zone averages. Record an undefined reachable floor when no priority zone can participate. Keep the fraction search exact until display. Round historical demand-weighted mean minutes to five decimals and extension floor percentages to six.

## SP-02 · Opening occupancy

Use the two releases on each of days 2, 3, 4 and 5 for the eight starting occupants. The first of those four release days is day 2. There are no other releases from this initial group. New requests release on admission day plus nights. After day 120 continue the last staffed count with no new requests through day 124 to check the drain. Count lost spaces as 16 minus the lower ceiling. Record occupants above the limit separately. Count free spaces after release and before placement, floored at zero. Report peak-day totals separately from 120-day totals.

## SP-04 · Exactly what is a paired disruption?

Each of 84 days contains **two shifts**, early and late. Read one listed absence count per day and shift even if the count is repeated on several task rows. Reject conflicting counts. Compare these cases for both early/late staffing splits.

- **none** sets both absence counts to zero.
- **listed** uses the given absence on each shift.
- **paired** tests whether either shift has any listed absence on this day. If so, each shift uses the larger of 1 and its own listed absence. If neither does, both use zero.

Compute available people separately as the larger of zero and roster size minus absence. This floors staff availability without erasing a recorded loss of two. Give every available worker a fresh 90 minutes per shift. Charge documentation once for a task. For a handoff, charge the receiving increment only when the whole task fits. An attempted placement that fails consumes no time. Verify minutes per worker including the accepted handoff increments. Test a day with a listed loss on only one shift, a day with no absence, and a shift with more absences than rostered staff.

## Optional source replay

Use the supplied tables for analysis. No random draws enter allocation. To check the invented input chronology, use a fresh Python standard-library random.Random stream for each schedule. The route table is fixed.

- SP-02 uses seed 42002. In day order from 1 through 120, draw an inclusive integer 2–5 then add two on days 41–80. Number that day's requests from one. In request order draw nights uniformly as integers 2–4 inclusive.
- SP-04 uses seed 42004. Visit each day from 1 through 84, early then late. For each shift draw absence with choice from the ordered ten entries 0,0,0,0,0,0,0,1,1,2. Draw the upper bound of an exclusive task-number range as an inclusive integer 3–6, adding one for early. Number tasks from 1 up to but excluding that bound. For each task draw minutes with choice from 20,30,45,60 in that order.

For each reconstruction, save the assumptions, decision table, row-level trace, a failed or boundary case and a brief oral explanation. The supplied scripts in the original studies are unnecessary.
