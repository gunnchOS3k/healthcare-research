# Two exercises • What did the records actually establish?

Keep the [public page codes](../../community/codes.csv) separate from [fictional units](../../community/routing.csv) and [fictional requests](../../community/referrals.csv). No public page represents one of the simulated desks. Work offline. Use the [answer key](key.md) after making your own attempt.

## PH-03 • Work out a check budget

1. On 1 January 2027, count days since the saved review on 27 December 2026. For the exercise allow positive codes to be reused up to and including day 30. A blank date prevents reuse.
2. Treat 1 as explicit, 0 as absent from the reviewed text and ? as unclear. Under strict coding, both 0 and ? need checking. For instance page R has ?, 0, ? and needs all three checks. Repeat for S, U, N and P.
3. With five checks, maximize fully documented pages. If one attempted check can remain unresolved, what is guaranteed? How many checks would be needed to keep one documented page in each region despite one failed attempt? Use the [region column](../../community/directory.csv).
4. Mask the dates. Recompute the bounds. Explain why a review date is different from a provider update date. Compare with the five-check rows of [directory.csv](results/directory.csv).

## CP-04 • Reconstruct the event order

1. Take all ten requests at minute zero. Use a 30-day age gate, exact group and language, five backup permits and ascending case IDs for ties. Refresh fictional D for 20 minutes and keep the original owner fields. Each send takes ten worker minutes. After sending, add the receiving unit's delay to get its reply minute. The worker remains free while waiting.
2. Q1 is ready at zero, sends at 30 and receives an owned yes at 90. For Q2, decide whether B is fresh. Determine the time of the first reply. Trace Q3 through its ownerless reply and the backup permit check. Which other cases use those permits?
3. Partition all requests at 480 minutes into unsent, sent without a reply, replied without named acceptance and named acceptance. Check against the [event log](results/dispatch.csv). Filter D, E_owner 0, backup_limit 5, ascending.
4. Suppose at least 60 minutes must follow acceptance and each desk can complete at most one request. Bound completions. Raise permits to ten and repeat. Actual service outcomes must stay unknown.

**Oral defense.** Why might refreshing a listing increase contacts while reducing timely handoffs? How would one distinguish an unanswered request from a completed service if only dispatch timestamps were available?
