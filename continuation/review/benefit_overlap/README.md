# G09 • When does overlap change the funded combination?

Private CP-02 decision exercise • 1 January 2027 UTC • AI-assisted, awaiting independent human review

**The 98-unit overlap between B and C matters even when both have a capacity limit.** At a common hypothetical budget of 90,000 and 3,000 slots per option, A+C can assign 4,707 distinct planning units. B+C can assign 4,664. Summing each site's bounded count would tie them at 4,707 and select the cheaper B+C. The resulting loss is 43 units. A loss of exactly 43 slots at A reverses the correct selection on the cost tie-break. A loss of 44 gives B+C a strict lead.

This is a comparison of fictional alternatives. The figures are conditional aggregate bounds. No partner, staffing level, enrollment, affiliation, available service or participation has been verified.

## Evidence boundary

| Layer | What the calculation uses | What remains unknown |
| --- | --- | --- |
| Public aggregates | [2020–24 ACS B08201 extract and provenance](../../../projects/CP-02/README.md). All 206 tracts reconcile across the two original projects and the population supplement. Five zero-household records are excluded from the assignment. | Sampling error, within-tract position, household eligibility and ability to travel. |
| Existing fictional baseline | The [original partner table](../../../projects/CP-02/partners.csv), grid distance, ten-minute wait, operating window and 30-minute cutoff give a baseline weight of 3,283 in the daytime scenario. Subtract those origins from every candidate's catchment. | Actual travel time, hours, throughput, uptake and whether existing sites can cover everyone in their modeled catchment. |
| New assignment rule | Count each remaining unit of no-vehicle household weight at most once. Split a tract's integer weight across options when useful. Candidate costs stay fixed as capacity changes. | Demand, real staffing losses, indivisible outreach runs, cross-site substitution, household preference and value of unused funds. |

The 201 retained tracts contain an estimated 307,402 households. The no-vehicle planning denominator is 18,435, comprising 14,036 in Lake, 2,320 in Porter and 2,079 in LaPorte. One hypothetical slot can be credited with at most one unit of this weight. This does not identify any household. The [prior review](../community/README.md) tested geographic and survey-weight sensitivity. The [earlier closure analysis](../../extensions/people/README.md) removed a whole selected option. Neither source supplies evidence of actual capacity. This analysis holds the public estimates fixed and separately tests finite assignment capacity and partial interruption.

## Decision details

The [design](design.md) and [input digests](design.sha256) precede the finite-capacity run. Original uncapped totals were known when choosing the illustrative 3,000 slots. The historical check reproduced 1,608 travel-time cells, 144 plan rows, 72 winning labels, 78 prior outage comparisons and 12 prior outage selections. The original unlimited result remains A+C at 5,608 for the main setting. Each new comparison maximizes distinct incremental weight, then favors lower fictional cost and alphabetically earlier plan label. All affordable alternatives compete under the same conditions.

| Common cap per candidate | Correct selection | Selection from summed site scores | Explanation |
| --- | --- | --- | --- |
| 0 | Empty | Empty | All gains are zero. |
| 1–1,090 | C+E | C+E | Two full caps fit at the lower price. |
| 1,091–2,957 | B+C | B+C | B can draw sufficiently from outside C or tie on value at lower cost. |
| 2,958–3,055 | A+C | B+C | Shared units prevent B+C from attaining the sum of the two site scores. |
| 3,056 and higher | A+C | A+C | A+C also leads the uncorrected ranking. Values saturate by 3,901. |

The two procedures disagree on 98 integer capacities in the main setting, each with a strict loss from the uncorrected choice. At capacity 3,055 the loss reaches 98. These are enumerated alternatives. Their frequency gives no probability of an operational error. Across all 18 budget and time settings the procedures differ at some capacity in four settings. The largest loss on that grid is 1,485 at the daytime 45-minute, 120,000 limit and cap 3,456. The corrected A+C+E value is 6,056. The uncorrected ranking picks A+B, which can assign only 4,571.

### Partial interruption

Assume staffing removes one in five slots at one option, leaving 2,400 of 3,000. This is a designed failure, with no observed staff or site. If A is affected, holding A+C gives 4,107. A decision made after learning of the loss can switch to B+C at 4,664, a difference of 557. If any other candidate is affected, A+C remains the primary choice.

If the site affected is unknown at commitment, A+C and B+C both have a worst case of 4,107. A+C wins the stipulated second criterion of higher nominal value. B+C would win a cost-first tie between those two. Across all 18 tested budget and time settings, none of the nominal winners was replaced by the maximum-guarantee rule with its prespecified tie-break. This null finding is specific to the exercise.

| Impaired site | First slot loss changing winner on price | Winner then | First slot loss yielding a strict defeat | Strict winner |
| --- | ---: | --- | ---: | --- |
| A | 43 | B+C | 44 | B+C |
| C | 1,336 | B+C | 1,911 | B+E |

The C threshold differs because both A+C and B+C include the affected option. At 1,664 C slots, both reach 4,664. Below that level B can shift assignments away from the shared tract. At 1,089 C slots, A+C has fallen to 4,089, below B+E at 4,090. Every comparison applies the same loss to C in **all** portfolios containing it.

## Why this bound is attainable

For selected sites S, let U(T) be the distinct incremental weight accessible to any site in subset T. No assignment can place more than U(T) at sites in T or more than their capacity at all remaining sites. The exact maximum is

```
minimum over T contained in S of [ U(T) + sum of site capacities in S outside T ]
```

To see why, connect a source to each incremental tract with capacity equal to its no-vehicle count. Connect a tract to each eligible site with an effectively unrestricted edge. Give each site-to-sink edge its slot capacity. For a cut that puts T on the sink side, every tract touching T must also sit on that side to avoid crossing an unrestricted edge. The cheapest such cut charges U(T) for those tracts and the other sites' capacities. The maximum-flow minimum-cut identity gives equality. Integer capacities allow a whole-unit assignment. Tract-to-site edges can equivalently use their tract's count because that is all the source can supply. The [separate network solver](network_check.py) constructs that assignment and checks every supply and capacity.

## Rebuild and inspect

From this directory with Python 3.10+ and standard library only, use the following offline checks. Default commands leave the files intact.

```sh
shasum -a 256 -c design.sha256
shasum -a 256 -c audit.sha256
python3 -B controls.py
python3 -B allocation.py
python3 -B network_check.py
python3 -B -m unittest discover -v
```

For a new result copy, use `python3 -B allocation.py --new repeat` followed by `python3 -B network_check.py --new-witness repeat/witness.csv`. The separate solver always checks the retained frontier before writing a fresh witness. Existing outputs cannot be overwritten through those options. See [verification record](verification.txt).

* [Primary choices](tables/primary.csv), [incremental tract weights](tables/incremental.csv) and [four assignment examples](tables/witness.csv) show how shared capacity is used. Each witness is one valid allocation among potential ties. Sum assigned within one A_slots and plan combination. Do not add repeated tract limits or plan totals.
* [Capacity ranges](tables/frontier.csv) preserve every contiguous pair of correct and uncorrected winner labels. The interval limits are inclusive. Endpoint scores can have changes of slope within a range. [Settings](tables/settings.csv) aggregates the comparisons without pooling across budgets or windows. [Reversal thresholds](tables/reversals.csv) and [interruptions](tables/interruptions.csv) describe the partial-loss tests.
* [Controls](controls.py) use the original public inputs and fictional coordinates. [Assignment code](allocation.py) uses the bound above. The separate network check reads stored minute rows and verifies both edges of all 74 capacity ranges, all 81 interruptions, four reversal boundaries and their immediate predecessors. The 3,152 network solves form a computational cross-check. [Eight tests](test_assignment.py) include brute-force assignment in 160 small cases, a case needing reassignment, empty budgets, ties and exact table reconstruction. Independent human confirmation remains open.
* [Worked lesson](exercise.md) gives a short manual reconstruction and oral-defense prompts.

## Holds

Before any external interpretation, a decision owner must specify service units, acceptable overlap, period and objective. Evidence would be needed on capacity, costs, schedules, underlying participation, remaining gaps at existing sites, geography and transferability. The model allows free reassignment at the planning stage. It tests neither real implementation nor clinical effects. The [G09 dossier](../dossiers/G09.md) retains the earlier D02 overlap, venue, human authorship, AI disclosure, validation and dissemination holds. No manuscript edits or outside contacts.
