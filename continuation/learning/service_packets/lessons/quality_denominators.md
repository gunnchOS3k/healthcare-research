## HQ-01 · Who remains on the scorecard?

1. **Predict.** Explain which facilities a volume floor might remove and what a stable median would fail to show.
2. **Read.** Use only the cached Indiana panel in input.csv. Preserve Facility ID as text. Check one row each for READM_30_HF and Hybrid_HWR per facility. Never turn scores into counts.
3. **Trace.** Screen in order by Indiana and target measure, exact dates, then footnotes. Exclude 1 as small and 5 as unavailable. Allow 29 only when partial coverage is enabled. A blank footnote is acceptable. Stop on other codes. Next require a positive integer denominator and score within 0–100, then apply the inclusive floor. Mark incomplete intervals when either end is blank or Not Available.
4. **Rebuild the comparison.** Start at floors 1, 100 and 300 excluding partial rows, then floor 1 including them. Record one disposition per source row, target coverage and median, minimum and maximum included score. Use the mean of the central two scores for even size.
5. **Work independently.** Apply every screen and omission count in design.md. Compute both trimmed medians and remaining coverage. Keep interval completeness, arbitrary deletion and exclusions separate.
6. **Challenge.** From a five-value toy panel enumerate all single deletions. Check your bounds and an empty retained panel. Do not blend the toy values into the source.
7. **Defend.** Show coverage next to each median. Explain why this descriptive panel cannot justify ranking or a performance payment.

## HQ-02 · Who acknowledges a missed assignment?

1. **Predict.** Draw the lead and shared cover schedules. Which event ends the original acknowledgment clock?
2. **Read.** Match reports.csv to roster.csv by eligible unit or both. Due equals opening plus budget. A role can serve one job at a time. Use that role's minutes and require completion by its end.
3. **Trace.** Order by opening then ticket. At each report try each role's earliest start after availability and opening. Add lag to opening for cover only. Choose earliest feasible finish, then prefer local lead, then role name. Reserve that time immediately even if late. Without a fitting option mark unassigned.
4. **Rebuild the comparison.** Vary A return over 0, 90, 240. For each try no cover or cover starting at 0 or 60 with lag 0 or 30. Keep other roster bounds. Count late and unassigned separately by unit.
5. **Work independently.** For the extension use only the cover settings specified in design.md. Build the second desk log from originally unassigned tickets. Retain failed tries and full duration. Preserve original owner and final status separately.
6. **Challenge.** Check an attempt ending at shift end, equality at due time and a failure with too little retry time. Reconcile occupied versus paid minutes.
7. **Defend.** Give a short handoff briefing separating ownership, timing and unobserved resolution.

## HQ-03 · How much remains uncertain after review?

1. **Predict.** Explain why the order of two reconciliation packets might depend on which denominator matters most.
2. **Read.** Use cohort.csv. Subtract repeat_rows and short_window from screened. Check this eligible count against documented events, confirmed clear and unknown. The endpoint spans days 1–30. Keep found columns hidden until applying a selected packet.
3. **Trace.** For one program-channel row move found event and clear counts out of unknown. Compute events among known records. Preserve the original eligible denominator for full-cohort estimates.
4. **Rebuild the comparison.** Compare no packets with all four. For phone, web and pooled counts, cross assumed event shares among remaining unknowns in A and B independently at 0%, 25%, 50%, 75%, 100%. Separately enumerate all integer unknown-event totals by arm and compare A minus B in percentage points to the known-record gap.
5. **Work independently.** Apply each four-bit selection in design.md. Calculate sharp pooled gap bounds, individual unresolved fractions and workload from initial unknown counts. Keep both objectives and all budget ties. Plot the requested interval against budget.
6. **Challenge.** Check the zero and full budgets. Compare an integer tie search to bounding zero. Reconcile all records after each packet.
7. **Defend.** Describe the information that was unavailable before packet selection and a condition under which the retrospective rule would fail.
