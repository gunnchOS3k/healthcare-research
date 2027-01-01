# B02 · What reached the local receiver?

**Private synthetic exercise.** The unchanged guard returned mapped records for 24 of 102 inherited requests. Comparison with the original synthetic sources found differences in nine replies, spanning twelve mapped fields. The other 78 requests were held. Those holds give no field agreement evidence.

| Stream | Requests | Held | Mapped fields agree | Replies with changes | Fields compared | Changed fields |
|---|---:|---:|---:|---:|---:|---:|
| Visits | 16 | 10 | 3 | 3 | 84 | 4 |
| Motion A | 44 | 35 | 6 | 3 | 324 | 4 |
| Motion B | 42 | 33 | 6 | 3 | 324 | 4 |
| Total | 102 | 78 | 15 | 9 | 732 | 12 |

Read [the case log](results/cases.csv) beside [the changed fields](results/changes.csv). In visit v2 both endpoints moved forward 60 seconds. An unchanged 30-minute duration concealed two altered fields. The two other visit changes flipped a flag and reassigned a person. Each motion writer delivered one speed edit, one packet edit and a paired substitution of zero packets and unknown speed for 59 packets and 14.2 at minute two. Both writers encode the same windows, so their repeated outcomes cannot be counted as independent evidence.

## How the records were paired

The [reader](reconcile.py) uses [people](../../informatics/HI-02/inputs/people.csv), [visits](../../informatics/HI-02/inputs/visits.csv), [session](../../informatics/HI-05/inputs/session.json) and [windows](../../informatics/HI-05/inputs/windows.csv). It ignores the fixture generator’s predicted rows. It checks the source inventory and reference paths before pairing complete key and field sets. The [replay](run.py) preserves raw lexical requests. It joins the prior case labels after all comparisons. All 102 prior classes were recovered. No previous file changed.

* **Equivalent** means the projected fields agree under the typed, keyed comparison. Instants use UTC seconds. Decimal speed uses the numeric value of the received number's decimal rendering. Neither representation preserves all original notation.
* **Changed** identifies differing observed fields with a complete reference and complete observation. **Held** means the guard withheld the request. **Unavailable** means there is no observed reply or projection.
* **Unpaired** marks missing or extra observed rows or fields. **Ambiguous** means a key repeats, including an identical duplicate. **Source gap** means the reference path cannot be completed. These paths contribute zero compared fields. A blank row count means that side was never scored.
* [All 732 field comparisons](results/fields.csv) join on series, stream and trial. The source and observed columns use JSON text. Decimal source values are quoted to retain exact digits. The type columns distinguish numeric, textual, boolean and unknown values. The recurring row count measures extra copies of the same complete value tuple under distinct source keys.

## Try a comparison without the answer

1. Open the window source and copy minutes 1, 2, 7, 10 and 11. Keep the minute identifiers. Find two rows whose values repeat exactly and another pair whose packet counts agree but speeds differ.
2. Swap the speeds of the second pair. Would a check of total speed, total packets or even the sorted list of speeds reveal this change? Predict the number of changed fields in a keyed comparison.
3. Consider three versions of minute 7. Keep an explicit unknown, replace it with zero, then omit the speed field entirely. Classify each version. Explain why a missing source file changes what you can conclude.
4. Verify your reasoning in the [separate exercise log](results/probes.csv) and [exercise field ledger](results/probe_fields.csv).

<details>
<summary>Answer key</summary>

Minutes 1 and 10 both have 60 expected, 60 received and speed zero. A swap of identical values cannot be detected here. Minutes 2 and 11 both received 59 packets. Exchanging 14.2 and 16.4 preserves the totals and the sorted values but changes two keyed fields. An explicit unknown at minute 7 agrees with its source. Numeric zero differs. An omitted field makes the projection unpaired. A missing reference blocks the comparison even when the observed record looks plausible.

</details>

## Reproduce and interpret

The [design](design.md), [21 interventions](probes.csv), [freeze time](frozen.txt) and [input fingerprints](inputs.sha256) precede this execution. The four additional wire cases went through the receiver. Nine projection exercises and eight reference exercises manipulate local copies downstream. All 21 matched their stated expectations. They remain separate from the [inherited totals](results/totals.csv). The comparison cannot recover alterations erased before projection, duplicate keys already collapsed by a parser, or errors shared by source and observation. The session binding uses one predetermined clock and device. The same team had access to prior outcomes. Independent human assessment and unseen reference sources remain open.

From this folder use Python 3.14.7 and the inherited Node 24.9.0 decoder as exercised here. The tests create and compare a fresh run inside this directory. For a retained replay choose a new directory name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

[Recorded checks](checks.txt) cover the case inventory, denominators, changed fields, probe outcomes, incomplete sources and byte-for-byte replay. Do not substitute real records.
