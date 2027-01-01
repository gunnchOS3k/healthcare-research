# A01 · Do balanced totals prove that the right visits were joined?

**No.** A deliberate ordering error changed which observation duration belonged to 776 of 3,801 fictional rows. The daily headcounts, service duration lists, scheduled pay and total kit costs stayed unchanged. The two resource options kept the same average ranking across all 164 comparisons on the original test grid. A closer look around the tie found three reversals, each involving less than 0.18 minute per visit on either calculation.

[Study question](../dossiers/A01.md) · [Primary evidence and exact locations](sources.md) · [Human and policy limits](routes.md) · [Frozen design](design.md) · [Later sensitivity](refinement.md)

## Why test the join?

The [Tan conference article](https://journals.sagepub.com/doi/10.3233/SHTI260965) goes beyond the earlier abstract screen. Table 2 compares distribution fit for a total time and one component. With 43 spaces and the initial duration fitted from total time, the reported distance for the total is 0.062 and the distance for the wait alone is 0.88. Smaller means closer. Reducing capacity to 34 spaces raises the former distance by 0.198 while reducing the latter by 0.39. The total mean rises by 16 minutes under either input fit. Agreement on one contrast can coexist with different absolute levels and poorly matched components.

The [other primary readings](sources.md) document an immediate-release assumption and difficulties reconciling reported linkage counts. The [17 calculations](results/external.csv) audit aggregates. No defect in any external record linkage or the original EX-01 code is alleged.

## Reconstruct the failure

1. Sort the [frozen visits](../../../projects/EX-01/arrivals.csv) by arrival within demand and day. Process intake at two desks. Order transfers by their finish times. With a correct join, carry each observation duration by demand, day and visit. In the faulty version give the first transfer the first arrival's duration and continue in row order. [All identity checks](results/links.csv) use the same request slots. Verify source identity before comparing totals.
2. Follow usual day 1 with a 15-minute reset in the [transfer trace](results/trace.csv). Visit 5 arrives before visit 6. Visit 6 finishes intake at 89.436570, ahead of visit 5 at 90.573307. Under the additional bay plan the keyed departure for visit 6 is 149.124215. The wrong duration moves it to 155.965300. Both visits still count, yet a room release and the sequence of reset work change.
3. Compare seven bays and one reset worker with six bays and two workers. Both have two desks. Scheduled pay is $3,600 and $3,400 respectively under a common $3,600 ceiling. The $8 kit charge per visit stays outside the payroll cap. These prices are unequal and neither includes overtime. The pairing error adds no resources. The split model permits immediate parallel resets. Only the linked model respects worker availability.

## What changed

All differences below are extra bay minus extra worker. Positive wait favors the worker. Each scenario uses the same 40 historical days with equal weight per day. Across the usual set 310 of 1,682 durations were assigned to the wrong visit. The surge set had 466 of 2,119. These sets share arrivals. The counts describe the injected error and give no real-world incidence.

| Linked reset | Usual keyed | Usual row order | Surge keyed | Surge row order |
|---|---:|---:|---:|---:|
| 10 minutes | −7.79 | −8.16 | −12.94 | −13.16 |
| 15 minutes | 20.20 | 20.09 | 35.59 | 35.54 |
| 20 minutes | 69.24 | 69.34 | 106.51 | 106.77 |

[Daily discrepancies](results/days.csv) can exceed the average distortion. On surge day 35 at 15 minutes, the gap rises from 15.875248 to 22.525381. On usual day 39 at 10 minutes it changes sign, from +0.050446 to −0.551985. A [separate one-pair test](results/single.csv) swapped only adjacent arrivals whose intake finish order reversed. None of 388 such swaps reversed that day's linked ranking at 15 minutes. The largest absolute change was 4.790758 on surge day 35, for visits 7 and 8. This is a diagnostic with full hindsight.

[All quarter-minute comparisons](results/decisions.csv) cover both models, two demands and 41 reset lengths. The linked model first favors the worker at 12.25 minutes in both pairings and demand groups. The split model always favors a bay. The grid alone cannot establish a continuous switching time.

**Post hoc refinement.** After identifying that bracket we froze a [one-second replay](results/boundary.csv) of its 16 points for each demand. The incorrect join favors the bay instead of the worker at 730 seconds under usual demand and 721 and 722 under surge. At 730 seconds the keyed gap is +0.049907 minute, against −0.087757 with row ordering. A raw sign rule could spend an extra $200 for that shift. These differences are tiny. Withhold the ranking near a tie until decision-makers justify a meaningful margin, time precision and resource prices. No timing recommendation follows from this selected bracket.

## Scope and verification

EX-01 is the sole operating input. [A02](../reading_a02/README.md) examines the quality of an opening prediction. [G02's linked ward audit](../shared_ward/README.md) concerns release and posting clocks. G03 concerns role coverage. [The center's payment analysis](../../center/payment_close/README.md) distinguishes earned activity from settled cash. These clocks and IDs are separate. We did not add their payroll or claim a shared facility. A01 still needs a genuine shared-resource decision, an authorized independent crosswalk, separate demand days, priced overtime, documented ownership of each charge and human overlap review. The present technical result supports a visit-level validation requirement. It establishes neither originality nor a deployed twin.

The [control counts](results/controls.csv) cover 260 visit rows, 1,920 daily results, 48 summaries and [six decisions](results/original.csv). The original four-plan comparison is unchanged. The error experiment focuses on two alternatives only. Gap columns for remaining visits count departures later than minute 600. Overrun is elapsed minutes through last reset. Neither counts paid hours. Values round after computing differences. The first clock uses exact decimal input ticks. A [separate chronological replay](test_linkage.py) processes queues, departures and worker release using floating minutes. Both are AI-assisted and await independent human verification.

Run here with standard Python 3.9 or later. [Saved checks](checks.txt) include rebuilding all nine outputs in a fresh directory.

```sh
shasum -a 256 -c inputs.sha256
python3 -B replay.py
shasum -a 256 -c refinement.sha256
python3 -B boundary.py
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```
