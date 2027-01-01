# HQ-04 | Who accepted responsibility?
1. **Explore.** Compare free, required and verified with time held constant. Predict whether filling every box resolves ambiguous ownership.
2. **Explain.** In T1 the first receiver acknowledges at minute 30. Unit C receives at 48. A 15-minute check finishes at 45, leaving three minutes. Always use the earlier applicable deadline.
3. **Reproduce.** From transfers run `python3 -B run.py first-copy`. Open first-copy/handoff-audit.csv. Filter to T4, then T7. Look at source_valid and policy_pass side by side.
4. **Guided rebuild.** Fill form.csv with one row per leg. Carry the B result forward into prior_leg_cleared for C. Look up task, language, due and the correct unit's owner. Check acknowledgments separately. Count each blank and each invalid leg once at its own level. If counts disagree, inspect T8 for multiple errors in one row.
5. **Alone.** Open just the independent kit. Rebuild the audit using the same cases. Save the first discrepancy before consulting the key.
6. **Extend.** Find the first extra integer delay that breaks T1. Test your boundary both ways.
7. **Defend.** Present a rule for routing a disputed transfer and a way to observe delays caused by review. Explain whose preferences are missed if language is omitted.

Check yourself. Which chain has two named owners? What is wrong with T7? Does a 15-minute review disqualify T1?
