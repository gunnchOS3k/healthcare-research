# VC-03 · From intake to file completion

The clock starts on Monday, day 0. A complete file is the endpoint. No coverage decision is simulated.

```text
Paper or portal file
      |
      v
Capture case ID, channel and three presence flags
      |
      v
Apply the proposed single intake check, if selected
      |
      v
Day 2 initial review ------ all present ----------------> File complete
      |                                                        ^
      v                                                        |
Start all missing fields together or first serial field         |
      |                                                        |
      v                                                        |
Mark due day = start + interval                                |
      |                                                        |
      v                                                        |
Wait for open day and slot <------ Requeue after interval       |
      |                                    ^                   |
      v                                    |                   |
Use one check -------------------- still incomplete            |
      |                                                        |
      v                                                        |
Close ready field ----------- all fields closed ---------------+
      |
      +---- serial case with more work -> start next field today
      |
      +---- parallel case with more work -> await remaining checks
```

**Implementation card.** Preserve the case ID and channel. Read owner, attachment and contact in that order. Zero indicates missing. Give the first missing field two, four or three calendar days to become ready according to its type. A serial successor gets its own full duration starting on the prior field's closure day. A field that will be ready tomorrow still consumes today's check if due. A check on the readiness date closes the field.

On each open day, serve due checks by original due day, case ID and field order. A deferred check keeps its original due day. A failed check restarts the interval on the day of the actual attempt. A new due date cannot fall on that same day. No slot carries forward. Count one round for each distinct check day within each file. Two fields checked together use two slots and one round. Sum check delays separately because several can accrue on the same day. Sum file completion days from the common intake day for elapsed case-days.

**Candidate change.** For the weekday example, give both channels an explicit contact field at intake, preserve access to supported paper intake and keep a route for unresolved details. The simulation models universal capture, so the contact exception route still needs an independent workload estimate. Record any added applicant actions, abandoned files, staffing minutes and delay by channel before treating the change as beneficial in practice.

## Why A05 waits longer

Follow the [field log](results/field_checks.csv) under serial repairs, interval 1, slots 3 and open days 5. File A05 already contains contact details.

| Event | Existing intake | Complete contact capture |
|---|---|---|
| Initial owner check | Day 4, ready | Day 3, too early |
| Owner closes | Day 4 | Day 7 after weekend |
| Attachment ready | Day 8 | Day 11 |
| Attachment checked | Day 8 | Days 8, 9, 10 and 11 |
| Total repeat checks | 2 | 6 |

Initially A04 uses the third Thursday slot. Removing its contact repair lets A05 move into that slot. A05's owner field is ready only on Friday. Other overdue files occupy every Friday slot, so the repeat waits until Monday. This is a queue effect even though A05 itself has the same two missing fields. Compare every file alongside pooled savings.
