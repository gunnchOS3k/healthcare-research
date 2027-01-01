# Independent exercise • Two offices need one person

Allow 25 minutes to do the staffing check by hand. Plan separate sessions for programming, checking and presenting the decision. Work on the extracted files in your own folder. Keep your first attempt separate. No information is sent or graded.

### 1 · Explore the choice

A ward cannot reuse a room before the desk posts its cleaning record. The research office has four-hour work requests. One paid relief worker can help either team on Monday, Tuesday and Wednesday from 16:00 to 20:00. Take 13 weeks. Mark every evening W or A. Before calculating a result, choose a maximum delay you would accept, say what would change that choice, and predict which office would benefit from Tuesday duty.

### 2 · Explain the clocks

The opening file is the state after two earlier days. Blank placement means still waiting. For an unplaced visit, use the supplied stay, forms and transport durations. Earlier work is already paid. For an already placed visit, preserve absolute times, even if the audit is still open. Describe how posting can affect a later arrival and why an earlier clean alone cannot release a room. Explain the difference between ten requests each waiting one week and one request waiting ten weeks.

### 3 · Reproduce one week

Open quarter.csv. For week 4 write paid hours, required service, eight teaching hours and the number of four-hour requests. Try zero, one, two and three academic shifts. Subtract obligations before dividing the remaining hours by four. Reject negative balances. Record complete blocks and keep spare hours separately. Add outstanding requests to week 5, oldest first. Multiply each worker's booked hours by the price, including idle time.

### 4 · Rebuild with guidance

1. Choose q=0 and week 1 from training.csv. Use the first 12 IDs within each day. For later weeks start empty only after checking every earlier audit finished. Keep the same requests for all eight patterns. Follow protocol.md for the desk, rooms and cleaning shifts.
2. On every quarter-hour, release completed posts, admit arrivals to free rooms, and consider the next cleaning and office jobs. Keep exact departure and cleaning minutes. A job may start off the quarter-hour in cleaning only. At 15:45 check whether an audit fits before the regular shift ends. Treat both staff members as distinct.
3. Store the eight wait totals for each week and quarter. For each week, queue and shift count, preserve the feasible continuation with least accumulated waiting. Retain the calendar that produced each total. Compare the ordered request ledger against a second calculation using completed counts. Reread the tie rules.
4. Write out the calendars and seal your training decisions before opening evaluation.csv. For the further delay-budget comparison, use the rule in budgets.md, seal the second set of choices, then open further.csv. Keep the two tests separate.

### 5 · Rebuild independently

Use only quarter.csv, opening.csv, the three arrival tables and the rules in protocol.md and budgets.md. Try a different tool or algorithm. A visit ID repeats across quarters, so join on quarter, week, plan and visit. Account for the opening cohort separately. Export the worker's full calendar, weekly research counts, hourly activity, direct costs and the estimated difference for each pair. Preserve signed changes, failed schedules and intervals.

**Self-checks.** Does every completed request have exactly one finish week? Can two people use the same terminal at 16:00? Will an audit ending exactly at noon count? If you find unexplained capacity, total the paid time again and look for a repeated shift. If old waits differ between hand and software calculations, check whether you counted minutes before 2880. If your intervals are tiny, confirm that each observation is a whole paired quarter.

### 6 · Extend the decision

Introduce an academic due day before Wednesday evening. Pick the affected request, expected change, price, comparison rule and unused evaluation days in writing before trying it. Show whether a formerly feasible assignment fails even if spare weekly hours remain. This extension needs an explicit calendar for the base office team.

### 7 · Originate and defend

Prepare a one-minute recommendation followed by a three-minute challenge. Give one cost, one service measure and one research delay measure. Explain who would need to confirm staffing, time records and authority to proceed. Defend how you would respond to an executive offering one worker to both teams, a researcher with a same-week deadline, and a board member asking who waited longest. Record your own reasoning privately.
