# E05 · Is the review current when the clock stops?

**Keep the recovery question open.** In a fictional booking office, giving two verifiers a four-minute start delay raised the number of scenarios with six current reviews by minute 24 from 13 to 24 out of 24. With one verifier it cut that count from 21 to zero. Moving the freshness check earlier removed the apparent need to delay the two-person team. **Every scenario still had two to five exceptions awaiting human decisions.** The exercise cannot say when all six bookings will be resolved.

[Source readings and gaps](sources.md) · [Policy and human roles](routes.md) · [Design frozen before the new comparison](design.md) · [All schedules](results/notices.csv) · [Matched totals](results/paired.csv)

## Why this comparison

The [E05 register](../../inputs/handoff/control/papers_50.csv) asks whether alternate recovery plans change residual discrepancies and elapsed recovery time. The [earlier reading](../primary/contrasts.md) identified Fang’s reported-event study. Its [indexed abstract](https://pubmed.ncbi.nlm.nih.gov/41135583/) helps describe event frequency. It cannot establish that a record was current at signoff. The full text remains to be obtained. A closer [implementation report, pp. 517–519](https://pmc.ncbi.nlm.nih.gov/articles/PMC10322225/pdf/#page=6) already documents formal notice, repeat work and elapsed recovery. The [Irish registry abstract](https://pubmed.ncbi.nlm.nih.gov/37036406/) distinguishes case capture from reconciliation labor.

A narrower question survives this reading. Holding paid verifier time fixed, does the delay between availability and a verified start still matter when the team can check for changes earlier? A one-time outage drill or faster return alone would be a weak claim to originality. No priority claim follows from this limited search.

## A check on the published denominator

[Four selected percentages](results/counts.csv) reproduce the [Fang abstract](https://pubmed.ncbi.nlm.nih.gov/41135583/#abstract), including 196 unplanned reports out of 204, or 96.1%. The attributes overlap across dimensions. The ratio of the two printed daily rates is 0.142 ÷ 0.064 = 2.21875, which rounds to the reported 2.22.

A direct reconstruction from a hypothetical calendar gives a different last digit. Full months from January 2018 through August 2022 give 1,218 Monday–Friday days and 486 weekend days. Assuming all reports enter, 173 and 31 are the only integer counts consistent with both rounded rates under that split. The unrounded ratio becomes (173 × 486) ÷ (31 × 1,218) ≈ 2.22676, or 2.23. Moving a single exposure day to the first group produces 2.22 with the same displayed daily rates. [Seven possible day allocations](results/calendar.csv) fit those rates under the exercise assumptions. The printed rates alone do not identify the exposure split. This is a rounding and definition check, with no finding of publication error. Keep the rates out of the simulation.

## What the clock measures

The [HG-03 drill](../backup_operations/drill.md) has eight tickets covering six slots. A second copy of one request and two conflicting instructions for another are different problems. Review consumes four minutes per distinct slot, with no actual booking change. In the new comparison the original order stays fixed. A start notice arrives at 0, 4 or 8 minutes. A returning slot becomes visible at minute eight in the late arm. Another slot can change at minute six. Updates at a review’s exact finish are visible.

Within each staffing level the same 24 combinations of office, return, edit and ordering are paired. Each verifier is reserved through minute 24, including idle time. A pass requires all six reviewed versions to match the current snapshot. A current exception is a reviewed slot that still needs a decision. A late or outdated review requires additional work. The comparison assigns no delay or work cost to issuing the notice itself.

| Verifiers | Start minute | Paid minutes per scenario | Current passes by 24 | Scenarios gaining a pass vs immediate | Losing one | Additional work after 24, summed reviewer-minutes |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 24 | 21/24 | — | — | 12 |
| 1 | 4 | 24 | 0/24 | 0 | 21 | 96 |
| 1 | 8 | 24 | 0/24 | 0 | 21 | 192 |
| 2 | 0 | 48 | 13/24 | — | — | 44 |
| 2 | 4 | 48 | 24/24 | 11 | 0 | 0 |
| 2 | 8 | 48 | 24/24 | 11 | 0 | 0 |

The final column sums projected work over separate test scenarios for arithmetic comparison. It is neither an operational budget nor a probability-weighted forecast. The two staffing levels use different resources. Four and eight minutes tie on the pass count but two verifiers finish at minutes 16 and 20 respectively. The fixture stops changing at minute eight. The four-minute hold places the very first completion exactly there. A later edit or different tie rule could undo this result.

**Hand check.** Use West, late B, C updated at six, two verifiers, eligibility first. A and C finish at four. C’s first review appears eligible and later becomes obsolete. E and B finish at eight, D and F at 12. A freshness check only at 24 returns C for four more minutes, ending at 28. With a four-minute start delay C is first seen at eight and the pass ends at 16. In either case C, D and F still need decisions.

**Challenge the comparison.** The [existing minute-12 controls](../backup_operations/results/HG-03.csv) already allow an earlier freshness check. Under immediate start, two verifiers finish all first reviews by 12 and the one possible repeat by 16. All 24 cases therefore have a current log by 24, assuming no later changes. One verifier still achieves 21 of 24. These controls were considered after the new comparison as a check on interpretation. Early verification itself has no separately modeled cost. The hold is not established as necessary or superior.

## What the other E05 projects contribute

- **HC-02**. The [correction ledger](../service_recovery/results/corrections.csv) has 130 completions per selected relief plan. The [fixed comparison cohort](../service_recovery/design.md) includes 60 outage requests and the first 60 arrivals before minute 60. During the simulated shift change, after 30 offline minutes and oldest-first assignment, both plans empty at 70. Front versus back relief leaves 55 versus 80 of those 120 corrections older than 30 minutes at completion. Those clocks measure waiting and service. No slot revision appears in this ledger.
- **HG-04**. The [daily evidence log](../retention/results/log.csv) shows V1 passing day 30 at 60-day validity and seven-day posting lag despite unsupported days 16 through 21. Document availability does not measure a vendor’s return time. There is no validated way to map an unsupported day to a late booking here.
- **Boundaries**. Keep [E03 message ambiguity](../decisions/boundaries.tsv), G10 network allocation and G12 procurement distinct. Before advancing E05, human reviewers need an independently adjudicated reference list, realistic staffing and notification costs, a common clock for all service dependencies, separately justified vendor scenarios and an unseen administrative sequence with changes after the first check. Specify how unresolved entries are followed or censored. A signed-off roster, real recovery time, system capability and operational suitability remain unverified.

## Replay locally

Run inside this folder using Python 3.9 or newer with its standard library. The [tests](test_reading.py) use independent decimal and calendar arithmetic and a separate reconstruction based on the original per-slot log. They depend on the same printed abstract and original fictional inputs. This is a technical check with no independent human extraction. The first check of the HC-02 denominator failed because ten later arrivals were included. Applying the existing fixed-cohort definition resolved it without changing the pilot.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit.py
python3 -B -m unittest discover -v
```

[Recorded execution](checks.txt) includes byte regeneration in a fresh directory. To keep an additional copy, use `python3 -B audit.py --new replay` with an unused folder name. The local AI use and human review record is in [routes.md](routes.md). No article was drafted or revised.
