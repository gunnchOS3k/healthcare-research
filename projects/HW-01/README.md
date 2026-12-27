# HW-01 · Does the overtime story survive a fair comparison?

**Workforce pilot · Fictional aggregate data.** A staffing committee thinks the 5+ weekly overtime group is leaving more often. You have five minutes to decide whether that comparison alone justifies a scheduling rule.

## Rebuild the comparison

Use [four cohort totals](cohorts.csv). Each row represents a separate group in one fictional unit. Weekly overtime is grouped into 0–4 or 5+ whole hours in a baseline week. Staff is the initial headcount. Voluntary exits are counted once per person over the next 90 days with complete follow-up assumed. Respondents answered a fictional yes/no exhaustion question at baseline. No survey answer is linked to an exit.

1. Pool North and South within each band. Divide exits by initial staff, never by survey respondents.
2. Compare bands inside each unit. Then give the two units equal weight in both bands. Which population does that represent?
3. Estimate exhaustion among respondents. Bound the percentage among all staff by treating every nonrespondent as first answering no, then yes.
4. Reproduce [the table](results.csv) with `python3 scripts/pilots.py` from the repository root. Inputs are deliberately constructed to demonstrate a reversal. There is no random sampling.

| Weekly overtime | Pooled exits | North | South | Equal mix | Exhaustion among respondents | All-staff bounds |
|---|---:|---:|---:|---:|---:|---:|
| 0–4 h | 26/500 (5.2%) | 10% | 4% | 7% | 25.9% | 22–37% |
| 5+ h | 39/500 (7.8%) | 9% | 3% | 6% | 46.0% | 32.2–62.2% |

**Committee memo.** Hold the proposed rule. North has the higher baseline exit rate and accounts for 80% of the higher overtime group, versus 20% of the comparison group. The pooled difference of +2.6 percentage points changes to −1 point under equal weights. Neither direction establishes a causal effect. Survey response also differs (85% versus 70%). Missing answers could change the exhaustion comparison. Do not treat a single item as a measure of burnout or profile individuals.

**Independent exercise.** Start a blank sheet and give North a weight of 0.7 in both bands. Predict the difference before recalculating. Which unmeasured factor, such as role or tenure, could still matter? What would a staff representative want to know before a new survey? Check yourself after trying it. The two standardized rates should be 8.2% and 7.2%.

## A04 · Proposed protocol, unreviewed

Ask whether conclusions about voluntary exits change with unit mix and selective response. Freeze band definitions, the 90-day denominator, the equal-mix contrast and nonresponse bounds before generating new scenarios. Vary the unit mix, response mechanism and underlying exit rates independently. Test whether reversals persist when risk is equal across bands. Report the full grid, including null results. Compare with G14 before considering a separate cost analysis.

The [NIOSH WellBQ](https://www.cdc.gov/niosh/publications/numbered/2021-110.html) is a starting point for evaluating broader constructs. It was not administered. A study involving workers would require a defensible instrument, privacy and consent review, appropriate permissions and a plan to prevent re-identification or employment use. No human author or study approval is implied.
