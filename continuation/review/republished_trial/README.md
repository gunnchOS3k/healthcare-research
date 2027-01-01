# G08 • The trial, the notice and the direction of the contrast

Private source audit • 1 January 2027 UTC • Technical review only

**Keep PMID 31593271 as the corrected report of one trial. Exclude the 2018 article from estimates.** The [fourth reference returned](../citation_paths/positions.csv) for the [G08 lead](https://pubmed.ncbi.nlm.nih.gov/42644762/) points to the 2019 report. Its [indexed relationship](../citation_paths/metadata_check.csv) points to 31593257 under a republication label. That target is an Editor’s Note. It is not the original trial. The reference list establishes a link only. The full lead's treatment of this citation remains unverified.

## Reconcile the four records

| Document | Official links | Where to check |
|---|---|---|
| Aboumatar et al., original trial, 2018 | [JAMA](https://jamanetwork.com/journals/jama/fullarticle/2714645) · [PMID 30419103](https://pubmed.ncbi.nlm.nih.gov/30419103/) · 10.1001/jama.2018.17933 | Retraction flag and Article Information. Primary Outcomes above Table 2 used for discrepancy checking only. |
| Aboumatar and Wise, authors’ notice, 8 October 2019 | [JAMA](https://jamanetwork.com/journals/jama/fullarticle/2752474) · [PMID 31593277](https://pubmed.ncbi.nlm.nih.gov/31593277/) · 10.1001/jama.2019.11954 | NLM RetractionOf points to 30419103. The authors describe reversed arm coding during recoding from 1/2 to 0/1, an imputation error involving deaths beyond the analysis horizon and other corrections. |
| Bauchner and Golub, Editor’s Note, same date | [JAMA](https://jamanetwork.com/journals/jama/fullarticle/2752451) · [PMID 31593257](https://pubmed.ncbi.nlm.nih.gov/31593257/) · 10.1001/jama.2019.14503 | The editors explain publication of a new report after reanalysis. NLM lists reciprocal republication links to the new report and to [31593255](https://pubmed.ncbi.nlm.nih.gov/31593255/), separate commentary. Neither editorial is a trial arm or an independent trial. |
| Aboumatar et al., corrected report, same date | [JAMA](https://jamanetwork.com/journals/jama/fullarticle/2752467) · [PMID 31593271](https://pubmed.ncbi.nlm.nih.gov/31593271/) · 10.1001/jama.2019.11982 | Additional Information identifies the earlier DOI. Abstract, Primary Outcomes and Table 2 identify the corrected arm order, event totals and score analysis. |

Direct access to some pages, including the corrected PMC copy, returned a browser challenge or error. The original JAMA text and indexed official JAMA passages and PubMed records supplied these checks. No private data, trial files or supplements were obtained, no article copied and no reuse rights inferred. Reconfirm the editions and unresolved values directly before any scholarly use.

## Recalculate the direction independently

[Selected printed aggregates](reports.csv) · [Arithmetic](arithmetic.csv) · [Pre-run design](design.md)

Use intervention minus usual care throughout. Count the six-month disease-specific acute-care events per participant, including both hospitalizations and emergency department visits. This is a recurrent count, not a proportion or a task outcome.

| Check | Retracted version, historical only | Corrected report |
|---|---:|---:|
| Arm means, intervention then usual care | 0.72 and 1.40 | 1.40 and 0.72 |
| Signed difference from those means | −0.68 | +0.68 |
| Six-month event analysis denominators | 113 and 112 | 112 and 113 |
| Component sum | 195 + 42 = 237 | 196 + 42 = 238 |
| Integer counts consistent with crude means | 81 and 157, sum 238 | 157 and 81, sum 238 |
| Questionnaire change sample sizes | 94 and 94 | 88 and 91 |
| Difference of printed score changes | −6.97 | +5.50 |
| Reported adjusted score difference, 95% interval | −6.69 (−12.97 to −0.40) | +5.18 (−2.15 to 12.51) |

The positive magnitude 0.68 appears in both abstracts. Recording only that number loses the reversal. The corrected adjusted score interval includes zero. Changing the sign of the old adjusted value does not reconstruct the new analysis. The adjustment cannot be reproduced from these aggregates.

**Rounding check.** For each printed mean m and arm denominator n, admit whole event counts from n(m − 0.005) through n(m + 0.005), inclusive. In the corrected report 157/112 and 81/113 round to the respective means. The two counts also sum to the reported total. The original total falls one short under this simple calculation. Treat these as conditional arithmetic witnesses only. Fitted values, participant records, regression adjustment and interval calculations have not been recovered. Neither 240 randomized nor 203 completing the study replaces the outcome-specific denominators.

**Unresolved.** The authors’ notice describes two previously uncounted hospitalizations. The disease-specific hospitalization total changes by one between reports. The notice also prints lower limits 1.10 and 0.46 for corrected arm event means where the corrected report and PubMed abstract give 1.01 and 0.45. Check endpoint scope, exclusions and the versioned analysis before reconciling. Do not infer which event or interval is responsible.

## Test the G08 labels without transferring outcomes

G08 asks who has a timely, unambiguous owner. No trial estimand measures that. Use only the [480 simulated routing rows](../care_coordination/results/transition_map.csv) and [earlier release assumptions](../reading_g08/README.md). A task is a gap if neither response arrives by the deadline or if two arrive on time and releasing one assignment takes too long. A late second response cannot change the earlier decision.

[All 24 mappings](labels.csv) reassign the four worker labels globally across 72 fixed combinations of other controls. Every mapping preserves **869** total gap flags over the repeated settings. This total checks arithmetic only. It is not a number of distinct tasks or people. Among 216 adjacent comparisons, swapping only the labels for three and four workers changes 16 differences, including **11 strict sign reversals** and five new ties. It changes 22 task flags across the 288 groups of ten. The 24 alternatives have no probabilities.

**Try one case.** Fix FIFO, fallback 30, stagger zero and release lag 15. Count gaps with three and four workers. Then swap just the labels. Does the pooled count reveal the error?

**Key.** J7 and J8 produce two gaps with three workers. Four workers add unresolved duplicate responses for J5 and J10, giving four. The four-minus-three contrast changes from +2 to −2 under the swap. The sum stays six. Keep the original setting key and task ID through export. Compare by those keys against independently retained routes before reporting the signed contrast. This is a deliberate error test. No such swap was found in G08. Neither an acceptance nor a simulated release demonstrates a completed transfer, readmission effect or patient outcome.

## Recheck locally

Use standard Python from this directory. [Runner](run.py) · [Independent tests](test_trial.py) · [Checks](checks.txt)

```sh
shasum -a 256 -c inputs.sha256
python3 -B run.py
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

Default replay compares the two derived tables in memory. The optional write mode requires absent outputs. Aggregate analysis and labeling tests run separately. All 288 deadline gap sets and 216 signed contrasts match their earlier records.

Both [G08 routes](../reading_g08/routes.md) remain on hold. The same-day checks of [Taylor & Francis](https://authorservices.taylorandfrancis.com/editorial-policies/using-ai-in-your-research-and-manuscript-preparations/), [authorship](https://authorservices.taylorandfrancis.com/editorial-policies/defining-authorship-research-paper/), [Health Services Research §§3.1–3.2](https://onlinelibrary.wiley.com/page/journal/14756773/homepage/author-guidelines) and [Wiley](https://authors.wiley.com/ethics-guidelines/index.html) leave drafting, critical judgment, oversight, disclosure, approval and accountability with human authors. The Health Systems title instructions remained inaccessible. This AI-assisted technical source and arithmetic audit cannot establish human review, author contributions, a clinical conclusion or permission to submit.
