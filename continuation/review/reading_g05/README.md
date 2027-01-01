# G05 | Which clock is a recovery bed measuring?

**Private research decision record, 1 January 2027 UTC.** The selected primary lead is readable through PMC. The earlier machine-readable [request failure](../primary/retry.json) remains a failed request. The [prior comparison](../primary/comparisons.md) already noted bundled duration and overflow. This check adds a published arithmetic discrepancy, a closer recovery model and a local test of its mechanism. [Publisher checks first](routes.md) · [Search, access and rights log](search.md) · [Timestamped local pre-analysis design](design.md). No registration, human signoff or manuscript work.

## Decision on the selected lead

Jian-Jun Wang, Zongli Dai, Ai-Chih Chang and Jim Junmin Shi, *Annals of Operations Research* 315(1), 463–505 (2022). [PubMed record](https://pubmed.ncbi.nlm.nih.gov/35340826/) · [publisher identity and abstract](https://link.springer.com/article/10.1007/s10479-022-04645-z) · [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/). Retain as a related planning model. Exclude its scores from calibration.

| Exact location in the PMC article | What this settles | Implication for OR-01 |
|---|---|---|
| Deterministic scheduling section, opening paragraphs, assumptions 1–2 and equations 1–3, 5–8, 11–13 | Selection, assignment, overtime and inpatient ward placement share an objective. The assumed procedure duration bundles preparation and recovery inside the operating room. Emergency work is excluded. | Moving a case to another inpatient ward has a different resource unit from waiting for a recovery bed. Never add the complete published operating duration to separate cleaning and recovery clocks. |
| Solution section, nine-patient illustration immediately before discharge-order steps, dummy bed 0 / day 6 | Unscheduled demand can be represented beyond the planning horizon. The illustration alone does not establish its observed next-day fate. | A deferred candidate must not be counted as an observed cancellation or a completed retry. The local [two-day work](../overflow/README.md) already separates failed attempts and unresolved bookings. |
| Fuzzy duration section and computational experiments, Figure 8, equations 29–30 and Tables 6, 11–13 | Generated cases, uncertain durations and lengths of stay, and scenario-based evaluation appear in separate experiments. The model assesses objective values and constraint violations. | Table 4 deliberately removes duration and stay uncertainty. Using its idle changes as evidence about robustness under uncertain recovery would conflate experiments. |
| Table 1, Appendix C Tables 9–10 and Table 4 | Regular room time, problem size and selected idle-minute totals permit a denominator audit. | Room idle rates, overtime minutes, failed attempts and cancellations per original booking each require a distinct denominator. |

### Selected printed arithmetic

**Problem 1.** In [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/), the OR-U values are 3,330 and 2,612 minutes. Both Appendix C problem-size tables give two rooms. Of the two horizons in Table 1, five days at eight hours produces the consistent 4,800-minute denominator. The idle shares round to 69.38% and 54.42%. The decrease of 718 minutes is **14.96 percentage points** of capacity, matching R2. The relative fall from baseline idle time would be **21.56%**. Dividing the capacity-point change by five overflow beds gives 2.99 points per bed, matching R3. This is an aggregate ratio and cannot identify the marginal benefit of adding a bed. [Computed quantities and denominators](results/arithmetic.csv)

**Problem 10, hold for version check.** In the [PMC main article, Table 4, last two rows](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/), Naive and Overflow display OR-U of 155 and 1,351 minutes respectively, yet R1 falls from 8.04% to 0.92%. B is eight under overflow. R2 and R3 display 7.12 and 0.89. **No positive common denominator** can make rising idle minutes give falling shares, even allowing rounding. Under the seven rooms of Table 9 and five days of Table 1, 16,800 available minutes yield 0.92% and 8.04% in the displayed minute order. Exchanging just the idle-minute cells would instead reproduce 8.04%, 0.92%, 7.12 points and 0.89 points per bed. Of the eight [diagnostic combinations](results/problem10.csv), only that alternative does so. This is a possible cell transposition or rendering issue. Other field errors or undisclosed denominators cannot be ruled out. Do not change the published cells, infer a correction or use this row for effect estimates. Compare the typeset publisher table, PMC rendering and current notices independently.

## Stronger test of the mechanism

Jill H. Iser, Brian T. Denton and Russell E. King, 2008 Winter Simulation Conference, pp. 1601–1608. [Introduction, p. 1601](https://informs-sim.org/wsc08papers/196.pdf#page=1) retains same-day cases and no cancellations. [Section 3, p. 1603, Figures 1–2](https://informs-sim.org/wsc08papers/196.pdf#page=3) allows recovery during a blocked transfer, including completion in the room. [Sections 5–6, pp. 1605–1607](https://informs-sim.org/wsc08papers/196.pdf#page=5) test sequencing across multiple rooms, variable durations, downstream capacity and multiple objectives. The introduction includes last turnover in room closure, while section 5 describes overtime relative to the last surgery. Check the exact convention before comparing values. Retain the local final cleaning charge. Use only the recovery-onset mechanism here. The conference experiment supplies no local effect sizes or cancellation rule.

**Practical consequence.** A schedule can encounter the same initial bed blockage even when the start of recovery moves earlier. The next transfer may then face a bed released sooner. A case that completes recovery in the room consumes no bed minutes. Omitting this possibility changes other bookings, so subtracting minutes from a fixed final total cannot reproduce the comparison.

## Matched local calculation

Keep one bed, linked durations and a 15-minute buffer in the original 200 lists. Count all 1,023 scheduled bookings once per scenario. Only recovery onset changes. The score uses the earlier fictional weight of 60 per cancellation, one per overtime minute and one quarter per minute after the buffered appointment. Blocked minutes have no separate weight.

| Start of recovery | Completed | Canceled | Blocked room min | Overtime min | Start delay min | Recovery entirely in room |
|---|---:|---:|---:|---:|---:|---:|
| At bed handoff | 771 | 252 | 17,215 | 1,990 | 4,493 | 0 |
| Immediately after procedure | 803 | 220 | 14,466 | 2,072 | 4,808 | 15 |

**32 fewer cancellations coexist with 82 extra overtime minutes.** The second schedule completes a different mix. Its 97,876 recovery minutes split into 14,466 in-room and 83,410 outside. This arithmetic cannot establish staffing feasibility or a service benefit. [144 endpoint rows](results/endpoints.csv)

**The measured burden changes more than the preferred buffer.** [Across the six buffers](results/decisions.csv), with one bed and linked durations, both recovery endpoints prefer 15 minutes on the original lists and 20 minutes on the separate 1,003-booking sample when timing against buffered appointments. Both prefer zero on the common grid in both samples. In the [whole-minute lag sweep](results/sweep.csv) the original buffered choice changes to 20 only at lags 12 and 30 of the 186 tested values. The 20-minute advantage at 30 is only eight quarter points across 1,023 bookings. The new sample never switches. These isolated changes do not establish a practical threshold. Neither sample is external validation.

## Novelty and decisions

* **Established overlap.** Coupling rooms to downstream resources, modeling recovery under blocking, uncertain durations, overtime and conflicting objectives all have precedents. Retire broad novelty claims around those elements.
* **Residual question.** The combination of fixed order, a hard cancellation rule, recovery onset and two clocks for starts gives a diagnostic for reporting sensitivity. The present evidence supports a teaching exercise and a decision to retain both clocks. It cannot establish originality, a universal buffer or a site-specific capacity requirement. The 2026 Zhan paper and the blocked algorithm and emergency-work leads in the search log remain human review priorities.
* **Avoid double counting.** Keep this intervention with G05. The earlier frontier, capped access experiment and this run reuse related assumptions. The first and this run reuse the same lists. They are sensitivity analyses. Do not count them as independent populations or create a second paper from this contrast. Check the [shared study boundaries](../dossiers/G05.md) before a consolidation decision. No HA-03 ward costs or HW-02 staffing estimates enter the calculation.
* **Human decision remains open.** Verify published cells and article versions, reconstruct code from the design, review original writing and AI records under both journal policies, and validate whether local definitions and staffing allow any in-room recovery. No data collection, clinical guidance, staffing decision or outreach is authorized here.

## Reproduce locally

Use standard Python 3.10 or newer from this folder. The optional final command creates a new result directory.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
python3 -B compare.py replay
diff -r results replay
```

[Independent checks](test_g05.py) use integer and rational arithmetic for the published values, occupied-minute counts for the 144 endpoint schedules, and an alternative one-bed recurrence for every lag. The tests check the 72 prior rows on ten shared count and timing fields and regenerate the five output files. These are computational checks with shared inputs. A matching digest identifies bytes only. No independent human replication, external calibration or proof of scientific validity follows.
