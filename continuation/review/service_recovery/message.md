# HC-03 · Minimal appointment message for a closed exercise

**Task.** For each of four known event keys, determine whether the fictional batch contains a reservation request, a cancellation request, both, or neither. A revision belongs to the key. The exercise concerns event reconciliation only. There is no rule for the current appointment state, and no action is taken.

## Fields and decision rules

| Code | Meaning | Width in ASCII characters | Example |
|---|---|---:|---|
| S | Site | 1 | A |
| L | Slot, as text with leading zero preserved | 2 | 09 |
| V | Revision | 1 | 1 |
| A | Action, R for reserve or C for cancel | 1 | R |

The full projection SLVA produces a row like A091R. Retain the original field order even when omitting fields. Both desks know the projection, row boundaries and number of delivered rows. A field contributes one byte per character in this exercise. Do not count delimiters, catalog maintenance or other overhead. Empty is a boundary case where only the row count survives.

The receiver knows the possible keys A/09/1, B/09/1, A/10/1 and A/09/2 independently. Under **all**, every key occurs. Under **optional**, up to one can be absent. Each included key may have R, C or one of each. A single extra copy of any existing key-action pair may appear in the whole batch. No arrival order or original action is available to the receiving calculation.

1. Enumerate each permissible original batch. Project every row to the fields kept. Compare the unordered **multiset** with the observed one, preserving repeated rows.
2. For each key gather its action sets across all matching batches. In [the event ledger](results/events.csv) the separator is a vertical bar and a dash denotes absence. A question mark means multiple explanations for that key.
3. Only a unique R or C counts as reconciled. A certain conflict RC is held separately. Mark a certain absence separately too. An uncertain key cannot be credited. The truth column appears only in the retrospective check.
4. A batch has exact dispositions if every key has a unique correct action set, including any conflict. The minimum flag identifies all field subsets attaining exact disposition at least total bytes. This is conditional on the batch and the receiver assumptions.

## Counterexample using the same eight bytes

The observed VA rows are 1R, 1R, 1R and 2C. If all keys must appear, all three revision-one keys are R and the revision-two key is C. The four full rows would have used 20 bytes.

Now allow a missing key. The same visible rows can arise when B/09/1 is absent and A/09/1 is repeated. Six explanations omit a revision-one key and copy another. Including the original explanation gives seven. Only the revision-two action is certain. No visible field proves that all keys arrived.

## Remove one more field when an action conflicts

Keep all four expected keys and add a cancellation for A/09/1. The fifth row opposes its reservation. No other copy is added.

| Fields kept | Bytes | Reconciled | Certain conflicts | Ambiguous |
|---|---:|---:|---:|---:|
| SLVA | 25 | 3 | 1 | 0 |
| LVA | 20 | 2 | 0 | 2 |
| SVA | 15 | 2 | 0 | 2 |
| SLA | 20 | 2 | 0 | 2 |
| SLV | 20 | 0 | 0 | 4 |
| VA | 10 | 1 | 0 | 3 |

Every one-field removal loses at least one disposition here. Omitting slot is inexpensive but confuses the two site-A revision-one keys. A full payload still leaves a genuine conflict for human review. A review would need separately established identities, key completeness, correction procedures and authority to act before extending this exercise.
