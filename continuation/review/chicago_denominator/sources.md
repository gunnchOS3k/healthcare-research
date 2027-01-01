# Chicago portal evidence and access record

Accessed 1 January 2027 UTC via indexed publisher and public records. This targeted source check is limited to Matthews AK, Steffen AD, Akufo J, Burke L, Diaz H, Dodd D, Hughes A, Madrid S, Onyiapat E, Opuada H, Sejo J, Vilona B, Williams BJ and Donenberg G. [Factors Associated with Uptake of Patient Portals at a Federally Qualified Health Care Center](https://doi.org/10.3390/healthcare12151505). *Healthcare* 2024, 12(15), 1505. Published 30 July 2024. PMID [39120208](https://pubmed.ncbi.nlm.nih.gov/39120208/) and PMCID [PMC11311389](https://pmc.ncbi.nlm.nih.gov/articles/PMC11311389/).

[Publisher HTML](https://www.mdpi.com/2227-9032/12/15/1505) and [publisher PDF](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461) were accessible as full text. PDF pagination follows the printed pages. The selected counts and model-size discrepancy are present in both versions. These are two formats of one report. The NCBI index supplied metadata. Direct NCBI page opens returned browser challenges, so the earlier team's PMC reading is separate from this check.

## Source to use

| Location | Evidence used | Restriction on inference |
|---|---|---|
| [PDF pp. 1, 3, §§2.1–2.2](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461#page=3) | Chicago FQHC network, 40,852 people. Methods give age 18 or older and an appointment between 1 September 2018 and 31 August 2022. | Abstract age wording differs at exactly 18. The eligibility interval does not date a portal offer. |
| [PDF pp. 3–4, §§2.3.3–2.3.6](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461#page=3) | Binary activation, further status for those without activation, activation procedure, and separate usage indicators. Staff could generate a link or a visit summary could provide a code. | No public crosswalk from every three-way nonactivation status into the two displayed table cells. The May 2021 utilization review reference cannot establish the activation extraction date. |
| [PDF p. 4, Table 1, Number and Total, adjacent Results](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461#page=4) | Four detailed counts and two totals transcribed under the exact table labels in [printed.json](printed.json). Prose percentages are recorded separately as integers. | The table caption specifies July 2021. No assignment rule for the boundary month can be reconstructed from the before and after labels. No evidence to rename a table column as pending. |
| [PDF p. 4, §2.4 and pp. 5–6, Table 2](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461#page=5) | Methods list five variable-specific missing counts, aligned to Table 2 labels for calculation. [available.csv](available.csv) retains the six relevant total rows by enrollment. The tests separately sum the category cells. | The partner field has its own shortfall. Missing totals are field counts and can overlap within people. |
| [PDF p. 6, Results after Table 2](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461#page=6) | Complete analysis size 34,724, 37% activated, secondary restriction linked to apparent access, 46% in the restricted group. | No subgroup count, common exclusion sequence or model-versus-raw rate definition sufficient to reconstruct the selected sample. Do not use odds ratios as counts. |
| [PDF pp. 7–8, Table 3 heading and continuation](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461#page=7) | Both headers give 34,687. The partner variable is included. | Applying 37% to this second size is hypothetical. Table 2's binary current-smoking variable and Table 3's multi-category smoking variable need not share a missingness rule. Duration also appears in the model. No published row proves the exact deletion rule. |
| [PDF pp. 8–9, Table 4 and Discussion opening](https://www.mdpi.com/2227-9032/12/15/1505/pdf?version=1722318461#page=8) | Method total 13,979, usage margins 13,982. The discussion links 46% to documented opportunity. | The three-count difference concerns an enrolled-only method field. Neither those fields nor the approximate discussion description of reach identify the access subgroup or validate receipt. |
| [HTML, Data Availability Statement and license](https://www.mdpi.com/2227-9032/12/15/1505) | The authors direct readers to the article. The publication identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). | Selected aggregate counts have been reorganized. All count bounds and checks here are new. No artwork, review text, person-level data, licenses for underlying EHR records or affiliation claims are included. |

## Versions, supplements and unresolved chronology

[Official version notes](https://www.mdpi.com/2227-9032/12/15/1505/notes) list the July 2024 PDF as version of record, the July 2024 original HTML and a 26 June 2025 HTML update. The log does not specify the content of that change. I found no labeled supplement, separate correction, retraction or replacement flow table resolving these counts in the retrieved records. This negative search has limits. Indexed pages can lag, and a format update is insufficient evidence of a correction.

[Publisher review history](https://www.mdpi.com/2227-9032/12/15/1505/review_report) gives an additional reason to withhold a single cohort interpretation. Round 1, Reviewer 1, author responses 1, 3 and 4 refer to a 2018–20 sample and 2021 work. The final paper's Methods describe the longer eligibility window and 2023 work. Round 1, Reviewer 2, responses 2, 4, 5 and 8 address missingness or tables. Round 2, Reviewer 2, responses 2–3 point readers back to the paper. No missing-status cross-tabulation was located there. Earlier replies could describe a different analysis version. Never substitute a review-stage date or infer the source of a discrepancy from this alone.

## Search record

I opened the article, version notes, review reports, DOI, publisher PDF and NCBI records. I checked article and PDF sections on the study clock, categories, model size, exclusions, data availability, supplements and corrections, then used the following searches. All terms concern public bibliographic information.

```text
"10.3390/healthcare12151505" site:pubmed.ncbi.nlm.nih.gov OR site:pmc.ncbi.nlm.nih.gov
"10.3390/healthcare12151505" (correction OR erratum OR supplement OR retraction) site:mdpi.com OR site:pubmed.ncbi.nlm.nih.gov
"Factors Associated with Uptake of Patient Portals at a Federally Qualified Health Care Center" supplement correction data "MyChart" Chicago
site:mdpi.com "healthcare12151505" "Supplementary Materials" OR "Correction" OR "Retraction"
site:mdpi.com "Matthews" "9435" "17,435" MyChart "pending" opportunity
site:pmc.ncbi.nlm.nih.gov "PMC11311389" "supplementary" correction data access "17,435"
"Matthews" "9435" "17,435" "MyChart" -site:mdpi.com -site:pmc.ncbi.nlm.nih.gov
"10.3390/healthcare12151505" "Correction" "Matthews" site:pubmed.ncbi.nlm.nih.gov
"Factors Associated with Uptake of Patient Portals at a Federally Qualified Health Care Center" "Supplementary" site:mdpi.com/2227-9032/12/15/1505
"Healthcare 2024, 12, 1505" erratum retraction correction Matthews site:mdpi.com
```

Third-party copies, issue listings and studies that only cite the DOI add no independent counts. No service, author or institution was contacted. No records were requested.
