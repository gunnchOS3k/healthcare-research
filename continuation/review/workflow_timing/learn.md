# Reconstruct a reviewer’s two clocks

This exercise uses a fictional packet ledger and a separate administrative assignment. Start on paper and set aside the [answer key](answers.md) until you have a prediction.

## 1 · Count expected work

Draw minutes 1–60. Remove the first six packet rows. Enter 55 packets for minutes 31–36 and 60 for all other rows. Restore all expected positions and leave the absent rows distinguishable from partial rows. At a 95% cutoff, count the held minutes and predict whether batching affects that number.

## 2 · Form jobs

Group two minutes per review. Release each batch at 60 times its last minute. Add 15 seconds for setup, five per slot and 25 per hold. For every held minute, compute its endpoint plus 180. The earliest such deadline controls the batch. Give clean batches a final deadline of second 3960. Add a separate 120-second assignment released at every sixth minute and due six minutes later.

## 3 · Build the original queue

Make a ledger with columns for job, release, start, restart, work, finish and due. Serve whole jobs by release time with ties going to the competing assignment. Start at the later of release and the previous finish. Work through minute 8. How many deadlines in the third review are missed? Calculate lag from each held minute's endpoint.

## 4 · Permit pauses

Give ready reviews priority and split each competing task into four 30-second fragments. Complete any fragment already started. Add five seconds before the next fragment only when a review has interrupted a task. Repeat the first eight minutes. Explain why four fragments need fewer than three restart charges in this example.

## 5 · Check the resource constraint

Calculate the full hour's active time excluding restarts at one-minute and two-minute review. Multiply the number of interruptions by five and add it back. After making your own ledger, use [examples](results/examples.csv) to check timestamps and [the phase table](results/phases.csv) to inspect all offsets. Keep distinct counts of late held minutes and late assignments. A phase needs zero in both columns, at most 3600 active seconds and completion by 3960.

## 6 · Try an impossible window

Keep two-minute batches and replace each 120-second assignment by 240 seconds. At phase zero, list all jobs released at or after second 1800 and due by second 2160. Sum their required work. Can more frequent pauses resolve this local conflict? Rebuild all 60 phases by adding the phase to each original affected minute, wrapping minute 61 to 1. Count the same windows in each phase before looking at [the interval table](demand_windows.csv).

## 7 · Defend the workflow

Explain why a zero count of late holds could conceal a poor staffing decision. Identify which information a real-time scheduler lacks compared with a planner who knows future gaps. Explain why a close deadline margin matters when restart duration is unknown. Name two outcomes you would require before trusting a labor-saving claim.
