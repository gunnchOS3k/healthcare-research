# E01 · Which case labels fit the transfer totals?

**The Table 2 direction is compatible with a necessary size check. The opposite assignment in the opening of Section 4.1 fails it.** This conclusion assumes the reported Ethernet rate represents a complete 20-second window of the described sensor blocks. No tested convention reproduces every measurement with a fixed whole-byte overhead. Retain the conflict and the original case IDs. Do not infer the actual implementation.

[Primary article](https://www.mdpi.com/1424-8220/22/24/9866) · [Evidence and access](sources.md) · [Editorial holds](routes.md) · [Pre-run design](design.md) · [Practice](learn.md) · [Worked key](answers.md)

## Distinguish the two conflicts

The [earlier E01 study](../reading_e01/README.md) checked the reported P1 reduction relative to P26 and raised the frequency conflict. This extension separates the frequency labels from the arithmetic. The source is the hand-sensor comparator, Pielka et al. (2022), not the narrative lead. No local signal, patient record, transfer log or invented measurement was added.

- **Labels.** Table 2 places all 16 sensors in the nominal 5 Hz group for P1 and 60 Hz group for P26. The opening paragraph in Section 4.1 reverses those assignments. Section 4.3.2 includes P1 in the low-rate cases and describes P26 as the largest transfer.
- **Percentages.** Table 5 reports case means and differences at two decimal places. Using printed means alone does not reproduce every difference. Allowing one common unrounded reference per path reconciles all 50 percentages without a tie.

## Size check · Ignore all overhead first

The [26 configurations](study.csv) use a 119 Hz clock with divisors 24, 8, 4 and 2. The 5, 15, 30 and 60 Hz labels are approximate. Appendix A gives **53 bytes per included sensor**. At the highest frequency the 20 seconds contain 1,190 transmissions per sensor. With 16 sensors that requires at least **1,009,120 bytes** before overhead.

P1’s Ethernet mean of 4.50 kB/s allows at most 4.505 × 20 × 1,024 = **92,262.4 bytes** at the more generous of two unit conventions. If P1 were the all-fast case, at least 90.86% of that minimum body would be outside this allowance. This is a necessary accounting gap under the assumptions, not a measured loss rate. The all-slow interpretation allows 99 or 100 transmissions per sensor, giving a minimum body of 83,952 bytes.

|Meaning of the frequency assignments|Cases where minimum body exceeds the upper display allowance, of 26|
|---|---:|
|Table 2, coincident opportunities counted once|0 at either unit|
|Paragraph endpoints, counted once|1 at either unit, P1|
|Table 2, coincident frequencies charged separately|18 at 1,000 bytes per unit, 17 at 1,024|
|Paragraph endpoints, charged separately|18 at 1,000 bytes per unit, 17 at 1,024|

[Summary](results/size_check.csv) · [208 case checks](results/cases.csv). Under the nested convention each sensor contributes once at its assigned fastest cadence, including its slower opportunities. Under the additive alternative each applicable cadence contributes a separate block and rate-specific frame at a coincidence. In each case 24 aligned starting phases are allowed. These are accounting hypotheses. Wi-Fi is excluded from the complete-window size check because Section 4.3.2 notes capture gaps and different counted components.

**Why the result stops there.** Under the table and nested convention, 17 of 26 cases admit some nonnegative integer overhead per frame at 1,000 bytes per unit, and 11 at 1,024. No single overhead fits even P2 through P25 together. For example, 1,190 full frames at 900 bytes yield 1,071,000 bytes, and at 901 yield 1,072,190. Neither falls within P26’s allowed 1,071,900–1,072,100 at the decimal convention. The check assumes equal whole-frame length each time in this full configuration. Exact capture timing, per-second averaging, frame accounting and underlying observations remain unverified.

## A scale check without choosing byte units

P24 and P25 assign all sensors to the intermediate groups. Their Ethernet means sum to 40.18 kB/s. Under nested nominal rates the calibration exposure is 15 + 30 = 45 frames per second summed across those two conditions. The ratios for the low and high endpoints are 5/45 and 60/45. Using 119 divided by the stated divisors gives the same ratios. This is a long-run proportional calculation, separate from finite-window phase enumeration.

|Endpoint|Reported kB/s|Prediction with Table 2, nested|Prediction with paragraph labels, nested|
|---|---:|---:|---:|
|P1|4.50|4.464444|53.573333|
|P26|53.60|53.573333|4.464444|

The table direction gives absolute relative errors of 0.790% and 0.050%. Even these predictions miss exact overlap under rounding alone. [All eight predictions](results/endpoints.csv) include the additive alternative and the display limits. The endpoint rows are distinct from the two calibration rows, but the endpoint observations were already known.

## One reference for 25 reductions

Let x be a displayed mean, p a positive magnitude of reduction in percent and h = 0.005 in the respective display units. A candidate common reference b must lie between 100(x−h)/(100−p+h) and 100(x+h)/(100−p−h). Intersect all 25 intervals with the display band for P26, separately by path.

|Path|Reductions reproduced directly from printed means|Common compatible reference interval in kB/s|Upper constraint|
|---|---:|---:|---|
|Ethernet|12/25|53.5950000000–53.5982384146|P25|
|Wi-Fi|11/25|44.8350000000–44.8407948288|P3|

The lower endpoint on each path comes from P26. Interior examples satisfy every row with one common denominator on that path. [Exact references](results/common.csv) and [per-case examples](results/ratios.csv) are numerical witnesses only. The earlier two [endpoint checks](../reading_e01/results/published.csv) reproduce exactly. These results settle rounding compatibility without choosing unreported digits or assigning a frequency to an actual run.

## Rebuild and limits

Use standard Python 3.10 or newer here. Choose an unused replay name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B run.py fresh
diff -r results fresh
shasum -a 256 -c proof.sha256
```

[Runner](run.py) · [Independent tests](test_primary_counts.py) · [Dated evidence](checks.txt). The tests use an explicit repeating clock, integer byte inequalities, decimal rounding of every constructed example, outside-interval failures, disjoint calibration rows and byte reproduction. No evidence here establishes the authors’ code, signal fidelity, effective withdrawal, confidentiality, real costs or the behavior of a local project. A human reviewer still needs a versioned case map, actual frame and capture totals, averaging convention and any published correction. No inquiry or publication action taken.
