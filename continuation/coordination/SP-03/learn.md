# Which tasks lack owners?
1. Explore. Compare primary alone to a 30-minute backup request.
2. Explain. J3 declines at minute 10. Immediate fallback with 45 minutes to respond finishes at 55. With 30 extra staffing minutes that becomes 85 against a 60-minute deadline.
3. Reproduce. Run `python3 -B run.py ownership-copy` from coordination. Find J3 and J5 in SP-03-trace.csv.
4. Guided rebuild. Mark each valid acceptance. Flag missing or ambiguous names. Calculate fallback start before adding delay. Check that cases with two unresolved tasks are counted once at case level.
5. Alone. Use only the challenge and tasks. Reconstruct the case map from unit to facility to home.
6. Extend. Prevent two concurrent Desk1 reservations. Measure which conclusions change.
7. Defend. Explain the distinction between accepting work and completing it.

Check yourself. Who wins the J5 tie? What if no backup replies for J8? Does a refused task always miss its deadline?
