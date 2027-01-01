# G04 • Why a payment and a modeled saving cannot be counted twice

Private source and arithmetic audit. Public pages checked on 1 January 2027 UTC after [venue and author rules](routes.md). Prior [claims timing review](../claims_delay/evidence.md) already identifies related research. This check focuses on signed flows and which reported values may be added.

## Indexed lead

Johnson DC, Bravo F, Kwok E, Ahn C, Pashchinskiy A, Litwin MS, Saigal CS. [Modeling Financial Outcomes and Quantifying Risk in Episode-Based Payment Models](https://www.ajmc.com/view/modeling-financial-outcomes-and-quantifying-risk-in-episode-based-payment-models). Am J Manag Care 2021, 27(8), e278–e286. [DOI 10.37765/ajmc.2021.88729](https://doi.org/10.37765/ajmc.2021.88729) · [PMID 34460182](https://pubmed.ncbi.nlm.nih.gov/34460182/). Publisher article body and PubMed indexed metadata. Direct PubMed page challenged. Full display rights, supplementary methods and image licenses unverified.

* Abstract Methods, Methods Step 4 and Results Case Study 1, text accompanying Figure 1. The 157 empirical cases are inputs. The 200 simulated cohorts of 160 are repeated draws for annual-volume modeling. They do not supply 32,000 independent observations. Costs and alternative episode terms enter a stakeholder comparison. The payer and physicians have payment endpoints, while the accountable entity includes hospital and physician components. Do not add its total to its own components or add component medians and assume they reconstruct a combined median.
* Case Study 1 reports the hospital fares better in 3% of the simulations under the baseline terms. If 3% were exact it would correspond to 6 of 200, but the printed percent does not establish a unique underlying count or a probability of missing payroll. Case Study 2 changes several clinical inputs together. Limitations cite institution-specific inputs and use of marginal costs. Neither study establishes transfer dates for the fictional plans.
* Prior work already considers downside sharing, outliers and alternative payment terms. A cost scenario alone cannot establish distinctness. The open decision is whether specific dated obligations change feasibility after separating their components and identifying which party actually pays them.

## Direct aggregate reconstruction from CMS

The Lewin Group and partners for CMS, [BPCI Advanced final evaluation technical report, August 2026](https://www.cms.gov/priorities/innovation/data-and-reports/2026/bpci-adv-ar7#page=18), §II.A, printed pp. 11–13, Exhibits 5 and 6 and associated notes. Publisher-hosted report text and visual check of Exhibit 6. Figures below are in **millions of dollars** and use the CMS perspective. A positive transfer is net to CMS.

| Model years | Reduction + signed net transfer | Sum at displayed precision | Printed net |
|---|---:|---:|---:|
| 1–2 | 550.7 − 616.5 | −65.8 | −65.7 |
| 3 | 514.1 − 627.8 | −113.7 | −113.7 |
| 4–6 | 886.9 + 28.9 | 915.8 | 915.8 |
| 7–8, limited interval | 85.6 + 0.2 | 85.8 | 85.8 |

The displayed components sum to 2,037.3 − 1,215.2 = 822.1. The four net values sum to 822.2. The 0.1 difference is compatible with separate rounding of two inputs and an output to tenths of a million, which permits a 0.15 discrepancy per row. Preserve both calculations. Neither is exact to the dollar. These estimates include modeled expenditure changes. They are not provider receipts or a second amount to add to settlement. The evaluation flags likely overestimation for years 7–8 due to different data and comparison methods. No independent validation of the counterfactual or uncertainty bounds here.

### Follow-up on aggregation after the initial audit

The [official appendices](https://www.cms.gov/priorities/innovation/data-and-reports/2026/bpci-adv-ar7-app#page=104) add precision and a useful sign check.

* Appendix I pp. I-1 to I-3, Exhibits I.1 and I.3, rows with quality and stop-loss/gain adjustments applied. For years 4–6, the medical and surgical reconciliation estimates sum to 111.77 − 82.84 = 28.93. However the two payment reduction estimates sum to 483.87 + 394.80 = 878.67, which is 8.22 below the pooled 886.89. Grouped net savings of 595.64 and 311.97 sum to 907.61, or 8.21 below the pooled 915.82.
* For years 7–8 through 2 April 2025, the same reconciliation check gives 14.15 − 13.97 = 0.18. Payment reductions of 26.62 and 59.37 total 85.99 versus 85.58 pooled. Net estimates of 40.77 and 45.40 total 86.17 versus 85.76 pooled. Both discrepancies of 0.41 exceed the two-decimal rounding tolerance of 0.015.
* [Appendix C, pp. C-49–50, parts c and d](https://www.cms.gov/priorities/innovation/data-and-reports/2026/bpci-adv-ar7-app#page=66) explains aggregation of adjusted reconciliation amounts and calculation of savings separately by grouping. Model-dependent reductions can differ between grouped and pooled estimates. Keep the pooled estimate for the pooled question. The evidence does not establish a transcription error or identify which weights or comparisons explain the exact size. Verify the estimation samples and methods with an independent analyst.
* [Appendix J, p. J-2, preamble and Exhibit J.1](https://www.cms.gov/priorities/innovation/data-and-reports/2026/bpci-adv-ar7-app#page=110) instead uses positive values for payments to participants. Its participant distribution cannot be added to the payer totals. Appendix C also distinguishes second revisions in performance periods 5–11 from first revisions in 12 and initial reconciliation in 13. Maturity matters even within a final evaluation report.
* [Historical participation agreement, p. 83, B](https://www.cms.gov/priorities/innovation/files/x/bpciadvanced-participation-agreement.pdf#page=83) distinguishes two, eight and fourteen months of claims run-out and successive differences. They describe information available at recalculation. No basis for using them as observed cash receipt dates. This document is historical context only. Check amendments, periods and eligibility before any interpretation.

## Search record and limits

Targeted public web queries and direct DOI, title and agency retrieval. Also searched report text for “net reconciliation payments”, “550.7”, “65.7”, “separate models” and timing terms. This is a challenge of one accounting assumption, with uncontrolled indexing and coverage.

~~~text
site:cms.gov Shared Savings Program ACO preliminary prospective savings payment recoupment reconciliation annual payment financial payments June timing paid recoupment year advanced payments withholding
site:cms.gov bundled payment reconciliation first reconciliation true up overpayment repayment initiated episodes performance year payments net payment amount subsequent reconciliation timing report
site:pubmed.ncbi.nlm.nih.gov bundled payment reconciliation changes after resubmission first reconciliation true up changes payment reconciliation amounts risk subsequent reconciliation payments hospitals
site:cms.gov "BPCI Advanced" "reconciliation" net payment amounts repayments Medicare impact year report offset savings evaluation final report estimated reconciliation payments economists
site:cms.gov "BPCI Advanced" "initial reconciliation" "true-up" difference payments subsequent paid months net amount reports before after participants
site:cms.gov BPCI Advanced Final Report August 2026 report Errata updated corrections savings Exhibit 6 reconciliation
"10.37765/ajmc.2021.88729" author correction retraction notice site:pubmed.ncbi.nlm.nih.gov OR site:ajmc.com
site:ajmc.com "Modeling Financial Outcomes and Quantifying Risk" "Pashchinskiy" 2021 pdf Johnson
~~~

Kept original journal and CMS documents for definitions and aggregate arithmetic. No reliance on commercial contract summaries, commentaries or extracts of older program specifications for current terms. Prior Medicaid and single-clinic timing studies answer different service-to-receipt questions. No associated correction or withdrawal surfaced in the reviewed results. Check title status, notices, exact agency version and any updates before relying on them. CMS hosting alone cannot settle contractor, supplemental or third-party rights. No downloads, individual records, figure reproduction, license clearance, legal determinations or external treatment of these notes as publication material.
