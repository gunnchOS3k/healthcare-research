# HE-02 · The three-visit puzzle

**A 12-minute paper lesson for a scheduling coordinator.** Print this page and cut out the four incoming cards below. Use invented IDs only. The aim is to explain which field changed, which counting rule used it and why the reported number could be misleading.

## Minutes 0–3 · What counts as one visit?

Say, “Your board says three visits were attended. Before accepting the total, point to the thing being counted.” Give the learner these incoming cards. Each line is a record received by the dashboard.

|Visit|Person|Status|
|---|---|---|
|A|P1|attended|
|B|P2|attended|
|B|P2|attended|
|D|P3|canceled|

Ask for three numbers. Count attended rows, different attended visit letters and different people with any attendance. Ask why a visit letter is more useful than a person label for counting appointments.

## Minutes 3–7 · Follow the number back

The coordinator expected four letters, A to D, one card each. Place the incoming cards in the four trays. Write a zero in any empty tray.

|Tray|Cards received|Attended rows|Visit counted at most once|Question for the source|
|---|---|---|---|---|
|A| | | | |
|B| | | | |
|C| | | | |
|D| | | | |

Read the diagram from left to right. Then ask the learner to explain it in reverse.

```text
Card names a visit   →   Status decides whether it counts
                                      ↓
Board shows a total  ←   Add contributions across trays
```

Give one source check. Compare checking A first with checking the first tray whose card count differs from one. A check replaces the entire tray with the coordinator's verified card. The coordinator can consult attendance.csv privately.

## Minutes 7–10 · Worked illustration for the facilitator

Reveal that the original cards are A attended, B attended, C attended and D canceled. P1 attended both A and C. The incoming rows show A once, B twice and C zero times. B's extra row and C's missing row cancel in the grand total. Two visits have the wrong contributions. Counting one visit per letter prevents B's double count but cannot recover C.

Checking B first reduces the row total from three to two. The board now visibly misses a visit, but the tray evidence improved. Checking C next restores the visit. Ask which other error could survive a row-count check. A status change on an otherwise complete card is one example.

## Minutes 10–12 · Teach it back

Ask the learner to write a two-sentence note to the board owner. It should identify the counting unit, the duplicate and omission, and the next source check. Record a separate concern if two cards for one visit disagree on status. A contradictory pair needs review even when totals happen to agree.

A successful demonstration traces each number back to a card. The source roster is deliberately complete for this exercise. In practice its authority, update times and correction process would need verification.
