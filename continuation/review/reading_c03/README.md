# C03 · When two transfers agree, what is still missing?

Private technical decision record · 1 January 2027 UTC · v1. For the exercise start with [the case](learn.md) before inspecting any results. [Assessor key](answers.md) · [Pre-run design](design.md) · [Published evidence, route checks and human decisions](sources.md).

**Decision within this fictional model.** Pool aligned sample indices before interpreting a count. When a trusted cue schedule and verified bounds are available, request just enough of the intact archive to resolve all uncertain slots. Hold when the budget is insufficient or the clock contradicts the readings. A count alone cannot identify the missing position.

## What changes under the same loss per transfer?

The [original WR-03 exercise](../../movement/WR-03/challenge.md) tested whether pace confused a missing repetition with a slower complete sequence. [Historical results](../../movement/results/WR-03.csv) gave 100% count-based classification at every speed with intact readings. The pace score flagged all 30 complete slow sequences. In the [later repeatability exercise](../movement_tasks/results/WR-03.csv) at usual speed, gain 100 and two readings lost per ten, splitting produced 57 equal wrong pairs in 60. Joining over those short gaps recovered both counts in all 60. That comparison supplied neither an archive budget nor a check of omission location with long correlated losses.

Here each transfer loses 40 consecutive readings, two seconds at 20 Hz. Moving the second gap changes how much evidence is absent from both. All integer centers from 40 through N − 40 are used on the same scripts at each separation. Every case is a dependent replay of one of 60 scripts per speed, half containing an omission. The [agreement table](results/agreement.csv) compares counting first with reconstructing the pooled sequence first.

* At usual speed with gaps separated by 40, the individual counts agree **5,868 times out of 7,260 and every agreement is wrong**. Among 3,630 complete cases both views report nine on 2,111 occasions. With complementary gaps the original readings are jointly available. Pooled counts and occupied positions are exact in all 7,260. Agreement includes counts outside nine or ten that the earlier rule would leave unresolved.
* The individual views never both report ten on a nine-event script. No case has two correct counts concealing erroneous run-start locations in this particular long-gap sweep. The new location error below arises from assigning observations to the wrong clock.
* At usual speed with separation 20, pooling recovers the correct count in 4,605 cases. The guarded rule can certify only 4,374 vectors with no read. It declines to infer absence from an unseen core. One additional archive sample per held case resolves the other 2,886.

### When the two gaps coincide

[Detailed decisions](results/coverage.csv) and [request lengths](results/needs.csv) count exact vectors released under each read cap. Cases left over in this trusted-clock comparison are held. No released vector is wrong. The last column is the largest required read, measured in contiguous sample positions.

| Speed | Cases per cap | Exact at 0 | Exact at 1 | Exact at 10 | Exact at 20 | Maximum needed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Usual | 7,260 | 0 | 4,303 | 4,303 | 7,260 | 12 |
| Slow | 13,260 | 3,673 | 13,260 | 13,260 | 13,260 | 1 |
| Fast | 2,460 | 0 | 0 | 504 | 2,460 | 20 |
| Varying | 7,260 | 0 | 4,398 | 4,398 | 7,260 | 12 |

In the fast case the 40-sample gap spans more than three slot widths. In the slow case it spans just over one. The chosen request minimizes a single interval touching every still-unknown slot's guaranteed high region under the stated binary rule. It can leave part of the archive unread. These are workload counts with no packet overhead, failure probability, waiting time or energy measurement.

### A second failure survives complete recovery

The 200-sample varying schedule alternates 12 and 28 samples. Replacing those with ten equal slots of 20 preserves duration. With complementary transfers and no missing samples in the union, this naive segmentation gives an incorrect count on **13 of 60 distinct scripts**. The 1,573 wrong count rows are those same 13 repeated across 121 equivalent centers. The consistency guard rejects all 60 scripts under this assumed uniform clock. This prevents misrelease here at the price of zero coverage.

With coincident losses and a cap of 20, the unguarded wrong clock makes 1,528 count errors and six additional errors where the count is right but the omission is misplaced, across 7,260 cases. See T206 in the [failure examples](results/witnesses.csv). The trusted schedule releases all vectors at that budget. An extra post-design negative control in the tests scales one intact trace by 0.3. All crossings disappear and even the guard accepts an all-quiet vector. External evidence of calibration and cue alignment remains essential.

## Reproducibility and interpretation

Run here with Python 3.10 or later and the standard library. The [frozen checksums](inputs.sha256) include the source, earlier logs, practice file, mapping and design. The [freeze time](frozen.txt) is a local record before the new sweep, without external registration.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit_c03.py
python3 -B -m unittest discover -v
shasum -a 256 -c checks.sha256
```

[Implementation](audit_c03.py) · [Independent tests](test_c03.py) · [Saved test run](tests.txt). The [control replay](results/controls.csv) matches 720 original score rows, 12 summaries, 4,320 later pairs and 72 later summaries. These 5,124 records are historical checks. The [new reference](results/reference.csv) derives the zero-based omitted slot from the [generator draw order](../../movement/generate.py) and checks the original amplitudes and totals. Blank means complete. The independent tests use central-sample energy, a separate set-based decoder and enumeration of candidate intervals, verify all request-length and outcome cells, check the published aggregate arithmetic and rebuild all six CSVs byte for byte. Both technical checks share the same synthetic model. They provide no external validation.

For lookup use **pace, separation** in agreement and append **policy, budget** in coverage. For example, compare usual, separation 0, trusted at budgets 1 and 20. In coverage, exact9 and exact10 count correct occupancy vectors by original event total. Add those to count_error and displaced for releases. Initial and post-read vetoes plus over_budget are holds. Reads and samples_read measure operations and volume respectively. A maximum of −1 means all cases were vetoed before a request could be designed. In needs, a zero width with initial_veto never authorizes release. The witness vectors read left to right from slot 0, and read_stop is excluded.

**Limits and disposition.** This is an archival reconstruction exercise on fictional pulses. Real timing drift, off-cue movements, repeated actions within one slot, gain changes, inaccurate clocks, incomplete archives and independent reference error are outside its guarantees. Burst locations are enumerated, with more centers for longer scripts. Their frequencies have no population interpretation. No sensing or clinical impact has been demonstrated. Existing publications already describe automated counting and missing-packet retrieval. The bounded question is the trade between abstention, read size and exact position recovery given this model. Separate device evidence, independently adjudicated timing and omissions, a locked evaluation with withheld sequences and human decisions on permissions, distinctness and venue requirements remain outstanding. No manuscript, authorship attestation, approval or public release.
