# HI-03 · Worked checks and debugging

## Hand replay

The 480 source readings become 48 minutes by grouping ten consecutive sequence numbers within each device. The first radian minute is B2. In A1, removing slot 0 and repeating slot 7 gives ten deliveries across nine identities. Slot 8 becomes km/h. Slot 9 is scheduled at 57,000 ms. Its clean time of 57,002 plus 54 ms drift gives 57,056, an absolute residual of 56.

Rows credits ten with no alarm. Strict flags gap, copy, unit and clock and credits six. Reconciliation flags gap, copy and unit and credits eight. The actual usable set contains slots 1 through 7 and 9. At eight required readings strict makes a false hold.

## Full replay

Sixteen scenarios times three rules times 48 minutes produce 2,304 ledger rows. Each scenario yields 11 detection rows, one for rows and five each for strict and reconciliation, or 176 total. Sixteen times three rules times three thresholds gives 144 eligibility rows.

| Enabled faults | Actual usable at eight |
| --- | ---: |
| None | 48 |
| Clock | 33 |
| Gap | 32 |
| Gap and copy | 30 |
| Gap and unit | 28 |
| Clock and gap | 22 |
| All four | 18 |

The fully clean strict alarm rate is 10 / 48 = 20.83%. With every mechanism enabled, 44 minutes show at least one fault. The row rule spots 36 and misses eight. Both sequence rules spot 44, but strict also flags two of the four unaffected minutes. Reconciliation spots only five of 15 unit faults. In the unit-only replay it finds nine of 19. An alarm for another problem can disguise a missed unit label.

At eight required readings with all faults, rows releases 36 with 18 incorrect releases. Strict releases seven and holds 11 valid minutes. Reconciliation releases 21 and incorrectly admits B7, B12 and D5. In D5, two slots disappear and a relabeled slot 8 passes the allowed-unit list. The receiver credits eight while only seven are valid. Requiring nine leaves 13 minutes valid and 14 released by reconciliation. Requiring ten gives seven valid and seven released.

## Transfer solution

Nine identities survive the loss. Two extra copies give eleven messages. Ground truth excludes 1, 5, 7 and 8. Slot 6 is exactly on the allowed boundary and 4 contributes once. Six remain valid. Every threshold in this transfer should therefore lead to a hold.

| Rule | Alarms | Credit | At seven | At eight |
| --- | --- | ---: | --- | --- |
| Rows | Length | 11 | False release | False release |
| Strict | Gap, copy, clock, unit | 4 | Correct hold | Correct hold |
| Reconcile | Gap, copy, clock | 7 | False release | Correct hold |
| Reconcile with trusted unit | Gap, copy, clock, unit | 6 | Correct hold | Correct hold |

Strict excludes 1, 4, 5, 6, 7 and 8. Reconciliation excludes 1, 5 and 7. A trusted declaration catches 8 as well. A seventh valid reading cannot be manufactured by copying one.

## Debugging

- More than 48 minutes per scenario and rule suggests a repeated identity became a new minute.
- A1 credits seven under strict if you used the wider clock tolerance or ignored the added drift.
- A fully missing minute has just a gap. Check the order of operations if it shows a copy or unit alarm.
- An apparent zero sensitivity on clean data should be blank. There are no actual positives.
- If valid and credited always agree, check that the receiver never consults the answer labels.

[Reference code](../../../projects/HI-03/run.py) · [Automated checks](../../../projects/HI-03/test_quality.py) · [Draft](../../../projects/HI-03/B03.md)

## Comparison check
1. Change receiver check from row count to strict validation. Keep 48 incorrectly scaled device-minutes.
2. missed on lines 5 and 13 — 0 − (48) = -48. Interpret as faulty minutes missed. Both trials present the same deliberately introduced faults. Inspect converted clean minutes separately for false alarms.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.