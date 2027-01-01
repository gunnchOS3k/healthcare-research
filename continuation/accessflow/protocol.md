# Frozen operational comparisons • 27 December 2026

These synthetic, exploratory tests extend the two small fixtures in ../models/flow.py. We wrote the reference week and first day to reproduce those exercises. Remaining inputs were selected to vary timing, small strata and missingness. All cases are administrative workload exercises. No patients, diagnoses, clinical acuity decisions, actual contracts or employer records. Use every input row and every predetermined combination once. There are no random draws. No estimated causal effects or confidence intervals.

## HA-02

Run 12 separate eight-hour arrival traces with and without two additional priority arrivals in hour 4. Clear queues between days. Compare no relief to one four-hour shift starting at 0, 1, 2, 3 or 4. A continuously available desk and any active relief desk each take one whole task per hour. Arrivals precede dispatch. Priority then routine, oldest within group. Drain at base capacity after hour seven. One hour is a deliberately coarse unit that keeps the original problem visible. Each relief hour costs 40 synthetic dollars. No base cost savings are credited.

Pool individual waiting hours for each group mean, nearest-rank 95th percentile, maximum and threshold count above two hours. Pair each day against no relief to report mean and range of daily mean reductions plus marginal hours saved per paid relief hour. Record each queue event and relief utilization. Do not select by overall mean alone. Compare timings under a priority-tail-first and a routine-tail-first rule. Minimize the chosen tail, then the other tail, then total wait, then earliest start. These are descriptive alternatives, never staffing guidance.

## HA-05

Compare three units on recorded administrative timeliness, a binary field in the fixture. Use raw pooled results, then direct standardization to 10%, 50% or 90% simple work. Exclude unknowns from the observed rate, then count all as late or all as timely. Construct worst and best pairwise A minus B by assigning the missing outcomes oppositely across units. Report rates and rank reversals against the raw order. Higher wins. Exact ties sort alphabetically. Reject a missing stratum. Use full four weeks, week one only to anchor the legacy fixture and each leave-one-week-out set. Large case-mix changes and small strata are intentionally present. Coding validity, staffing adequacy, population inference and causal effects remain unassessed.
