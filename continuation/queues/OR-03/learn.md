# How much notice is useful?

1. Set the absence threshold to 20 and standby notice to 48. Predict why reminders both too early and too late may fail.
2. Explain the two tests. For an absent booking with a reachable channel and a 72-hour response window, a 24-hour reminder may release the slot but misses the 48-hour standby threshold.
3. Reproduce day one in booking_days.csv for a 48-hour reminder. Count the seven qualifying absence draws. Five release. Limit the replacements before subtracting them.
4. Make one flag column per rule. Calculate absent first, then released, then eligible for standby. Group by day before capping at three. Compare against zero lead. If the no-reminder scenario releases any slot, check the requirement that lead exceed zero.
5. Use the independent kit without the formulas.
6. Extend by shrinking standby capacity on selected days. Report how the best lead changes.
7. Defend a policy that offers a non-digital route. Explain how to assess burden without messaging anyone.

Check yourself. How many day-one slots remain empty at 20/48/48? Can an unreachable absence release a slot? Which lead can satisfy 96 hours of notice?
