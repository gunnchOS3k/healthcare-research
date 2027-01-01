## Evidence and units

Use inputs/itinerary.csv, a local four-row transcription of historical Michigan City Transit Triangle timetable facts inspected on 27 December 2026. Each row gives its identifier, Marquette Mall departure, outbound stop time and return-direction stop time in local minutes after midnight. The stop label and the service address do not establish a physical link. Provider planning hours in this historical exercise are minute 540 through 840 Tuesday and 540 through 1020 Wednesday. This is a time calculation only. Never treat a row or crossing as a verified route, current availability or a safe journey.

Separately use inputs/households.csv for 2020–2024 U.S. Census Bureau ACS five-year B08201 household counts in Chicago city and three Indiana counties. E001 is total households, E002 those without a vehicle and M fields the published 90% count margins. Record the share 100 × E002/E001 separately for each positive total. Do not mix that geographic comparison with the timetable or infer how anyone travels.

## Rebuild two timing questions

For the older flexible timing check test each day, a single equal transfer time each way of 5, 15 or 30 minutes, inbound delay of 0 or 30, and visit length 120 or 180. For each outbound use the later of opening and delayed stop time plus transfer for the earliest visit. Check whether it can finish by closing and leave time for the transfer to any listed return-direction stop at or after readiness. No check-in, boarding buffer or idle cap in this control.

In the new test choose one nominal start s, one outbound row i and one return-direction row j before timing becomes known. Rows may differ. Require one fixed choice to work for every permitted combination of whole minutes. Allow inbound delay 0–30, independently chosen transfers 5–30 each way and service length 120–180. Actual start is s plus a drift from zero through the chosen maximum. The return stop time stays fixed. Boundaries are inclusive.

- Require a 10-minute check-in beginning at s − 10, no earlier than opening and no earlier than outward stop time plus delay and first transfer.
- First idle is actual start minus arrival at the service location minus ten minutes. Include any wait before opening. Require it within zero and the chosen cap.
- Finish by closing. Second idle is the return-direction stop time minus finish, second transfer and a 10-minute boarding allowance. It too must be between zero and the cap.
- Test the two days separately. Also report the intersection of nominal starts across days and, separately, the intersection of exact (s,i,j) plans. Each grid begins at midnight.

Cross maximum start drift 0, 5, 15, 30 with wait caps 60, 90, 120, 180 and unrestricted, and grids 1, 5, 15, 30 minutes. The primary comparison holds the cap at 90 and grid at 15 and varies drift from zero to five. With drift zero, cap 90 and grid 15, separately omit each return row once, test an unusable physical link, and test an optimistic case with both transfers fixed at five, no delay and a 120-minute service.

Keep all fixed-pair integer windows, their binding conditions and counts, distinct grid starts, earliest and latest starts and total plans. For each day, maximum drift and grid find the smallest common idle cap permitting any choice. Break ties by earliest nominal time then smaller outbound and return row IDs. Leave the threshold blank when infeasible. A failed physical link prevents all plans in that branch. Make no assumptions about lodging, accessibility, eligibility, safety, intake completion or onward travel.
