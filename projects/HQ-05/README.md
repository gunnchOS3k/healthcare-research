# HQ-05 · When a better checklist takes too long

**Improvement pilot · Synthetic weekly totals.** Chair a review of a fictional discharge documentation process. A form is complete when every required administrative field is filled. Completion says nothing about the accuracy of the entries or patient outcomes.

## Plan, do, study, act

Use the [IHI worksheet](https://www.ihi.org/library/tools/plan-do-study-act-pdsa-worksheet) as a method reference. The following thresholds and values are invented for practice.

* **Plan.** Test a prompt in one fictional unit. Aim for at least 95% complete forms while adding at most one minute per eligible form relative to baseline. Keep incomplete forms in both denominators.
* **Do.** Examine [12 weeks](weeks.csv), four per phase. The second change condenses duplicate prompts into a single review. Eligible counts all forms, complete counts those with all fields, and total minutes sums elapsed processing time over all eligible forms.
* **Study.** Sum each column within a phase before dividing. Rebuild [the scorecard](results.csv) with `python3 scripts/pilots.py` from the root.

| Phase | Complete / eligible | Completion | Mean minutes | Both targets? |
|---|---:|---:|---:|:---:|
| Baseline | 96 / 120 | 80% | 13 | No |
| Prompt | 114 / 120 | 95% | 16.5 | No |
| Revised prompt | 114 / 120 | 95% | 14 | Yes |

* **Act.** Test the revised prompt for another cycle before expanding. It lands exactly on both thresholds. A single additional incomplete form would reduce completion to 94.2%. Ask a second reviewer to audit correctness and look for missing eligible forms. There is no control unit, case-mix adjustment, or safety outcome. Four invented weeks cannot establish sustained improvement.

**Independent exercise.** Graph weekly completion and mean time on separate charts. Write the decision again with a half-minute allowance. Propose a check for work shifted to another team. State what could reverse your decision.

**Writing route.** Produce a one-page improvement brief with an aim, timeline, two measures, a failed iteration and a next test. The reproducibility lessons can feed the broader G20 methods candidate. There is no separate effectiveness paper at this stage.
