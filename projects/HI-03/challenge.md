# HI-03 · Independent release audit

Use only this brief, clean.csv and faults.csv. Start with a blank script or workbook. Save an untouched copy of the inputs, your first prediction, your calculations, a discrepancy log and a short decision memo. No real device or clinical data are required.

## Source and interventions

Four fictional devices A through D have sequence numbers 0 through 119, ten slots per minute. Sequence s belongs to minute floor(s / 10) + 1 and local slot s modulo 10. Expected time is 3000 + 6000 × s milliseconds. A reference value of zero is valid. Require distinct device-sequence pairs, one clean finite nonnegative magnitude per slot in deg/s or rad/s, a reference time residual no larger than 250 ms in magnitude, and one schedule row per device-minute.

Replay every subset of clock, gap, copy and unit, including none. Start each replay from the original. Gap removes slots numbered less than the gap column. For surviving readings, clock adds drift_step_ms times the global device sequence to the reported time. Unit changes local slot 8 only. Unknown sets the unit to km/h. Flip switches between the two allowed angular units without changing the number. Copy repeats slot 7. Same repeats exactly and conflict adds one to the repeated numeric value only. None leaves the corresponding field or packet unchanged.

Use the plan and reference directly to establish actual faults and valid distinct slots. A gap, absolute residual above 250 ms, conflicting repeat or any unit edit invalidates the affected slot once. An exact repeat is a fault but leaves one valid slot. Do not count edits on missing slots. Enumerate absent minutes too.

## Independent rules

Give each receiver the delivered tuples for a scheduled minute without access to planted labels. Rows alarms when length differs from ten and credits the full length. Strict and reconcile flag missing sequence identities as gap and repetitions as copy. Check every delivered packet and flag clock or unit for a failed field. Strict permits an absolute residual of at most 50 ms and only deg/s. Reconcile permits up to 250 ms and either angular unit. A failing field excludes its identity. Strict excludes all repeated identities, reconcile keeps a single reading for identical repeats and excludes conflicting ones.

## Deliverables

1. Produce a minute ledger by scenario and receiver with delivered count, actual faults, alarms, valid slots and credited count.
2. For any defect, compare alarms with actual defects by minute using true and false positives and negatives. Repeat by named fault for strict and reconcile. Calculate sensitivity and false alarm percentage, leaving undefined denominators blank.
3. For minima of 8, 9 and 10 separately, compare credited count at least the minimum against valid count at least the minimum. Give total usable, usable percentage, released, correct releases, false releases, false holds and correct holds. Demonstrate one incorrect release and one incorrect hold by tracing their slots.
4. Compare isolated and joint faults, preserving all 48 minutes per replay. Explain why an apparently successful alarm score can mislead.

## Transfer to an unfamiliar minute

A new device sends ten planned slots indexed 0–9, all exactly on time in deg/s initially. Slot 1 vanishes. Slot 4 is repeated identically. Slot 5 has a conflicting copy. Slot 6 has a +250 ms residual and slot 7 a −251 ms residual. Slot 8 is relabeled rad/s without conversion. Compare alarm sets, credited counts and decisions under both seven and eight required readings. Identify the result if a trusted source unit declaration were added to reconciliation. Show your arithmetic.
