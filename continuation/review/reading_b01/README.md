# B01 • Can the report show that consecutive readings belong together?

Private decision check v1 · 1 January 2027 UTC · [Practice kit](results/Practice.zip) · [Learner cards](learn.md) · [Worked key](answers.md) · [Primary studies](sources.md) · [Route checks](routes.md)

**Keep the lengths of runs touching the beginning and end of each packet.** The longest run inside each packet can miss a longer run across two packets. In the existing four-second test, seven consecutive high readings end one packet and eight begin the next. This proves a 15-position run. Reverse the order in the next packet and those eight move to its far end. The longest uninterrupted run is now eight. Both packets still have the same feature values, missing positions and longest local run counts.

This comparison concerns a fixed engineering query on fictional angular rates. No validated threshold, actual device, human interpretation, clinical conclusion or solution for reconstructing missing samples is implied.

## What the raw record can answer

The [original data](../../../projects/WR-01/traces.csv) have 200 native gyroscope samples per motion at 50 Hz. Apply each [original mask](../../../projects/WR-01/masks.csv) without joining across gaps. At the primary threshold of strictly above 200 degrees per second, look for ten consecutive sample positions. A fully observed run confirms **Yes**. If every possible ten-position window contains a measured failure the answer is **No**. The remaining cases are **Open** because different values at genuinely missing positions could change the answer.

Each of 123 original records is tested with four ordered packets of 50 samples. The rows below all use these same records. Read Open as an instruction to retain uncertainty.

| Method | Yes | No | Open | What changed |
| --- | ---: | ---: | ---: | --- |
| Ordered raw window scan | 18 | 42 | 63 | Reference |
| Best run in one packet | 0 | 62 | 61 | 3 Yes and 17 Open become No. Another 15 Yes become Open. |
| Hold when neighboring possible maxima could join | 0 | 42 | 81 | All 18 Yes become Open |
| Preserve both packet edges | 18 | 42 | 63 | All 123 match, including individual Open cases |

**How much depends on alignment?** Every strong pulse in this fixture occurs near index 100. After observing the primary result, a [separate diagnostic](alignment.md) kept the samples and masks unchanged and shifted the grid one position at a time. At offsets 0, 1, 2 and 49 the local rule missed all 18 confirmed cases. At offsets 5 through 43 it agreed with every raw label. The other seven positions missed one or three confirmations. [All 50 offsets](results/alignment.csv) are deterministic. This sensitivity explains why the initial miss count cannot be used as a real-world error rate. The identical-summary counterexample still shows that relying on a favorable alignment cannot guarantee the answer.

## What no reader could recover from the shorter report

[Pre-run design](design.md) · [Counts](results/summary.csv) · [1,476 original comparisons](results/cases.csv) · [361 witness pairs](results/witness.csv)

For each original case, compare all choices of reversing the observed stretches within selected packets. No missing slot moves. These are order tests without a claim of physical plausibility. A baseline reports each packet's valid sample and adjacent-pair counts, x and vector RMS, peak, step RMS and exact missing positions. The tested reversals preserve even the unrounded feature sums because within each stretch every vector and every unordered adjacent pair remains present.

* **26 of 123** starting records produce at least one pair of identical baseline reports with different reference answers for the primary question. Adding each packet's confirmed and possible maximum run still leaves **19**. Adding the edge counts leaves **zero**. The first two numbers are counts with a demonstrated conflict in a finite search. They are lower bounds on the number vulnerable to information loss. They describe no measured reader error.
* In the witness file, a sequence beginning z lists packet reversals from left to right. For intact pulse compare z0000 with z0010. The payloads distinguish what the shorter baseline cannot. Original view and reversal share the same per-packet confirmed and possible maxima. The third packet changes from 880880 to 808808.
* Each [summary](results/summary.csv) row starts with packet width, threshold, required length and subset. Values 150 and 200 are illustrative. At 150 with length ten and width 50 the raw counts are 22 Yes, 32 No and 69 Open. The cautious rule adds 54 unnecessary holds. All 123 combinations of motion and deleted positions are distinct in the original set. The first and last ten seed subsets are reproducibility checks. No held-out human or instrument sample exists.

## How the compact reader works

For one threshold send three lengths for confirmed runs and three for possible runs. Each triple is longest, leading and trailing run. Four bits per length saturate at 15. The six counts require three binary bytes per packet, 12 for the four-packet primary exercise per threshold. The CSV uses six printable hexadecimal digits per packet. These sizes exclude identification, units, timebase, threshold, sequence, width, checks and other required provenance.

Every k-window fits inside one packet or crosses once because k ≤ 15 and packets have at least 50 positions here. At one crossing the best run is exactly the sum of the left trailing and right leading lengths before saturation. Saturating any component at 15 does not change a test against k ≤ 15. Apply this once counting only observed highs and again allowing missing positions. A confirmed run gives Yes. If even the permissive rule fails, return No. Otherwise return Open. This is a task-specific sufficiency argument. Different thresholds, exact event location, direction and full trajectories are outside this claim.

The [reader](receiver.py) is separate from the [encoder and raw reference](check.py). It checks packet order, coverage, threshold, length and elementary consistency. It assumes a truthful encoder and correct source identity, timebase and units. It cannot authenticate measurements. The earlier [signal gap bound](../signal_gaps/README.md) concerns an unseen maximum, [C01](../signal_reference/README.md) mounting and transfer, and [B02](../receiver_trial/README.md) attribution at a receiver. Those mechanisms are held fixed here.

## Rebuild offline

Use standard Python in this directory with the retained private tree. The first build regenerates only the primary audit and learner kit here. The second rebuilds the offset diagnostic after checking the first result. [Eight tests](tests.txt) verify the controls, independent signal and witness replay, exact byte regeneration, packet guardrails, exercise contents and the published arithmetic. The directory also retains the [primary](inputs.sha256) and [diagnostic](alignment.sha256) input fingerprints.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B check.py
python3 -B alignment.py
python3 -B -m unittest discover -v
shasum -a 256 -c checks.sha256
~~~

Independent checks cover 123 native rows from [WR-01](../../../projects/WR-01/results/features.csv) and [earlier controls](../signal_gaps/results/WR_controls.csv). Across two widths, six queries and all combinations of packet reversals including originals, 14,760 reference labels matched decoded labels. Another test enumerates all 6,561 eight-position strings of high, low and missing statuses and every binary completion for lengths one through four. Passing these checks cannot establish reader understanding. Before any authorized human evaluation, use unfamiliar independently scored cases and mask assignments, compare readers on counterbalanced reports, preserve justified Open decisions, measure excess holds separately and verify the actual task and accessibility needs. No contact or study approval is recorded.
