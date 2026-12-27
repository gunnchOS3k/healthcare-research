# RA-02 · Independent grant selection

Use a clean folder containing only [proposals.csv](proposals.csv), [limits.json](limits.json) and this assignment. Save your initial prediction for a $130,000 budget and 84 monthly hours. Decide which grants to schedule and identify the next document you would request.

## Model agreement

Each row is a fictional proposal. The letter is its ID. Internal dollars count against a quarterly budget. Award dollars represent conditional funding. Coordinator hours are indivisible and must all fit in one start month. The readiness and deadline months are inclusive. In the timely case use ready. In the delayed case add late_by to ready and leave latest unchanged. Do not carry hours between months. The five binary fields from access through methods indicate which research areas a proposal covers.

Enumerate every subset, including the empty one. Generate the portfolio label by sorting and joining its letters. In a given setting, maximize the number of distinct research areas represented. Break ties by higher award dollars, lower internal expense and alphabetically earlier label in that order.

1. Screen by budget alone.
2. Screen by budget and total hours across the three months.
3. Screen by budget and a feasible calendar. For each selected grant, enumerate its allowed start months. Require that no month exceeds monthly_hours. Report the first feasible month tuple in ascending order with proposals sorted by ID.

Check all budget and hour alternatives in the input, each with both file conditions. For every choice report the original selection, proposed cost, award, distinct priorities, eligible set count, and minimum missed starts. To count misses, keep the largest feasible subset of that choice without adding other proposals. Break ties with the original ranking rule. Show which grants, award and priorities remain, the schedule and all three monthly loads.

## Stress exercise and new question

Keep each timely winner fixed. Test every subset of the three grants with positive late_by as a set of delayed files. Rescheduling is allowed before the quarter. Substitution is prohibited. Compare this exercise with choosing again after learning which files are late.

Then fix the budget at $130,000, apply all specified delays and separately test 107 and 108 hours per month. Report whether the leading calendar portfolio changes. Explain the smallest monthly limit that allows the budget winner to start in full.

## Evidence to retain

Submit a repeatable program or workbook, one hand-checked schedule, a test that rejects duplicate IDs, a deadline boundary test and a memo under 250 words. Include an alternative priority rule you would ask the committee to consider. Keep a dated record of what you predicted, where your implementation differed and how you verified the correction. Distinguish the choices you made independently from any help you used.
