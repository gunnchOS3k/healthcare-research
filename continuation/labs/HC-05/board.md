# HC-05 • Board discussion · Synthetic exercise
## 1. Decision
Compare sending every motion reading with summarizing readings locally. Measure the effects on storage, waiting time and usable reports.
## 2. Evidence
At 120 bytes/s and 1200 bytes, summaries retain four aggregate reports with two seconds to drain. Raw retains two and needs 7.5 seconds. Trace review requires raw data, so test larger buffers where that need applies and stratify loss by reporting volume.


## Evidence to put on the board
Read lost from lines 2 and 5 of comparison.csv. The values are 4 and 2. Change buffer capacity from 240 bytes to 1,200 bytes. Read as lost reports. This is a practice contrast.

## Cost, distribution and next measurement
Price extra storage. Which report is discarded first and who must request a repeat?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Wireless communications and resilience • Informatics. Intended deliverable — Buffer size experiment and synchronization trade-off plot. The current exercise is applied pilot. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.