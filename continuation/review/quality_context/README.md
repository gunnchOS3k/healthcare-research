# HQ-01 · What the Indiana scorecard can support

**[Open the aggregate scorecard](results/scorecard.html)** · [Independent exercise](learn.md) · [Worked key](answers.md) · [Source and access record](sources.md)

Use this release to audit which facilities have a displayed score and how the choice of records affects a summary. **Withhold a performance ranking.** The CMS comparison field and both interval endpoints are unavailable for every one of the 114 Indiana heart failure rows. An unavailable comparison provides no evidence of equivalence to the national result.

[CMS’s reporting notice](https://data.cms.gov/provider-data/topics/hospitals/measures-and-current-data-collection-periods) identifies inaccurate national comparisons and intervals for readmission and EDAC measures and describes withholding them until the July 2027 release. This notice concerns those comparison fields. It does not establish an error in every displayed score. Check the actual release and any revised methodology before reconsidering comparisons. Do not treat July as confirmation that the values have returned.

## What the source says

The 1 January 2027 [live metadata and distribution check](source_check.txt) confirmed the 12 November 2026 [CMS release](https://data.cms.gov/provider-data/dataset/632h-zaca) against the earlier national digest and reproduced all 228 retained rows byte for byte. The original ten-field extract lacked the comparison column. [The companion file](agency.csv) supplies that public field directly, joined only by original text facility ID and measure. The [October dictionary, page 5](https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/hospital/HOSPITAL_Data_Dictionary.pdf#page=5) explicitly permits reuse of the public reporting data. CMS is the source. These local analyses carry no agency endorsement.

[READM_30_HF](https://qualitynet.cms.gov/inpatient/measures/readmission) is a risk-standardized 30-day readmission measure. Its target period here is July 2023 through June 2025. The 114 Hybrid_HWR rows start a year later and describe a different measure. Keep those out of both the numerator and coverage base. A published percentage cannot recover events by multiplying by the reported denominator. The summary weights each included facility equally.

|Target publication state|Facilities|Scores present|Visible denominator range|National comparisons present|
|---|---:|---:|---:|---:|
|No footnote|84|84|26–1,935|0|
|1 · Too few cases to report|17|0|Unavailable|0|
|5 · Result unavailable|7|0|Unavailable|0|
|29 · Partial period under an exception|6|6|72–491|0|

[Availability audit](results/availability.csv) · [Official footnotes](https://data.cms.gov/provider-data/topics/hospitals/about-data). Neither a missing result nor an invisible denominator means zero. The six partial records have the same displayed dates as the unflagged records. The footnote changes the interpretation. The comparison notice and individual footnotes answer separate questions.

## What two import choices change

The first version of this new reader stopped on an incorrect digits-only key rule. The [documented correction](key_check.md) uses all six text characters. Two real public keys contain a letter. Silently discarding them loses two eligible facilities in the strict screen even though its median remains 21.00%. The surviving 82 represent 71.93% of the intended 114 facilities. Recomputing coverage as 82/112 would report 73.21% and hide part of the loss.

|Local screen|Retained with text IDs|Displayed median|Retained after mistaken digit filter|Median after loss|
|---|---:|---:|---:|---:|
|Strict|84|21.00%|82|21.00%|
|Include code 29|90|20.95%|88|21.00%|
|Strict with minimum denominator 300|37|21.00%|36|21.05%|

[All import checks](results/key_loss.csv). The floor of 300 is exploratory. No institution type is inferred from the key. The prior studies retained both keys.

## What display precision alone could change

This is an invented numerical stress. Scores lie on a grid of 0.1 percentage point. Twelve visible values appear as integers. For the exercise alone, let each facility vary by up to 0.04 point around its display, including integers. Give every facility the same value wherever it appears. Also check the closed ±0.05 envelope as a limiting case where the actual tie convention could exclude endpoints. Neither assumption models sampling uncertainty or supplies a CMS interval.

|Change from the strict set|Displayed median shift, points|Shared-value limits at ±0.04|Separate limits if common rows could change twice|
|---|---:|---:|---:|
|Add the six partial rows|−0.05|−0.13 to −0.01|−0.13 to +0.03|
|Raise the floor to 50|0.00|−0.08 to 0.00|−0.08 to +0.08|
|Raise the floor to 300|0.00|−0.08 to +0.08|−0.08 to +0.08|
|Raise the floor to 400|+0.50|+0.42 to +0.58|+0.42 to +0.58|

The independent subtraction can imply a reversal that shared observations preclude. With code 29 included, the change can reach zero under the closed ±0.05 model but cannot become positive. This is an arithmetic property of the selected medians. It says nothing about performance changes through time. [All 32 paired contrasts](results/paired.csv) · [Extremal assignments by tied score](results/blocks.csv).

**Desk exercise.** Suppose 40 source checks are available. The local question is how many displayed figures exceed 21.00%, the strict median. Exactly 40 are above, four equal, and 40 are below. A check of the literal display fits. If instead the desk intends to cover every value that could exceed the same reference under the interior shifts, it needs up to 44 slots. This hypothetical workload does not identify poor performance. [Sixteen workload checks](results/workload.csv).

## Why the bounds are sharp

Distinct tenths stay ordered under these perturbations, allowing equality only at the larger radius. Only the blocks containing a central order position in either cohort affect the median contrast. In each block count facilities unique to the reference, shared, and unique to the alternative. Assign every row a low or high shift, enumerating the number assigned high in each group. Each shared row moves once. For an odd sample count the middle position twice, then divide by two as for an even sample.

Endpoints suffice even for intermediate values. Write each shift as a fraction of the way from its low to high endpoint. Sweep a common threshold from zero to one and give a row its high endpoint whenever its fraction exceeds the threshold. This preserves the order inside each tied block. Each central position therefore averages back to its original value over the sweep. A difference of medians is bounded by the minimum and maximum endpoint differences. Different score blocks use disjoint rows, so their extrema combine. The blocks table gives the three group sizes and numbers placed high in the same order. The tests check each resulting assignment independently.

## Verify and restart

[Design](design.md) · [Input freeze](frozen.txt) · [Follow-up freeze](supplement.txt) · [Historical checks](results/controls.csv) · [Dated verification](checks.txt). The 4,632 matched controls include the lab copy, repeated filters and both exclusion logs. They are bookkeeping rows, not independent observations.

From this folder, use standard Python 3.10 or newer and an unused directory. The normal replay is offline.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B run.py fresh
diff -r results fresh
shasum -a 256 -c proof.sha256
```

The [independent tests](test_context.py) enumerate individual endpoint assignments for each contrast, check interior values on a small grid, validate keys and markers, reject changed bytes and regenerate all files. The optional [layout check](card.cjs) uses local Chrome and Playwright. The separate command `python3 -B retrieve.py --compare` reads the public CMS catalog and pinned file over the network. A changed digest requires review. No new release is substituted.

The [earlier omission study](../quality_denominators/README.md) asks a different question. Its deletion ranges remain intact. Human review of release revisions, comparability, omissions and any proposed use remains outstanding. This private standalone exercise provides no clinical guidance, incentive rule or regulatory assessment.
