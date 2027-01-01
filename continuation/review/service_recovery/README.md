# Service recovery · Which work can still be completed?

[Independent kit](Practice.zip) · [Seven-stage exercises](learn.md) · [Worked answers](answers.md) · [Design](design.md)

Private AI-assisted exercises using the fictional [transport pilots](../../transport/README.md). Packet ticks, correction minutes and message bytes are separate measures. No actual service, communication, appointment change, connection or clinical interpretation is involved.

## 91 · HC-01 · Which copies can finish a report?

[Completeness curves](results/completeness.svg) · [168 scenarios](results/HC-01.csv) · [2,016 frame replays](results/frames.csv)

Four consecutive original losses leave an average of 1.25 complete reports out of three across twelve start positions. Keep all twelve source positions available, allow twelve ticks after each report's last scheduled position, and offer two retries per frame. With oldest-first retry, six additional reports finish across all starts. Giving precedence to reports that can be finished raises that to nine and halves the retries used.

| Four original losses | Initial mean | Oldest first | Finish first | Worst complete count, oldest to finish |
|---|---:|---:|---:|---|
| Consecutive | 1.25 | 1.75 | 2.00 | 1 to 2 |
| Every second packet | 0.50 | 1.67 | 2.00 | 1 to 2 |

![Mean complete reports by pattern, retained history and retry rule](results/completeness.svg)

Use the first five controls for lookup. Retention counts the most recent original positions, including successful deliveries. The loss mask wraps around position 11. Retry opportunities occur at ticks 12 and 13. A value of −1 indicates an unused opportunity. In the consecutive example, oldest first uses 24 attempts across the starts and 15 land in reports still incomplete. Finish first uses 12 and all contribute to completed reports. Total additional completion delay rises from 49 to 56 report-ticks as more reports qualify. Interpret totals with the rescue counts. The paired example assumes all losses are known, every retry succeeds and no new traffic competes. Report completeness cannot verify values or real reliability.

## 92 · HC-02 · A common clearance time hides late corrections

[Recovery dashboard](results/recovery.svg) · [96 comparisons](results/HC-02.csv) · [436 block snapshots](results/blocks.csv) · [6,760 correction records](results/corrections.csv)

After 30 minutes offline at shift change, the desk begins with 60 corrections. Add ten each block. Each relief plan supplies 30 extra places during the first hour. Serve oldest first. All three plans reach zero at minute 70. Moving relief from the last three blocks to the first three reduces the number exceeding 30 minutes of age from **80 to 55** among the same 120 requests.

| Relief timing | Backlog after blocks 1 through 6 | Late from outage | Late from first six batches | Maximum age |
|---|---|---:|---:|---:|
| Front | 50, 35, 20, 15, 10, 5 | 55 | 0 | 40 min |
| Even | 55, 45, 35, 25, 15, 5 | 60 | 15 | 43 min |
| Back | 60, 55, 50, 35, 20, 5 | 60 | 20 | 50 min |

![Two timelines and correction-age comparisons under the same relief totals](results/recovery.svg)

The first five controls select shift, outage duration, relief placement, queue priority and inclusive maximum age. Match only the first four to the ledgers since changing the age target leaves service unchanged. Age begins when a correction is created, including time offline. The current priority policy serves that block's new requests first and then returns to oldest pending work. It can increase the longest wait. In the front-loaded shift-change example the maximum rises from 40 to 73 minutes.

The fixed scoring cohort includes all outage requests and new batches at minutes 0 through 50. Later requests still use capacity while clearing the queue. They appear as later in the log and stay outside the score. Post-restart observations occur only at block ends. The model has no actual productivity data, correction accuracy, staff cost or evidence of ability to move capacity.

## 93 · HC-03 · What does the appointment message assume?

[Message specification and counterexamples](message.md) · [128 field comparisons](results/HC-03.csv) · [512 event dispositions](results/events.csv)

When the receiver independently knows the four expected event keys and all must occur, revision and action alone identify each outcome in the original four-row batch. Allow even one key to be absent and an extra copy to appear instead. The exact same eight payload bytes now identify just one of the four outcomes. With an opposing action for the first key, all four fields are needed to determine every disposition under both catalog assumptions.

The first four controls select coverage assumption, added copy, conflicting action and retained fields. The minimum flag identifies the smallest total payload for exact dispositions within that setting. Among the sixteen field subsets only the complete five-character row handles every tested case exactly. This result depends on the restricted message family, free shared catalog, row boundaries, copy limit and known batch scope. It cannot establish general minimality or validate a usable appointment service.

## Replay and remaining evidence

Use Python 3.9 or newer with the standard library from this folder. Choose an unused folder for a replay. For the independent exercise extract [Practice.zip](Practice.zip) and open START_HERE.md. Its other files are the three original input tables.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

The [local design time](frozen.txt) and [source fingerprints](inputs.sha256) preceded this extension following pilot review. The [five controls](results/controls.csv) agree on all 658 rows. The [checks](checks.txt) examine all possible two-tick allocations for each loss mask, independently replay the age ledger and enumerate action multiplicities without using the analysis generator. The new outputs and answer-free kit regenerate byte for byte.

[E02](../dossiers/E02.md) still needs independent timing and loss evidence. [B03](../dossiers/B03.md) and [C01](../dossiers/C01.md) require separate field and measurement validation. [E03](../dossiers/E03.md), [E04](../dossiers/E04.md) and [E05](../dossiers/E05.md) require justified catalog, workload, fallback and recovery assumptions. Human review and independent reconstruction remain open.
