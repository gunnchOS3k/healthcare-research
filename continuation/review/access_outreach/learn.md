# Seven stages per study · Independent practice

Extract the [three original fictional input tables](results/inputs.zip) into a new private directory. Keep each exercise separate. Use the [design](design.md) for the full rules. Record predictions, independent calculations, corrections and assistance. Set the [worked key](answers.md) aside until the oral defense.

## PH-04 · Reconstruct a corridor

1. **Predict.** Read areas.csv. With 40 hours available, predict the allocation by residents and identify which area might change direction when unresolved cases enter the denominator.
2. **Calculate need.** Multiply each unresolved count by its own assumed fraction, then add documented need. Divide each area's projected count by the three-area total. Keep fractions exact.
3. **Build quotas.** Blend population and projected-need shares equally. Multiply each by 20 two-hour blocks, round down and allocate remaining blocks by largest fractions, using West then Center then East to resolve ties.
4. **Map.** Draw three adjacent cells for each of three profile rows. Start with zero unresolved, then 25/0/75 and 0/100/0 percent in West/Center/East order. Compare each with population-only hours. Confirm every row sums to 40.
5. **Test.** Repeat with shared fractions of 0, 25, 50, 75 and 100 percent. Then vary those five levels separately in each area. Count Center gains, losses and ties relative to population. Explain why those counts are not frequencies of observed events.
6. **Challenge.** Use projected need alone across the independent grid. Identify the Center range. Then revisit the 25/0/75 profile at equal weights and award a tied block to Center instead of West.
7. **Defend.** Explain why two-hour blocks and the tie rule matter. Identify one input and one policy judgment needing independent validation.

## CP-03 · Trace responsibility to the deadline

1. **Predict.** Open referrals.csv. List tickets lacking a recorded original response. Predict whether one extra acceptance guarantees one extra timely update.
2. **Reserve.** Process original replies through day two. Assign four backup slots in ascending ticket order among unresolved tickets. Give originals precedence on day three.
3. **Replay.** Let any unused slot lapse. Then repeat by immediately assigning a released slot to the first remaining open ticket. Record the accepting party, date and any slot reassigned. Preserve the school as owner before acceptance.
4. **Post updates.** Add the specified delay to each acceptance day. Process at most two updates per day, earliest ready first and ascending ID for ties. Count events through inclusive day five.
5. **Reconcile.** Partition all eight tickets into awaiting acceptance, lag, ready but unposted and logged. Compare who gains or loses a timely update after reassignment.
6. **Challenge.** Raise posting capacity to four per day with no change to backups. Recompute the reassignment result. Explain which ticket still cannot have a logged update by day five.
7. **Defend.** Propose a short charter with one accountable role for an unresolved acceptance and a separate escalation for ready but delayed updates. Explain what a logged update cannot establish.

## HE-05 · Work within shared phone limits

1. **Predict.** Inspect tasks.csv. Start with Compact, 100 kbps and a retry on each task. Predict the shortest task and one paper alternative.
2. **Account for retry work.** Convert kB to kilobits by multiplying by eight. Add a failed half transfer to a full transfer. Include two seconds for each of two setups and three seconds between attempts.
3. **Rebuild.** Compute per-task seconds and transferred kB. First check tasks separately against 35 seconds. Then share 35 seconds and 350 kB across all three.
4. **Select.** Enumerate the empty set, each single, each pair and the full set. Reject options exceeding either budget. Select the most tasks, breaking ties by shorter time then smaller transfer then earlier indices.
5. **Change priorities.** Require preparation first if possible. Identify which steps move to alternatives. Offer a paper or verbal rehearsal without contacting anyone.
6. **Challenge.** Remove retries with everything else unchanged. Then drop the speed to zero. Explain how to handle exact equality and an unavailable transfer.
7. **Defend.** Demonstrate the selected route to a practice partner. Give a reason a simulated fit may still exclude someone. Name a real-device check that remains unperformed.
