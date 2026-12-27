# Research plan and review record

**Working scope.** Use the December 2026 selection brief for durable IDs and titles. The earlier 80-project / 30-paper list is incorporated into the 120-project / 50-candidate catalog. Technical work, learning, scientific review and release have separate records.

## Next decisions

1. Complete the [learner pathway](../LEARN.md) for one decision at a time. Keep the first independent attempt, including mistakes, and identify where assistance was needed.
2. Record a new question and predictions before extending a model. Use HA-01 to examine whether average waits and long waits favor the same policy. Use HF-01 to compare a threshold with the first positive point on the spending grid.
3. Ask a reviewer to reconstruct one table from inputs alone. Compare calculations, software versions and interpretation. A separate, human-led investigation is required for the wider G20 comparison.
4. Design the first connected hospital experiment under EX-01 only after resolving the data definitions below. Treat the six teaching studies as separate models until then.

## Connections and dependencies

These are proposed paths, not prerequisites for browsing. The [catalog](../registry/README.md) assigns each program a home and each candidate manuscript a set of projects. Additional links indicate research possibilities. They do not establish that the evidence already exists.

| Shared input | Next work | Decision enabled | Check before combining |
| --- | --- | --- | --- |
| HA-01 visit trace and daily resource availability | HA-03, HA-04, FS-02 → EX-01 | Compare where beds, handoffs or turnover limit flow | Match units and timestamps, conserve visits, distinguish clinical departure from resource release |
| EX-01 generated events + HF-01 budget logic + HW-02 staffing scenarios | G03, A01 | Trade off capacity, cost and coverage | Agree on incremental staffing prices, shift calendars and overtime. Never count the same time twice. |
| HW-01 + HW-03 + HQ-05 | A04, G14 | Test whether workload and cost conclusions depend on mix | Align time periods and definitions. Review whether these papers should merge. |
| DH-01 review trace + WR-01 sensor model + HI-05 exchange design | F01, B01, B02, B03 | Assess missingness, interpretation and implementation | Version units and missing values. Validate any future mapping independently. |
| PH-01 public counts + verified sites and transit schedules | D02, CP-01, G09 | Compare service access and possible investments | Match geography, service type, period, routing assumptions and survey uncertainty |

The four proposed environments are the **Healthcare Executive Command Center**, **Health Informatics Research Laboratory**, **Edge I/O Biomedical Research Laboratory** and **Population Health and Global Healthcare Observatory**. Current cases share the catalog, offline reader, evidence registry and checks. They have separate units of observation. The present tools do not simulate one connected hospital.

## Acceptance record for the first six

| Project | Current evidence | Next unresolved question |
| --- | --- | --- |
| [HA-01](../projects/HA-01/) | Matched simulations, uncertainty, sensitivity, tests, learner lab, memo and exploratory A02 | What gives a defensible range for service times and costs, and what has already been published? |
| [HF-01](../projects/HF-01/) | Seven scenarios, 252 grid cells, break-even checks and A05 draft | Which saved hours could plausibly reduce spending? |
| [HW-01](../projects/HW-01/) | Four cohorts, 363 unit-mix comparisons, nonresponse bounds and A04 draft | How would results change with other roles, nonresponse mechanisms and measures? |
| [HQ-05](../projects/HQ-05/) | Four synthetic phases, 16 weeks, content audit, robustness tests and QI01 draft | Would a third cycle replicate the result and preserve accuracy? |
| [DH-01](../projects/DH-01/) | Twelve-minute example and 5,400 hour-long schedules with F01 draft | How would competing duties, late packets and clock drift affect a single reviewer? |
| [PH-01](../projects/PH-01/) | Four areas, 206 tracts, modeled travel and D02 draft | Which services are actually reachable across time of day and travel modes? |

### Review checklist

Use the project ID in each review. Record the evidence path, revision, reviewer, date, specific challenge and decision. Leave a missing check open. A successful test run establishes only technical repeatability.

| Stage | Evidence needed before sign-off |
| --- | --- |
| G0–G3 · Design | Bounded question, documented literature search and novelty check, method and comparator, authorized provenance and ethics assessment |
| G4–G8 · Analysis | Implementation, baseline, alternatives, uncertainty, separate reproduction and documented threats to validity |
| G9–G11 · Communication | Manuscript where justified, guided and blank reconstruction exercises, reviewed executive brief |
| G12–G13 · Personal work | A human independently reproduces and explains the work. Contributors agree on intellectual contributions, disclosures and accountability. |
| G14–G15 · External release | Independent scientific review, audience and venue assessment, data permissions, author approval, explicit release decision for the specific version |

All six cases still need literature and novelty review, external evaluation and human reproduction. No final-stage approval is recorded. For each candidate, search by question and method, record databases, exact queries, dates and exclusions, inspect full texts and corrections, then document competing findings and why this analysis adds value. Preserve negative results. Consolidate redundant topics and retain the original IDs as cross-references.

The [source registry](../registry/sources.csv) distinguishes abstract-level reading from other verification and records limitations. It is a starting bibliography. Before use in a paper, verify each record, publication status, permissions and relevance against the original source. Follow the selected venue's AI disclosure and authorship rules. Do not infer a role, affiliation, clinical capability or approval.

## Data and collaboration boundaries

Use synthetic materials and permitted aggregate public data. Keep real patient, employee, placement, account and confidential institutional data out of this repository and notebook. No hardware, EHR or clinical integration is present. Pause for appropriate permission and review before any work involving people, nonpublic data or real systems. Keep public release and manuscript submission separate from adding a private collaborator.

**Local inventory at setup.** A read-only check located a research portal, Edge I/O measurement prototype, device operating system, WAIKE platform and learning operations repository. This workspace imports no production assets or dependencies. The device exercise starts from a synthetic trace. The earlier conversation and personal background are excluded from the repository.
