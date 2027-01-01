# Can 46% be recovered from the Chicago tables?

**G15 • internal denominator audit • 1 January 2027 UTC**

**Leave the rate after a documented opportunity unresolved.** A count reconciliation is possible under several complete-case assumptions. The published totals cannot identify which people were included or whether the published percentage was a raw rate. Keep the 46% as a reported subgroup value only. This does not supply an invitation, delivery or uptake rate for another site.

[Source and access record](sources.md) · [Venue holds](routes.md) · [Local design](design.md) · [Independent exercise](learn.md) · [Key](answers.md)

The [earlier study](../reading_g15/README.md) checked how changing the denominator affects the missing-information percentage. This extension asks whether complete-case selection might explain a further reported result. Its only research source is [Matthews et al., 2024, Tables 1–3 and Results](https://www.mdpi.com/2227-9032/12/15/1505). It leaves the existing calculations and DC comparisons intact.

## 1. The three percentages cannot identify the categories

Treat the prose as three disjoint categories of the 26,870 people without activation. A whole-percentage reading of 43%, 23% and 34% permits [54,271 integer triples](results/partition.csv). The missing count must be 6,046–6,314. Table 1 shows 9,435. Under identical group definitions, even the nearest feasible count differs by **3,121** people.

A different arithmetic check has a unique match among [six permutations](results/permutations.csv). For all 40,852 patients, the table's 17,435 under *Not Activated*, 9,435 under *No Information* and 13,982 under *Enrolled* round to 43%, 23% and 34%. Those are different categories. A numerical match is a reason to check the original analysis, with no basis for silently changing a status label.

## 2. What must change to reach 46%?

If all 13,982 enrolled people stay in the analysis, the denominator must fall between 30,069 and 30,729 to round to 46%. This [requires excluding 10,123–10,783](results/whole.csv) inactive people. Removing all 9,435 without information still leaves **688–1,348 further exclusions** to explain. This argument does not apply to an adjusted prediction, a different cohort or loss of enrolled people.

There are two published sizes for the complete-case model. Results give 34,724. Table 3 gives 34,687, a 37-person difference. Even if no one lacks two fields, the five missing-field totals named in §2.4 allow at most 5,893 distinct exclusions. The two model sizes require 6,128 or 6,165. Thus the five fields alone leave at least **235 or 272 exclusions** unexplained.

[Table 2 margins](results/missing.csv) identify another possibility. The partner field available for 39,133 people implies 1,719 additional *field gaps*, including 300 among those enrolled. This could supply enough distinct exclusions. The overlap with the other five fields is unknown. The field definitions in Tables 2 and 3 also differ for some variables.

## 3. Can complete-case overlap explain the rate?

Assume six fields alone determine completeness, the reported 37% is a rounded enrollment fraction, all complete enrolled people remain, and only complete inactive people from the original 9,435 are removed in the second step. Test the Results size and, separately, apply 37% as a sensitivity to the Table 3 size.

| Starting model | Possible enrolled count | Of the 9,435, missing from the model already | Of the 9,435, excluded at step two | Final denominator | Feasible count pairs |
|---|---:|---:|---:|---:|---:|
| Results 34,724 | 12,716–13,021 | 2,058–3,328 | 6,107–7,377 | 27,347–28,617 | 186,118 |
| Table 3 sensitivity 34,687 | 12,716–13,007 | 2,095–3,334 | 6,101–7,340 | 27,347–28,586 | 177,506 |

These are [marginal ranges](results/models.csv). Each pair is one possible enrolled count and one possible second exclusion count. Do not combine arbitrary endpoints or treat these possibilities as equally likely. [The full table](results/feasible.csv) preserves the joint restrictions for each numerator.

For example, with 34,724 complete cases, 13,000 enrolled gives 37.44%. Removing 6,300 remaining unknowns gives 45.74%. Removing 6,500 gives 46.06%. Both display 46% and imply different overlaps with listwise deletion. These are arithmetic examples only.

**A further check works without either sample size.** If exactly the same complete cases had an activation fraction rounding to 37% and a missing fraction among inactive rounding to 23%, removing that missing group alone could never produce 46%. For activation share `r` and missing share among inactive `m`, the retained rate is `r / (1 − m × (1 − r))`. It increases with either share. Even using both upper rounding boundaries, 0.375 and 0.235, gives only 43.956…%, below 45.5%. The 23% in the article could refer to a different group. This test rules out one interpretation, without identifying the actual analysis.

## Why the limits are attainable under the assumptions

In each activation stratum, the size of the union of missing fields ranges from the largest single missing count to the sum capped at the stratum size. For any proposed union size in that interval, arrange that many abstract positions on a circle. Assign each field's missing count to the next consecutive positions, continuing around the circle. Each field fits once around and their combined lengths cover the circle. This proves feasibility using counts alone.

For a model of size `c` with `a` enrolled, there are `c − a` inactive cases. The number `x` among them from the original unknown group cannot exceed that count or 9,435. At most `26,870 − (c − a)` unknowns can already have left. For every allowed intersection, assign the remainder to the excluded inactive group. No other link between information status and missing fields is imposed. Intersect these bounds with the integer rounding conditions for 37% and 46%. This establishes a conditional range, without assuming missingness is random.

## Decision and next evidence

The minimum useful clarification is an authorized **aggregate flow table** with the original eligibility and extraction dates, mutually exclusive statuses, activation totals before and after listwise deletion, the number excluded for documentation at each step, and the precise definition of the 46% statistic. A model-based figure additionally needs its prediction population and weighting rule. The [publisher review record](https://www.mdpi.com/2227-9032/12/15/1505/review_report) and final Methods describe different study windows. Neither resolves the missing flow. No participant records, institutional conclusions, external contact or cross-population transfer follow from this work.

## Reproduce offline

Run in this folder with the existing private tree and standard Python. The first command verifies input fingerprints, rebuilds all six tables in memory and compares bytes. The second independently checks published component sums, integer possibilities, small-set limits and a temporary rebuild. The third writes a new copy and refuses to overwrite an existing directory.

```sh
python3 -B bounds.py
python3 -B -m unittest discover -v
python3 -B bounds.py --new independent_copy
```

[Local input lock](inputs.sha256) · [Run record](verification.txt). The time marker documents a local design only. Passing software tests cannot resolve an unpublished analysis decision.
