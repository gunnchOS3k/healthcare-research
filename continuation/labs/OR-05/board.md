# OR-05 • Board discussion · Synthetic exercise
## 1. Decision
Compare keeping patients at one fictional hospital with sharing capacity across sites. Include transfer time before estimating any waiting hours saved.
## 2. Evidence
# Network simulation review
1. With B open at zero, compare the single-vehicle cases.

| Travel hours | Total wait | Saved | Added at B |
|---|---|---|---|
|1|24|12|8|
|2|29|7|9|
|4|42|−6|15|
|7|40|−4|7|

2. Examine the B burden before favoring a pooled total. A greedy assignment can reserve a distant future slot and push local requests back. Measure waiting by origin and vehicle utilization. No eligibility or care decisions are modeled.
3. Portfolio challenge. Explain why fleet size appears irrelevant on this trace and show a separate arrival pattern that changes that conclusion.


## Evidence to put on the board
Read saved_h from lines 2 and 3 of comparison.csv. The values are 0 and 12. Change routing from local only to permit concurrent trips. Read as total waiting hours saved. This is a practice contrast.

## Cost, distribution and next measurement
Include the workload shifted to the receiving team. Who faces the longest delay after the transfer?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Advanced healthcare operations research • Executive. Intended deliverable — Multi-hospital transfer simulator and network dashboard. The current exercise is applied pilot. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.