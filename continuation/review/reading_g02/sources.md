# G02 | Targeted reading notes and exclusions

1 January 2027 UTC. Scope is limited to the [assigned lead and room-transition decision](../../records/reading_followup.md). These are checks on three primary records for human follow-up. No comprehensive review, journal argument or bibliography. No numerical parameters from these papers were used to set the local scenario.

## Initial lead • hospital planning model

**Cudney EA et al.** [PubMed 31017064](https://pubmed.ncbi.nlm.nih.gov/31017064/) and [Emerald, Design/methodology/approach and Findings](https://www.emerald.com/ijhcqa/article-abstract/32/2/499/132888/A-decision-support-simulation-model-for-bed?redirectedFrom=fulltext). International Journal of Health Care Quality Assurance 32(2), 499–515, 11 March 2019, DOI 10.1108/IJHCQA-10-2017-0186. [Institutional record](https://scholarsmine.mst.edu/engman_syseng_facwork/724/) corroborates the abstract. PubMed was available through indexed text. The publisher displayed its abstract and article history, with acceptance on 5 July 2018. Full published methods and data were not examined. The institutional record indicates reserved rights.

* The discrete-event model represents four departments and 50 beds using five years of records for 23,019 patients. The abstract associates a modeled one-hour reduction in turnover with less queue time and considers length of stay and additional beds separately.
* The one hour is a scenario change. It does not quantify a one-hour reduction in waiting. The record does not establish an equivalent start or stop event for FS-02. Check the model’s turnover definition, worker constraints, calibration, stochastic replication and validation in the final article. No transfer of significance or effect size.
* The [historical PubMed check](../checks/12.json) lists no linked notices for 31017064. No distinct correction surfaced in the targeted searches. The [earlier comparison](../primary/comparisons.md) covered the modeling precedent. The following sources add audited event definitions and a validation failure that can otherwise be missed.

## Stronger timing comparison • which event ends turnaround?

**Chartier LB, Simoes L, Kuipers M and McGovern B.** [PubMed 27752312](https://pubmed.ncbi.nlm.nih.gov/27752312/), [BMJ Quality Improvement Reports 5(1), Baseline measurement](https://bmjopenquality.bmj.com/content/5/1/u206156.w2532), [PDF pp. 2–3, Figures 1 and 2](https://bmjopenquality.bmj.com/content/5/1/u206156.w2532.full.pdf#page=3), 28 September 2016, DOI 10.1136/bmjquality.u206156.w2532. The indexed publisher HTML and extracted PDF were readable. Direct page rendering failed, so the diagram labels still need visual verification. The article’s final Open Access section points to [CC BY-NC 2.0](https://creativecommons.org/licenses/by-nc/2.0/). Check all rights notices and figure credits separately. No figure copied.

* The process audit separates notification, cleaning including a status update, and idle time until assignment. The indexed diagram reports 13 + 9 + 26 = 48 minutes, matching the stated average. The first two components sum to 22. These numbers belong to an emergency department improvement project. Its description also refers to successive occupants, so verify which arrival and assignment timestamps were actually captured.
* The report separately describes a 120 to 66 minute change in a high-acuity time-to-bed measure after multiple changes. The baseline was the average weekly 90th percentile of triage-to-assignment time. The 54-minute difference is neither a cleaning effect nor the mean duration between occupants. No single intervention can be isolated from this arithmetic.
* FS-02 ends at completion of the modeled cleaning job. It contains no measured notification latency, office clearance, assignment or arrival. Its 48.125-minute standard average at 300 m and 45-minute jobs cannot be validated against the superficially similar 48-minute audited turnaround.

## Stronger operational model • which resource is circulating?

**Hosteins G, Larsen A, Pacino D and Sørup CM.** [DTU-hosted version of record](https://backend.orbit.dtu.dk/ws/files/338405451/1-s2.0-S2211692323000310-main.pdf), Operations Research for Health Care 39, article 100408, online 22 September 2023, DOI [10.1016/j.orhc.2023.100408](https://doi.org/10.1016/j.orhc.2023.100408). The repository cover identifies the published version. Article p. 1 identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Inspect any third-party notices before reuse.

* [Figure 2 and the operating description, article pp. 3–4](https://backend.orbit.dtu.dk/ws/files/338405451/1-s2.0-S2211692323000310-main.pdf#page=5) concern a circulation system for physical beds, processing, operators and inventory. They are not evidence that a room always becomes assignable at cleaning completion.
* [Table 3 and accompanying validation discussion, article pp. 8–9](https://backend.orbit.dtu.dk/ws/files/338405451/1-s2.0-S2211692323000310-main.pdf#page=10) report observed and simulated Friday morning inventory means of 97.17 and 123.84. The difference of 26.67 beds lies inside their displayed difference interval of about 23.0–30.4. This is a time-specific discrepancy in inventory. It does not estimate a transport speed, staffing target or error in minutes.
* A useful follow-up would validate transition errors by hour and proximity to closing before examining a pooled mean. An inventory model cannot supply that validation for fixed rooms.

## Retrieval trail

Public web searches used the following identifiers and concepts. Direct article links and official institutional copies were preferred. Search indexes can change.

| Search or check | Disposition |
|---|---|
| “A decision support simulation model for bed management in healthcare” 31017064 scenario bed cleaning original publication | Match publisher date, DOI and abstract to PubMed. A similarly titled [master’s thesis](https://scholarsmine.mst.edu/masters_theses/7460/) and third-party reposts cannot establish the final article’s methods. |
| “bed turnaround” “cleaning” inpatient bed management delay time bed cleaning ready discharge vacancy ward study on bmj.com | Retain Chartier for process boundaries. Treat the ED endpoint as a different setting. Repeated HTML and PDF records count once. |
| “bed cleaning” hospital capacity discrete event simulation environmental services turnaround patients transfer timing audit notification times bed management empirical discharge ward | Retain the bed-logistics model after following its title to the university-hosted published PDF. Exclude vendor case reports, a general hospital flow model and infection-control reviews from calibration of timing assumptions. |
| Each retained DOI with correction, erratum and retraction terms | No matching notice surfaced in this limited pass. Unrelated corrections and other articles in the same issue were excluded. No blanket clearance. |

Human reviewers need to verify the publisher versions, updates, precise process definitions, rights, diagram transcription, full source eligibility and a wider search including discharge-task precedence, indoor transport and shift-boundary scheduling. No outside records, observations or site contacts were obtained for the model.
