# Does the largest delay identify the best addition?

1. Compare batching with spacing before adding a server. Predict where arrivals accumulate.
2. Distinguish elapsed time from work. Day one ID 1 arrives at minute 1, reaches reception at 17 and finishes at 20. Its first wait is 16.
3. Follow that ID through lab_log.csv. Processing begins at 25 and finishes at 38. Final review ends at 44. The three service durations sum to 22.
4. Add a next-free column for each server. Start every clock at zero. Assign the earliest free server after sorting by readiness, update its clock and sort again for the next stage. Compute end minus arrival. For the percentile sort ascending. For the component analysis select four rows by elapsed descending and ID ascending. If components do not add to elapsed, check that each stage uses the same jobs.
5. Rebuild with only challenge.md and requests.csv.
6. Extend by tracking the original slowest jobs after a staffing change. Explain why some escape the tail.
7. Defend whether spacing merely shifts time before arrival. Propose a measure of upstream delay.

Check yourself. What is ID 1’s total wait? Which ascending position defines P95? Does doubling reception eliminate processing queues?
