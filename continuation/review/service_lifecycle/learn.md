# Seven stages of independent practice

Extract the [input-only archive](results/inputs.zip) into a new private folder. Keep a separate worksheet for each exercise. The [design](design.md) supplies rules and tie breaks. Start with a prediction. Save calculations and an oral response before opening the [answer key](answers.md). Use only the supplied fictional tables. Keep any personal notes, corrections or feedback outside the research tree.

## DH-03 · Can a screen clear too soon?

1. **Predict.** Open week.csv. Repeat the seven rows three times. Start a ledger with day, generated, opening pending, slots, reviews, matching work, visible close and missing close. Predict the effect of failing to transfer every fourth offline summary.
2. **Build capacity.** Set initial outage to two days, processing to six minutes and permanent staff to two. Add a third person on each of the first seven connected days. For each staff member subtract competing minutes from 240, divide by six, discard partial slots and only then multiply by staff count. Force zero processing on outage days.
3. **Reconcile.** In each outage day set aside the integer part of generated divided by four. Keep all remaining records in order of generation. Run one replay with the withheld records never visible. In the second, restore them on the third connected day and charge one additional standard slot per restored item before reviewing reports. Preserve original arrival dates.
4. **Check the ledger.** Each day add arrivals, then subtract only completed reviews. Check that cumulative generated equals completed plus visible or retained work plus missing items. Rebuild day five by hand. Find the first visible and actual empty closes in connected days.
5. **Choose shifts.** Try every subset of the first seven connected days as relief days. For each shift count select the lowest true day-21 backlog, then the fewest total pending report-days then earlier relief dates. Find the smallest count clearing day 21 for each feed.
6. **Challenge.** Repeat at four outage days and seven relief shifts in the reconciled feed. What remains? Plot the 21 closing values. Identify later positive closes even if the backlog first clears.
7. **Defend.** In one minute explain why an unmatched item has no completed wait. Name two measurements needed to validate a real workload estimate and a concrete reason a relief plan may be unavailable.

## DH-05 · When does an owner become a bottleneck?

1. **Predict.** Inspect features.csv and changes.csv separately. For each request list missing acceptance evidence, incomplete tests, missing role or date issue. Do not sum defect counts as a count of requests.
2. **Patch carefully.** Copy the features table. Apply only nonempty patch fields by ID. Test neither batch, each batch separately, then both. A complete request needs a criterion, unique script, positive required count, all cases passed, named owner and check day in the allowed range.
3. **Price the work in cases.** With both batches and day 30, give each of three roles six units at checkpoints 7, 14, 21 and 28. Each case uses one unit. List cumulative cases due by each deadline. No unit can occur after the check day.
4. **Select.** With execution restricted to owners, enumerate subsets of traceable requests and reject any exceeding a role's cumulative available units by a deadline. Maximize complete requests, then cases, then prefer earlier IDs. Repeat using all three roles' shared capacity. Keep original sign-off ownership.
5. **Reconstruct.** Allocate the selected cases by earliest deadline, then ID and alphabetical executor. Record role and day totals. Find the smallest per-role capacity allowing all traceable requests in each routing rule. Explain why total capacity alone cannot settle the question.
6. **Challenge.** Shorten the maximum signed check date to 14. Keep both patches and the six-unit pooled rule. Distinguish missing eligibility from unscheduled work. Draft one acceptance replay and follow-up procedure for P3.
7. **Defend.** Describe who signs off when a different role performs a check. Name a reason pooled execution could be impossible and state why a scheduled case carries no evidence of passing.

## RA-05 · Can a current packet go stale before follow-up?

1. **Predict.** Compare dossier.csv and additions.csv. Identify which gates originally lack verified evidence. Draw the record dates for each of six gates.
2. **Freeze the packet.** Start with daily meetings from day 15 through 90. Subtract the lead time to get the packet cutoff. Keep only the latest eligible record per gate. Start with no lead. Reject absent records, blank evidence IDs, missing stewards and unverified dispositions.
3. **Apply age limits.** With validity 30, compute age as meeting day plus the requested horizon minus record day. Equality passes. Compare a horizon of zero with seven days. Identify failing gates on days 29 and 50.
4. **Build intervals.** Mark every qualifying date. Combine consecutive dates. Intersect with the weekly agenda beginning day 15. Which valid intervals contain a meeting? What changes at a seven-day horizon?
5. **Change filing.** Freeze packets five days early at horizon zero. Recalculate valid dates for daily, weekly and fortnightly meetings. Keep the meeting origin fixed.
6. **Challenge.** Extend validity to 60, retain five days of lead and require a further 14 days of freshness. Derive the gap between qualifying intervals from the record dates. Explain why the replacement cannot be used earlier.
7. **Defend.** Give a committee recommendation confined to the exercise. Identify two pieces of missing evidence, a role accountable for each, and the independent determinations still needed before any real study.
