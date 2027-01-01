# Seven-stage practice · Keep the denominator visible

Choose one track and use a new private worksheet. Complete all seven stages for that track before opening the [key](answers.md). Preserve your first calculation and corrections. Use only supplied inputs. The exercises do not require personal records or communication with anyone outside this folder.

## 37 · HQ-01 · Facility scorecard

1. **Predict.** Could the same median conceal a large coverage loss? Write what would change if a volume floor rose from 1 to 300.
2. **Define.** Inspect [the cached panel](../../benchmark/input.csv). Count unique facility IDs as text. Explain why two rows for each facility cannot be combined. Write the target measure and dates above your work.
3. **Reconstruct.** For Indiana READM_30_HF rows covering July 1, 2023 through June 30, 2025, separate footnote 1, 5 and 29. Hold 29 out for the first calculation. Only now check positive numeric denominators and scores from 0 through 100. Apply the 300 floor and reconcile every target row.
4. **Calculate.** Sort the eligible scores numerically. Which one-based position gives the median? If ten eligible scores are dropped, which original positions give the two extreme retained medians? Compute the interval and retained share of all target facilities.
5. **Rebuild independently.** Start again using only the panel in a fresh sheet. Repeat at floors 1 and 300, allowing the partial flag first and then excluding it. Keep a mutually exclusive reason for every row. Compare your totals with [the log](results/exclusions.csv).
6. **Test.** On paper use five invented values 3, 9, 10, 20 and 25. With one deletion find both retained medians. What if five are dropped? Leave these numbers outside the public panel.
7. **Defend.** Give a one-minute explanation of why a stable median cannot justify ranking facilities. Distinguish a score deletion range from the uncertainty around any one facility estimate.

## 38 · HQ-02 · Handoff exceptions

1. **Predict.** Write whether an assignment by the end of the shift proves the acknowledgment was timely.
2. **Define.** Open [tickets](../../escalation/HQ-02/inputs/reports.csv) and [roster](../../escalation/HQ-02/inputs/roster.csv). Mark each due minute and each shift end separately.
3. **Trace.** Apply [the workflow](workflow.md) with A returning at 90 and original cover available at opening. Schedule each desk one report at a time. Follow R09 and R10, identifying the earliest achievable finish before adding a second desk.
4. **Calculate.** Open the new desk at minute 230 with ten-minute attempts and immediate confirmation. Compare a successful first confirmation with a lost first confirmation. Show each attempted interval, confirmed owner, acceptance minute and missed share across all reports.
5. **Rebuild independently.** Start a fresh assignment for A absent through 240 with no original cover. Keep the new desk at 230. Compare successful and failed first confirmations. Reconcile on-time, late, unassigned and active minutes before consulting [the case log](results/ownership.csv).
6. **Test.** On a separate sheet try a ticket opening at 240, due at 250, with a desk ending at 250. What changes with a failed first response or an added five-minute confirmation requirement?
7. **Defend.** Explain how the number of late reports could fall while unowned work rises. Name the missing evidence needed to claim that an acknowledged report was resolved.

## 39 · HQ-03 · Follow-up reconciliation

1. **Predict.** Would reducing the total number of unknowns always help the channel with the largest missing share?
2. **Define.** Read the [four synthetic rows](../../outcomes/HQ-03/inputs/cohort.csv) and [cohort rules](cohort.md). Pool counts by program. Check that event, clear and unknown categories exhaust eligibility before and after every reconciliation.
3. **Reconstruct.** Derive each packet's workload points and recovered counts. Enumerate the subsets affordable at a 24-point budget. Keep phone and web totals separate until the final division.
4. **Calculate.** Compare A phone plus B phone and B web against A web alone. Compute the observed gap, both full-cohort endpoints and the largest unresolved percentage across the four cells. State which option each objective selects.
5. **Rebuild independently.** On a fresh sheet list all 16 subsets. Sweep integer budgets from zero to 46. Plot the minimum and maximum gap for the narrowest-range choice. Compare with [the plot](results/sensitivity.svg) only after saving the attempt.
6. **Test.** Use all four packets. Can a tie occur? Give the additional integer event counts needed in each program. What changes if that final packet of work cannot be afforded?
7. **Defend.** Explain why the choice uses retrospective information. Identify two facts to obtain before expecting the same results on a new cohort.
