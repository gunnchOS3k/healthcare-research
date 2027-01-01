# A07 • Would you sign before you know the update?

[Try the case](Practice.zip) · [Initial choices](contracts.csv) · [Decisions after each update](outcomes.csv) · [Design](design.md) · [Literature notes](sources.md) · [Venue holds](routes.md)

**The same update can follow two defensible initial choices.** In one forecast the director must allow for no evening gain at all. With a tighter forecast, the director knows that at least three evening slots will open. Both forecasts are compatible with the trainer taking a slot and the second-day trial being canceled. Compare the two choices before judging the result.

## Facilitator key

Keep evening and daytime denials in different columns. The unchanged two days leave 12 evening requests unmet and no daytime denials. The scoring convention in this case is two points of loss per unmet evening request and one per daytime request. A trial costing five daytime slots is worthwhile by this convention if it gains at least three evening slots. No real service priority has been set.

1. **Protect.** In the linked exercise this closes both days to a trial. If each trial would have gained four slots, each is worth 8 minus 5, or three points. The largest avoidable loss is six.
2. **Commit.** If the first day gains nothing and the second is canceled, the five displaced daytime slots buy nothing. Five is the largest avoidable loss. With a guarantee of at least three slots, the forced first trial is always worthwhile. The second remains optional. Worst loss relative to a director with advance knowledge falls to zero.
3. **Reserve.** The director can adapt both days. At most the one-slot deposit separates this decision from the best informed arrangement. When both trials are worthwhile the deposit is entirely avoidable. Worst regret is exactly one.
4. Choose reserve for the wide forecast and commit for the narrow one. After the actual update, both run day one only. Commit leaves five daytime and nine evening denials, a loss of 23. Reserve leaves six and nine, a loss of 24. Protect leaves zero and twelve, also 24. A single answer written afterward could look optimal while concealing the overnight risk.

## Extension and reconstruction

Open day two to all contracts. The worst cost of protection at weight two falls from six to three. Reserve is still best for the wide forecast. With weight 1.5, the cost of protection falls from two to one, tying reserve at one. State all tied choices.

For any day, multiply the evening gain by its weight and subtract five. Choose optional moves only when the result is positive. When it is zero, prefer fewer moves. For each update compare all three contracts after the optional choices. Subtract the smallest loss in that same update and take the maximum of those differences for each contract. Retain every minimizing contract. See [calculation](choices.py) and [independent identities](test_choices.py).

The minimizing set changes between forecast ranges in 28 of 42 matched settings. The linkage rule changes it in three of 42 comparisons holding the forecast range fixed. In 20 of 42 wide settings and four of 42 narrow settings, even the best initial option has positive worst regret. These settings share inputs. They provide no frequencies of management behavior.

Run `python3 -B choices.py`, `python3 -B practice.py` and `python3 -B -m unittest discover -v`. Each of 1,260 rows records the best feasible follow-up choices given a contract and update. In contracts.csv, columns protect, commit and reserve are worst regrets, expressed as exact values.

**Defense.** Would two interchangeable answers after the update reveal a good initial decision? Ask for the information available at signing and the rejected alternatives. Require explicit agreement on valuation, deposits, rights, forecast support and actual context. The [historical prompt](../../training/HE-04/inputs/case.md) did not specify binding contracts. This constructed contrast and the [related scoring exercise](../reading_g17/README.md) share one case. Neither compares observed learners, justifies multiple publications or establishes management competence.
