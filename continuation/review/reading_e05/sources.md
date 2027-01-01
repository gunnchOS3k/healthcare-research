# What each primary report can establish

Private source check on 1 January 2027 UTC. [Routes were checked first](routes.md). This is a targeted retrieval and arithmetic audit. A human still needs to read and evaluate each work independently, including related literature.

## Original lead · Event frequency

**Fang Q, Liang J, Xiang P, Zhao M, He Y, Zhang Z, Wan H, Hu Y, Wang T and Lei J.** Applied Clinical Informatics 16(5), 1419–1429, October 2025. Online October 24. [PMID 41135583](https://pubmed.ncbi.nlm.nih.gov/41135583/) · [DOI 10.1055/a-2701-5819](https://doi.org/10.1055/a-2701-5819) · [PMC12552068](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552068/) · [original title and registration, row E05](../primary/register.csv).

- **Read** the PubMed abstract and indexed figure captions. The abstract's methods describe adverse-event reports at one Chinese hospital from January 2018 through August 2022. Its first numerical results give the counts used in [the fraction check](results/counts.csv). The next sentence gives the two daily rates and ratio. The caption to Figure 2 distinguishes annual and pooled comparisons. We did not extract graph values.
- **Still missing** the article body. PMC returned an access check. [Thieme HTML](https://www.thieme-connect.com/products/ejournals/html/10.1055/a-2701-5819) showed maintenance. Europe PMC and the publisher links did not return the full paper here. PubMed indicates reserved rights. The free-access flag does not establish reuse rights. Check original day definitions, exposure counts, handling of holidays, exclusions, repeated events, model and interval calculation in the authoritative full version. Do not infer that the paper omitted a measure from its absence in the abstract.
- **Use** for reported-event context. Differential reporting by shift could confound time comparisons. Event reports cannot supply booking-level unresolved counts, time through rechecks, a vendor effect or a calendar for the fictional office.

## Closer implementation comparator · What happened after restoration?

**Lyon R, Jones A, Burke R and Baysari MT.** Applied Clinical Informatics 14(3), 513–520, 2023. Online July 5. [PMID 37406674](https://pubmed.ncbi.nlm.nih.gov/37406674/) · [DOI 10.1055/s-0043-1768995](https://doi.org/10.1055/s-0043-1768995) · [PMC10322225 main article PDF](https://pmc.ncbi.nlm.nih.gov/articles/PMC10322225/pdf/#page=6).

**Full main text inspected.** No supplementary forms or patient records were reviewed. The PDF first page identifies [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). PubMed's abstract has a separate rights notice. Keep the original diagrams, templates and text out of the private exercise. No license clearance is claimed.

| Printed location | Observed evidence | Relevance to E05 |
|---|---|---|
| pp. 515–516, district context, roles and staffing | A four-hospital Sydney district organized responsibilities and recovery teams. | Preserve who can review and who can authorize an exception. Do not import clinical staffing times. |
| p. 517, recovery section preceding Table 3 | A formal return notice and retrospective entry were separate steps. | Introduce an explicit review start clock. The local cycle lengths are invented. |
| p. 518, evaluation and staff feedback | The planned outage lasted about eight hours. The authors report completion of the return process within six hours. Feedback came from 83 people. | Neither six hours nor the response count is a denominator for individual record accuracy. No matched staffing comparison follows. |
| p. 519, Table 4, implementation rows | Some early restarts required repeat entry. Handover and tracking problems also arose. | Repeated work and incomplete records already have precedent. Ask whether checks become stale even with equal time budgets. |

## Additional primary comparator · Labor versus elapsed time

**Russell SP, Fahey E, Curtin M, Rowley S, Kenny P and Cashman J.** Clinical Orthopaedics and Related Research 481(9), 1763–1768, 2023. [PMID 37036406](https://pubmed.ncbi.nlm.nih.gov/37036406/) · [DOI 10.1097/CORR.0000000000002643](https://doi.org/10.1097/CORR.0000000000002643) · [PMC10427069](https://pmc.ncbi.nlm.nih.gov/articles/PMC10427069/).

**PubMed abstract only.** Methods and Results cover nine Irish registry sites. Despite reported capture of all cases, reconciliation consumed 2,850 additional person-hours. The 134-day median measures site downtime. Dividing person-hours by sites cannot recover the time to close each entry. Preserve the distinction between a complete paper list, paid work and elapsed time. Examine timekeeping and the basis for capture in the full article before any quantitative use. The abstract credits the Association of Bone and Joint Surgeons. No reuse permission is assumed.

## Search and decisions

- Reopened the [four-record Europe PMC snapshot](../metadata/E05.json). The original query required hospital, downtime, operations and resilience in titles or abstracts. It missed the two closer reports above. Follow-up used official PMC, PubMed and publisher searches. Search families included the exact lead title, PMCID and DOI, then `hospital EHR downtime recovery "reconciliation" backlog minutes time planned downtime paper simulation`, `"downtime" "reconciliation" recovery time after restoration electronic record`, and searches by specific PMCID for full texts. These are targeted searches. No exhaustive database coverage, duplicate independent screening or novelty clearance is implied.
- Retain [Larsen et al., PMID 31291677](https://pubmed.ncbi.nlm.nih.gov/31291677/) for a later timing review. Only the indexed extract and [PMC Table 3 search extract](https://pmc.ncbi.nlm.nih.gov/articles/PMC6620179/) were visible. Laboratory turnaround differs from post-restoration exception closure. Exclude [PMID 42094748](https://pubmed.ncbi.nlm.nih.gov/42094748/) from this primary comparison because PubMed classifies it as a review. Exclude [PMID 41461791](https://pubmed.ncbi.nlm.nih.gov/41461791/) because its topic is energy infrastructure. Search-result mirrors were not used as primary evidence.
- Checked the accessible PubMed records and DOI searches with correction, erratum and retraction terms. No linked correction or withdrawal was identified for the three retained primary reports in that bounded check. [PMID 37310990](https://pubmed.ncbi.nlm.nih.gov/37310990/) appears as commentary on Russell. The [earlier Fang snapshot](../checks/48.json) had an empty link list. Crossref API lookups were inaccessible. Recheck journal versions, notices, author corrections, supplements and rights directly before relying on any source. No printed table, illustration, patient information or article file is redistributed.
