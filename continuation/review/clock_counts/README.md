# B03 • Can rounding explain 198 versus 182?

**No, under the same unweighted night counts.** Table 3 gives 198 random-forest predictions of absence. Table 6 gives 182. Even if we discard the Table 3 cells and keep only its three rounded performance measures, the compatible total lies between **193 and 202**. This rules out a narrow explanation. It does not identify which numbers or procedures the authors intended.

Private technical audit C1 • 1 January 2027 UTC. [Source, exact locations and access limits](sources.md) · [Frozen design](design.md) · [Venue holds](routes.md) · [Practice](learn.md) · [Key](answers.md)

## What was checked

The [published report](https://mhealth.jmir.org/2026/1/e81123) and [journal PDF, pp. 8–9](https://mhealth.jmir.org/2026/1/e81123/PDF#page=8) agree on the printed model counts. The [previous B03 calculation](../reading_b03/sources.md) held both separate matrices fixed and tested an agreement count. This audit instead holds **the four actual cells of Table 6** fixed and allows the forest vector underlying Table 3 to differ. The numbered tables all refer to Mobley et al. The study concerns absence of recorded nights. The present exercise does not use participant data or reconstruct either classifier.

| Evidence allowed | Result | Limits |
|---|---|---|
| Same forest predictions in Tables 3 and 6 | Impossible under literal counts | Changing the pairing order cannot change a marginal total. Equal sample sizes cannot prove row identity. |
| Only rounded sensitivity, specificity and accuracy | Forest 193–202, GEE 93–102 predicted absences | Exactly 22 admissible integer matrices per model. Table 6’s GEE total 97 is compatible. The test assumes one unweighted classification set per metric trio. |
| Same nights, same actual statuses and GEE predictions, forest may differ | Table 6 forest could classify 900–1,198 nights correctly in steps of two. GEE classifies 1,049 correctly. | The direction of the accuracy comparison is undetermined without further assumptions. |
| Add the smallest possible change from Table 3 | At 16 changed forest labels, Table 6 permits 1,098–1,130 correct in steps of two | The forest remains ahead throughout this restricted scenario. No evidence that this minimum occurred. |

## Why 66 matters

Let t count truly missing nights among Table 6’s 182 forest-positive nights. Table 5 constrains the numbers of missing nights inside each GEE prediction class. Summing the feasible class-specific intersections gives t = 21–170. With 1,040 recorded nights, overall correct is 858 + 2t. The smallest possible number of changed forest labels from Table 3 is |136−t| + |120−t|. These bounds are attainable by nesting positive sets separately within each truth class. The actual sets are unknown.

**With at most 64 label changes, the forest must score higher. At 66, the opposite direction first becomes possible.** An example with 41 fewer true positives and 25 more false positives scores 1,048 versus 1,049. A smaller net change of 16 in the number flagged does not specify the number of records whose predictions differ. These are compatibility bounds, not evidence of model improvement, statistical significance or a reproducible ranking on new data.

[44 rounding checks](results/rounded.csv) · [150 possible true-positive totals](results/forest.csv) · [183 possible change counts](results/changes.csv). All attainable change counts are even. Columns with low and high bounds describe the same constraints. In particular, the two stratum TP counts must sum to t. Counting possible tables gives no probability distribution.

## Other consistency checks

* **Table 4.** [All ten job and night combinations](results/logits.csv) have stable signs allowing coefficient rounding. A hypothetical probability cutoff of 0.5 with job coded 0 or 1 and night 1–5 admits only job = 1 on night 5. That could yield a total of 97 under one consistent aggregation. The published totals cannot verify the convention.
* **Table 1.** The [two sets of site sums](results/site_totals.csv) differ by −1, +2 and −1 under the assumption that both panels partition all 455 missing nights. The unavailable cell is constrained to zero residual only under that assumption. The [endpoint check](results/cohorts.csv) shows that adding one observation could account for the fifth-night change but cannot reduce 67 missing to 66 on the first night.
* **Human hold.** Preserve both printed versions of the forest total. Do not combine their accuracy and agreement measures as one verified run. Check evaluation samples, score definitions, resampling, thresholds, ties, version and table construction first. No supplement or correction resolving this was located in the limited source check. Nothing here determines a loss mechanism or validates the artificial HI-03 error tolerance.

## Rebuild offline

Use Python 3.10+ in this folder. The [manifest](inputs.sha256) and [freeze record](frozen.txt) identify the protocol, [transcribed counts](counts.csv), [Table 1 numerators](sites.csv) and prior evidence. The [script](audit_counts.py) checks each original matrix cell against the earlier extraction. [Nine tests](test_counts.py) independently enumerate allocations, derive alternate change bounds by additions and removals, check coefficient rounding corners and rebuild every CSV byte. [Local test log](checks.txt).

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B audit_counts.py
```

The final command writes only these six derived CSVs. Preserve [source attribution and license](sources.md). No model rerun, raw-data inference, manuscript text or human verification is claimed.
