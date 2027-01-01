# Seven steps · Can the center commit cash on day 3?

Use this private practice set offline. Everything is fictional. The payment arrangements are classroom assumptions. No decision about actual services, financial obligations or billing is involved. Reconstruct the cash and decision layers from frozen operating inputs. The exercise begins after room and office simulation.

## 1 · Separate the decisions

A center is considering a $600 deposit for a future academic workshop on the morning of day 3. It also needs an operating plan. Compare the optional deposit with doing nothing extra. Keep the center's starting cash of $1,800 separate from its temporary funding limit. Do not add that limit to earned money. Predict whether a positive final balance suffices to make the deposit. Explain how you would distinguish postponing the workshop from holding an operating commitment.

## 2 · Read the ledgers

Use gate, plan and seed together to identify an operating run. Linked means a room reopens only after its office post, separate means it reopens after cleaning. Base uses regular office hours, relief extends them and cart shortens cleaning. Each seed supplies the same requests to all six combinations. Each run has 58 visits including eight initial stays, 20 earlier requests and 30 new arrivals. Every visit eventually has a post and an audit.

* operations.csv has one row per funded day. Day 1 is Monday. Operating is the entire daily expense in dollars. Arrivals, posts, cleans and audits are counts. Fields ending by15 or by16 are subsets at or before those local times. Never add them to their totals.
* service.csv has the sum of placement waits in minutes over the 30 new arrivals and the last audit in minutes from day 1 midnight. Use these only for the service screen.
* events.csv has actual simulated timestamps for seeds 0, 255, 256 and 511. Visit names are local to a run. Minute zero counts as arrival for existing stays. An event at minute 1,440 is on day 2. Match one run to its daily counts and explain why arrivals need not equal posts on a given day.

Use only seeds 0–255 before step 6. Select linked, relief, seed 0 for the hand calculations.

## 3 · Trace a single payment

Pay $100 per distinct visit, exactly once. Booking is a hypothetical trigger at first recorded arrival. The other trigger is completion of the office post, even when a room reopens earlier. Neither uses the audit date. Construct both alternatives at end of day and at 16:00. Also test posting at 15:00. An event exactly at cutoff is eligible. Monday through Friday are banking days. An event after cutoff or on a weekend is accepted the next banking day. Credit it on the evening of the second banking day after acceptance. No holidays. For the earlier controls use all posts without a cutoff and credit either that evening or 30 calendar days later.

Find I05, E02 and N301 in events.csv. Assign acceptance and credit dates for the 16:00 posting rule. Using daily totals alone, split each date into before-or-at and after cutoff counts and reconcile the credit counts with the individual visit dates.

## 4 · Build the cash account

Each morning subtract the full operating expense, then the optional deposit once on day 3. Record the low before adding that evening’s credits. Continue through the last payment or operating day, whichever comes later, keeping inactive days. Record paid, posted but unpaid and paid before posting counts separately. The reserve needed is the largest negative morning balance in absolute dollars, or zero if all are nonnegative.

Compare booking and posting under the 16:00 cutoff for day 3 and day 4. Show the exact morning and evening balances with the deposit. Check total receipts, the final cash identity and the difference between the two runs. Produce a day-by-day ledger before calculating means.

## 5 · Make a decision in advance

Test funding limits of $1,800, $2,400 and $3,000. Compare each gate and term separately. Every development stream must finish audits by hour 168, fit the reserve and leave at least $500 after settlement. Equality passes. The $500 requirement applies only after settlement. Determine the largest whole-dollar deposit per plan that preserves all three conditions. If zero fails, report no feasible deposit.

For each of zero and $600, find eligible plans. Retain all within 15 minutes of the smallest eligible mean wait per new arrival. Among those pick the lowest average operating expense, breaking ties by shorter mean wait then alphabetical plan. Record a hold if none qualify. Save the choices before proceeding. State explicitly what happens in the linked case at $2,400.

## 6 · Try to disprove the choice

Use the separate seeds 256–511 without changing the selection. Count reserve breaches, late closes, final-floor breaches and streams failing any requirement. Report the largest reserve excess. Repeat for choices made using booking receipts while actual payment follows posting at the same cutoff. This time keep the chosen plan even when it fails. Do not rescue it by choosing another after the simulated stream is known.

## 7 · Defend the result

Prepare one cash chart or table, the selection grid, your independent calculation and a 90-second recommendation for the fictional committee. Address these questions.

1. Which timestamp is only a proxy and how would a payment file challenge it?
2. Which one-minute cutoff change can push one payment into a different banking week?
3. Could a plan have enough final cash and still fail? Show the first shortfall.
4. Does changing the chosen plan improve or worsen service for new arrivals?
5. Can the model establish that the future workshop justifies a slower plan?

Award one practice point per correct mechanism and one per numerical check or specifically missing input, out of ten. Save the attempt before comparing it with the separate instructor key.
