# Which signals reach the board?
1. **Explore.** Compare count and rate spike rules before opening the context file.
2. **Explain.** S4 at week three has 22 outstanding against 200 requests. That is 11 per 100. The count exceeds 16, while its rate misses the spike threshold.
3. **Reproduce.** From escalation run `python3 -B run.py board-copy`. In board-copy/HS-05-trace.csv compare S4 and S7. Inspect S5 for a missing week.
4. **Guided rebuild.** Join by series and week. Count consecutive qualifying weeks, resetting on a gap or low value. Flag from the first qualifying endpoint onward. Use the maximum of binary flags for either. Compare the finished ledger with context only after the decisions are frozen.
5. **Alone.** Use the blank practice kit. Recreate all 14 settings. Verify that simultaneous triggers add one review.
6. **Extend.** Introduce a two-week pause after a review. Predict which board items disappear and recompute first-review delay.
7. **Defend.** Explain a control that would be falsely flagged under one workload definition. State what evidence would change its classification.

Check yourself. When does S5 first qualify with three consecutive weeks? Can S8 week three trigger? Does S4's high count prove worsening performance?
