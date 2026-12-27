# Research plan and review record

**Working scope.** Use the December 2026 selection brief for durable IDs and titles. The earlier 80-project / 30-paper list is incorporated into the 120-project / 50-candidate catalog. Technical work, learning, scientific review and release have separate records.

## Next decisions

1. Complete the [learner pathway](../LEARN.md) for one decision at a time. Keep the first independent attempt, including mistakes, and identify where assistance was needed.
2. Record a new question and predictions before extending a model. Use HA-01 to examine whether average waits and long waits favor the same policy. Use HF-01 to compare a threshold with the first positive point on the spending grid.
3. Ask a reviewer to reconstruct one table from inputs alone. Compare calculations, software versions and interpretation. A separate, human-led investigation is required for the wider G20 comparison.
4. Check the first linked experiment under EX-01 against HA-01. Before adding a shift policy from HW-02 or cost inputs from HF-01, reconcile operating hours, role definitions and the basis for payment.

## Connections and dependencies

These are proposed paths, not prerequisites for browsing. The [catalog](../registry/README.md) assigns each program a home and each candidate manuscript a set of projects. Additional links indicate research possibilities. They do not establish that the evidence already exists.

| Shared input | Next work | Decision enabled | Check before combining |
| --- | --- | --- | --- |
| HA-01 visit trace and daily resource availability | HA-03, HA-04, FS-02 → EX-01 | Compare where beds, handoffs or turnover limit flow | Match units and timestamps, conserve visits, distinguish clinical departure from resource release |
| EX-01 generated events + HF-01 budget logic + HW-02 staffing scenarios | G03, A01 | Trade off capacity, cost and coverage | Agree on incremental staffing prices, shift calendars and overtime. Never count the same time twice. |
| HW-01 + HW-03 + HQ-05 | A04, G14 | Test whether workload and cost conclusions depend on mix | Align time periods and definitions. Review whether these papers should merge. |
| DH-01 review trace + WR-01 sensor model + HI-05 exchange design | F01, B01, B02, B03 | Assess missingness, interpretation and implementation | Version units and missing values. Validate any future mapping independently. |
| PH-01 public counts + verified sites and transit schedules | D02, CP-01, G09 | Compare service access and possible investments | Match geography, service type, period, routing assumptions and survey uncertainty |

PH-02 reuses the same 206 Indiana tract IDs and geographic points as PH-01 and CP-02. Their counts come from distinct tables. The WR-01 motion and HI-03 message fixtures are independent synthetic experiments. Combining them with HI-05 requires an explicit agreement on timestamps, sample counts, units and missing values. The RA-02 proposal names refer to research topics. They carry no real award commitments.

The four proposed environments are the **Healthcare Executive Command Center**, **Health Informatics Research Laboratory**, **Edge I/O Biomedical Research Laboratory** and **Population Health and Global Healthcare Observatory**. Current cases share the catalog, offline reader, evidence registry and checks. They have separate units of observation. EX-01 reuses the HA-01 requests and adds its own turnaround and budget rules. The complete portfolio does not represent a single hospital.

## Evidence for the eighteen worked cases

| Project | Current evidence | Next unresolved question |
| --- | --- | --- |
| [HA-01](../projects/HA-01/) | Matched simulations, uncertainty, sensitivity, tests, learner lab, memo and exploratory A02 | What gives a defensible range for service times and costs, and what has already been published? |
| [HF-01](../projects/HF-01/) | Seven scenarios, 252 grid cells, break-even checks and A05 draft | Which saved hours could plausibly reduce spending? |
| [HW-01](../projects/HW-01/) | Four cohorts, 363 unit-mix comparisons, nonresponse bounds and A04 draft | How would results change with other roles, nonresponse mechanisms and measures? |
| [HQ-05](../projects/HQ-05/) | Four synthetic phases, 16 weeks, content audit, robustness tests and QI01 draft | Would a third cycle replicate the result and preserve accuracy? |
| [DH-01](../projects/DH-01/) | Twelve-minute example and 5,400 hour-long schedules with F01 draft | How would competing duties, late packets and clock drift affect a single reviewer? |
| [PH-01](../projects/PH-01/) | Four areas, 206 tracts, modeled travel and D02 draft | Which services are actually reachable across time of day and travel modes? |
| [AI-01](../projects/AI-01/) | Four service areas, forward-only comparisons and B05 | How stable are these results with new demand patterns or a different error measure? |
| [HW-02](../projects/HW-02/) | Matched schedules, queues, overtime and G03 | What changes with relief breaks, varied service times and a limit on overtime? |
| [SC-01](../projects/SC-01/) | Reorder policies, paired delay scenarios and G01 | Do small differences persist with independent random streams and other order sizes? |
| [HI-05](../projects/HI-05/) | Two local writers, two readers, altered messages and B02 | Can an independent implementation reproduce the exchange under an agreed profile? |
| [CP-02](../projects/CP-02/) | 206 tracts, eight hypothetical partners, funding comparisons and G09 | Would actual opening hours, verified sites and local priorities change the choice? |
| [EX-01](../projects/EX-01/) | Matched visit streams, 1,920 day-level audits and A01 | Which choice survives on fresh days after overtime is costed? |
| [WR-01](../projects/WR-01/) | Four features, 200 samples per trace, loss experiments and C01 | How would attachment movement or new patterns affect the result? |
| [HI-03](../projects/HI-03/) | Four devices, 16 fault combinations, three receiving rules and B03 | Which checks still work under an unfamiliar pattern of timing or unit errors? |
| [PH-02](../projects/PH-02/) | Two Census tables, a 206-tract atlas, sensitivity checks and D01 | How would local validation or direct measures of digital service use alter the shortlist? |
| [OR-01](../projects/OR-01/) | 200 lists, 1,023 bookings, recovery constraints and G05 | Would the ordering persist with carryover and independent procedure lists? |
| [VC-01](../projects/VC-01/) | Matched service volume, payment delays, risk sharing and G04 | How sensitive is the cash position to utilization and collection assumptions? |
| [RA-02](../projects/RA-02/) | Eight proposals, 256 subsets, a budget workbook and G13 | Would the same portfolio win if startup work could be split across months? |

### Review checklist

Use the project ID in each review. Record the evidence path, revision, reviewer, date, specific challenge and decision. Leave a missing check open. A successful test run establishes only technical repeatability.

| Stage | Evidence needed before sign-off |
| --- | --- |
| G0–G3 · Design | Bounded question, documented literature search and novelty check, method and comparator, authorized provenance and ethics assessment |
| G4–G8 · Analysis | Implementation, baseline, alternatives, uncertainty, separate reproduction and documented threats to validity |
| G9–G11 · Communication | Manuscript where justified, guided and blank reconstruction exercises, reviewed executive brief |
| G12–G13 · Personal work | A human independently reproduces and explains the work. Contributors agree on intellectual contributions, disclosures and accountability. |
| G14–G15 · External release | Independent scientific review, audience and venue assessment, data permissions, author approval, explicit release decision for the specific version |

All eighteen cases still need literature and novelty review, external evaluation and human reproduction. No final-stage approval is recorded. For each candidate, search by question and method, record databases, exact queries, dates and exclusions, inspect full texts and corrections, then document competing findings and why this analysis adds value. Preserve negative results. Consolidate redundant topics and retain the original IDs as cross-references.

The [source registry](../registry/sources.csv) distinguishes abstract-level reading from other verification and records limitations. It is a starting bibliography. Before use in a paper, verify each record, publication status, permissions and relevance against the original source. Follow the selected venue's AI disclosure and authorship rules. Do not infer a role, affiliation, clinical capability or approval.

## Data and collaboration boundaries

Use synthetic materials and permitted aggregate public data. Keep real patient, employee, placement, account and confidential institutional data out of this repository and notebook. No hardware, EHR or clinical integration is present. Pause for appropriate permission and review before any work involving people, nonpublic data or real systems. Keep public release and manuscript submission separate from adding a private collaborator.

**Local inventory at setup.** A read-only check located a research portal, Edge I/O measurement prototype, device operating system, WAIKE platform and learning operations repository. This workspace imports no production assets or dependencies. The device exercise starts from a synthetic trace. The earlier conversation and personal background are excluded from the repository.
