# Reconstruct a choice review

Unzip [the four input tables](results/practice.zip) in an empty private folder. Work offline on these fictional examples. Keep the inputs unchanged. Use a blank spreadsheet or write your own script. Hide the answer key and results until you have saved a dated attempt with your assumptions, exceptions, per-item work and comparison tables. The guides provide the scenario rules. The exercise makes no legal or clinical determination.

## HP-02 • Evidence by claim

1. **Explore.** In HP-02/copy.csv, circle pairs with shared wording. Note screen, audience and proof words separately. What does changing one word do in the log screen?
2. **Explain.** Make four columns, count, accuracy, purpose and audience. Require count everywhere, accuracy on “exactly” or “disorder,” purpose on “disorder” and audience for a team. Each required cell is one question. Explain how several unresolved cells can belong to one row.
3. **Replay.** Count questions, missing cells and incomplete rows with count alone, these four rules, then audience required everywhere. Repeat after hiding all accuracy tags. Keep all phrases.
4. **Trace.** Show the potential source IDs of each required tag on rows 2 and 3, first within a row, then across identical wording. Mark whether borrowing makes a row look complete.
5. **Reconstruct.** Test four separate scopes, row, wording, screen and whole collection. Cross each with accuracy available or hidden and no source missing or one source’s tags missing at a time. Keep a prompt ledger, then count visible and concealed gaps and newly complete rows against the matching row-only comparison.
6. **Stress.** Remove row 3’s tags only. Recompute the row and wording comparisons. Why might concealed gaps persist when one source disappears? Check that every source ID still points to an available tag.
7. **Defend.** Give a two-minute explanation of why filling more cells can be misleading. State which product, audience and evidence questions a qualified person must check.

## HP-03 • Capacity for appeals

1. **Explore.** In HP-03/notices.csv, mark each explanation mismatch and each empty intersection between listed channels and usable channels. An empty recorded reason always fails.
2. **Explain.** Show how an offered channel differs from a usable one. Write separate definitions for a receipt, clarification case, assigned slot and actual outcome.
3. **Replay.** Restore explanations from the record where available or keep the notice as shown. Try this repair on and off, adding phone on and off, with no outage, phone down or web down. Count unique notices with either problem. Do not count a single notice twice.
4. **Trace.** Apply both repairs. Assign one request per notice in ID order, choosing phone before web if both available. Start with three slots per channel and five separate human-review slots. Put receipts lacking matched reasons in clarification. Assign review slots to the rest in ID order.
5. **Reconstruct.** Compare that routing with a rule maximizing receipts, then phone-only receipts, then earlier IDs served, then preferring web on ties. Enumerate possible assignments using each ID’s reachable channels and a wait option. Reject excess capacities. Keep reason codes hidden until intake is finished. Cross web slots 0, 2, 3 with phone slots 0 through 4 and review slots 3 or 5. Save the complete case log and totals.
6. **Stress.** At three slots on each channel, drop review capacity from five to three. Report clarification, review waiting and missing reasons separately. Verify that changing only review capacity leaves intake unchanged.
7. **Defend.** Which measure would hide displaced requests? Explain why no scenario establishes that a hearing occurred or the scheduling decision changed.

## HP-05 • Choice changes and copy follow-up

1. **Explore.** In HP-05/history.csv and jobs.csv, draw a timeline per person. Before the first event and for unmatched IDs use unknown. Events precede actions in the same minute. Treat the send and use times as proposals.
2. **Explain.** Mark each uninterrupted allow period with its start minute. Declining or withdrawing ends permission. Distinguish a live allow from an allow that has persisted since queue.
3. **Replay.** Use one check at queue, two through send, then three through use. For each number of checks, read all checked stages with the same lag of 0, 5 or 10 minutes. Read the most recent event at or before action time minus lag. A failed check blocks every subsequent action. Count actions without a live allow and jobs with live allow at all three times that fail to reach use.
4. **Trace.** For the extension, keep queue live. Trace jobs 2, 3 and 7 without lag. Test current visible allow at all three stages, then require the same permission period as queue at each check.
5. **Reconstruct.** Vary send lag and use lag independently across 0, 5 and 10. For both rules, report actions lacking live allow separately from actions in renewed periods. Make a copy per send. Open follow-up at the later of send or the first withdrawal after queue, if any. Count pending notices at minute 30 for acknowledgments after 0, 5, 10 minutes or never. Treat acknowledgment at 30 as on time.
6. **Stress.** Trace job 5 at five-minute send lag and live use. Compare job 7’s copy at a ten-minute acknowledgment delay with never acknowledging. When finished, test the [practice screen](results/choice.html) with keyboard only. Decline, allow, queue, send, withdraw, allow again and acknowledge. Record what remains.
7. **Defend.** Explain how a current allow can conceal an interrupted permission period. Identify which data would be necessary to assess timing and recipient actions in a real process.

After saving work, compare with [answers](answers.md). Locate the first diverging row and explain one correction before looking at the reference implementation. Independent reconstruction and oral defense require human review.
