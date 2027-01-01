# D01 • One list, two definitions of a digital gap

**A list optimized for households missing both a computer and a broadband subscription can perform poorly when either missing resource qualifies.** In the Northwest example the largest loss across these two tasks falls from 36.37 to 11.09 expected qualifying reviews when the arithmetic protects against both definitions. Under the separate estimate stress, the best attainable larger loss rises to 49.08.

Private numerical audit • 1 January 2027 UTC. Saved Census 2020–24 ACS household estimates. No household draws, site choices, outreach, health outcomes or deployment. [Live venue holds](routes.md) · [Source definitions](sources.md) · [Frozen design](design.md) · [Calculation guide](proof.md) · [Practice](learn.md) · [Worked answers](answers.md)

## What is held fixed?

Exactly ten distinct tracts per region. Up to 100 opportunities per tract. Assume equal chance for each estimated household within a tract and no repeats. A tract with only 40 estimated households contributes at most 40, with no transfer of the remaining 60. This repeats the [earlier cap](../access/contact_limits/README.md). It is an equal nominal capacity comparison. Some lists use fewer opportunities.

**X** counts the estimated households missing both resources. **U** counts those missing at least one resource, once each. A qualifying review earns one unit. The compromise protects the maximum loss across every common partial credit from zero to one for exactly one missing resource. No human preference or eligibility rule has been established. A different measure of loss can favor a different answer.

| Frame | Positive tract bases | Household estimate | X missing both | U missing either | Exactly one |
|---|---:|---:|---:|---:|---:|
| Lake, LaPorte and Porter | 201 | 307,402 | 13,269 | 32,473 | 19,204 |
| Marion | 252 | 400,432 | 12,967 | 36,415 | 23,448 |

Five zero bases in the first frame and one in the second were excluded. [Frame totals](results/totals.csv) and [cell audit](results/cells.csv) use the archived [aggregate counts](../access/robust/tract_counts.csv). Missing a computer and lacking a broadband subscription can coincide. The third table distinguishes a household with both resources. This permits computing the union directly without adding marginal gaps twice.

## How much does the definition matter?

Loss compares a fixed list with the best ten chosen with full knowledge of the task and estimates. Smaller is better. All values below are expected opportunities, with no attempt to identify individual households. Each column uses its own optimization, and the table reports the larger loss across tasks for that choice.

| Estimate condition | Region | Optimize X alone | Optimize U alone | Protect both tasks |
|---|---|---:|---:|---:|
| Published values | Northwest | 36.37 | 38.01 | **11.09** |
| Published values | Marion | 50.00 | 37.44 | **14.03** |
| Component stress | Northwest | 64.24 | 101.71 | **49.08** |
| Component stress | Marion | 95.81 | 104.82 | **56.34** |

With Northwest point estimates, the X and U optima share six of ten areas. The compromise gives 238.15 expected X reviews against 247.56 attainable for X and 381.74 U against 392.83 attainable for U. The two losses are 9.41 and 11.09. In Marion the two single-task optima share four of ten areas. The compromise loses 13.88 for X and 14.03 for U.

For the stress comparison, keep each household total fixed and let earlier nested component bands vary by a quarter of their reported margins. Use a consistent table within each tract. The most adverse component values can differ across tasks. In each region the compromise changes two members from the point-only compromise. In the Northwest, retaining the point compromise under stress gives a larger loss of 56.46. Re-optimizing cuts it to 49.08, but the larger loss evaluated at published values grows from 11.09 to 21.54. The corresponding Marion comparison is 66.18 to 56.34 under stress and 14.03 to 20.91 at published values.

**The uncertainty calculation is conditional.** These are stress bounds on estimated scores under a selected model. The endpoints are not simultaneous survey confidence limits. No tract covariance, regional control total, denominator variation, participation model, unequal cost, other eligibility or geographic minimum enters this test.

## Relationship to the earlier precision exercise

The [earlier marginal precision screen](../reading_d01/README.md) retained ten Northwest tracts using two local percentage differences. Under that screen there is no remaining choice if ten distinct tracts are required. Its largest point shortfall here is 45.82 against the unrestricted benchmark. That comparison measures the cost of a **different task**, without challenging the value of a precision screen. The larger-base condition leaves eight, and the strict condition none. We do not backfill a shortfall or treat either screen as evidence of precision on X or U.

[All 30 comparisons](results/scores.csv) are keyed by frame, evaluation mode and choice. The prefix point or fixed in the choice indicates where the choice was optimized. The mode indicates where it is evaluated. Fixed means nested stress with fixed N. The suffix both_tasks is the compromise. The original choice is the preserved marginal ranking. The last column carries aggregate identifiers solely to reproduce numerical checks. Decimal loss fields are displays. Exact fractions determine rankings. [Screen checks](results/eligibility.csv) · [Earlier controls](results/controls.csv) · [Threshold search](results/search.csv)

## Recheck offline

Run from this folder with Python 3 and an unused subfolder name. No downloads. The [independent program](verify.py) uses separate aggregate arithmetic and subset search. The [tests](checks.txt) also check every subset and extreme corner on small slices, the 40-household component bands, ties and byte recovery. The numerical checks share source data and some mathematics. Human verification is outstanding.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c proof.sha256
python3 -B verify.py
python3 -B -m unittest discover -v
python3 -B compare.py fresh
diff -r results fresh
```
