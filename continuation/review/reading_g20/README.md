# G20 | Reproducing an output and recovering a decision

**Private evidence assessment, 1 January 2027 UTC.** Keep the [original screening lead](../primary/register.csv) excluded. A cervical screening simulation answers a different question. Replace it for methods appraisal with two direct empirical precedents, while preserving the earlier registry. No draft, recruitment, publication or human performance claim. [Publisher rules checked first](routes.md) · [Search, notices and rights](search.md) · [Source attribution](attribution.md) · [Local calculation design](design.md)

**Decision.** Do not claim a new reproducibility framework on the strength of worked examples, an interface or automated comparisons. The narrower unresolved question is whether a person rebuilding from a frozen packet reaches the same feasible choice for the same reason, before seeing answers or receiving help. The available technical checks cannot answer it.

## Two primary studies

**A. Healthcare simulations.** Amy Heather, Thomas Monks, Alison Harper, Navonil Mustafee and Andrew Mayne. [On the reproducibility of discrete-event simulation studies in health research: an empirical study using open models](https://doi.org/10.1080/17477778.2025.2552177). *Journal of Simulation*, online 9 September 2025. The published PDF, Figure 3 and Table 4, and the [team report, §5.2](https://pythonhealthdatascience.github.io/stars_wp1_summary/pages/reproduction.html) agree on all eight pairs of successful and scoped outputs.

* Sections 2.1–2.5 and 3.1 specify a purposive mix of Python and R models. Team members agreed which figures, tables or text results counted. The team attempted the original software, allowed modifications or new code, could consult authors and judged agreement with allowance for simulation variation. Forty hours of reproduction effort excluded computation. A second researcher checked execution of the resulting work, sometimes with smaller tests. This does not establish that a reader working from raw inputs alone reproduced the publication.
* [Project protocol summary §§3.1, 3.3–3.4](https://pythonhealthdatascience.github.io/stars_wp1_summary/pages/protocol.html) records expansion from six to eight studies, use of newer R dependencies, judgment calls and timing limitations. The reported time mixes tasks of very different scope. Use neither the completion fraction nor elapsed hours to forecast a novice’s progress.
* A study could contribute one item or seventeen. The [published-count check](results/heather.csv) finds **four of eight** reproduced every scoped item, all eight reproduced at least one, and **49 of 63** individual items were reproduced. Giving every study equal weight for its own item fraction gives 78.01%, versus 77.78% pooled. These summaries describe the same evidence and answer different questions.

### What remains unidentified when a decision needs two outputs?

The [new calculation](results/requirements.csv) asks about a hypothetical requirement for two distinct, designated outputs from each study. It uses the published counts alone. The article did not designate these decision pairs. One scope contains only one item and is ineligible for this diagnostic. Among the other seven, the number with both required items successfully reproduced could be **any integer from three through six**.

| Question | Denominator | Result |
|---|---:|---:|
| Both required outputs necessarily reproduced regardless of their identity | 7 eligible studies | 3 |
| Both could have been reproduced given a favorable pairing | 7 eligible studies | 6 |
| Equal study weighting, then a uniformly drawn pair within each study | 7 eligible studies | 65.56% |
| Uniform weighting of every possible within-study pair across those studies | 293 pairs | 220 / 293 or 75.09% |

**Why the endpoints are attainable.** Three eligible scopes are complete. A fourth has only one successful item and cannot supply two. Each of the other three has both a possible successful pair and a pair including a failure. Those three choices can be varied separately. For instance, with 16 successes among 17 items, 120 of the 136 distinct pairs contain two successes. All 16 remaining pairs include the single failed item. That study supplies nearly half the pairs when all pairs receive equal weight. No independence assumption is needed. Uniform selection is an illustration, with no evidence that actual decision inputs were randomly chosen. Even two recovered numbers could describe the wrong scenarios or omit a constraint.

**B. Assisted learning.** Heidi Seibold and colleagues. [A computational reproducibility study of PLOS ONE articles featuring longitudinal data analyses](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0251194). *PLOS ONE* 16(6), e0251194, 21 June 2021. The [23 May 2022 correction](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0269047) concerns an author affiliation.

* Methods, project circumstances and selection, Figure 1 and the subsection on replication describe supported graduate groups using R on existing data. The selection account goes from 57 search results to 14 candidates and then 11 included articles after two negative replies and one nonresponse. Open data, prior contact, teacher support and the ability to work backward from expected findings limit comparisons to a blind independent exercise. This is same-data reanalysis even where the paper uses the term replication.
* [Published PDF, pp. 8–9, Table 4 and interpretation paragraph](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0251194&type=printable#page=8). Six of 11 were fully reproduced by the authors’ interpretation criterion, two partly and three unsuccessfully. Model computability and interpretive agreement are separate. Reference 11 in that table permits only partial computation despite agreement on interpretation. The case account explains how selecting a different correlation structure could change the interpretation.
* The [joint indicator](results/seibold.csv) intersects complete computation and agreement with zero further queries during reconstruction. Cases 10 and 19 meet it, **two of 11**. Four of the six complete results involved a query. An attempt to get help does not establish receipt, dependence or a causal effect. All groups had course support and all included papers had passed initial contact. Do not compare this 2/11 to the 4/8 in A as if they represented the same endpoint.

## Decision on the local work

[National Academies, 2019, chapter 3, discussion following Table 3-1](https://www.nationalacademies.org/read/25303/chapter/6) distinguishes recomputing with existing resources from replication with new observations. Keep availability, author rerun, independent same-code reproduction, fresh implementation on the same inputs, a repeat study with new data, and learning transfer on an unseen problem separate in the records.

The [previous mutation audit](../reconstruction/comparison.csv) deliberately preserved all 120 selected pairs when dropping an unrelated row. Each full table then failed. The designed swaps instead kept the outcome sets intact while changing all 120 comparisons. Those are constructed counterexamples. The external counts show **why a decision denominator has to be set before looking at success rates**. They supply no estimate of local error frequency. The [earlier literature notes](../replication.md) and [teaching corrections](../reconstruction/README.md) remain intact.

| Candidate test | Required joint evidence | When to withhold agreement |
|---|---|---|
| [HQ-05 / QI01](../ledger_methods/README.md) | Match the same phase, 120-form denominator and audit rule. Follow-up goes from 116 before audit to 113 after. Keep the 95% target separate from the 114/120 observation. | A matching percentage with the wrong phase or verification rule cannot establish the decision. QI01 alone cannot carry G20. |
| [HA-01 flow comparison](../flow/holding/README.md) | Under the same restricted waiting space and equal incremental cost, preserve extra bay minus desk, the mean difference, the over-hour share and the preselected materiality rule. | A positive mean difference of 1.05 minutes and negative tail difference of 0.57 percentage points cannot be reduced to a single direction. A method name alone cannot establish equivalence. |
| [EX-01](../../labs/EX-01/comparison.csv) or [HI-03](../../labs/HI-03/comparison.csv) as a later transfer check | Keep cost ceilings and frequency of overruns in EX-01. Keep faulty, clean, missed and false alerts distinct in HI-03. | Reserve a genuinely unseen task for transfer. Seeing the result earlier disqualifies a claim of blinded performance. |

**Open human decision.** If an authorized study ever proceeds, freeze admissible settings, targets, tolerances, ties, version, time limit, help policy and a concealed reference first. Count starts, unavailable inputs, unfinished work, submitted decisions, constraint errors and assisted recoveries separately. Preserve the first unassisted attempt. A defensible comparison would balance task difficulty and prior exposure and handle repeated work by the same person or team. Counting files as independent learners would inflate precision. Neither a study of intervention effects nor an independent learner rebuild exists here. Obtain a human determination on oversight, permission, consent and confidentiality before recruiting or retaining any logs. Separate the technical G20 question from G17 competency and A01 model integration. Hold novelty and route decisions for human review.

## Independent arithmetic checks

Use Python 3.10+ and the standard library in this folder. The final commands optionally create a local copy.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
python3 -B compute.py replay
diff -r results replay
```

[Five tests](test_g20.py) cross-check the figure counts against the project table in a different order, enumerate possible subsets and attainable totals, test the single-item boundary, reconcile article-level categories and regenerate the CSVs. The companion report and journal article describe the **same study**. This checks calculations on published aggregates. It neither reproduces the original eight models nor reruns any participant analysis. Matching digests establish file identity only.
