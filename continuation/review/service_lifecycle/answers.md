# Independent practice · Worked checks

## DH-03

1. **Demand.** One week totals 460 summaries, so 21 days generate 1,380. The outage hides 21 + 20 = 41 items, even if the visible list later empties.
2. **Slots.** On day three each reviewer has 240 − 60 = 180 minutes or 30 slots. Three reviewers supply 90. The two offline days still generated 165 records.
3. **Reconciliation.** Day three ends at 165 + 70 − 90 = 145 actual pending. Day four ends at 145 + 75 − 105 = 115. Of those, 41 remain invisible. Returning them changes visibility without increasing true pending work.
4. **Day five.** Reconciliation uses 41 of 90 slots, so 49 reports are reviewed. Actual pending is 115 + 65 − 49 = 131. Without matching, 90 are reviewed and 90 remain, of which 49 are visible. The unmatched screen first empties on calendar day six, four connected days, but actual work never clears. Reconciled work first clears on calendar day seven, five connected days.
5. **Relief.** Test 128 placements. Intact clears by day 21 with four shifts and reconciled with five. Unmatched always retains at least 41. At seven shifts both use the same relief days, totaling 1,410 available relief minutes after other work. Reconciled still has nine positive closes after the first clearance.
6. **Transfer.** Four outage days with six-minute reviews, seven shifts and reconciliation require 76 matching slots. The team reviews 1,298 reports and 82 remain. The recovery metric is −1.
7. **Defense.** A missing report has no completion timestamp. Counting it as a zero wait would bias the workload interpretation. Measure acknowledged versus generated reports and actual handling minutes. Relief may conflict with other duties.

[Check the calculator and plot](staffing.md)

## DH-05

1. **Inventory.** At 30 days P1 and P6 are initially supported. P2 lacks an owner, P3 has seven of eight passes, P4 lacks a date, and P5 lacks a defined test.
2. **Patches.** The ownership batch repairs P2 and P4. Verification repairs P3 and P5 on paper. Either alone supports four features. Together they support six.
3. **Capacity.** Cumulative demand by days 7, 14, 21 and 30 is 12, 33, 41 and 47. Pooled availability is 18, 36, 54 and 72 cases. The first checkpoint gives Data only six owner-specific slots for P1's twelve cases.
4. **Selection.** Owner-only execution fits P2 through P6, comprising 35 cases. Shared execution fits all 47. Delegating work leaves owner sign-off unchanged.
5. **Bound.** At day seven Data and Design each take six P1 cases. Desk takes P2's five and one P4. The pooled minimum is six per role because day 14 needs 33 units over six role-checkpoints and 33 ÷ 6 rounds up to six. Owner-only needs 12 per role because of P1. Later deadlines fit those capacities. The prescribed pooled assignment delegates 27 cases.
6. **Transfer.** Under the 14-day limit, P3 and P6 fail date eligibility. All other four requests fit 33 cases. For P3 replay every keyboard task without a mouse, flag any interruption, and require Design to inspect the failed step and assign a retest.
7. **Defense.** Data retains P1 accountability if Design executes six checks. Actual qualification, access and independence need validation. A feasible calendar cannot establish technical success.

[Check the feature register and milestones](milestones.md)

## RA-05

1. **Original gaps.** G2 is pending with a blank evidence identifier. G5 initially failed. Their verified replacements are dated 20 and 25 respectively.
2. **Packet.** Use G1's day-zero document on day 29. Day 45's later replay cannot be included before that cutoff. The same timing applies to G3, G4 and G6 updates.
3. **Ages.** At day 29 plus seven, G1 and G3 reach ages 36 and 31. On day 50 plus seven, G2 and G5 reach ages 37 and 32. The day-50 meeting itself passes with G2 aged exactly 30.
4. **Windows.** At horizon zero the valid intervals are days 25–30 and 45–50 inclusive. The weekly agenda hits 29 and 50. The seven-day extension removes every qualifying date because the original replay expires before the first possible extended review and rights expire before the second.
5. **Filing.** Five days of lead delay the first feasible dates to 30 and 50. Only those dates qualify. The weekly calendar reaches 50. Neither lies on the 14-day calendar starting on day 15.
6. **Transfer.** With validity 60, lead five and horizon 14, eligible intervals are days 30–46 and 50–66. The old day-zero replay cannot support a date after 46. The day-45 refresh first enters the packet for day 50. Day-20 rights end the second interval at 66.
7. **Defense.** Hold the extended day-50 packet. The ResearchOffice role lacks fresh scope evidence and Design lacks fresh accessibility evidence. Real rights, oversight, institutional review, ethics, supervision, finance and stopping authority require distinct determinations. Passing this fictional check permits no real action.

[Check the evidence dossier](dossier.md)
