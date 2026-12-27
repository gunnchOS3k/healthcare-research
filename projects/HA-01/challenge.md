# HA-01 · Design the next resource review

**Brief.** With only the arrival and service schedule, determine which single additional resource should be tested. Write a fresh implementation in a blank folder, without importing the reference code or copying its formulas. Save a dated prediction.

## Input contract

Use [the 28 visits](results/visits.csv). Time is in minutes after opening. Begin with two staffed intake stations and six staffed bays. A visit releases its station once intake ends. Assign the next free bay in order of intake completion. Ties use the smaller visit ID. Include ten minutes of cleanup between uses of a bay.

## Simulation specification

Use a new empty unit on each day with no overnight carryover. Begin at minute 0. Visits arrive at rates of 4, 6 and 4 per hour in blocks [0,120), [120,360) and [360,480) minutes from opening. Generate independent exponential gaps within each block, restarting at the block boundary. For an exact Python comparison, start a fresh `random.Random(271828 + 2*d)` on zero-based day d. With U the next uniform draw, each gap is −ln(1−U) times 60 divided by the hourly rate. Discard a gap that reaches or exceeds the end of its block. For each accepted arrival draw independent uniform intake and observation durations, in that order, on 12–24 and 30–90 minutes. Finish everyone before resetting.

For a demand surge append a quarter-rate stream with the next seed, give those visits new IDs and then order by arrival. Compare (stations, bays) equal to (2,6), (3,6) and (2,7), plus (3,7) for context. Test observation durations at 50%, 75%, 80%, 85% and 100% of each original draw. Do not scale intake or turnover. A visit's wait is total time before each service excluding service and cleanup. Weight each daily mean equally (an empty day contributes zero). Use bay minus intake and report simulation error. For the share above 60 minutes, use all visits as denominator. Repeat at the middle three scales with seed 90000 and 1,000 days.

## Required evidence

1. Derive both waits and a capacity check for the baseline and each single addition. Nobody can occupy the same resource at the same time. The number leaving must equal the number entering.
2. Write a generator from your interpretation of the stated arrival and duration model. Replay 500 paired days per demand level and compare two case mixes without selecting a favorable seed. Explain any difference between your day-one decision and the full comparison.
3. At three intermediate durations, compare average waiting with the share of waits over one hour. Repeat with a different seed. Show how you decide when an apparent difference is too small to defend.
4. Add your own constraint, state in advance how it could change the answer, and deliver a one-page memo plus reproducible files. Explain why a narrow simulation interval cannot guarantee a real improvement.

**Review standard.** A peer should be able to rerun the analysis, check an individual timestamp, trace a comparison to paired inputs, and identify the assumption that drives your choice. Record any help received.
