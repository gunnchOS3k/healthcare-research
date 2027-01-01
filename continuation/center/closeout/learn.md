# Close the academic center's books

Private classroom case. Work from the three files in this exercise alone. Use a blank sheet and a calculator, or implement your own scheduling method. No patient information, external contacts or real policy decisions.

## The starting point

Two days have elapsed. The clock counts minutes since midnight at the beginning of day one. The next day starts at 2,880. Read visits.csv, where empty event times indicate unfinished stages. Initial stays start with I, early requests with E and late requests with L. Room numbers range from 1 through 8. The seven time fields from arrival through audit report the state **only through the cutoff**. Stay, forms and transport allowances apply to unplaced requests. Read opening.csv for prior spending and posts. Opening funds on day one were $1,800. Teaching and protected desk work are complete.

### The rules

- There are no new requests. Keep the same cohort through every step. Place waiting requests in order of arrival and then ID in the lowest free room. At a placement, add stay time and then the larger of forms and transport time to get departure.
- A single cleaning crew at a time works 07:00–15:00 and 15:00–23:00. Allow 45 minutes per clean. Complete within one shift. Among departed records take earliest departure first, then ID. Post only after the clean. A room becomes free at the end of posting.
- Buy the same office window each extra day until all files are audited. Compare 08:00–12:00, 08:00–16:00 or 08:00–18:00. On the last two choices reserve a paid 12:00–12:30 break. At a free quarter hour post the earliest clean record first (ties by ID), for 15 minutes. If none can be posted, audit the earliest posted record still due for 30 uninterrupted minutes. If neither fits, move to the next quarter hour. No new outage or teaching.
- Buy both cleaning shifts and carts for $520 per extra day starting with an unplaced, active or unclean visit. A kit costs $5 per new clean. Pay the whole office window at $32 per hour for the first eight hours and $48 per hour beyond eight. Include a $25 terminal per day and $8 per new audit. No added receipts for audits. Each completed post earns $100 once, paid at the end of that day or 30 days later. Deduct the day's costs before adding any receipts due. An advance equals the amount needed to keep the unfinanced balance from going below zero. Calculate final cash separately without borrowed money.

## Seven stages

1. **Explore.** Count files, unplaced requests, unfinished posts and unfinished audits. Draw a line from the first unposted clean room to the waiting request it could unblock.
2. **Explain.** Show how a post changes both the room and cash ledgers. For a warm-up, a fictional clean ends at minute 3,365. The coordinator is free. Work out the earliest quarter-hour posting start and the time the room becomes usable.
3. **Reproduce.** Rebuild the hour-48 position using the visit rows. Reconcile prior posting counts to the daily cash file. Sum placement waits through the cutoff only, excluding initial stays.
4. **Rebuild with guidance.** Begin with the longest window. On a fresh timeline first draw office breaks and cleaning boundaries. Fill the first eligible posting, check waiting placements at its end and schedule any new departure. Repeat in time order. Mark every audit once. Never add a half-hour job across a break.
5. **Rebuild independently.** Close this page after copying the rules. Recompute all three shifts from untouched files without using an earlier schedule. Compare last audit time, final wait minutes, daily spend, advance and final cash. Find the least expensive plan with every audit done by hour 96. Break ties by earlier finish and then alphabetically by policy name. In the absence of a feasible choice report that fact.
6. **Extend.** Move the deadline to hour 72 and switch the payment lag. Separately reprice the terminal at $50 instead of $25. Explain when extra days matter more than overtime. Do not silently alter the original comparison.
7. **Originate and defend.** Present a 90-second proposal to a mock panel. The chair asks why a less expensive day can cost more by settlement. The finance lead asks whether final cash is available at hour 48. A community member asks whose delay was missing at the cutoff. Offer one independent measurement that could overturn your recommendation.

Before checking a key, save your assumptions, timeline, two cash ledgers and one unresolved question. If counts fail, check for double-counted events, pre-cutoff charges charged again or a room released at cleaning instead of posting. A second reviewer should be able to reconstruct every transition.
