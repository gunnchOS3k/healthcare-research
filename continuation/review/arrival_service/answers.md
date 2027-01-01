# Answer key · Decisions from a clock and a count

## 1. Relief

The base desk starts three priority tasks at 0, 60 and 120. At 180 the routine arrivals from minutes 0, 60, 120 and 180 are waiting. Base takes the request from 0. Relief takes the one from 60, which has waited 120 minutes.

Relief runs 180–255, 255–330 and 330–405. The last 15 minutes cannot accommodate the next 75-minute task. The burst places three priority arrivals at minute 240 including the original one. The base desk accepts one at 240 and relief takes another at 255. At minute 480 five routine requests have yet to finish. The task ending exactly at 480 does not add a sixth. The final completion occurs at minute 780, giving 300 base minutes beyond closing.

Across 196 requests the longer cycle adds 34,395 − 28,620 = 5,775 waiting minutes, or about **29.46 additional minutes per request**. Both versions pay for 2,880 relief minutes. The shorter cycle uses 2,640, leaving 240 idle. The longer cycle uses 2,400, leaving 480 idle. Some idle periods are shorter than one complete task and other time can precede demand.

At 60 minutes per relief task and the same hour-3 start, moving routine work ahead after two hours keeps overall wait at 28,620 minutes. Routine P95 improves by 300 minutes while priority P95 worsens by 360. Exactly 120 minutes triggers promotion, while the count of waits over two hours uses a strict greater-than test. The two measures answer different questions.

## 2. Missing outcomes

| Group | Total | Recorded timely | Unknown | Gap change per timely record, points |
|---|---:|---:|---:|---:|
| A simple | 350 | 312 | 18 | +50/350 |
| A complex | 50 | 20 | 5 | +50/50 |
| B simple | 80 | 74 | 4 | −50/80 |
| B complex | 320 | 159 | 17 | −50/320 |

Start with 50 × (312/350 + 20/50 − 74/80 − 159/320), or **−6.522321 points** to six decimals. For A’s best outcome take the five A complex records first, then 18 A simple, then B complex and finally B simple. The ordering reflects marginal impact, independent of any claim about the actual missing records.

At K = 29 allocate 5 to A complex, 18 to A simple and 6 to B complex. The maximum becomes 50 × (330/350 + 25/50 − 74/80 − 165/320) = 25/224, about +0.111607 points. A can lead. The thirtieth goes to B complex, reducing the maximum by 50/320 to −5/112, about −0.044643 points. Even this most favorable allocation leaves B ahead.

When C also contributes to the count, put seven timely recoveries in C and all 23 available in A. B receives none, and A leads by 235/224 points. The opposite extreme gives B all 21 of its available recoveries and C nine. The A minus B gap is −327/28 points. These are feasible examples for a different report covering 74 unresolved records. They are not observations about any person.

The number of timely records must be an integer in each group. Discrete jumps can skip zero. The exhaustive check finds no exact tie in the grid. Request the units covered, task types, period, unresolved counts, whether the combined total covers only unresolved records, and how class weights were chosen. Without those definitions a count of 30 is ambiguous.
