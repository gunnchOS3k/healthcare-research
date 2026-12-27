# OR-01 · Rebuild the operating list simulator independently

Use only this brief and cases.csv. Create a blank workbook or script. Before calculating, predict how a longer buffer affects late cancellations, cutoff cancellations and overtime separately. Everything in the assignment is invented.

## Inputs and resource clocks

Each record gives a day, scheduled position starting at 1, whole procedure minutes and whole recovery minutes. Check that durations are positive, positions are consecutive and days are distinct groups. Keep all bookings, including ones a scenario cannot fit. A case has no clinical identity.

Reset one operating room and each interchangeable recovery bed to minute zero every day. The room has 480 regular minutes. A case at position j has planned start (j minus 1) times (80 plus buffer). Replay each list in its original order for every combination of one, two or three beds and buffers of 0, 5, 10, 15, 20 or 25 minutes.

1. Candidate start is the later of planned start and current room availability. Cancel as cutoff when the candidate exceeds minute 410. Otherwise cancel as late when the candidate exceeds its plan by more than 45 minutes. Equality is allowed. A cancellation changes no clocks. Keep subsequent appointments fixed.
2. A completed booking finishes at candidate plus procedure time. Choose the bed with earliest release, breaking ties by lowest number. Transfer at the later of finish and that bed's release. Set that bed's new release to transfer plus recovery. Keep all other releases unchanged.
3. The room becomes available 10 minutes after transfer even after the final completed case. Measure blocked time from finish to transfer and delay from plan to actual start. Daily overtime is final room availability beyond 480, floored at zero. Ignore recovery that continues after room closure for this outcome.
4. Repeat the entire grid with recovery times rotated within each day. Position one uses position two's recovery, position two uses position three's and the last position uses the first's. Rotate before applying any cancellation rule. Preserve procedure times.

## Analysis and verification

Build a day-one trace under every scenario and retain one row of totals per scenario and day. Summarize scheduled, completed, both cancellation reasons, total cancelled, overtime, blocking and start delay. Calculate cancellation percentage, overtime and blocking per scheduled case, and start delay per completed case using pooled totals.

Within each bed count and pairing, identify every undominated buffer. A competing buffer dominates if it has no more overtime and no more cancellations with at least one strictly lower. Compute scores as total overtime plus weight times cancellations, all divided by scheduled count. Use weights 15, 60 and 120. Rank smaller scores first and break ties by shorter buffer.

For weight 60 compare each buffer with zero using paired days. Let D be the daily difference in weighted totals, N the number scheduled that day and R the sum of D divided by the sum of N. Calculate sample standard deviation of D minus R times N across days. Divide by mean N and by the square root of day count to obtain a standard error. Report R plus and minus 1.96 standard errors as a simulation interval.

Plot cancellations against overtime per scheduled case. Label buffer lengths. Prove that cancellations plus completions reproduce the input count, no bed is double booked and cancelled cases leave all clocks unchanged. Verify threshold equality in a tiny hand-built list. Aim for exact counts and agreement within 0.01 for displayed measures.

## New assignment

Add a 12-minute buffer with two beds and the original pairing. Compare it with the existing grid at weight 60. Predict your answer before calculating. Does it dominate both neighboring buffers? Show separate changes in cancellations and overtime and explain why a weighted winner may still entail a trade-off.

Save code or formulas, input, outputs, chart, a 150-word interpretation and a dated note on assistance and limitations. Explain why this simulation cannot authorize a real scheduling policy.
