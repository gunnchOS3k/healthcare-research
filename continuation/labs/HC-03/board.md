# HC-03 • Board discussion · Synthetic exercise
## 1. Decision
Design the smallest appointment message that still lets a team reconcile bookings offline. Test what happens when you remove one more field.
## 2. Evidence
Retain the five-character payload in this restricted exercise. Removing slot saves eight bytes across four deliveries but merges two keys and leaves all four events pending. Conflicting actions still require review even with every field. Estimate review burden by site and validate time, identity and ordering requirements before designing any real process.


## Evidence to put on the board
Read reconciled from lines 2 and 4 of comparison.csv. The values are 4 and 3. Change revision conflict from absent to present. Read as reconciled events. This is a practice contrast.

## Cost, distribution and next measurement
Budget a reviewer for conflicting versions. Which update must stay unresolved after reconnection?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Wireless communications and resilience • Informatics. Intended deliverable — Minimal message specification and degraded-service tests. The current exercise is applied pilot. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.