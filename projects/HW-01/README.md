# HW-01 · Does the overtime story survive a fair comparison?

**Fictional workforce analysis.** A committee wants a scheduling rule after seeing more voluntary exits in the higher overtime group. Would you support that proposal if the comparison went the other way within both units?

Start with [four cohorts](cohorts.csv) and a prediction. The [learning guide](learn.md) walks from a calculator to a reproducible analysis. Then try [the blank rebuild](challenge.md). Keep the [answer key](answers.md), [committee memo](memo.md) and [A04 manuscript](A04.md) closed until your first attempt.

## What the four rows mean

Each synthetic staff member belongs to one mutually exclusive unit and band. There are no person-level records. Weekly overtime is measured in whole hours in one baseline week. Follow-up is assumed complete. Unit assignments are held fixed. The numbers were constructed to expose a misleading pooled comparison.

| Field | Meaning |
| --- | --- |
| unit | Fictional workplace, North or South |
| weekly_overtime | 0–4 or 5+ hours. Import as text to keep the labels. |
| staff | Initial headcount, the denominator for exits and survey participation |
| voluntary_exits_90d | People who voluntarily leave within the following 90 days, at most once each |
| respondents | People who answered a fictional yes/no exhaustion question at baseline |
| reported_exhaustion | Yes answers among respondents. No response can be paired with a subsequent exit. |

## Reproduce

Open a terminal in this project directory with Python 3.9 or newer. No additional packages or network access are needed. The tests compare all output files to the reference. The second command writes a fresh copy in a separate folder. For an alternative scenario, pass a copy of the same schema using the input option.

```sh
python3 -B -m unittest discover -v
python3 run.py --output scratch
python3 run.py --input cohorts.csv --output scratch/repeat
```

Running [the model](run.py) without options regenerates the four tables under results. [The tests](test_workforce.py) also accept alternative cohort sizes. The stress grid requires lower-band unit exit rates between 1% and 99% inclusive so both shifts stay feasible. All decisions use exact ratios. Displayed percentages use six decimals. No random draws or seeds are involved.

## Follow the evidence

| Download | Read it this way |
| --- | --- |
| [Cohort summary](results/cohorts_summary.csv) | North, South and their pooled counts per band. Low and high percentages bound all-staff yes answers under missing responses. Do not sum the pooled and unit rows together. |
| [Common mix](results/common_mix.csv) | Compare actual unit rates at the same hypothetical North weight in both bands. Differences are higher minus lower overtime in percentage points. |
| [Exit scenarios](results/exit_grid.csv) | Hold lower-band rates fixed, impose a common within-unit shift of −1, 0 or +1 point, then vary each band's North share independently. Reversal means strictly opposite signs. |
| [Missing responses](results/response_grid.csv) | Each row fixes one possible count of missing yes answers in the lower band. The last three columns count higher-band totals yielding negative, zero and positive differences. Blank tie counts in the high_tie_yes column mean equality is impossible. |

The original [pilot output](results.csv) remains for comparison. Its four-decimal summary is a subset of these analyses. No individual, institution, actual burnout rate or effect of a scheduling policy can be identified. This AI-assisted reference project has not undergone independent scientific or human authorship review.
