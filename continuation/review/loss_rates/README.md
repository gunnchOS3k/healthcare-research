# E02 • which packet loss rate can the exercise use?

**Neither printed ETPC value is suitable for calibration.** Both appear in the same published comparison. Rounding, changing from sent to received packets, and applying one common denominator adjustment across methods all fail to reconcile them under the assumptions below. A different experimental window, aggregation or definition remains possible. The article does not identify which explanation applies.

[Primary evidence and venue checks](sources.md) · [Local plan](design.md) · [Practice](lesson.md) · [Answer key](answers.md)

## What survives the discrepancy?

The [publisher PDF, p. 18](https://www.mdpi.com/1424-8220/18/3/923/pdf?version=1525344511#page=18) places both claims together. The labels 5A and 5B below mark the two passages in section 5. They do not assert separate trials. The [source ledger](figures.csv) stores percentages in hundredths of a percentage point.

| Passage | ETPC | Constant TPC | ETPC excess in points | Possible excess if both rounded to nearest 0.01 point |
|---|---:|---:|---:|---:|
| 5A | 5.51% | 2.87% | 2.64 | greater than 2.63 and less than 2.65 |
| 5B | 3.75% | 2.87% | 0.88 | greater than 0.87 and less than 0.89 |

ETPC is numerically higher than constant TPC under both readings. The implied excess differs threefold. This describes printed values only. No sampling uncertainty, reliability ranking or tradeoff per unit of energy can be estimated. The [additional within-passage comparisons](results/contrasts.csv) retain Gao and Xiao only in 5B.

## Three explanations tested

1. **Rounding.** A display of 5.51% allows 5.505% up to but excluding 5.515% under nearest rounding with halves up. The interval for 3.75% is 3.745% up to but excluding 3.755%. Even allowing truncation to two decimals leaves the intervals disjoint.
2. **A changed denominator.** If each method kept its own loss count, its denominator ratio B/A must equal its rate ratio A/B. ETPC would need roughly 1.466–1.473. Constant TPC would need roughly 0.997–1.003. One scale change cannot do both. If every unique send is received or lost once, a loss fraction p per send becomes p/(1−p) per receipt. Starting from 3.75% gives about 3.89–3.90% after rounding uncertainty, still far below 5.51%. [Definition checks](results/definitions.csv) include a truncation sensitivity.
3. **Reconstructing a packet count.** For display r in hundredths of a percent and integer loss count k among n attempts, require (2r−1)n ≤ 20,000k < (2r+1)n. The first common denominator for the two 5A percentages is 835. For all four 5B percentages it is 1,814. That same 1,814 also accommodates the first passage **if the two ETPC numerators differ**. Counts 100, 68, 52, 67 and 64 would display as 5.51%, 3.75%, 2.87%, 3.69% and 3.53%. Doubling every count works too. These [integer examples](results/witnesses.csv) establish nonuniqueness. They are not observed transmissions.

**Why the clock does not resolve it.** The acquisition rate and the first 60 seconds of the radio plot have different units. Even supposing 250 synchronized sampling instants per second throughout that interval, the result is 15,000 instants. Under the artificial assumption of equal whole batches with one transmission each, both one and two instants per batch work arithmetically for both passages with distinct loss counts. [All 40 equal-batch possibilities](results/batches.csv) were checked. The article does not tie the loss calculations to this simplified clock. An average across trials need not even be a single integer ratio with one common denominator.

## Why this matters for the private E02 benchmark

Use the [same 144 fictional frames](../reading_e02/results/examples.csv) highlighted in the [earlier comparison](../reading_e02/README.md). Each frame starts with four consecutive losses among twelve positions. Four notices arrive late. The last retry slot fails if used. Each original report contains four distinct positions. All eligible retries occur before the 12-tick grace period ends. The rates below use sums across matched frames, with no empirical weighting or substitution of published device rates.

| Question | Oldest confirmed gap | Certified finish | Smaller fraction |
|---|---:|---:|---|
| Initially lost positions per original position | 576/1,728 | 576/1,728 | Equal |
| Failed retries per attempted retry | 144/276 = 52.17% | 69/126 = 54.76% | Oldest |
| Failures per transmission including originals | 720/2,004 = 35.93% | 645/1,854 = 34.79% | Certified |
| Positions still missing per original position | 444/1,728 = 25.69% | 519/1,728 = 30.03% | Oldest |
| Incomplete reports per scheduled report | 225/432 = 52.08% | 222/432 = 51.39% | Certified |

The oldest rule restores **75 more positions** and still leaves **three more reports incomplete**. A successful retry can leave another gap in that report. The attempt denominator also changes with idling. The [reconstructed counts](results/fictional.csv) retain all scheduled reports for the completion measure. The earlier 12 wins, 123 ties and nine losses for certified remain intact.

The published comparison concerns transmission power, while the fictional decision concerns complete reports by a deadline. A replacement calibration would need versioned per-method loss and send counts, units, retries, covered time and aggregation rules. A report-level comparison would also need loss ordering, status arrival, buffer and retry timing, report boundaries and deadlines. Those inputs remain unavailable. No person, hardware, clinical, deployment or publication decision follows.

## Verify offline

From this folder with standard Python and the existing private tree, run the first two commands. The third optionally writes a fresh copy to a new directory.

```sh
python3 -B audit.py
python3 -B -m unittest discover -v
python3 -B audit.py --new replay
```

[Input fingerprints](inputs.sha256) cover the local plan, aggregate transcription and earlier case tables. The [checks](verification.txt) independently enumerate rounded fractions and reconstruct both rules from circular masks, compare earlier counts and rebuild every output. They do not establish publication correctness. The [local design time](time.txt) follows the original analysis and public-source review.
