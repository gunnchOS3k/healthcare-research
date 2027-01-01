# Worked key · Workplace tasks

## WR-05

1. One above-threshold pulse can create two local maxima if detection restarts across the split.
2. Every trace contains 60 × 20 = 1,200 samples. Use contiguous threshold runs without looking up truth during detection.
3. The three separations correspond to 0.25, 0.55 and 1.10 seconds. Compare against the last accepted sample.
4. At one-second files and fixed pace, a ten-sample offset splits each A pulse at its center.
5. With a 20-second pause and five-sample spacing, aligned windows give A = 60 and B = 80. At offset ten, A rises to 120 and B stays at 80. Sixty duplicate detections reverse the ranking.
6. At 11-sample spacing and offset five, B counts 80. Only 40 true events are represented. Forty duplicates cancel 40 misses in the total.
7. Validate event location as well as count. Independent synchronized labels and an unobserved test set are needed before extrapolating.

## HW-05

1. Four breaks leave 28 productive blocks, split 14 each.
2. Six exchanges give four positive runs for worker one and three for worker two. The number of balanced schedules is 286 × 78 = 22,308.
3. Each exchanged block allows 13 productive minutes per worker and costs four person-minutes. Six exchanges consume 24 person-minutes.
4. The throughput choice changes at blocks 2, 4, 6, 12, 16 and 25. Each worker completes 196 scheduling minutes. Of 398 tasks, six remain. The longest assigned and active intervals are 90 minutes.
5. The short-run choice changes at blocks 2, 6, 12, 16, 22 and 29. It leaves eight scheduling tasks after 195 minutes per worker and reduces both longest intervals to 58 minutes. Both plans clear the review queue.
6. With one handoff and zero cost, worker one completes 186 and worker two 208. Multiplying by 60 and 80 gives 11,160 and 16,640. Multiplying by the detected 60 and 44 gives 11,160 and 9,152, reversing the order.
7. Demand varies by block. Multiplying separate scripts can reveal a fragile ranking but cannot establish observed behavior, workload exposure or risk.

## EX-03

1. The first interruption is month one, entry two. A checkpoint requires text.
2. At full intended uptake there are 214 outage fallbacks, 2,186 interface uses, 421 mismatches and 210 interruptions.
3. Capture 28 + verify 19 + half repair 30 gives 77 seconds to the interruption. Text resumption reaches 134, voice restart 184 and manual fallback 160. A held draft has no completion time.
4. With both modes available, checkpoint yields 63,692 − 421 × 60 = 38,432 seconds saved. Restart yields 58,028 − 526 × 60 = 26,468 seconds saved.
5. Checkpoint time breaks even at 151.29 seconds. The $300 fee needs 60,000 seconds, bringing its threshold down to 8.77 seconds. Restart loses its time advantage at 110.32 seconds and cannot cover the fee even with zero repair duration.
6. Voice-only checkpoint holds 210 drafts. Only 2,190 entries complete. Withhold the annual comparison.
7. Scripted access is a condition, with no actual voice collection, control testing or participant assessment. The [walkthrough](results/workflow.html) and [time budget](time_budget.md) distinguish an incomplete draft from a slower complete entry.
