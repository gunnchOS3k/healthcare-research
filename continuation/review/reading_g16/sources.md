# G16 · What counts as follow-up?

Primary records inspected 1 January 2027 UTC after [route checks](routes.md). Focused reading for internal design and denominator checks. No clinical decisions, source contacts, restricted records or imported parameters.

## Selected Ontario cohort

Motsenok M, Clarke M, Cheng I, Morrow K, Knoepfli A, Ziegler N, Landau S, DasGupta T, Hitzig SL. *A Mental Health Care Navigation Program for Older Adults: Scope of Practice and Patient Outcomes*. Canadian Journal on Aging / La Revue canadienne du vieillissement 45(4), 522–529. Online 9 September 2026, December 2026 issue. [Publisher full text](https://www.cambridge.org/core/journals/canadian-journal-on-aging-la-revue-canadienne-du-vieillissement/article/mental-health-care-navigation-program-for-older-adults-scope-of-practice-and-patient-outcomes/93D17C1B66502C7873DEF4BD44495DF8), [DOI](https://doi.org/10.1017/S0714980826100816), [PubMed 42712035](https://pubmed.ncbi.nlm.nih.gov/42712035/) match the [selected record](../primary/current.csv). © The authors 2026, Cambridge University Press for the Canadian Association on Gerontology, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). New arithmetic on aggregate counts only.

* Methods, setting and inclusion paragraphs, and first Results paragraph. This retrospective Ontario program distinguishes a short interaction from admission to the formal caseload. Of 74 referrals, 53 entered it, 71.6% at one decimal. Of the other 21, the named reason counts are 9, 3 and 1. Even if disjoint they leave 8 without a reason in that breakdown. No inference of failed navigation or missing data in the underlying records.
* Final two Results paragraphs before Discussion. At extraction 35 patients had been discharged, with median support duration 99 days for that group. The following paragraph addresses discharge **or consideration for discharge**, reporting 55.8% connected to services and placing n = 43 near its final category. [Integer check](results/cohort.csv) tests a possible shared denominator, without assuming it. 24 of 43 rounds to 55.8%. No integer numerator over 35 does. Other denominators, weights or documentation rules remain possible. Do not assign 24 as an observed count, impute outcomes for the rest or multiply that percentage by 53 or 74.
* Methods and Results give October 2023 through December 2024. Limitations describes November 2023 through October 2024 while calling it 15 months. Verify which observation window and eligibility rules govern each measure before reuse. Neither window calibrates the synthetic workday. A program tracking connection is stronger evidence than an inbox state, yet this cohort cannot validate the ranking exercise.

## Closer comparators

**Ramelson H, Nederlof A, Karmiy S et al.** *Closing the loop with an enhanced referral management system*. Journal of the American Medical Informatics Association 25(6), 715–721 (2018), online 17 February. [Publisher text and Table 4](https://academic.oup.com/jamia/article-pdf/25/6/715/24969603/ocy004.pdf), [DOI](https://doi.org/10.1093/jamia/ocy004), [archived record](https://pmc.ncbi.nlm.nih.gov/articles/PMC7647022/), [PubMed 29471355](https://pubmed.ncbi.nlm.nih.gov/29471355/). The publisher's figure on the referral queue and the Results paragraph introducing Table 4 document tracking by stage and breakdown. Tracking, work lists and documenting closure are prior work. Six practices were studied over September 2014 through February 2015. Table 4's footnote separates a closed record from note completion, acknowledgment and communication to the patient. The last three percentages use the closed group. No assumption these statuses are a strict cascade.

[Separate arithmetic audit](practice_check.md) checked the publisher text rendering against indexed PMC table values. Printed total 1,030 closed of 1,341 gives 76.8%. Summing all six practice rows gives 1,123 of 1,494, or 75.2%, **if** practice units are disjoint and counted identically. This is a discrepancy to check against the canonical typeset table and possible overlaps, exclusions or changes, with no determination of cause. Do not overwrite the total, pool across practices, infer attendance or use either proportion locally. Only the aggregate count pairs were transcribed for private checks. Verify actual rights before any wider reuse.

**Pace CA, Gergen-Barnett K, Veidis A et al.** *Warm Handoffs and Attendance at Initial Integrated Behavioral Health Appointments*. Annals of Family Medicine 16(4), 346–348, July–August 2018. [Publisher report](https://www.annfammed.org/content/annalsfm/16/4/346.full.pdf), [DOI](https://doi.org/10.1370/afm.2263), [PubMed 29987084](https://pubmed.ncbi.nlm.nih.gov/29987084/). Methods, first Results paragraph, Table 2 and discussion of confounding. The retrospective Boston analysis considered referrals during July 2015 through December 2016. Of 2,690 scheduled initial appointments, 1,087 were attended. The adjusted odds ratio for attendance after a warm handoff was 0.96 (95% CI 0.79–1.18). A personal introduction differs from a named electronic reply. Absence of a clear adjusted association cannot establish equivalence or lack of effect. No data reuse assumed.

**Official endpoint contrast.** [CMS Quality ID 374, 2026 specification](https://qpp.cms.gov/docs/QPP_quality_measure_specifications/CQM-Measures/2026_Measure_374_MIPSCQM.pdf#page=3), numerator, report definition and first-referral note. This measure involves a written report back to the referring clinician. A receiving unit's reply to dispatch travels through a different workflow and contains no comparable findings. The exercise does not score the CMS measure or determine compliance.

## Decision and remaining checks

The literature already covers formal navigation, closed referral records, missed appointments and attendance. The narrower teaching question here is whether an office choosing a fixed number of reviews by a deadline would miss different requests when its reply display lags. A small repeated batch does not establish novelty, benefit, deployability or generalization. The [earlier D03 comparison](../reading_d03/README.md) counts pages or calls seeking an offer. It contributes no request, opening, delay, reviewer score or denominator here.

Full relevant main sections were available for the three scholarly reports via publisher web or PDF text. No independently reviewed raw data. No specific correction or retraction surfaced in the bounded DOI checks. Verify notices, author spelling, data definitions, rights and final versions with a human reader. The [pediatric handoff report](https://pubmed.ncbi.nlm.nih.gov/37061906/) was screened at abstract level only and not used to set parameters. Excluded broad program and interface studies without a matching deadline or auditable disposition from numerical reconstruction. No comprehensive-search claim.

### Search record

Public queries plus direct opens of the records above. Search service ranking, no private case codes or source attachments.

```text
site:pubmed.ncbi.nlm.nih.gov Warm Handoffs and Attendance at Initial Integrated Behavioral Health Appointments Gergen 2263
"A Mental Health Care Navigation Program for Older Adults" patient outcomes barriers referrals contact referrals 10.1017 S0714980826100816 site:cambridge.org OR site:pubmed.ncbi.nlm.nih.gov
resource navigation platform closed loop referrals receipt service completion patient report electronic referrals closed service agency referral completion rates site:pubmed.ncbi.nlm.nih.gov OR site:pmc.ncbi.nlm.nih.gov OR site:jamanetwork.com OR site:academic.oup.com
"referral status" "services received" accountable health communities 90 days beneficiaries referrals closed need service connection follow up site:cms.gov OR site:innovation.cms.gov
primary care behavioral health referral completion warm handoff retrospective attendance follow-up days appointment site:annfammed.org OR site:pubmed.ncbi.nlm.nih.gov OR site:pmc.ncbi.nlm.nih.gov
"referral" "closed" follow up status accepted service provided referral completion referral platform time status closed-loop social care observational 30 days site:pubmed.ncbi.nlm.nih.gov OR site:pmc.ncbi.nlm.nih.gov OR site:academic.oup.com OR site:jmir.org
referral closure follow-up referral manager pending status receipt completion lost follow up electronic referrals referral tracking "closed" primary care status site:academic.oup.com OR site:pmc.ncbi.nlm.nih.gov OR site:pubmed.ncbi.nlm.nih.gov
site:cms.gov "Closing the Referral Loop" "receipt" provider report electronic quality measure 2026 referral receipt
"10.1017/s0714980826100816" retraction correction corrigendum site:cambridge.org OR site:pubmed.ncbi.nlm.nih.gov
"10.1370/afm.2263" retraction erratum update site:annfammed.org OR site:pubmed.ncbi.nlm.nih.gov
"Closing the loop with an enhanced referral management system" site:academic.oup.com OR site:pubmed.ncbi.nlm.nih.gov OR site:pmc.ncbi.nlm.nih.gov
"10.1093/jamia/ocy004" corrigendum erratum "Closing the loop" Ramelson site:academic.oup.com OR site:pubmed.ncbi.nlm.nih.gov
"1030 (76.8)" "closed" "Practice 2" Ramelson enhanced referral management system Table 4 site:academic.oup.com OR site:pmc.ncbi.nlm.nih.gov
```
