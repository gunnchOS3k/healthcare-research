# Independent practice · Three service constraints

Work from the [design](design.md) and the supplied fictional inputs. Save the first calculation, a corrected copy and a short oral explanation for each project. Keep each population separate. No actual appointments, admissions, staffing changes or outreach are involved.

## 73 · SP-01 · A finite outreach session

1. **Predict.** Which site might reach the largest number of communities with few travel options? Write a different objective that could change your answer.
2. **Define.** Read [routes](../../populations/SP-01/inputs/routes.csv). Identify the original priority zones, count their requests and draw the four-column grid using x and y. A zero alternative means no alternate exists. Mark trips longer than 45 minutes for North without disruption.
3. **Trace.** Send all requests with an eligible alternate there. Order reachable priority zones by travel time to North. Assign 36 outreach slots to the shortest trips. Write each zone's assignment, the smallest served fraction and the sum of assigned priority minutes.
4. **Rebuild with guidance.** Test a minimum of 40% for every reachable priority zone. Round each zone's requirement upward to a whole request. Could any higher fraction be feasible with the same slots? Compute travel minutes, assignments moved and coverage of the six original zones.
5. **Rebuild independently.** Sweep every site, disruption, limit, capacity and rule in the design. Try a candidate fraction for every possible whole assignment in each reachable priority zone. After the highest feasible minimum, fill the remainder by travel time. Retain all requests in a four-way reconciliation. Draw one map per site and rule at 36 slots, 45 minutes and no disruption.
6. **Test.** For Central at 45 minutes, compare the reachable floor and number of zones reached with and without disruption. Then reduce the disrupted cutoff to 30. How should the minimum be reported with no reachable priority zones?
7. **Defend.** Explain which decision trades travel minutes for geographic coverage, which community still lacks an option and what assumptions must be examined before extending the result.

## 74 · SP-02 · Seasonal inventory

1. **Predict.** Would equal additional staffed bed-days produce the same number of unplaced requests regardless of timing? Identify one physical constraint and one consequence after the surge ends.
2. **Define.** Inspect [the request list](../../populations/SP-02/inputs/schedule.csv). The identity is day plus request number. Begin with eight places occupied, with two released on each of days 2–5. A newly accepted request leaves on admission day plus nights. Draw the first two mornings at 12 staffed places and no closure.
3. **Trace.** Continue through day 50 with three additional staffed places on days 47–66. Close six physical places on days 51–60. On days 51 and 52 compute retained occupants, ceiling, free places, above-ceiling occupants and unplaced arrivals. Preserve prior occupants.
4. **Rebuild with guidance.** Repeat for the increase on days 61–80. Compare peak unavailable bed-days and attempted admissions. Record the outcomes on day 81, including the request numbers differing from the base schedule.
5. **Rebuild independently.** Simulate the base, 21 continuous starts and two alternating schedules under each closure. Save each day's releases and assignments. Check 60 additional staffed bed-days per added schedule. Follow releases through day 124. Plot peak and full-season unplaced demand. Select the leading equal-budget schedules using the design's criteria.
6. **Test.** Compare the alternating schedules under closure. Does the same effective inventory produce identical unmet demand? For the day-61 increase verify full-season changes using the requests newly accepted and those displaced.
7. **Defend.** Explain the danger of accounting only for days 41–80. Describe why an inventory exercise cannot establish safe operating capacity or predict the next season.

## 76 · SP-04 · Late handoff

1. **Predict.** Under two workers scheduled per shift, will handling early transfers before the late list always reduce the total number of unassigned tasks? Identify a case where that priority could be costly.
2. **Define.** Open [the support calendar](../../populations/SP-04/inputs/schedule.csv). Identify tasks by day, original shift and task number. Apply absent counts once per shift. Calculate available support minutes for both rosters under listed absences. Explain why scheduling the same total people can produce different remaining hours.
3. **Trace.** Use day 2, two workers per shift before losses, no documentation increment and ten minutes per accepted transfer. Place the early tasks by ID on the person with most remaining time. Compare no transfer, early transfers first and original late tasks first. Record each worker's balance and the exact missed tasks.
4. **Rebuild with guidance.** Repeat on day 14. Identify which previously unassigned late task now fits. Across all 84 days reconcile the number of rescued early, displaced late and newly assigned late tasks against the no-transfer roster.
5. **Rebuild independently.** Sweep every roster, absence pattern, documentation cost, handoff priority and receiving time in the design. Report misses by originating shift, days with gaps, uncovered minutes and a complete task log. Verify all paid minutes and distinguish receiving effort from required task time.
6. **Test.** Compare ten and 20 receiving minutes in the listed 2/2 roster. In a separate boundary example let a 60-minute early task require 15 minutes of documentation. No early worker is present and one late worker is free. Compare receiving costs of 15 and 16 minutes.
7. **Defend.** Choose a policy for reducing total gaps, explain the burden it moves to another shift and name evidence needed to verify actual completion.
