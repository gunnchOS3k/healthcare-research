# Which desk should respond?
1. **Explore.** Keep both agents available. Increase transfer work from 15 to 30 minutes and compare how many responses miss their deadline.
2. **Explain.** In central routing at 30 extra minutes, Q01 occupies A until 45. Q02 could finish locally at 90 or remotely at 75. Its deadline is 75, so reserve B until 75.
3. **Reproduce.** Run `python3 -B run.py complaint-copy` in escalation. Open PE-04-trace.csv in the new folder. Filter to Q02 and Q04, then compare with unit routing.
4. **Guided rebuild.** Draw both queues on one clock. For each desk take the later of opening and last finish, then add service and any transfer charge. Update the chosen desk only. Compare sets of late IDs to uncover displaced work. Check tied arrivals by case ID if queues disagree.
5. **Alone.** Use the independent kit and calculate the 21 distinct settings. The unit baseline ignores transfer charge.
6. **Extend.** Test a protected local slot. Record both the rescued cases and those that wait longer.
7. **Defend.** Argue for a stopping rule when total overdue minutes improve but more people wait past deadline. Show how the exception owner verifies follow-up.

Check yourself. Is Q02 late at 75? When does Q04 finish in this example? Does the rescue rule remove every miss?
