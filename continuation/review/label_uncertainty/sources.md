# Evidence eligibility and reporting scope

Checked 1 January 2027 UTC. This standalone project is a private teaching benchmark, with no assigned manuscript route in the original candidate register. No article work or editorial permission assessment. OpenAI Codex, GPT-6 at session level, assisted the source search, mathematical design, software, checks, interpretation and instruction. Exact build and independent human verification remain open.

## What informed the design?

| Primary material and locator | Use here | Limits |
|---|---|---|
| Morris TP, White IR, Crowther MJ (2019), [Using simulation studies to evaluate statistical methods](https://onlinelibrary.wiley.com/doi/full/10.1002/sim.8086), *Statistics in Medicine*, doi:10.1002/sim.8086. Checklist, §§3, 5.2–5.3 and [§6 reporting](https://discovery.ucl.ac.uk/id/eprint/10066118/1/2019%20-%20Morris%20-%20simulation%20studies%20tutorial%20-%20stat%20med.pdf#page=17). Publisher text and institutional PDF. | The design records the aim, generating assumptions, target, methods and performance measures. Preserve comparisons on the same rows and state the simulation uncertainty. | This is a deterministic restriction of one earlier simulation. No between-run Monte Carlo standard error is estimable. Exact completion bounds address only withheld labels. |
| [Official STRESS project, v1.1](https://stressguidelines.github.io/stress-guides/) and [EQUATOR, Provided for](https://equator-network.org/reporting-guidelines/stress/), scope pages. | Check whether a simulation reporting checklist covers the benchmark. Retain the time rules, inputs, parameter choices, code and verification. | The named model families are discrete-event simulation, agent-based simulation and system dynamics. A fixed binary prediction panel does not become a discrete-event simulation simply because its outcome is called event. No claim of checklist compliance. |
| Kossen J, Farquhar S, Gal Y, Rainforth T (2021), [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html), ICML, PMLR 139, 5753–5763. [Paper §§2–3](https://proceedings.mlr.press/v139/kossen21a/kossen21a.pdf#page=2), open proceedings PDF. | Targeted acquisition for evaluation and selection bias in the labeled subset already have direct precedent. Keep the linked-only score as a diagnostic. | That approach uses probabilistic acquisition and risk estimation. Here the selected batch is deterministic and we bound the score of the entire finite window. No unbiased population estimate is claimed. |
| Komiyama Y, Matsuda Y, [arXiv:2610.32488v1](https://arxiv.org/abs/2610.32488), 23 October 2026. [PDF §2.3, p. 8, Proposition 2.3](https://arxiv.org/pdf/2610.32488#page=8). Author preprint. | A paired Brier comparison needs one common unknown outcome for both forecasts. Separate extremal scores can give loose limits. | Their target involves survival functions and censoring over time. No event-time distribution, survival endpoint, coverage guarantee or fitted parameters transfer here. |
| Dong Z, [arXiv:2612.13650v1](https://arxiv.org/abs/2612.13650), 8 December 2026. [PDF abstract, pp. 4–6, related work and evaluation setup](https://arxiv.org/pdf/2612.13650#page=5). Author preprint. | Early ranking errors under delayed conversion labels already have a nonclinical example. Separate training validity from evaluation timing. | The paper discusses e-commerce and log loss. Our event labels are withheld under a fixed administrative lag after the horizon, with no partial early conversion process or claimed commercial behavior. |

The two preprints were accessible directly on arXiv. Their peer-review and subsequent publication status were not verified. The check was targeted to methods, with no duplication or novelty certification. No external records, figures, code, results or text entered the calculation. No new redistribution rights are assumed.

## Search trail

Public search strings included the following. Additional direct checks used the publication and reporting pages in the table. The PMC page for Morris returned a browser challenge. The publisher and UCL versions supplied the relevant material. Abstract listings and third-party preprint mirrors were discovery aids only.

```text
simulation reporting studies simulation studies statistical methods ADEMP Morris White Crowther EQUATOR reporting guidelines
evaluating predictive models missing outcome labels partial identification Brier score bounds calibration incomplete labels prediction validation methods paper
partially observed binary outcomes forecast comparison Brier score selective labels bounds evaluation validation missing outcomes machine learning partial identification
identification bounds outcomes binary incomplete missing data Manski Horowitz original upper lower bounds population missing outcomes public methodology
"Brier" "partial identification" evaluation missing labels ranking prediction loss missing outcomes Brier validation bounds machine learning preprint
STRESS reporting guidelines empirical simulation studies official STRESS DES ABS SD checklist equator STRESS Guidelines journal author guidelines
"ADEMP" guidelines reporting simulation studies evaluation methods Morris white simulation study reporting methodology checklists sim.8086
"partial identification" missing outcomes auxiliary data aggregate labels prediction loss bounds mean available prevalence sorting scores capacity evaluation labeling active testing risk minimization data acquisition Kossen
"Active Testing" evaluation Kossen cost-efficient model risk active testing site:proceedings.mlr.press
```

General missing-outcome work on randomized treatments was outside the score-comparison target. Quality improvement reporting for simulation-based training and clinical validation studies would require materially different designs and evidence. The limited contribution here is a reproducible exercise allocating shared checks under explicit pooled or band-specific totals. The sources already motivate partial identification, paired contrasts, active testing and delayed comparisons.
