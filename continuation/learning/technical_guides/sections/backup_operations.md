## LinkCost · HC-04 · A lost hour

Use HC-04/demand.csv. Take the first 1, 3 or 6 hours of flat or surge. At each hour opening add the entire batch, marking positions 1, 4, 7 and so on as priority, starting over in each batch. Delivery happens at hour end. Only messages delivered in their arrival hour are timely. At the final hour end restore the primary and drain everything remaining. In the primary-only comparison the last batch is therefore timely.

Satellite offers eight messages per hour, $15 setup and $20 per hour. Relay offers four per hour, no setup and $5 per hour. Charge all hours. Impair none, first, peak or last by removing all backup capacity for the selected hour. Peak means highest demand with earliest ties. FIFO takes oldest messages first. Priority dispatch takes current priority messages, current ordinary messages and then older backlog in original arrival order. Keep the original order within each group.

Against the same primary-only day value additional timely priority messages at $9 and additional timely ordinary messages at $3. Subtract the entire backup cost to obtain net_usd. For a positive priority gain, the break-even value per priority message is cost minus extra ordinary value, divided by extra priority messages. Otherwise leave that ratio blank.

### Seven stages
1. **Predict.** Choose one hour you expect to matter most to backup value. Record why before calculating.
2. **Explain.** Draw a separate ledger for each profile. Label age, priority, dispatch and restoration.
3. **Trace.** Use surge and mark the first three batches. Count how many priority positions compete for capacity when the backup first becomes available.
4. **Compare.** Fix surge, six hours, satellite and priority dispatch. Compare A impairment first to B impairment peak on net_usd. Retain both categories of timely gain and the contract cost.
5. **Rebuild.** Run both profiles, lengths, links, dispatch rules and all impairment positions. Confirm all messages are delivered once, even after restoration.
6. **Stress.** Solve for the priority price that would cover each contract. Check how the answer changes under FIFO.
7. **Defend.** Explain which demand, service and price assumptions need evidence before a real procurement decision.

## Buffer · HC-05 · Records that serve their intended task

Read HC-05/reports.csv in availability order. M1 and M3 need an aggregate, M2 and M4 need original detail. Raw meets either requirement, summary only aggregate. Choose all raw, all summary or mixed, where mixed uses summary for aggregate and raw for detail. Store a whole item if it fits the unused buffer, otherwise skip it and continue. Never evict. Include the item arriving at second 240 before starting transmission.

At second 240 begin FIFO service. Use 20 elapsed one-second intervals numbered 0 through 19. Count completion exactly at 260. Within a second use any spare bytes for the next report. Clean has no loss. Burst loses seconds 4 through 7 inclusive. Scattered loses 1, 6, 11 and 16. A lost second sends nothing. Resume keeps partial progress. Restart discards current partial progress on interruption and retries that report from byte zero at the next available instant. Finished reports remain complete.

Test buffers 240, 1200, 1800 and 2400 bytes, rates 60, 120 and 600 bytes per second, three encodings, three losses and both recovery policies. Count usable as completed reports meeting their task requirement. Track transmitted bytes, discarded partial bytes, unfinished progress, skipped items and wait from original availability to exact completion for usable reports. Leave undefined averages blank.

### Seven stages
1. **Predict.** Identify what would make equal bytes transmitted correspond to different task completion counts.
2. **Explain.** Label accepted, skipped, incomplete, complete and usable records separately.
3. **Trace.** At mixed encoding with 1,800 bytes draw a buffer map. At 120 bytes per second trace the first eight seconds with restart after interruption.
4. **Compare.** Keep that buffer, rate, mixed encoding and restart policy. Compare A burst to B scattered on usable, transmitted and discarded bytes.
5. **Rebuild.** Run every setting. For each, reconcile bytes sent to the sum of finished record sizes, unfinished progress and discarded progress.
6. **Stress.** Preserve the interruption times while switching to resume. Test whether the first changed report satisfies its intended task.
7. **Defend.** Name two performance or quality questions the simplified ledger cannot settle.

## Recheck · HG-03 · A revision during review

Use HG-03/paper.csv and HG-03/restored.csv. Group paper tickets by slot and distinct pairs of base and request. Preserve ticket IDs. Process only requested slots. Under either East or West, B is present from the start or returns late at minute 8. With C edit minute 0 leave C unchanged. With edit minute 6 increment C's revision by one then. Other restored values are fixed. For a given timestamp classify missing first, then conflicting requests if several distinct pairs exist, then version mismatch if the base differs, otherwise eligible for human confirmation.

Use one or two reviewers. At minute zero freeze alphabetical, eligible_first or exception_first order with alphabetical ties. Each reviewer processes one distinct slot per four minutes including held slots. Read status at completion with simultaneous changes applied first. Never reorder or perform an actual update.

At minute 12 or 24 classify each slot as unreviewed, changed since review, current exception or current eligible. Count stale_eligible when the first completed check was eligible but the slot is ineligible by the target minute. For changed reviews, schedule one additional four-minute review apiece after both cutoff and initial work, using the same staffing. Keep unresolved exceptions visible.

### Seven stages
1. **Predict.** Explain why prioritizing apparently eligible work might change which items need review twice.
2. **Explain.** Make one row per slot retaining all underlying ticket IDs. Separate duplicate requests from incompatible requests.
3. **Trace.** For West with B late and C edited at minute six, draw snapshots at minutes 0, 4, 6, 8 and 12.
4. **Compare.** With those settings, two reviewers and target minute 12, compare A alphabetic to B eligible_first on stale_eligible. Preserve the full review sequence.
5. **Rebuild.** Run both units, both return times, both edit settings, staff counts, orders and targets. Confirm all four status counts partition the requested slots.
6. **Stress.** Change the number of reviewers. Explain whether an edit at the same instant as a completion can make that completed check stale immediately.
7. **Defend.** Describe the documentation needed for a human decision after the last version check.
