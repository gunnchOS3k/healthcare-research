# CP-01 • A small weight change can alter the top ten

Private sensitivity test • 1 January 2027 UTC • AI-assisted, pending human review

**The first membership change requires a transfer just above 1.459553 percentage points.** Move that much weight from the no-vehicle rate to the no-broadband-subscription rate while leaving the device weight fixed. At the exact threshold, Lake tract 109 keeps the tenth position on the ID tie-break. A 1.5-point transfer brings Lake 118 in instead. No smaller shift in any direction changes the ten under the point estimates.

The complete region of weights preserving that membership occupies **3.617625%** of the triangle of nonnegative three-part weights summing to one. This measures the geometry of a hypothetical scoring rule. It says nothing about the frequency, legitimacy or popularity of those preferences. No residents were consulted. The exercise recommends no particular weighting or outreach.

## Why check this?

The [existing comparison](../../community/results/CP-01.csv) tested a few weighting rules and a count-based alternative. Giving three criteria equal weights assigns two thirds of the composite to two digital measures. The alternative two-domain rule gives those measures one quarter each and the vehicle measure one half. It retains eight of ten and selects ten Lake tracts. Neither rule identifies distinct households with any barrier. The underlying indicators can overlap.

| Point estimates, ten places | Retained from equal rates | Lake / LaPorte / Porter | Households in selected tracts | Replacements to include every county | Loss in summed score, percentage points |
| --- | ---: | --- | ---: | ---: | ---: |
| Equal criteria | 10 | 9 / 1 / 0 | 4,474 | 1 | 13.783 |
| Regional affected totals | 9 | 9 / 1 / 0 | 4,838 | 1 | 13.551 |
| Two domains | 8 | 10 / 0 / 0 | 5,499 | 2 | 14.450 |
| Omit device | 8 | 10 / 0 / 0 | 5,079 | 2 | 17.729 |
| Omit broadband | 8 | 9 / 1 / 0 | 4,946 | 1 | 11.968 |
| Omit vehicle | 8 | 9 / 1 / 0 | 5,788 | 1 | 11.264 |

None of these six settings includes Porter without a separate representation requirement. Under equal weights, giving each county at least one place would replace Lake 109 with Porter 504.07. The resulting loss in **average** score is 1.3783 percentage points across the ten places. Maximizing a score and ensuring representation are separate decisions. To maximize the sum subject to that constraint, keep the highest-ranked tract per county, then fill the remaining slots in score order. Replacing any required county representative with a higher-scoring tract from the same county can only improve or preserve the sum.

## Inputs and limits

The [retained Census inputs and methods](../../community/README.md) cover 206 tracts. B28001 line 11 supplies the no-device count, B28002 line 1 minus line 4 the no-broadband count and B08201 line 2 the no-vehicle count. Household totals and associated margins agree. Five zero-household rows are excluded. The remaining 201 tracts contain 307,402 estimated households. The historical check matches 1,809 method-by-tract scores and all nine earlier top tens including the lab copy.

The same calculation in the historical lower and upper margin stresses gives ten-place thresholds of 2.589261 and 0.442240 percentage points relative to each stress's own equal-rate list. These deterministic input changes are separate from weight sensitivity. The thresholds are conditional on fixed data, slot count and tie rule. Neither stress supplies a joint confidence region. Published tract counts cannot establish participation, preferences, travel, access or individual disadvantage. Confirm the purpose, weighting rationale, geographic scope and meaning of county representation with authorized human reviewers before considering any real application.

## How to check the result

For each selected tract and outsider, compare their three rate differences. Equal membership requires that every selected score stays ahead of every outsider, with earlier full GEO_ID winning ties. Each pair gives one linear inequality. Intersect these half-planes with the weight triangle. A boundary changes area by zero. [Exact vertices](results/vertices.csv) and the shoelace formula give the surviving area.

For a pair, the fastest decrease per unit of transferred weight comes from moving mass from the largest rate difference to the smallest. Exhaust that donor before using the next one. A choice with a smaller rate contrast cannot erase a larger gap for the same moved mass. Scan every cross-boundary pair and take the smallest attainable reversal or infimum. The [boundary table](results/boundaries.csv) gives exact fractions. An attained flag of zero means a move beyond equality is necessary. The probe is one explicit changing weight vector. The [comparison table](results/comparison.csv) contains 54 rows by 19 columns. Its retention baseline is the equal-rate list at the same view and size. A county-rule loss is the difference in summed percentage scores. No score is a number of people.

Run these offline checks here using Python 3.10+ with standard library only.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B control.py
python3 -B weights.py
python3 -B independent.py
python3 -B -m unittest discover -v
```

The [design](design.md) and [input digests](inputs.sha256) preceded the new run. The [separate implementation](independent.py) intersects pairs of 260 boundary lines directly, reconstructs six vertices and computes the nearest boundary from edge breakpoints. [Tests](test_weights.py) include exhaustive small county selections, tie cases and byte reproduction in a temporary directory. A hand expectation in a synthetic test was corrected from 7/12 to 5/12 after checking a transfer of 1/3 plus 1/12. Analysis outputs were unchanged. [Verification log](verification.txt) records the checks. This is a computational cross-check by the same assistant. Independent human validation remains open.

Use the [worked lesson](lesson.md) before opening the [answer key](key.md).
