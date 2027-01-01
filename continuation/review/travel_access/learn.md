# Independent practice • D02 with a D01 boundary exercise

Unzip [the six raw tables](results/practice.zip) into a new private folder. Use your own spreadsheet or program. Read [the rules](design.md) and keep the results, implementation and [key](answers.md) closed until you save a dated attempt. Record help separately. Do not seek actual addresses, appointments or personal information.

## 1. Explore the evidence

- In walkin/timetable.csv identify the departure time, intermediate stop and opposite-direction time for each row. Convert two minute values into clock times to check your units. Read walkin/windows.csv. List facts that remain uncertain even if the printed times are accurate.
- In households/areas.csv distinguish the city from the counties. Crosswalk the three tract tables by full GEO_ID, not by row order. Count duplicates, mismatches and zero denominators. Keep empty areas for reconciliation.
- Save a two-column note separating source facts and hypothetical conditions.

## 2. Explain the unit

Define a departure protected for all conditions. Describe the difference between choosing the return in advance and after readiness is known. Explain why a time match cannot count riders. Separately define no vehicle, no computer, no broadband and the intersection of the last two. Give one reason a high tract percentage cannot establish a joint household count.

## 3. Reproduce the earlier controls

- For each area compute 100 × B08201_E002 / B08201_E001. Keep M001 and M002 as count margins. For a share p, estimate the percentage-point margin as 100 × sqrt(M002² − p² M001²) / E001. If the radicand is negative use addition as the earlier exercise did. Use proportion p before multiplying by 100.
- Cross Tuesday and Wednesday with 5, 15 and 30 minutes per transfer, 0 or 30 minutes of inbound delay and a 120- or 180-minute visit. Begin at opening or arrival if later. Count each departure once if the visit ends by closing and another same-length transfer fits by any return time. This earlier control has no new boarding buffer or idle cap. Keep 24 settings.
- For the earlier fixed screen try quarter-hour starts, 10 minutes each for check-in and boarding, an idle limit of 90 before and after service, delays 0–30, transfers 5–30, visits 120–180 and no start drift. Check-in must begin at or after opening. Require the latest arrival before or at check-in, the earliest arrival to respect pre-service idle, the latest finish to meet closing and boarding, and earliest finish to respect return idle. Repeat allowing up to five minutes’ service start drift after the nominal start. Keep both appointment and walk-in controls separate.

## 4. Trace two departures

Set the transfer ceiling to 30, the inbound delay range to 0–30, and the total registration-to-release time to 120–180. For each of the first two rows draw a timeline from stop arrival to registration, release, transfer back and ten-minute boarding allowance. Compute the earliest and latest readiness. Try a hypothetical time at minute 765 and a 90-minute wait limit. Mark the interval before each return during which it can be used. Test the two endpoints and one instant just after 765.

## 5. Rebuild without reference code

- For each day and transfer maximum 15, 30 or 45 list the four readiness intervals. Reject any row that could wait over 90 minutes for opening, register after closing or finish after closing. Keep the gate reason.
- Compare no extra return and one optional extra at multiples of 1, 5 or 15 within the retained return range. Exclude duplicate times. A fixed choice requires one interval [return − W, return] to cover the whole readiness range. A flexible choice can cover it with the union. Try all integer W from zero through 1,440, or use binary search. Keep unreachable cases separate.
- For every schedule sort required waits and record the second-smallest finite wait when it exists. Then minimize across schedules. At W=90 instead maximize row count and minimize worst wait among the covered rows. Prefer fewer additions then the earliest addition. Save all candidates and winners. Follow the [stress rules](design.md) for the eight additional Tuesday cases.
- Use households/device.csv and cross.csv. Compute D = B28001_E011 − B28002_E004 + B28003_E004. Check equal totals, nonnegative components and the computer partition. For each tract with V = B08201_E002 and N = B08201_E001, try every J from 0 to V. Keep a value only when all four cells J, D − J, V − J and N − D − V + J are nonnegative. Sum the tract extrema and compare with pooling before calculating.

## 6. Challenge the result

Reduce the optimum wait by one minute and demonstrate which row fails. Try a minute grid instead of quarter hours. Remove return row 3. Suppress the outgoing or returning link. Test the impact of a longer intake. Construct one digital and vehicle table with maximum overlap and one with none for the first tract. Report whether both meet the published margins.

## 7. Defend and hand off

Give a two-minute account distinguishing timing feasibility, a complete journey, a visit and a healthcare outcome. Explain why checking only endpoints can fail when returns are flexible. Identify a condition under which no waiting limit solves the problem. Name the evidence needed for independent validation and for a matched Chicago comparison. State exactly which household claim the tract exercise can and cannot support. Save your work before opening the key. An independent reviewer must assess reconstruction and reasoning.
