# HI-02 · When correct old messages produce a wrong dashboard

**Private exercise.** Two historical editions can both pass the receiver, have the same total minutes and disagree about which fictional account holds those minutes. In this teaching model, track the edition separately and mark the view incomplete if it trails the expected edition. That choice relies on a timely authoritative notice. It creates more blank displays when updates cannot be obtained.

[Rebuild the display](learn.md) · [Answer key](answers.md) · [Local design](design.md) · [Original profile](../../informatics/protocol.md)

## Separate three questions

* **Could it be read?** The existing visit-1.0 collections go through [guard 1.2](../guard12/README.md) and its Node decoder. The source-derived result is compared by typed fields, including the false active flag. Reordering is harmless. A malformed duration, unit, link or missing flag is held.
* **Does it match the expected edition?** All three constructed editions and reversed copies match. Reusing edition 1 data with edition 3's label is readable but disagrees with the edition 3 source. That comparison uses an authoritative reference in the exercise. A receiver alone lacks this information. See [controls](results/controls.csv).
* **Is it current?** Each of 192 histories changes the timing or availability of the three complete snapshots. The four rules see the same deliveries. Each reading occurs after all activity at a tick. A rule with a notice can see that a revision exists before receiving it. It cannot reconstruct that edition. See [all 768 combinations](results/cases.csv).

| Rule | Current | Stale | Held | Stale with unchanged total | Wrong account flag |
|---|---:|---:|---:|---:|---:|
| Last arrival | 1,116 | 1,803 | 921 | 687 | 1,539 |
| Largest edition received | 1,632 | 1,287 | 921 | 315 | 1,023 |
| Current edition notice | 1,632 | 0 | 2,208 | 0 | 0 |
| Notice delayed three ticks | 1,632 | 432 | 1,776 | 0 | 216 |

The first three counts partition [3,840 reading times per rule](results/totals.csv). The last two columns can overlap. The instantaneous notice moves every remaining stale display to a hold. It adds no current views. The delayed notice still exposes 432 wrong versions. Some missing-message histories have identical paths under different retry instructions. These are scenario durations and designed contrasts. They are neither independent observations nor failure-rate estimates.

## Limits and reproduction

A full snapshot, reliable sequence, single source, known issuance clock and unambiguous ordering are design assumptions. These are fictional administration flags. No standard mandates the edition channel in this exercise. There is no hospital deployment, clinical alarm or conformance certification. The external parser results for earlier fixtures do not apply to the new editions. Human review of completeness, escalation ownership, permitted delays and the cost of held views remains open. The delay mechanism helps distinguish G18 from B02's source fidelity question.

From this directory run `shasum -a 256 -c freeze.sha256` and `python3 -B revisions.py replay` with a new destination. Compare `diff -r results replay`, then run `python3 -B -m unittest -v`. The tests reconstruct each of 15,360 reading times by a second as-of lookup, review the guard outcomes and reproduce all saved tables. These are technical checks in the same development environment.
