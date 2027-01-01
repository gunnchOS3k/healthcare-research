# D03 · What the primary sources actually measured

Focused screen, 1 January 2027 UTC, following the [policy review](routes.md). Technical source notes only. Three different observation units. No rate from a published study was used to fill any local field.

## Selected lead · Australian navigation tools

Woods CE, Furst MA, Dissanayake M, Koerner J, de Miquel C, Lukersmith S, Rosenberg S, Salvador-Carulla L. *Mental Health Care Navigation Tools in Australia: Infoveillance Study*. JMIR Public Health and Surveillance. 22 November 2024, 10:e60079. [Publisher full text](https://publichealth.jmir.org/2024/1/e60079), [DOI](https://doi.org/10.2196/60079), [PubMed 39584574](https://pubmed.ncbi.nlm.nih.gov/39584574/) and PMCID PMC11612577 match [the lead record](../primary/current.csv). © 2024 the named authors, originally published in JMIR Public Health and Surveillance, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The calculations here are new arithmetic on reported counts. No source figures or instrument reproduced.

* Methods, Table 1 and following extraction paragraph. Two reviewers screened tools. Three authors extracted features independently. This is a reason to retain the human recoding hold on PH-03.
* Results, Tables 2–3. Through February 2024 the investigators found 102 tools. Of these, 101 featured a directory and 27 had a referral information component. Modules can overlap. Neither presence nor functionality measures a person's receipt of services.
* Results, navigation tool modules, paragraph on estimated waits and acceptance of new referrals. The stated 44% with count 43/101 does not reconcile by conventional rounding. Three described subgroups have 22, 16 and 2 tools. They total 40 under a partition reading. Other tools discussed nearby may use unclassified mechanisms. Do not reassign them.
* Results, Accuracy, first paragraph. Link issues use 77 interactive tools with links as denominator. The 13/77 rounds to 17%. Update counts across five date bands total 73 against 72 tools reporting updates. Repeated dates per tool or coding differences could contribute. The reported 72 plus 30 with no update information does reconcile to 102. Inspect the supplemental inventory with a second reader and verify distinctness before adoption. Preserve the printed values in the meantime.

## Closer primary evidence · conditional timeliness

Burman A, Haeder SF, Xu WY. *Provider Directory Inaccuracy and Timely Access for Mental Health Care*. American Journal of Managed Care. 2023, 29(2), 96–102. [Publisher main text](https://www.ajmc.com/view/provider-directory-inaccuracy-and-timely-access-for-mental-health-care), [PubMed 36811984](https://pubmed.ncbi.nlm.nih.gov/36811984/) and [DOI](https://doi.org/10.37765/ajmc.2023.89318). Methods, final three paragraphs defining denominators. Results, Inaccuracies of Listings and Timely Access. These are 2018–19 California survey measures. Accuracy was assessed conditional on successful contact. The timeliness analysis further restricted attention to verified correct listings. For those psychiatrist listings, general appointments satisfied the study's timing criterion in 73.6% of cases in 2018 and 69.5% in 2019. This directly challenges the inference from correct listing to timely offer. Neither is a proportion of all listed providers. Do not combine denominators or transfer timing criteria across programs. Main text inspected. Supplement and source microdata unverified. No license assumed for republication.

## Official primary comparator · New York offers

Office of the New York State Attorney General. *Inaccurate and inadequate: Health plans’ mental health provider network directories*. [Primary report](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf), [official release 7 December 2023](https://ag.ny.gov/press-release/2023/attorney-general-james-uncovers-major-problems-accessing-mental-health-care). Public report, no independent license review for redistribution. Only the private arithmetic inputs for this audit were transcribed. No identifying records or contact scripts retained.

* [Page 18](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=18). Simulated adult and child requests across 13 plans. The two exceptions to selecting listings marked as accepting new patients are the plans in Tables 6 and 9. The investigators could follow redirected numbers and leave messages. Broad confirmation means acceptance of some plan under the insurer. Some calls ended before this could be established. No confirmation cannot be treated as confirmed error.
* Page 18, final paragraph. An offer required the named insurance and listed provider. The report sometimes counted an opportunity for preliminary screening when later scheduling seemed possible. No visits were booked by the investigators. Offers can be contingent and lack a uniform waiting threshold. Page 19, Findings, groups wrong or nonworking numbers with unreturned calls (93). This cannot be reduced to an error count or 93 independent fixable barriers.
* [Tables 1–13](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=20), printed pp. 20–26, 28–31 and 33–34, two scenarios per plan-location block. [Detail inputs](ny_detail.csv) use those counts and printed page numbers. Independent plan totals in tests. [Table 14](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=36), p. 36, all, scenario and city counts in [summary inputs](ny_summary.csv). Only count columns are used.
* Visually rechecked the conflicting printed tables on [p. 25](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=25) and [p. 36](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=36). Rochester covers a single plan. Differences could reflect revisions, a copied table or changed classification. The screens do not resolve the cause. Profile totals also disagree outside a simple one-count difference. Do not repair one set by allocating residual calls to profiles or assume either is definitive. Seek a second human extraction and an authoritative revised report if one exists.

## Scope and exclusions

The [commercial plans study](https://jamanetwork.com/journals/jama-health-forum/fullarticle/2855163) and an [older CMS review](https://www.cms.gov/medicare/health-plans/managedcaremarketing/downloads/oy2_provider_directory_industry_report_11-21-2018.pdf) were screened but excluded from calculations. The former uses a different evaluability protocol and carries restrictive reuse terms. The latter concerns a broader Medicare Advantage directory review. [PMC11292564](https://pmc.ncbi.nlm.nih.gov/articles/PMC11292564/) presented an access challenge. No full-record inference. No specific correction or retraction surfaced in the targeted title and DOI searches. Confirm notice histories and final versions manually. The search was targeted, with web-index ranking, no exhaustive or duplicate-screened claim.

Assessing navigation tools and separating verified directory status from appointment access have clear precedents. A possible contribution for further testing is a paired field-change audit that withholds unsupported claims of access. Its priority and usefulness need independent review against stronger local comparators.

### Public searches

Exact queries in addition to direct source opens and checks within the linked records. No private page codes or research records in queries.

```text
"provider directories" behavioral health directory accuracy mental health appointment availability secret shopper inaccurate psychiatrist availability study site:pubmed.ncbi.nlm.nih.gov OR site:healthaffairs.org OR site:jamanetwork.com OR site:pmc.ncbi.nlm.nih.gov
behavioral health appointment directory "availability" secret shopper directory listed ghost network phone appointments site:ag.ny.gov OR site:oig.hhs.gov OR site:finance.senate.gov
psychiatrist directory listing accuracy ability appointment 10 appointments psychiatric outpatient "appointment" accuracy mental health study provider directory California site:pubmed.ncbi.nlm.nih.gov OR site:healthaffairs.org OR site:jamanetwork.com
Medicare provider directory inactive inaccurate appointment network acceptance secret shopper CMS directory audit provider availability secret shopper standardized site:cms.gov
site:ag.ny.gov "396" ghost networks sample 2023 mental health acceptance appointment inaccurate nonresponsive filetype:pdf
site:finance.senate.gov "appointment" 2023 ghost networks mental health 118 appointment providers disconnected filetype:pdf
site:cms.gov "provider directory review" providers directory 2018 2019 accepting new patients location inaccurate filetype:pdf
site:ag.ny.gov/sites/default/files "ghost" 396 56 2023 mental health OAG ghost networks report
site:ajmc.com "Provider Directory Inaccuracy and Timely Access for Mental Health Care" timely general appointments 2018 2019
site:publichealth.jmir.org OR site:pubmed.ncbi.nlm.nih.gov "10.2196/60079" correction erratum retraction
site:ag.ny.gov "mental-health-report" inaccurate inadequate correction amended appointment 396 ghost networks
site:ajmc.com OR site:pubmed.ncbi.nlm.nih.gov "10.37765/ajmc.2023.89318" correction erratum retraction
site:ag.ny.gov "Inaccurate and inadequate" "health" "396" update amended report correction
```
