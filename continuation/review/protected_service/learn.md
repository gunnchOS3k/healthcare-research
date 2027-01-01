# A03 | Reconstruct a protected quarter

Start with [practice.zip](results/practice.zip) and this page. Keep your own scratch ledger. Leave the solution files and [answer key](answers.md) closed until you have a recorded result. All figures describe fictional scheduling capacity.

## 1. Orient yourself

Open both files. For each column write down its unit and the period covered. In the quarter table check consecutive week numbers and total paid hours, coverage and research requests. In the district table check how many visit combinations are possible before screening any of them. Explain which field would be counted twice if you added the district time ceiling to the paid hours.

## 2. Build a weekly service menu

Start A, B and C at zero. Advance each integer through its own capacity, including both endpoints. For each triple record the number of visits, smallest district count, total cost and staff hours. Multiply unit time by count. Charge the district setup once when its count is positive. Remove choices above a weekly budget of 1,400, below a minimum of one per district, or above the 16-hour district ceiling. Derive the cheapest minimum plan and the weekly slot ceiling. Write down a plan achieving each.

## 3. Reconstruct the two separate controls

For the weekly district pilot, subtract three teaching hours from its original 16-hour allowance. Keep the same budget and floor. Choose the largest number of slots, then the largest minimum district count, then the lowest spend, then the largest A, B, C tuple in that order. Record the plan.

For the office pilot alone take four weeks of the quarter table. Add 12 relief hours per week. Protect required coverage and eight teaching hours. With no district work, fill as many four-hour blocks as possible from the unserved requests plus those released this week. Carry unfinished requests only. Record assigned blocks and closing backlog for each week. Explain why the two old answers cannot simply be added together.

## 4. Walk through the new joint ledger

Now apply teaching only once, at eight hours per week. The district ceiling stays at 16. The one weekly paid pool includes the 12 relief hours. Check the first week with four blocks and the district triple (8,1,2). Calculate the slack. For week 4 assume zero opening backlog and try the triple (3,1,1). How many blocks fit and how many requests remain? Test again if week 4 loses eight hours. Identify any failed promise.

## 5. Rebuild without a template

Use 13 weeks with these controls. Start at cumulative blocks zero with no slots, closing backlog sum or cost. For each week do the following.

1. Add the new requests to the running releases. For each reachable total so far, try all integer block counts this week through both remaining releases and available time divided by four, rounded down.
2. Deduct coverage, teaching and the assigned blocks from paid hours with relief. Find the best menu entry fitting the remaining time and the district ceiling. If several give the most visits, use the cheapest then the largest district tuple. Skip impossible entries.
3. Label the new state by cumulative scheduled blocks. Retain the path giving the most total visits so far, then the smallest sum of weekly closing backlogs, then the smallest visit spending. Break remaining ties by choosing the lexicographically largest sequence of weekly (blocks,A,B,C) tuples, comparing the first difference.
4. At quarter end test minimums 0, 32 and 64. Among eligible totals, select the most slots, then the most blocks. Compare the slots for the same three cases when teaching falls to zero. Calculate the full protection loss in both orders. Prove upper bounds on slots in the two eight-hour cases with minimums 32 and 64. Start with the maximum weekly service and the release limit on week 1.
5. Check your main totals a second way. Hold cumulative slots fixed instead. For each weekly slot count retain the least possible hours. Update the maximum cumulative blocks completed subject to arrivals. Explain why this identifies the same attainable frontier.

## 6. Try to break the result

For each exact feasible count k write V(k), the highest slots available. For which nonnegative weights λ does V(60) + 60λ match or beat every other V(k) + kλ under the eight-hour setting? Check which counts tie there. Could a weighted score force 60 uniquely?

Then enumerate budgets 500, 800, 1,400 and 2,200, teaching hours 0, 8, 16 and 24, weekly floors 0 through 3, relief hours 0, 12 and 20, and losses 0 or 8 in weeks 4, 8 and 12. Use the same three targets. Charge 45 per relief hour separately. At the earliest failed week distinguish mandatory coverage, teaching, district budget and district time in that order. Keep quarter-level research failure separate. Compare the disrupted full protection result with 12 and 20 relief hours. Find a setting that fails only at quarter end.

## 7. Defend the decision boundaries

Give a two-minute explanation of why losses depend on the order in which protections are added. Explain what happens to a release in week 13, whether a spare hour can be moved, and whether a scheduled research block proves work occurred. Identify two staffing assumptions that could change the result, one reason district floors do not measure real access, and one way to validate a competing model without using identifiable records. Explain which evidence would belong in a separate study about starting funded projects.

Save your input record, a weekly witness, a proof or second calculation, and your unresolved questions. Compare with the key only after recording all four. No learner completion or proficiency is assumed.
