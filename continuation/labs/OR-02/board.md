# OR-02 • Board discussion · Synthetic exercise
## 1. Decision
Split a laboratory queue into stages. Identify which step contributes most to unusually long waits even when the average looks acceptable.
## 2. Evidence
# Board exercise · turnaround

Test arrival spacing before buying additional capacity. Under batches the mean daily P95 was 83.15 minutes. Spacing reduced it to 42.47. In the original four slowest jobs per day, reception wait accounted for 46.22 of 86.47 minutes. Yet with batches an additional processing server reduced P95 by 7.90 minutes versus 5.45 for reception.

Ask whether a release schedule hides earlier delay or disadvantages distant origin points. Compare total time from the original request, staffing expense and feasible work hours. The simulation assigns no price to spacing or equipment and has no clinical interpretation.


## Evidence to put on the board
Read p95_min from lines 2 and 3 of comparison.csv. The values are 83.15 and 77.7. Change extra staffing from none to reception. Read as 95th-percentile duration in minutes. This is a practice contrast.

## Cost, distribution and next measurement
Budget staff at receiving and processing separately. Who waits longest after work moves to the next queue?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Advanced healthcare operations research • Executive. Intended deliverable — Queue decomposition and turnaround percentile report. The current exercise is applied pilot. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.