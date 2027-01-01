# Restoring the booking ledger

1. Explore. Compare slot and ticket identifiers.
2. Explain. B appears twice with identical intent.
3. Reproduce. In continuity run `python3 -B run.py --output replay`. Review ledger.csv.
4. Guided rebuild. Group unique requests by slot. Match restored values. Mark absent, conflicting and version exceptions before counting eligible rows.
5. Independent. Rebuild the ledger including every hold.
6. Extend. Add another distinct request for C. Reverse the paper stack.
7. Defend. Describe what would permit a reviewer to close an exception.

## Self-check
1. Which slots need review in full East with B present?
2. Which of these clear in West?
3. What changes if B is absent?
