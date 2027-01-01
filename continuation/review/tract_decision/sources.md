# D01 • Reading and provenance

1 January 2027 UTC. Public method and policy pages read in place. Quantitative inputs are entirely the previously saved aggregate extract and prior exercise records. No new survey records, recipients, locations, contacts, reidentification or downloads. [Journal and human checks](routes.md).

## What the public tables measure

Use the [saved 459-row file](../access/robust/tract_counts.csv) and the [archived acquisition record](../access/robust/methods.md). Prior national files and acquisition steps were not repeated. All estimates refer to the 2020–24 American Community Survey five-year household universe. The record hashes bind this calculation to the local copies. Selected table definitions checked live against Census on 1 January 2027.

| Official source and lines | Operational use |
|---|---|
| [B28001](https://api.census.gov/data/2024/acs/acs5/groups/B28001.html) 001 and 011 | N total and D no computer. A computer can include a smartphone. |
| [B28002](https://api.census.gov/data/2024/acs/acs5/groups/B28002.html) 001, 003, 004, 012 and 013 | Q dial-up only, G any broadband subscription and V the sum of access without subscription and no access. H = N − G = Q + V. |
| [B28003](https://api.census.gov/data/2024/acs/acs5/groups/B28003.html) 001–006 | Line 2 is the computer total. Lines 3–5 partition it into W dial-up only, C broadband and Z no subscription. D also equals line 6. U = N − C is estimable directly from this table. |
| [2024 ACS subject definitions](https://www2.census.gov/programs-surveys/acs/tech_docs/subject_definitions/2024_ACSSubjectDefinitions.pdf#page=14) • Computer and Internet Use, PDF pp. 14–15 | Device and subscription categories depend on the questions and include mobile options. A subscription does not establish reliable access, adequate equipment or use. |

Matched households are never observed. Exact accounting assumes the categories agree across these three tables, and no missing survey relationships beyond the imposed restrictions for the stress calculation. The partial-margin accounting convention comes from the [earlier study](../access/contact_limits/stress-design.md). It is not a Census confidence procedure. The [replicate analysis](../reading_d01/README.md) tests the two separate marginal percentages against their regional referents. Its results cannot supply joint uncertainty on U or X.

## Distinct evidence and limits

Targeted checks used Census table identifiers, the known D01 lead and established selection citation, plus combinations of B28003, digital divide, computer and broadband gaps, telehealth and device distributions. Restricted to official dictionaries and primary publisher records. This set cannot establish independent novelty or replacement of the human literature review.

* [Okoye SM, Mulcahy JF, Fabius CD, Burgdorf JG, Wolff JL. J Med Internet Res. 2021, 23(6), e26242](https://www.jmir.org/2021/6/e26242/) • [corrected local metadata](../reading_d01/sources.md), DOI 10.2196/26242. Full journal Methods and Tables 1–2 distinguish an older adult sample linked to neighborhood data from the internet-user analysis. That outcome cannot be substituted for a household gap. Retain the prior metadata correction for human review.
* [Crocker T. Online J Public Health Inform. 2026, 18, e97872](https://ojphi.jmir.org/2026/1/e97872) • DOI 10.2196/97872. Full text, Methods, Overview and Limitations, CC BY 4.0. A convenience sample after laptop distribution reported device conditions, resources and health use. The selection process and cross-sectional self-reports illustrate why local subscription counts cannot establish a service response. No participants, parameters or effects imported.
* [Conde E. Mathematical Programming. 2004, 100, 345–353](https://link.springer.com/article/10.1007/s10107-003-0474-7) • DOI 10.1007/s10107-003-0474-7. Publisher abstract and record only, subscription preview. Selecting a fixed number under interval uncertainty with maximum regret as the objective is established. The proof here stands on its own. No inference of novelty relative to the full paper or the broader robust selection literature.
* Digital literacy questionnaire studies and broad online search-behavior analyses were outside the aggregate allocation question. Household-level engagement and G15 remain separate. Further work needs human review of source versions and notices, competing multiobjective selection methods, the actual administrative decision and costs, quality of the sampling frame and independently justified weights. No source text, maps or microdata redistributed.
