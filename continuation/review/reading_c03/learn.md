# Independent exercise · Which part of a stored signal should you request?

Use [the offline practice archive](../movement_tasks/Practice.zip), member `WR-03/signals.csv` only. Keep the old and new answer keys closed. Work with anonymous identifiers, samples indexed from zero and one reading every 50 ms. Pretend a transfer lost data even though the original archive is intact. Use separate copies for the archive and the two filtered views. Read a hidden value only after logging the requested interval.

## 1 · Define the deliverable

Write a ten-character sequence, one digit for each programmed slot. Use 1 when the slot contains a pulse and 0 for a quiet slot. You may hold a case instead of guessing. Explain why keeping both the count and the slot pattern matters. Never use the row order or an identifier as a clue to the output.

## 2 · Construct the views

Remove each specified interval from a separate copy, keeping original sample indices. In [a, b), a is missing and b is retained. Before looking at readings, sketch the positions still missing after pooling the available indices. Overlapping copies of the same sample supply one observation.

| Record | True cue widths | First gap | Second gap | Read budgets to compare |
| --- | --- | --- | --- | --- |
| T150 | ten slots of 20 | [5, 45) | [45, 85) | 0 |
| T150 | ten slots of 20 | [20, 60) | [20, 60) | 10 and 12 |
| T175 | ten slots of 12 | [20, 60) | [20, 60) | 12 and 20 |
| T206 | five pairs of 12 then 28 | [34, 74) | [34, 74) | 1 and 12 |

## 3 · Compute a baseline

A reading is high only if its value exceeds 0.5. Count one run at a high reading when the preceding index was low or absent. Count each view separately, then the pooled view. For the first T150 case, decide whether acting on two equal counts would agree with pooling the readings. Explain your choice.

## 4 · Use the cue clock

Derive a slot's core and possible region. In slot position i from zero through w − 1 put x = sin(π(i + 0.5)/w). If a pulse is present then the lower bound is 0.8x − 0.0400005 and the upper bound is 1.2x + 0.0400005. A quiet slot stays within 0.0400005 of zero. Use lower bound above 0.5 for the core and upper bound above 0.5 for the possible region.

Hold if any observed high is outside the possible region, or if a high and an observed low core sample occur in one slot. Otherwise any observed high marks that slot as filled. Without a high, a retained core reading marks it quiet. With neither, record a question mark. Do not infer a missing value from how many other slots were filled.

## 5 · Order one archive read

A single contiguous read must touch the core of every unresolved slot. Choose the shortest such interval. For one slot choose its first core position. Count every intervening position against the budget. When too expensive, hold without reading anything. Otherwise retrieve exactly that interval and repeat the checks. For each case show the status, requested indices, total samples read and final slot vector when released.

## 6 · Challenge the clock independently

Repeat T206 pretending it has ten slots of 20. First disable the inconsistency checks while keeping the same reading rule. Then restore the checks. Explain whether a single scalar count would identify any error you find. Show an observed sample that decides the consistency check.

## 7 · Defend the interpretation

Explain why the number of retained readings in each view is insufficient to set an archive budget. Give one example of a read that decides the task without restoring all missing data. List two assumptions whose violation could make the method fail silently. Identify an independent reference needed for any stronger claim. After committing your decisions, open [the key](answers.md).
