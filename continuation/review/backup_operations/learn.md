# Seven stages · Independent continuity exercises

Extract the [original-only archive](results/inputs.zip) in a private practice folder. Use the [frozen design](design.md) for the full rules. Keep exercises and units separate. Write each prediction before calculating. Preserve your work and any assistance received. Open the [answer key](answers.md) after the oral challenge.

## HC-04 · Extra messages per dollar

1. **Predict.** In demand.csv compare the first six surge hours. Predict whether the timing of a single lost backup hour matters as much as its duration.
2. **Identify the baseline.** Put each batch at the start of its hour. With restoration immediately after hour six, compute each batch's wait and mark delays of one hour or less.
3. **Build the queue.** Label message positions 1, 4, 7 and so on as priority within each batch. Give the satellite eight slots per available hour. Process current priority, current ordinary, then oldest remaining work.
4. **Compare.** Lose the first hour, then separately the busiest. Record capacity, delivered messages, remaining backlog and timely counts. Include the final primary drain only once.
5. **Price.** Charge $15 setup plus $20 for each hour. Value additional timely priority and ordinary messages at $9 and $3. Derive the value per extra priority message that exactly covers the contract after ordinary gains.
6. **Transfer.** At the same peak impairment, substitute four available relay slots per hour with no setup charge and $5 hourly. Compare timely messages and average wait. Try losing the last hour instead.
7. **Defend.** State a reason the lower-cost offer may still be unattractive. Identify the assumptions connecting a fictional priority label to any future budget case.

## HC-05 · Deadline and representation

1. **Predict.** Open reports.csv. Mark M1 and M3 aggregate tasks, M2 and M4 detail tasks. Choose mixed encoding and 1,800 bytes. Predict whether all stored reports will be usable at the deadline.
2. **Store.** Process arrivals in order. Keep each whole report only if it fits. Record omitted reports explicitly. Calculate stored bytes for raw, summary and mixed.
3. **Transfer.** Start at second 240, finish by second 260 and allow 120 bytes per available second. Keep fractional completion times. Subtract the four seconds starting at elapsed time four.
4. **Restart.** On interruption discard partial progress only on the current report. Record discarded, completed and unfinished bytes. Check their sum against bytes sent.
5. **Change timing.** Replace the continuous interruption by four lost seconds beginning at 1, 6, 11 and 16. Keep rate, encoding, retry rule and total loss fixed. Count usable reports and identify the task that blocks the others.
6. **Transfer.** Allow resumption instead of restart for both patterns. Compare usable counts, sent bytes and conditional delay. Explain why comparing delay alone could mislead.
7. **Defend.** Explain which completed reports fail the detail requirement under summaries alone. Name a validation needed before using real task requirements.

## HG-03 · Recover a review log

1. **Predict.** Open paper.csv and restored.csv. For West hide B until minute eight. Mark C's revision change at minute six. Predict the number of decisions after deduplication.
2. **Assign.** List unique actions within a slot. Do not discard contradictory requests. Rank the initially eligible group first, then other slots, alphabetically within each group.
3. **Time.** Assign two reviewers four minutes per distinct slot starting at minute zero. Record observed revisions at completion. Apply any change precisely at that instant before checking the slot.
4. **Reconcile.** At minute 12 compare every reviewed version with the latest snapshot. Partition reviewed-current eligible, reviewed-current exception, changed and unreviewed records.
5. **Challenge.** Repeat in alphabetic order. Identify which slot requires rechecking and whether an apparent eligibility survives the refresh.
6. **Change capacity.** Use one reviewer in alphabetic order. Count slots still awaiting review at minute 12 and calculate the complete initial-pass time.
7. **Defend.** Explain which records still need human judgment after all checks. Separate verification from authority to change a schedule. State one reason the simulated completion time could be optimistic.
