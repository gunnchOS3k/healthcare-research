# D01 • Private decision and evidence audit, 27 December 2026

**Disposition.** Reframe before submission work. The existence of different high-priority tract lists is already documented. The [preserved teaching draft](../../../projects/PH-02/D01.md) addresses a useful but narrower question. Proposed order remains Jordan A. McGee then Edmund Gunn, Jr. No contribution, authorization or review attested. AI-assisted internal audit only.

## What a regional enrollment team would need to decide

If a team can investigate ten neighborhoods before expanding telephone or in-person enrollment assistance, should it favor concentrations of households with two barriers, the largest number of such households or two separate elevated neighborhood rates? A follow-up study could compare coverage of each intended population under the same field budget. The original minimum of two regional ratios addresses the third objective. It is not a measure of how many households lack both resources.

### A correction to the evidence boundary

The two original marginal tables alone leave a range of 0 to 16,071 for aggregate overlap under fixed estimates. Keep that teaching result. Avoid suggesting the ACS offers no further information. The [2020–24 B28003 dictionary](https://api.census.gov/data/2024/acs/acs5/groups/B28003.html) line 004 reports the computer-and-broadband category. Subtract this from [B28002](https://api.census.gov/data/2024/acs/acs5/groups/B28002.html) line 004 to estimate broadband without a computer. Subtract that difference from [B28001](https://api.census.gov/data/2024/acs/acs5/groups/B28001.html) line 011. Require matching household totals, equal no-computer counts, exhaustive computer classifications and feasible cell bounds in each geography. All 206 passed.

| Sensitivity question | Result | Interpretation limit |
| --- | --- | --- |
| What is the implied count with neither resource? | 13,269 of 307,402 across three counties | Algebra of published estimates. No household identities, care outcomes or known sampling margin for this difference. |
| Which choices change with a ten-site budget? | Nine original choices persist by overlap percentage, four by count. No cutoff ties. | The original list contains an estimated 1,460 such households versus 1,544 by share and 2,280 by count. Choosing by count mechanically maximizes that sum. This does not prove better outreach. |
| Do local or regional perturbations matter more here? | Four tracts persist across three original local views and ten across nine regional-only views. | Scenarios vary different quantities. Neither is a rank probability or joint confidence set. |

See [pre-run question](planned.md), [check output](checks.txt), [regional analysis](../../community/README.md) and [raw local sensitivity](../../../projects/PH-02/results/sensitivity.csv). This is a post-baseline extension. Run `python3 -B check.py` here. Pass the downloaded [Census national file](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b28003.dat) as an optional argument to compare the regional subset to the pinned national digest. B28003.csv retains the Census field names, E for counts and M for margins.

A request for the corresponding B28003_18.csv.zip under the [Indiana tract replicate directory](https://www2.census.gov/programs-surveys/acs/replicate_estimates/2024/data/5-year/140/) returned HTTP 404. Verify availability independently. Do not combine marginal margins as if independent. Obtain defensible covariance evidence or report conservative bounds separately. Review survey processing and line definitions, particularly the 3,169 implied broadband-without-computer estimates. Before generalizing, lock a holdout geography and rule, evaluate each objective against simpler single-gap baselines and obtain independent reconstruction. Any validation involving residents needs separate review and authority.

## Prior evidence and novelty screen

Targeted web searches on the audit date, without language or time filters. Exact research queries were `10.2196/26242`, `census tracts digital divide telehealth broadband computer access index geospatial ranking tract site:jmir.org` and `digital divide ACS tract broadband no computer digital health vulnerability index neighborhood telemedicine map site:pmc.ncbi.nlm.nih.gov`. Selected primary studies of geographic prioritization, measurement and linked use. Excluded duplicate citations, device telemetry without comparable household denominators and studies without a pertinent decision or measured-use comparison. This is a purposive search and cannot establish priority.

| Full text reviewed | Source location and applicable evidence | Effect on D01 |
| --- | --- | --- |
| [Khairat and colleagues, 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13280703/) • 10.1001/jamanetworkopen.2026.19372 | Methods, robustness analyses and limitations. A national 21-indicator index covered 85,396 tracts. Highest-decile overlap with other indices was 33–44%. Weight and preprocessing sensitivity examined. | Closest comparator. Withdraw novelty claims about tract ranking, discordant high-priority sets or sensitivity alone. A constrained local loss comparison needs to outperform or clarify decisions relative to existing indices. |
| [Cuadros and colleagues, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC11975688/) • 10.1016/j.mcpdig.2023.04.004 | Methods and Figure 2E. County-level clustering combines subscription, health system and vulnerability indicators across 3,108 contiguous-US counties. | Combining geographic indicators to flag underserved places is established. Scale, vintage and household denominator differ. |
| [Okoye and colleagues, 2021](https://www.jmir.org/2021/6/e26242/) • 10.2196/26242 | Methods and Tables 1–2. 2017 NHATS linked 5,117 community-living older adults to tract characteristics. Online contact was assessed among internet users. | Different population, age-specific exposure and selection. D01 cannot infer portal participation or video attendance. |
| [O’Shea and colleagues, 2024](https://www.jmir.org/2024/1/e47100/) • 10.2196/47100 | Methods, Broadband Measures and Discussion. Two county broadband sources differ for a 2019–20 veteran mental health cohort. | Definitions can change exposure measurement. Subscription counts cannot verify achievable speed or actual service use. |

The three latter pages specify CC BY. Verify the first license and all versions before reuse. No source graphics or tables copied. Initial correction searches by DOI plus correction, erratum and retraction yielded no verified disposition. Search the two JMIR DOIs separately and check Crossmark and publisher notices before citation clearance. Prior draft clinical references require separate full-text support checks. Do not assign institutional or fellowship links from topic similarity.

G15 requires independent adoption or modeled behavior evidence. D02 studies vehicle and travel constraints. G09 adds portfolio costs and failure. PE-05 tests a scripted rescheduling workflow. Reused ACS geographies, data and rankings require disclosure. If the only new contribution is alternative household counts, seek a human decision on an integrated methods study rather than separate overlapping submissions.

## Reporting map

Adapted from the [STROBE cross-sectional checklist](https://www.strobe-statement.org/download/strobe-checklist-cross-sectional-studies-pdf). Numbers refer to baseline Markdown lines, pending final pagination. The unit is a tract. Participant treatment, follow-up, adjusted patient effects and diagnostic criteria are inapplicable.

| Items | Evidence and open questions |
| --- | --- |
| 1–3 | Lines 1–17. Add explicit ecological cross-sectional design, updated prior evidence and the operational choice. |
| 4–6 | Lines 19–24 and 49. Identify 2020–24 scope, 206 records and five zero denominators. Explain regional selection and separate the post-baseline extension. |
| 7–9 | Lines 25–43 and 82–84. Define thresholds, denominators, measurement bias and added joint category. Assess smartphone-only classification and survey editing. |
| 10–12 | Lines 29–43. Full regional frame. Document capacity rationale, missingness failures, weighting, regional margin computation and unavailable covariance. No confounder adjustment or subgroup effect analysis. |
| 13–15 | Lines 47–60 and coverage.csv in community/results. Tract accounting, zero and boundary flags. Report required-field missingness explicitly. |
| 16–17 | Lines 62–76 and checks.txt. Both tables, threshold boundaries, exclusions and sensitivity. Add overlap uncertainty and distinguish local from regional perturbations. Relative clinical risk conversion is inapplicable. |
| 18–21 | Lines 78–90. Address multiplicity, small denominators, direction of selection bias and transportability. No demonstrated benefit or external validation. |
| 22 | Lines 92 onward. Funding, sponsor role and institutional determinations unresolved. |

## Venue hold

[Health Affairs Scholar instructions](https://academic.oup.com/healthaffairsscholar/pages/general-instructions), checked 27 December 2026. Research Article allows descriptive secondary studies. Contrast the [Minnesota policy analysis](https://academic.oup.com/healthaffairsscholar/article/2/8/qxae100/7734184) using claims and public data. D01 needs a defensible policy lever and evidence of practical consequences. [PLOS One](https://journals.plos.org/plosone/s/criteria-for-publication) is an alternative for an original, methodologically defensible study. Its [AI rules](https://journals.plos.org/plosone/s/ethical-publishing-practice) retain human ownership and responsibility. Neither route cleared.

- Single-anonymized review. Maximum 100 title characters, 4,000 words excluding references, structured abstract up to 200, 1–3 takeaways, 1–15 keywords, four combined figures and tables. Draft counts by whitespace are 1,869 before references and 151 in the unstructured abstract. Title length 68 including ID. Missing takeaways, keywords, confirmed affiliations, corresponding author and postal and email contacts. Verify counts in final editable files.
- AMA and US spelling. Put editable numbered tables at end with units in headers. If figures are used include captions and alt text. Cite supplements and submit simultaneously. Provide data and software citations, a durable availability plan and any necessary permissions. A private local folder cannot substitute for reader access.
- [OUP policy](https://academic.oup.com/pages/for-authors/journals/preparing-and-submitting-your-manuscript/ai-principles-for-oxford-journals/policy-on-ai-use-and-disclosure-for-oxford-journals-authors) generally allows code, analysis and substantial editing with disclosure. Prior first drafting needs specific review. Record tool and version, directed tasks and actual human checks in cover letter and acknowledgments, with methodological uses in Methods. Update through revisions. No AI authorship or fabricated primary evidence. Historical details incomplete. Codex contributed new verification code, evidence screening and analysis. No manuscript revised here.
- [Prior public version](https://github.com/gunnchOS3k/healthcare-research/tree/9597141ce32c8f0aab545a1689c85c310b323ff9) includes identified draft, bundle and studio. Verify exposure dates and distribution. Original preprints may be permissible. Resolve GitHub classification before any originality attestation. Provide copies and explain differences for related electronically posted work. Confirm no parallel review, cover letter relevance and disclosures, actual author roles under ICMJE, ethics status and permissions, independent human reconstruction, method review and signed version approvals.
- CC BY or CC BY-NC, open-access charge. Quote, tax, institutional agreement and waiver eligibility unresolved. Discretionary waiver request precedes acceptance. Portal attestations remain human-only. No inquiry, submission, release, payment, agreement or G14/G15 approval.
