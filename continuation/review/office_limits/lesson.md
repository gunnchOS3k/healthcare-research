# Independent office practice

Work in a fresh private folder with the [rules](design.md) and the three supplied fictional inputs. Save one prediction, a worksheet or short program, a corrected comparison and an oral explanation for each track. Stop at the simulated administrative endpoint. Use no actual records or institutional processes.

## 52 · RA-01 · Eight extra shifts

1. **Explore.** Two plans place eight extra shifts on days 3–10 or 7–14. Predict which will deliver more timely setups and which will leave less unfinished work. Write down what would change your answer.
2. **Explain.** Compare the [startup rows](../../researchoffice/RA-01/inputs/startups.csv) with version one of the [documents](../../researchoffice/RA-04/inputs/documents.csv). Verify shared IDs and fields. For P01, P02 and P06 write each readiness date by version using no delays. Identify a missing dependency. Describe the distinction between meeting the original deadline and having current work finished on day 30.
3. **Trace.** Use the active version, deadline order and no closure. Draw the first 14 days with a second seat on days 7–14. Mark transitions first. For every opening with new work, list eligible packets before dispatching. Trace P02, P03 and P08.
4. **Guided rebuild.** Extend the chart through day 30. Multiply occupied shifts by six hours. Separate time on the latest versions from time on superseded versions. Classify each missed deadline by counting backwards from its due day to its latest possible open start.
5. **Rebuild independently.** Start from blank records and repeat for all five staffing plans. Cross version mode, positive use-scope date lag, priority and day-9 closure. Save outcomes for all twelve IDs and all available shifts. For the original no-delay pair, identify which two files exchange timely status across the temporary windows.
6. **Test.** Change the use-scope lag to five days and retain the day-7 window. Which first constraint is most frequent? In a separate edge case, close day 9 and calculate the new last shift of that temporary window. Explain why a single remaining temporary shift cannot take two days of work.
7. **Defend.** Present a conditional choice to a fictional manager. Include an individual delay hidden by the aggregate, an assumption about rework and the reason a completed setup cannot establish authority to begin.

## 53 · RA-03 · Fixed relief money

1. **Explore.** Estimate whether spending $7,020 on 12 added hours each week protects 16 teaching hours every week if weeks 4, 8 and 12 each lose eight hours.
2. **Explain.** Read [the weekly roster](../../researchoffice/RA-03/inputs/quarter.csv). Count total service demand and requested research blocks. Calculate the relief pool in hours. Explain why teaching missed in week 4 cannot be made good by a quiet week 13 under these rules.
3. **Trace.** For weeks 1–4 apply even relief, staffing losses and the 16-hour target. Write paid hours, coverage, delivered teaching, residual whole four-hour blocks and backlog. Then replace weekly relief by 0, 12, 12 and 28 hours. Recalculate week 4.
4. **Guided rebuild.** For an exact search start with zero assigned relief and zero backlog. In each week add 0 through 28 relief hours by fours. Record service and teaching gaps, carry requests beyond the available blocks, and add closing backlog to block-weeks. For matching totals of assigned relief and backlog, retain the best prefix according to the rules. Compare final states at exactly 156 hours. Why does this pruning preserve the best complete plan?
5. **Rebuild independently.** Use the full weekly roster to derive a normal plan and a disruption plan for each budget and teaching target. Keep both schedules fixed. Evaluate both and even relief under each actual attendance case. Plot research work versus teaching targets at 156 relief hours. Flag unfulfilled service or teaching. Compare ending backlog and block-weeks at the 16-hour target.
6. **Test.** Enumerate all four-week allocations with weekly additions limited to 0, 4, 8 or 12 hours. Group by total spending and verify your search. Separately compare the 24-hour target under actual disruption and 156 relief hours. Can a higher research total conceal an infeasible plan?
7. **Defend.** Explain what a 28-hour peak entails. Give one reason to choose a particular fixed plan, one cost of choosing it under different attendance and one unsupported assumption that could reverse the decision.

## 54 · RA-04 · A version change while a file travels

1. **Explore.** Predict what happens to a file that is complete when sent but replaced at opening on its due day. Identify the difference between an obsolete attempt and a prior valid transfer.
2. **Explain.** Read [the version log](../../researchoffice/RA-04/inputs/documents.csv). Create a tracker with one current row per packet per day. For day 20 with no delay, count all missing items and first holds by type. Explain the mixed-version error test.
3. **Trace.** Set five-day scans, three days in transit and one receiving slot per day. Use no extra delay. List the day-5 entrants in service order. Compare the transfers on days 8–11 with arrival-only validation versus daily cleanup.
4. **Guided rebuild.** For each version record first complete date, first scan, due date, disposition, retirement and waiting days. A superseded version stops accruing waiting at the earlier of its valid transfer or retirement. Calculate the difference between the two policies, including slots used and current versions delivered.
5. **Rebuild independently.** Use the input alone to replay every schedule in the design. Produce both the daily gap tracker and the per-version log. For every setting, reconcile the twelve current packets to mutually exclusive categories, then reconcile all receiving slots used.
6. **Test.** Set ten-day scans, seven days in transit and no added delay. Keep arrival validation. Compare one slot with two. Name a pending packet a second slot can help and one it cannot. Test immediate transfer with twelve daily slots and daily scans.
7. **Defend.** Challenge the claim that fewer waiting days always indicate a better desk. Identify a missing workload cost and a denominator change that could make delays look shorter. State exactly where this review exercise ends.
