# Source and limits • checked 1 January 2027 UTC

**Primary publication.** © Kate Mobley, Kevin B Gittner, Karen Nielsen, Lauren M Matheny, Gita Taasoobshirazi, Charles Natuhamya and Monica H Swahn. [Determining a Likely Mechanism of Missingness in Repeated Measures Sleep Data From Wearable Fitness Trackers: Longitudinal Analysis](https://mhealth.jmir.org/2026/1/e81123). Originally published in [JMIR mHealth and uHealth](https://mhealth.jmir.org/) 2026, volume 14, e81123, 31 March 2026. [DOI 10.2196/81123](https://doi.org/10.2196/81123) · [PMID 41915671](https://pubmed.ncbi.nlm.nih.gov/41915671/) · [PMCID PMC13037767](https://pmc.ncbi.nlm.nih.gov/articles/PMC13037767/). [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Numerical facts were extracted, relabeled and recombined for the local audit. All conditional calculations, exercises and hypothetical comparisons are ours. No endorsement implied. Preserve this attribution when using the [count inputs](counts.csv) or [site inputs](sites.csv).

## Reading log

Compared the journal HTML and the [journal PDF](https://mhealth.jmir.org/2026/1/e81123/PDF) at the locations below. PDF positions count from the first page. These are two renderings of a single publication. The counts of interest agree across renderings. The discrepancy persists within each.

| Source location | Use and limit |
|---|---|
| Data Collection and Processing, [PDF p. 4](https://mhealth.jmir.org/2026/1/e81123/PDF#page=4) | Of 300 devices issued, 299 returned. Missingness concerns absence of nightly sleep data. Zero in a recorded sleep stage has a different meaning. |
| Statistical Analysis and forest subsection, [pp. 5–6](https://mhealth.jmir.org/2026/1/e81123/PDF#page=5) | The published method describes participant-level resampling for the forest and a logit-link GEE for repeated nights. This does not identify the exact arrays used in every table. |
| Participant Characteristics and baseline sleep results, [p. 6](https://mhealth.jmir.org/2026/1/e81123/PDF#page=6) | Employment count 97 of 300. Reported 455 missing nights of 1,495. Employment count and analyzed denominator have different scopes. |
| Table 1 and Missingness Patterns, [p. 7](https://mhealth.jmir.org/2026/1/e81123/PDF#page=7) | Extracted missing numerators, overall totals and night counts by row. The site denominators in the lower panel repeat each row’s total missing count. For example, 34 + 65 + 56 = 155 and each site fraction has denominator 155. These describe the composition of the missing count. Site-specific missing rates by child category cannot be extracted from those fractions. Keep the unavailable cell unresolved outside an exhaustive accounting scenario. |
| Forest results, Tables 3–4 and GEE results, [p. 8](https://mhealth.jmir.org/2026/1/e81123/PDF#page=8) | Table 3 rows give predicted classes and columns observed absence. The adjacent text gives three two-decimal metrics for each model. Table 4 supplies the three displayed coefficients. No score vector, cutoff or link to a particular forecast run was inferred. |
| Tables 5–6 and model comparison, [p. 9](https://mhealth.jmir.org/2026/1/e81123/PDF#page=9) | Table 5 again uses predictions by observed status. Table 6 instead uses logistic rows and forest columns. Its agreement count includes both joint positives and joint negatives. Treating its columns as actual missingness would change the question. |
| Data Availability, [p. 11](https://mhealth.jmir.org/2026/1/e81123/PDF#page=11) | Individual data follow a separate request route. No participants, scores, records or requests were involved here. |

## What could resolve the discrepancy?

The [CRAN manual for randomForest](https://cran.r-project.org/web/packages/randomForest/randomForest.pdf#page=15), version 4.7-1.2, pages 15–16, predict.randomForest arguments and notes, distinguishes cached out-of-bag predictions from predictions supplied a dataset. It also documents class cutoffs and random handling of ties. The study reports version 4.7.1.1. The [package archive](https://cran.r-project.org/src/contrib/Archive/randomForest/) lists 4.7-1.1. This check used the later manual for **possible questions**, without inspecting the historical executable or attributing specific behavior to the study.

A human review could compare the following documentation without exposing night-level information.

1. Confirm each table’s inclusion rules, weighting, observation keys and outcome labels. Identical sample size alone cannot establish the same rows.
2. Check whether forest results came from the same fitted model, run, vote cutoff, tie policy and assessment sample. Check out-of-bag versus re-prediction and bootstrap pooling versus a single classified set. A changed model, threshold or reporting pipeline might change totals. No such mechanism is established here.
3. Confirm that both logistic columns of evidence refer to the same GEE version and include identical classifications. Request no records here. An authorized reviewer could use aggregate cross-checks on the data custodian's side. A joint table by truth, GEE class and forest class for each evaluation would settle the two accuracy questions. It would still take an aligned summary comparing both forest outputs to identify the actual change count.
4. Confirm the site totals, endpoints, any table transcription or layout issue and release version against the publisher’s source records. Do not silently replace a number.

## Versions, supplements and notices

The journal records receipt on 22 July 2025, final revision on 25 January 2026 and acceptance on 9 February 2026. The [earlier preprint listing](https://preprints.jmir.org/preprint/81123) points to the journal publication and has separate rights. It was used only for provenance. No draft files were accessed or redistributed. HTML and PDF searches for appendices, supporting tables and supplemental material revealed no linked prediction pairs or analysis code. Mentions of supplemental data in discussion are not a scored export. Journal XML did not yield an inspectable source in this check.

Targeted web searches combined the DOI, PMID or title with correction, corrigendum, erratum, retraction, expression of concern, appendix and supplement terms across JMIR, PubMed, PMC and Crossref. No matching notice or independent corrected table surfaced. The [historical PMID check](../checks/48.json) has no linked notice for this PMID. Direct PubMed and PMC pages presented browser checks. Crossref API and Europe PMC did not return usable records through the browser tool. The journal HTML and PDF supplied the actual counts. A negative targeted search cannot certify notice status. Recheck the publication and correction history before any external use.
