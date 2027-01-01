# AI-02 • can 30 early checks settle the ranking?

**Private fictional benchmark.** With 140 held-out results pending, 30 extra checks can settle the ranking in one information setting and give a misleading linked-only answer in another. The checks change what is known about the same departures. They do not change the forecasts.

[Independent practice ZIP](Practice.zip) · [Seven stages](learn.md) · [Key](answers.md) · [Design](design.md) · [Methods evidence](sources.md)

## A decision with a shared budget

Focus on the 700 late departures, weekly refits and opening day 331. All 30-day event windows have closed. The hypothetical 45-day reporting rule has linked 560 results. Suppose a separate count is available for the 140 awaiting linkage, with 15 positives in band 0 and 28 in band 1. This is a deliberate information restriction on the completed fictional file. There is no actual early-count service.

The target is the paired difference in mean squared probability error, **drop minus mature**. A negative interval favors drop on these rows. If zero lies inside, withhold a strict ordering. All methods below review 30 pending results in one batch.

| Choice before observing individual labels | Checks in bands 0 / 1 | Worst possible width | Interval after these links | Ranking |
|---|---:|---:|---:|---|
| Oldest first | 14 / 16 | 0.001307 | −0.001165 to −0.000056 | Drop |
| Greatest forecast disagreement | 26 / 4 | 0.001824 | −0.001437 to +0.000387 | Open |
| Smallest worst-case width | 0 / 30 | 0.000600 | −0.000719 to −0.000119 | Drop |

Why use all 30 checks in band 1? The two model predictions differ relatively consistently within band 0. Knowing its total already constrains the contrast. In band 1, the direction of forecast disagreement changes across refits. Locating the positives within that band can matter more than checking records with large individual differences. Concentrated checks are a consequence of the score objective, with no claim about equitable service or fair allocation.

**Now disclose only the pooled count of 43.** The optimizer still checks 30 in band 1 but changes the dates. The 590 linked rows alone suggest mature has lower loss, with a gap of +0.000073. For the full window the honest range is −0.001919 to +0.001260. At routine completion the gap is −0.000366, favoring drop. The linked-only direction also reverses at 10 and 60 checks in this setting. Those overlapping comparisons are not independent replications. No estimated frequency of error follows.

For comparison, without any extra count, the late weekly ranking at day 331 remains open with 30 checks under every strategy. Separate band totals alone pin down the mature forecast-minus-event gaps at −6.036 and −6.619 percentage points. They still leave the paired score sign unresolved until more linkage. A mean gap requires counts. The paired score also depends on where positives occur.

## Scope and controls

The [original protocol](../../forecast/protocol.md) generated ten fictional departures each day for 300 days using [seed 12002](../../forecast/generate.py). A binary band determines the repeat-record probability, 10% or 30%, rising by ten points after day 230. The deliberately unavailable reconciliation flag is a timing control. The exercise preserves the actual [frozen synthetic file](../../forecast/AI-02/inputs/events.csv) without another draw.

The [prior audit](../arrival_audit/README.md) varied information at training. Its scores used complete follow-up. [All 1,132 retained rows](results/controls.csv) from six tables matched a separate implementation at saved precision. This includes the original benchmark and bins, the prior audit summary, fits, weights and calibration. Its intentionally invalid rules never enter the new comparison.

The two eligible procedures use a band-specific smoothed frequency and only released training labels. For each refit t the mature window covers days t−134 to t−45. Drop restricts the previous 90 calendar days to t−90 through t−45. Both use 45-day release, with refits every 7 or 28 days starting day 151. Evaluation dates are 151–230 and 231–300. Openings are 31, 38 and 45 days after window end. The allowed checks are 0, 10, 30 and 60. No check alters fitted probabilities. Every calculation uses the original binary outcomes as the eventual reference.

## How to audit the limits

Let p denote mature, q drop and y the unknown event label. The difference in squared errors for one record is

```text
(q − y)² − (p − y)² = q² − p² + 2(p − q)y
```

Keep every constant, add contributions from linked results, and divide by the full window size. The unknown part is a sum of coefficients w = 2(p−q) at unknown positives. Without a count, the smallest sum takes negative coefficients and the largest takes positive ones. With exactly K positives still pending in a group, use the K smallest and K largest coefficients. Any contrary assignment can be improved by exchanging two labels. Each endpoint is attainable under the declared count constraints. Use one shared label for the two forecasts throughout.

**Selecting checks.** Without totals, each extra check removes exactly |w| from the unscaled width. For a known count K among n pending, retain m without review. The possible number still positive ranges from max(0,K−n+m) to min(K,m). For r remaining positives the width is the sum of the r largest retained coefficients minus the sum of the r smallest. It is symmetric in r and m−r, increasing to the midpoint. The worst width therefore uses h = min(floor(m/2), K, n−K) extremes at either end.

For fixed m an optimum exists among contiguous blocks of the sorted coefficients. If an omitted coefficient lies between two retained ones, insert it and remove a retained extreme. For an insertion in the lower half remove the smallest. This cannot increase the sum of the h largest or decrease the sum of the h smallest. For the upper half remove the largest. Removing an extreme shortens the index span, so repetition closes all holes. Scan each retained block and, for separate totals, try every split of the shared allowance. Arbitrary completions can occur independently across the disjoint groups under these assumptions, so their worst widths add. This is a fixed batch solution. It does not optimize sequential choices or the chance of a sign decision.

For a known nontrivial count and at least two remaining rows, guaranteed zero width requires all remaining coefficients to be equal. Retain the largest tied block. With separate totals, do this independently in both bands. In the late weekly main case the guaranteed exact-score costs are **140, 103 and 70** checks with no count, one count and two counts. Fewer can settle the sign on a given replay.

## Read the outputs

- [244 score comparisons](results/comparison.csv) use `epoch, refit_days, days_after_end, information, checks, method` as the first six keys. `lower` and `upper` refer to all scored departures after the selected links. `worst_width` is assessed before viewing them. `linked_only` uses only available outcomes and is intentionally a diagnostic. `final` is a hindsight control. Band gaps are in percentage points and marginal, so separate extrema need not occur together.
- [1,506 linkage groups](results/checks.csv) use those same keys, then day and band. These groups allow a second calculation of the reviewed contributions. The totals are fictional, conditional on the exercise and exact by assumption.
- [28 precision requirements](results/precision.csv) report the smallest batch guaranteeing a zero-width paired difference. Day +45 needs no effort. The day +31 early 28-day refit case also needs no extra links if both band totals are known, because the pending coefficients are constant within bands.

**Limits.** Only one simulated panel exists. Ratios are exact before display rounding. The bounds describe missing labels under explicit constraints. Neither resampling uncertainty, repeated-run precision, drift outside these windows nor errors in a hypothetical count feed are covered. If totals and group membership are uncertain, start with the no-count comparison. Uniform costs, perfect linkage and immediate successful checks are assumed. Independent human review, authorized process evidence and external validation remain open. There is no clinical or deployment recommendation.

## Rebuild offline

Use standard Python 3.9 or newer in this folder with the original private tree. No network or external packages are needed.

```sh
python3 -B study.py
python3 -B packet.py
python3 -B -m unittest discover -v
python3 -B study.py --new replay
python3 -B packet.py --new fresh.zip
```

The last two commands optionally write to unused destinations. The checks verify [the local input lock](inputs.sha256), all prior controls, exact terminal comparisons, enrollment of only eligible training rows, the tiny exhaustive optimization, the masked practice archive and byte reconstruction. The [run record](verification.txt) records the software checks. The [local time marker](time.txt) documents design timing after the earlier results had been seen.
