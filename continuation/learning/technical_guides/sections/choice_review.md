## Borrowed · HP-02 · What supports a claim?

Use HP-02/copy.csv. Split the lowercase wording into words. Every row requests count. The word exactly or disorder adds accuracy. Disorder also adds purpose. A team audience adds audience. Deduplicate requests within each row. Treat proof as space-separated tags.

For each required row and tag, find supplying rows in the selected scope. Row means just the same ID, wording means identical wording regardless of audience, screen means identical screen, and collection means all rows. If accuracy is lost, exclude every accuracy tag. If a source ID is absent, exclude its tags but keep the row and all its requests in the inventory. Count gaps as unsatisfied row-tag pairs and incomplete rows separately. A borrowed tag has an available supplier but none on the requesting row. A newly complete row has zero gaps and at least one borrowed tag.

Cross all four scopes, lost accuracy off or on and no absent source or one ID at a time. These are fictional records and bookkeeping assumptions. They do not establish whether a statement is true or suitable.

### Seven stages
1. **Predict.** Decide what could change when matching by wording instead of identifier. Keep the original claims fixed.
2. **Explain.** Draw separate lists for prompts and suppliers. Distinguish a missing tag from an entirely absent claim.
3. **Trace.** Make a prompt ledger for the first three claims. For each candidate supplier record its ID and audience.
4. **Compare.** Keep all accuracy tags and all sources. Compare A row to B wording on gaps, borrowed tags and newly complete records.
5. **Rebuild.** Evaluate every scope and loss setting. Verify that every request is counted exactly once as own, borrowed or missing.
6. **Stress.** Remove one supplying attachment. Keep its claims in the ledger and trace the change to each dependent record.
7. **Defend.** Explain which contextual differences require a human review before one attachment could support another claim.

## Appeal · HP-03 · Contact and review capacity

Use HP-03/notices.csv. Every ID seeks one receipt. Restore a reason from recorded only when it exists. A substantive matched reason must be recorded as time or full. Add phone to each offered channels set and intersect with usable. Treat the person as phone-only only if usable itself contains phone alone. One receipt uses one capacity slot on one reachable channel. No channel can exceed its intake capacity.

Under phone_first process ascending IDs taking an open phone place before web. Under protect enumerate assignments choosing web, phone or none from reachable options. Prefer most total receipts, then most phone-only receipts, then lexicographically earliest served IDs, then prefer web over phone in ID order. Do not route using reasons. Separate received notices lacking a substantive matched reason for clarification. Assign available review places in ascending ID order to other received notices. Count these as review_assigned. A receipt or review place is not an outcome.

Try web slots 0, 2 or 3, phone slots 0 through 4, review slots 3 or 5 and both rules. Preserve no-route, outage, capacity, clarification and review-wait categories separately.

### Seven stages
1. **Predict.** State when maximizing contact might not maximize review assignment.
2. **Explain.** Draw a sequence from offered channels through reachability, receipt, clarification and review.
3. **Trace.** For each notice write reachable channels. Circle those whose usable set is phone only. Do not inspect the reason while assigning receipts.
4. **Compare.** Use three web, three phone and five review slots. Compare A phone_first to B protect on review_assigned. Record receipt IDs by channel and clarification IDs.
5. **Rebuild.** Enumerate the full grid. Check capacity and uniqueness for each allocation and verify each tie by comparing ID-ordered assignments.
6. **Stress.** Close one channel and hold the other fixed. Separate the effects of losing a route and exhausting intake.
7. **Defend.** Identify which accessibility and review outcomes remain unmeasured in a single intake round.

## Withdraw · HP-05 · Choice changes while a job waits

Use HP-05/history.csv and HP-05/jobs.csv. Sort events by person and minute. Changes at a minute precede actions then. Initially status is unknown. Allow starts an episode labeled by its minute unless permission is already active. Any decline or withdrawal ends the episode. Unknown, decline and withdrawal block. A later allow begins a new episode.

At queue, require a live allow. At send and use, read the latest choice at or before action minute minus that stage's delay. Current requires visible allow. Continuous also requires the same episode as at queue. A failed stage blocks later stages. Compare each executed action with the live state at its actual minute. Count renewed_use when an executed use has a live allow from a different episode than at queue. Separate no-live-allow errors from these cases.

Vary send and use delays independently over 0, 5 and 10 minutes. For each send, a fictional recipient copy requires follow-up at the later of send and first post-queue withdrawal, if one exists. A subsequent allow does not close that follow-up. Test acknowledgment delays 0, 5, 10 or never and count open items at minute 30, counting same-minute acknowledgments first. The log establishes no real permissions or deletion.

### Seven stages
1. **Predict.** Decide whether the same visible status at two times always describes one continuous episode.
2. **Explain.** Draw a timeline marking live and visible states. Include a key absent from history.
3. **Trace.** For the first three jobs write queue, send and use status at zero delay. Explicitly apply same-minute changes first.
4. **Compare.** With zero send and use delay compare A current to B continuous. Count renewed_use and all executed uses. Save the IDs that explain the difference.
5. **Rebuild.** Evaluate all delays and policies. Check each executed use has an earlier allowed send. Independently replay the ledger one minute at a time.
6. **Stress.** Hold execution fixed and vary acknowledgment delay. Decide which copies still need follow-up at minute 30.
7. **Defend.** State what the exercise cannot establish about actual downstream behavior or authority.
