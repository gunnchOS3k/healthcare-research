# HI-03 • Board discussion · Synthetic exercise
## 1. Decision
Insert duplicate readings, time errors and incorrect units. Test which checks detect bad records without rejecting too many good ones.
## 2. Evidence
# HI-03 · Decision memo for a simulated telemetry team

**Recommendation.** Reconcile device and sequence identities before counting available readings. Ask for a separate declaration of the source unit before relying on this rule to release research summaries. Keep the original message and record the reason for any exclusion.

In the full stress case 18 of 48 device-minutes retained eight valid measurements. The following results apply to that threshold.

| Rule | Incorrect releases | Incorrect holds |
| --- | ---: | ---: |
| Count every row | 18 | 0 |
| Strict checks | 0 | 11 |
| Reconcile identities | 3 | 0 |

An alert dashboard would show that reconciliation spotted a problem in every affected minute. It still missed ten interchanges between valid angular unit labels. Three minutes crossed the release boundary because those edits passed, B7, B12 and D5. Inspect these examples in the [audit](../../../projects/HI-03/results/audit.csv) before accepting a general detection score.

**Next evaluation.** Keep missing slots, duplicates, timing residuals and unit conflicts separate in the audit trail. Test against a fresh schedule with sequence resets and uncertain clock alignment. Have a second reviewer compare source metadata, then check the resulting numerical summaries. Eight readings is an exercise assumption. No real device or patient record was assessed.

[Decision grid](../../../projects/HI-03/results/quality.csv) · [Alarm matrix](../../../projects/HI-03/results/detection.csv) · [Methods](../../../projects/HI-03/B03.md)


## Evidence to put on the board
Read missed from lines 5 and 13 of comparison.csv. The values are 48 and 0. Change receiver check from row count to strict validation. Read as faulty minutes missed. This is a practice contrast.

## Cost, distribution and next measurement
At the same review budget, how many valid windows are withheld? Include users whose devices have frequent gaps.
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Health informatics and interoperability • Informatics. Intended deliverable — Data quality rules, seeded fixture and detection matrix. The current exercise is reference + stress test. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.