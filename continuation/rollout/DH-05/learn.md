# Who owns the check?
1. Explore. Compare the ownership batch alone with the verification batch alone.
2. Explain. P3 has a test but only seven of eight checks pass. The review at day 21 also misses a two-week cutoff.
3. Reproduce. Run `python3 -B run.py feature-copy` in rollout. Filter DH-05-trace.csv by P3.
4. Guided rebuild. Join on ID. Patch only populated columns. Separate missing design, failed checks, missing role and late or missing review. Do not subtract overlapping defects twice.
5. Alone. Use the independent kit and reconstruct every feature status.
6. Extend. Add a backup reviewer and a test for unavailable owners.
7. Defend. Identify the evidence needed to validate the scripted acceptance counts.

Check yourself. Which request lacks a criterion? How many qualify with both changes at day 30? Which miss day 14?
