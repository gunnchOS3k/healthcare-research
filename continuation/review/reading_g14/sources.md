# G14 and A04 · Which quantities are observed?

Private technical reading log, 1 January 2027 UTC. [Prior comparative reading](../retention_overlap/evidence.md) covered intention, job changes, employer exit and costing. This follow-up checks the selected model's ratio, an independently identified administrative outcome definition and a cash constraint. [Both journal checks](routes.md) preceded the work. Small numerical transcriptions only.

## G14 lead · cost per employed year

K. Jane Muir, Tanya N. Wanchek, Jennifer M. Lobo and Jessica Keim-Malpass. *Evaluating the Costs of Nurse Burnout-Attributed Turnover: A Markov Modeling Approach.* Journal of Patient Safety 18(4), 351–357, 1 June 2022. Indexed online date 15 October 2021. [PubMed 35617593](https://pubmed.ncbi.nlm.nih.gov/35617593/) · [DOI 10.1097/PTS.0000000000000920](https://doi.org/10.1097/PTS.0000000000000920) · [public legislative copy](https://legislature.vermont.gov/Documents/2022/WorkGroups/House%20Health%20Care/Health%20Care%20Workforce/W~Elizabeth%20Deutsch~Study-%20Muir%20et%20al.%20%282021%29.%20Evaluating%20the%20Costs%20of%20Nurse%20Burnout-Attributed%20Turnover-%20A%20Markov%20Modeling%20Approach.%20Journal%20of%20Patient%20Safety.%20~2-9-2022.pdf).

**Access.** Indexed PubMed abstract and full text of the public copy in PDF text extraction. Publisher endpoint unavailable. Copyright 2021 Wolters Kluwer, rights reserved. A public hearing copy provides reading access and may differ from the final typeset version. Check values visually against the version of record. Do not redistribute the copy. [Local notice snapshot](../checks/24.json).

| Locator in public copy | Technical use | Limit |
|---|---|---|
| PDF pages 1–2, model arms, Figure 1 and outcomes | Model of new hires, up to ten years. Costs expressed in 2018 US dollars with 3% discounting. Time in the state is related to years employed. | Simulated occupation times do not observe individual departures. |
| Page 3, Table 1 and cost discussion | Different per-turnover inputs of $74,676 and $44,806 accompany different transition assumptions and an annual program bonus of $5,627. | A price difference of $29,870 per turnover is an input. It cannot be added to cost savings or attributed wholly to fewer exits. |
| Page 4, Table 2, both rows and footnotes, adjacent base-case results | Compare total modeled cost to employment duration, distinguish cost per year from total and check the reported proportions of time. | [Arithmetic](results/lead_rates.csv) leaves the percentages unresolved under ordinary rounded aggregate ratios. Verify the actual calculation, weighting, precision and version. |

The [cost/time split](results/decomposition.csv) does not recover transitions, model uncertainty, causal pathways or the share of turnover attributable to burnout. The annual bonus is already represented in the modeled alternative. Adding it again would duplicate a cost.

## A04 lead · departure intention

Abdullah Çağa and Zeliha Koç, leadership exposure and turnover intentions, Journal of Nursing Administration 57(1), 24–30, 1 January 2027. Online 11 December 2026. [PubMed 43192180](https://pubmed.ncbi.nlm.nih.gov/43192180/) · [DOI 10.1097/NNA.0000000000001808](https://doi.org/10.1097/NNA.0000000000001808) · [local notice snapshot](../checks/72.json).

**Abstract only**, Methods and Results. The survey of 405 nurses in one Turkish setting used a convenience sample, a short burnout instrument and a separate question set on continuing employment. Its associations concern reported intention. Withhold from any numerical payroll turnover or vacancy calculation. The questionnaire cannot validate the local aggregate exhaustion item. Publisher endpoint inaccessible. © 2026 Wolters Kluwer Health, rights reserved.

## Independent comparison · employment records

Jimmi Mathisen and colleagues, hypothetical psychosocial improvements and hospital turnover. Scandinavian Journal of Work, Environment & Health 47(6), 456–465, 2021. [Publisher and DOI 10.5271/sjweh.3969](https://www.sjweh.fi/article/3969) · [PMID 34052852, full PMC8504546](https://pmc.ncbi.nlm.nih.gov/articles/PMC8504546/). Article states CC BY 4.0.

- Methods, Study population, Figure 1 and Turnover. Danish regional employees were followed April 2014 through March 2015. Monthly wage affiliation and a permanent departure code together defined a regional exit. Exclusions included temporary staff and workers above 59 years. A departure from a post within the region is a different event.
- Table 1, Total and Occupational group, Nurses. Among 24,385 included staff, 2,552 recorded exits give 10.47%. Nurses alone had 943/8,768 or 10.76%. These fractions describe one-year cohort outcomes. Dates of each departure would be required to reconstruct exact contributed days from these totals. The hypothetical changes modeled using the parametric g-formula require assumptions. No effects, population rates or missing-data rules transfer to HW-01.

## Independent comparison · covered hours

Omid Razmpour and colleagues, operational RETAIN costing, Nursing Outlook 74(2), 102694, 2026. [Publisher](https://www.sciencedirect.com/science/article/pii/S0029655426000175) · [DOI 10.1016/j.outlook.2026.102694](https://doi.org/10.1016/j.outlook.2026.102694) · [PMID 41680014](https://pubmed.ncbi.nlm.nih.gov/41680014/) · [PMC13183457](https://pmc.ncbi.nlm.nih.gov/articles/PMC13183457/).

**Abstract and indexed extracts**, Methods, Results and Figure 1 footnote on contract utilization. Costs were linked to turnover events among 1,501 nurses in seven hospitals. Average time to fill was 21.7 weeks, with 75.5% of backfill hours covered by contracts. A reduction scenario assumes substitution by internal travel staff. That percentage describes hours covered and does not determine a minimum invoice or an available weekly supply. Direct PMC access was challenged. Check rights and the [previous Table 3 discrepancy](../retention_overlap/evidence.md) before operational use. No imported prices or shares.

## Search and exclusions

The [G14 search](../metadata/G14.json) combined hospital, turnover, burnout, cost and nurse in indexed titles and abstracts. All five results were in the snapshot. [A04](../metadata/A04b.json) saved only six of 430 hits for nurse, burnout and turnover. Live retrieval used the lead identifiers plus Markov, annual costs, years employed, and hospital payroll, permanent exit, turnover, person-years, vacancy coverage and agency replacement on PubMed, PMC, government and journal domains. Mathisen addresses the administrative exit definition. Razmpour provides an observed coverage comparator. The [earlier A04 work](../retention_overlap/evidence.md) already examined internal versus external moves.

- [Volk, Hultquist and Struwe, PMID 41325049](https://pubmed.ncbi.nlm.nih.gov/41325049/) · [DOI](https://doi.org/10.1097/NNA.0000000000001661), Journal of Nursing Administration 55(11), E45–E50, 2025. Abstract, six-month quality-improvement project. No participants left across three units. The abstract provides no comparable contract ledger or basis to assign local preventability. Rights reserved.
- [Cho, Bretthauer and Schoenfelder, PMID 38019329](https://pubmed.ncbi.nlm.nih.gov/38019329/) · [DOI](https://doi.org/10.1007/s10729-023-09659-y), Health Care Management Science, 2023. Indexed abstract. A ratio-setting model addresses a different intervention. Check for relevant cost mechanisms before any broader claim.
- [42233956](https://pubmed.ncbi.nlm.nih.gov/42233956/) and [15241077](https://pubmed.ncbi.nlm.nih.gov/15241077/) address distress discussions and infection in their titles. Defer pending broader review. Remaining A04 hits were not independently adjudicated. No systematic review or exclusivity claim.

Searched DOI or identifier plus correction, erratum or retraction in journal, publisher and PubMed records. No matching adverse notice surfaced in the bounded returns. Retrieval gaps, online versions, licenses and notices require independent human checks, including supplements and the final publisher model table.
