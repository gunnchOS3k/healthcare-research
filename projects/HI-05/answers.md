# HI-05 · Verification key and troubleshooting

Open after saving an initial result. The comparison worth defending is the meaning of each decoded field, including when a value was absent.

## Reference ledger

- **Minute 1** contains 60 packets and a recorded speed of 0.0 deg/s. It uses valueQuantity. Minute 10 is the other observed zero.
- **Minute 4** has 40 packets out of 60, or 66.67% coverage. Its 11.7 deg/s summary still exists. A separate 95% quality rule would hold it for review. Treating this partial value as absent changes the evidence.
- **Minute 7** has no packets. There is no valueQuantity. The result is represented by dataAbsentReason with code unknown. The packet counts still travel.
- **Time boundary.** Minute 5 ends on January 1 at 23:59:59 UTC. Minute 6 begins at 00:00:00 UTC on January 2. This equals January 1 at 18:00:00 with offset −06:00. Both readings start five minutes after the session origin.
- **Coverage.** The source has 625 of 720 packets, or 86.81%. A total of eleven minutes have a value, including two zeros and nine positives. The available-minute mean is 106.4 / 11 = 9.6727 deg/s. Replacing the missing minute with zero gives 106.4 / 12 = 8.8667. Dropping both true zeros yields 106.4 / 9 = 11.8222.

## Exchange audit

A collection has fourteen entries, with twelve observations, one device and one provenance record. The target list contains twelve distinct observation references. The four paths recover the same twelve slots each. Thus 48 matches repeat the same original twelve minutes.

For each pathway, two reorderings preserve the data, fifteen changes are rejected and two plausible edits reach the audit. Across four pathways those counts become 8, 60 and 8, respectively. The rejected set consists of two identity or coverage failures, three result-choice errors, two unit changes, two clock defects, four provenance or device changes and two packet-component problems.

A change to minute 2 from 59 to 58 packets remains inside the 60-packet maximum. Both counts even pass a 95% rule. A change from 14.2 to 14.3 deg/s keeps a valid number and unit. Only the source comparison exposes these specific edits. If the source is unavailable, report that limitation instead of labeling those values verified.

## Blind fixture

| Minute | UTC interval, inclusive seconds | +05:30 interval on March 1 | State |
| --- | --- | --- | --- |
| 1 | February 28 23:59:30 to March 1 00:00:29 | 05:29:30 to 05:30:29 | Measured zero |
| 2 | March 1 00:00:30 to 00:01:29 | 05:30:30 to 05:31:29 | Absent |
| 3 | March 1 00:01:30 to 00:02:29 | 05:31:30 to 05:32:29 | 6.3 deg/s |

There are five resources and three provenance targets. Packet completeness is (60 + 0 + 54) / 180 = 63.33%. Two measured windows give (0 + 6.3) / 2 = 3.15 deg/s. Filling the gap with zero gives 2.10. The 6.4 substitution still fits the local field rules but changes the available-minute mean to 3.20. Compare to a retained original before attributing a change to motion.

## Diagnose your first mismatch

| Symptom | Inspect |
| --- | --- |
| Missing two valid windows | Test for None or an empty cell explicitly. A numerical zero is false in a Python condition. |
| The B writer fails every time comparison | Compare timezone-aware instants, not calendar strings or hours alone. |
| Adjacent windows overlap | Use a 59-second addition at this precision. Slot numbering begins at 1. |
| Totals reverse or move between fields | Resolve the code in each component instead of trusting the first array element. |
| Duplicate entries disappear | Compare the pre-index entry count with the dictionary size. |
| A second result choice survives | Check for all keys starting with value and the absence field before reading a payload. |
| Every changed result is rejected, including plausible edits | Check whether the receiver was given the original speeds. The audit must be a separate step. |

## Readiness check

Give yourself one point each for reproducing the ledger, retaining missing and zero separately, passing the alternate-clock exchange, documenting failures by stage and defending an original test with limits. Repeat any unresolved step. Ask someone to alter a field without announcing the change, then show which evidence let you locate it.
