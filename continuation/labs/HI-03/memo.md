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
