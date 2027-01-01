# HI-05 • Board discussion · Synthetic exercise
## 1. Decision
Send a motion reading between two systems. Can the receiving system distinguish a true zero from missing data and recover the units and time window?
## 2. Evidence
# Sensor handoff • fictional logger
**Decision.** Retain packet counts, timestamps and provenance. Avoid replacing absence with zero. The larger record adds checking time and overhead, with no measured savings. Across each writer two plausible changes passed local checks. The baseline and extensions share underlying data.

**Board brief.** Distinguish measured zero from loss, then investigate why some devices lose packets more often. An exclusion rule could underrepresent unreliable connections. Stop if an independent clock or original record is unavailable. Measure recovered intervals and false holds on a separately prepared challenge. Can both senders be wrong together?

**Portfolio evidence.** Use recovered-A.json and recovered-B.json to show minute 7 and the plausible speed edit in trials.csv. No real device was used.


## Evidence to put on the board
Read outcome from lines 2 and 5 of comparison.csv. The values are match and reject. Change record for an absent minute from retained to removed. Read as exchange status. This is a practice contrast.

## Cost, distribution and next measurement
Price the human verification queue. Can the receiving team distinguish missing from measured zero after a value is edited?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about stream is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Health informatics and interoperability • Informatics. Intended deliverable — Observation mapping, sample messages and round-trip checks. The current exercise is reference + stress test. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.