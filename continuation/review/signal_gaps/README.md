# What can the retained records establish?

Private teaching exercises, 1 January 2027. WR-01 uses scalar speed magnitudes on a four-second fictional motion trace. HI-03 uses separate fictional device-minute messages. They share no clocks, subjects, measurements or outcomes. The [design](design.md) and [fingerprints](freeze.sha256) were recorded locally before running the comparisons.

## WR-01 / C01 · A peak inside a gap

Each original trace has 200 samples, one every 20 ms. All test masks retain 160. We tried every start for a single 40-sample gap and all five ways to remove every fifth point. The question concerns the maximum magnitude on the sample grid. Does it exceed an arbitrary classroom threshold of 200 degrees per second?

**In 14 of 161 contiguous pulse gaps, extrapolating the fastest visible change falsely ruled out a peak above 200.** The true sampled pulse peak is 421.12 degrees per second. In the worked gap at positions 80–119, the retained peak is only 20.83. The largest visible change per tick is 0.366 degrees per second. Imposing that same limit inside the gap gives a peak range of 20.83–28.15. A conservative bound derived from the known synthetic generator instead gives 20.83–920.83. The latter leaves the threshold question open.

| Pulse masks and bound | Above | At most 200 | Unresolved | True peak outside interval |
|---|---:|---:|---:|---:|
| Contiguous, generator | 135 | 0 | 26 | 0 |
| Contiguous, visible slope | 135 | 14 | 12 | 18 |
| Every fifth, generator | 5 | 0 | 0 | 0 |
| Every fifth, visible slope | 5 | 0 | 0 | 0 |

For a permitted change D per tick, a value observed at i bounds sample j from above by that value plus D times their index distance. Take the smallest such upper bound at each j, then the largest over all j. The lower endpoint is the largest retained speed. [Two constructed scalar completions](results/WR_example.csv) show these extremes are attainable under the change bound alone. Without a change bound or additional model, a missing sample has no finite upper limit. Nothing here establishes the continuous-time maximum, vector direction or hardware accuracy. The conservative bound also leaves every contiguous cycle and mixed example unresolved. A bound can be valid and uninformative.

See [all 12 summaries](results/WR_summary.csv), [996 mask and bound cases](results/WR_cases.csv), [123 native controls](results/WR_controls.csv) and [calculation](motion.py). The synthetic rate formulas justify a 45-degree-per-second change ceiling per tick for these examples only. A real instrument would require independent references, timing, bandwidth and saturation checks.

## HI-03 / B03 · A received value can disagree with its source

Each of the 48 source minutes has ten expected sequence slots. Removing each pair in turn gives 2,160 distinct eight-record views. For each, one synthetic source agrees with every delivered value. Eight alternative histories place a one-degree-per-second source disagreement at each possible retained position in turn. The visible records stay identical in every history. The alternative source is constructed solely to test what a receiver cannot know. No fault in an actual instrument or in the saved clean fixture is alleged.

Eligibility requires eight usable values including source agreement. For this experiment an independent check reveals the true source value at the first k retained positions. Checks are assumed perfect. The prior strict rule also rejects valid radian units. A false release accepts a window with only seven agreeing records. A false hold rejects a qualifying view.

| Receiver | False holds / 2,160 agreeing | False releases / 17,280 disagreeing |
|---|---:|---:|
| Count rows or reconcile identifiers | 0 | 17,280 |
| Strict rule | 450 | 13,680 |
| Reconcile and check 1 | 0 | 15,120 |
| Reconcile and check 2 | 0 | 12,960 |
| Reconcile and check 4 | 0 | 8,640 |
| Reconcile and check 8 | 0 | 0 |

For any identical receiver view a deterministic receiver-only decision must be the same across both histories. It cannot always give the correct verdict in both. Checking four positions leaves four unverified. The counts follow directly from the chosen enumeration. They do not estimate a real fault rate, recommend a verification policy or explain why records were absent. A reliable independent reference, common-unit conversion and access approval would all need verification.

See [all decisions by challenge position](results/HI_summary.csv), [views](results/HI_views.csv), [one example](results/HI_example.csv), [18 original controls](results/HI_controls.csv) and [calculation](receiver.py).

## Rebuild

Start with [Jordan’s two exercises](learn.md), then the [key](answers.md). [Eleven local checks](checks.txt) include exhaustive tiny completions, independent bound calculations for every mask, all receiver identifiers and byte regeneration. These are software checks. Human reconstruction and external validation remain outstanding. Use Python 3.14.7 with the standard library from this directory. The final command optionally exports to a new folder.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B run.py fresh
```
