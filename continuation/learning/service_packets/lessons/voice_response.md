## PE-01 · Which uncertainties should a limited review address?

1. **Predict.** Explain the difference between an equal-unit and a pooled-respondent question.
2. **Read.** Use survey.csv. Check favorable ≤ returned ≤ invited. Within each wave retain site and unit. For the combined view sum the two waves' counts within each cell before division.
3. **Trace.** Work a single site twice. Average its two unit percentages equally, then divide total favorable by total returns. Recompute both at the invitation denominator with every missing response unfavorable and then favorable.
4. **Rebuild the comparison.** For wave one, wave two and both, compare the respondent-only A minus B gap and all combinations of hypothetical missing-response favorability 0%, 25%, 50%, 75%, 100% independently in A and B under each weighting. Record coverage and sign changes.
5. **Work independently.** For each rule in design.md calculate how much one resolved status would remove from the gap width while keeping invitation denominators fixed. Allocate in the prescribed order. Check the first count where half the original width is removed. Under the most favorable possible sequence for each side, test whether the remaining interval clears zero strictly.
6. **Challenge.** Test a budget larger than all missing responses. Compare predicted and recalculated width after resolving one record. Keep actual answers unknown.
7. **Defend.** Explain which missingness assumptions matter for a decision. State what the interval cannot tell you about preferences.

## PE-04 · What happens after the first deadline?

1. **Predict.** Mark first response, original due and follow-up due. Predict whether the first miss can disappear from the record.
2. **Read.** Use complaints.csv. One worker per unit, working through drain. A starts at minute 0, 60 or 120 and B at zero. Due is opened plus budget. Each case uses its minutes without interruption.
3. **Trace.** Take cases in opening then case order. Compare the earliest local finish with the other unit's earliest finish including any transfer time on that worker. Reserve the chosen worker until completion.
4. **Rebuild the comparison.** Unit routing always stays local with zero transfer. Central considers either unit. Rescue considers the alternative only if local finish would be late. Switch only for a strictly earlier finish. For central and rescue test 0, 15 or 30 minutes per transfer at each A start. Compare case-level misses to matching unit routing.
5. **Work independently.** Build the second queue and both rules in design.md, logging releases, starts and finishes. Compute a separate hindsight bound by exploring feasible job orders. For a given timely subset keep the earliest possible completion before trying the next job. Count first misses and hypothetical timely follow-ups separately.
6. **Challenge.** Test a follow-up released after its deadline. Verify that it consumes work and that no rule exceeds the hindsight bound.
7. **Defend.** Respond to a claim that a timely second action proves resolution. Identify the evidence needed to assess that claim.

## HS-05 · Which signals can reach the board?

1. **Predict.** Draw the alert, release and review clocks. Explain why a review may be too late even when a signal triggers.
2. **Read.** Join backlogs and volumes by series and w1 through w8. Keep context.csv closed until retrospective scoring. Missing backlog or nonpositive volume invalidates both measures. The rate is 100 times backlog divided by volume.
3. **Trace.** Follow one series. Compute the current consecutive run at or above 12 and mark weeks at or above 16. For either rule take the union of spike and persistence, once per week.
4. **Rebuild the comparison.** Try both views. Test spike alone and persistence or either with lengths 2, 3, 4. Treat every trigger as immediately reviewed. After freezing the schedule, score episode coverage and delay to first hit. A context window of 0 to 0 means no declared episode.
5. **Work independently.** Return to the three-week design. Schedule each slot without context. Log every trigger week represented in each pending notice. Afterward compare review and trigger weeks to the inclusive context interval. For the retrospective ceiling match each episode to at most one weekly slot after an in-window trigger becomes visible and before its window closes.
6. **Challenge.** Check a gap in a streak, a merged notice, a repeat review and a week-eight notice delayed past the horizon. Reconcile reviewed, pending and in-transit signals.
7. **Defend.** Compare missed episodes to the attainable ceiling. Explain why the scripted context cannot establish actual need.
