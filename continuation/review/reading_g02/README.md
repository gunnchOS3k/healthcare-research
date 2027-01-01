# G02 | When a shorter turnover clock hides a later room

**Private room-transition audit · 1 January 2027 UTC**

[Source checks and exclusions](sources.md) · [Route restrictions](routes.md) · [Pre-run design](design.md) · [Six bounds](results/bounds.csv) · [Matched room ledgers](results/witness.csv)

**Decision for the next measurement.** Record clearance, start and end of both departure tasks, actual exit, cleaning start, physical readiness, posting, assignment and arrival separately. A shorter measured interval from departure to clean completion can coexist with a later clean room. Testing only simultaneous and fully sequential departure tasks also misses a large difference near shift end in these eight fictional records.

## Start with the unchanged pilot

At the staggered roster and 45 minutes per cleaning, the [original summary](../../operations/FS-02/results.csv) reports 93.75 minutes from departure to readiness at 300 m and 89.25 at 900 m. The [old key](../../operations/FS-02/answers.md) already flags the later start of the measured interval. Here is a reconstruction in summed room-minutes from the [same eight visits](../../operations/HA-04/discharges.csv).

| Clock | 300 m | 900 m | Longer minus shorter |
|---|---:|---:|---:|
| Clearance to departure | 465 | 527 | +62 |
| Departure to cleaning start | 390 | 354 | −36 |
| Cleaning | 360 | 360 | 0 |
| Departure to readiness | 750 | 714 | −36 |
| **Clearance to readiness** | **1,215** | **1,241** | **+26** |

The last two rows summarize earlier intervals. Do not add all five rows. With the same clearance origins, the longer path moves physical readiness later by 26 minutes in aggregate, or 3.25 minutes per room on average. Seven rooms meet the 18:00 cutoff in both arms. Neither the cutoff nor the local mean alone describes the movement in room clocks.

## Sensitivity to a missing timestamp

Transport originally starts with paperwork. Let it start any whole number of minutes later, up to the completion of paperwork for that visit. Keep each chosen lag fixed between the short and long route. Departure waits for both tasks. The original extra distance convention adds 12 transport minutes. The two daily shift windows and the job length stay fixed within each comparison. A job must finish inside a shift, with equality allowed.

The eight permitted lag counts multiply to **1,753,030,895,616 vectors** per setting. They span possible task overlap under the stated rule. They carry no probability weights. The table gives exact attainable extrema of longer minus shorter route time, summed over all eight rooms. Negative values describe a shorter elapsed interval. The extrema of the two clocks may come from different lag vectors.

| Roster | Job minutes | Simultaneous starts, common clock | Fully serial, common clock | All lags, common clock | All lags, departure clock |
|---|---:|---:|---:|---:|---:|
| Standard | 30 | 74 | 119 | 60 to 125 | −2 to 41 |
| Standard | 45 | 74 | 602 | 60 to 664 | −14 to 580 |
| Standard | 60 | 74 | 72 | 52 to 694 | −34 to 620 |
| Staggered | 30 | 38 | 60 | 38 to 60 | −36 to −24 |
| Staggered | 45 | 26 | 60 | 26 to 60 | −48 to −24 |
| Staggered | 60 | 26 | 48 | 26 to 48 | −60 to −36 |

Every staggered setting shows opposing signs for **every** admissible vector. The standard roster can also show a shorter departure clock. No vector in this fixed grid improves the summed common clock by lengthening the route. This is a finite property of these records, without an estimate of how often any lag occurs in practice.

## Inspect the largest change

Open [the witness ledger](results/witness.csv), select standard, 60 and **common_delta_max**. In visit order I01 to I08 the transport lags are **0, 0, 0, 0, 44, 0, 10, 4** minutes. The [totals](results/totals.csv) for clearance to readiness are 1,023 and 1,717 minutes. The 694-minute increase decomposes into 84 minutes of later departure and 610 of extra waiting for a continuous cleaning window. Both arms have 480 minutes of cleaning.

* **I08** exits at minute 1,309 on the short route and 1,321 on the long route. A 60-minute job can start as late as 1,320, because the second standard shift ends at 1,380. One minute beyond that threshold pushes the next start to day two at minute 1,860. Physical readiness moves from 1,369 to 1,920, a 551-minute difference.
* **I05** exits at 829 versus 841. The first standard shift ends at 900. Missing the 840 latest start sends this job to the second shift at 900, a 71-minute readiness difference. The remaining six rooms account for 72 more minutes.
* **Endpoint trap.** With all lags zero, I08 fits on either route. With all tasks serial, both routes postpone it overnight. Only an intermediate lag puts the two routes on opposite sides of that closing boundary. For I08 the long route alone misses the day at lags 4–15 for 60-minute cleaning and 19–25 for 45-minute cleaning. A 30-minute job fits in both cases. These are consequences of the no-spill rule. The data contain no information about actual handovers or overtime.

## Independent verification

[Calculation](room_clock.py) · [Checks](test_room_clock.py) · [Run log](tests.txt) · [Input hashes](inputs.sha256) · [Artifact hashes](checks.sha256)

The calculator partitions overlapping departure ranges, orders each route independently, and carries forward the two crew availability times on each route. Once a crew is free no later than the earliest possible next departure, its old completion no longer matters. Combining states preserves the signed totals, multiplicity and a concrete witness. [The joint distribution](results/distribution.csv) contains 8,928 distinct setting and contrast rows. The identity **common_delta = departure_delta + gap_delta** holds throughout. The 72 witness totals and 576 event lines can include the same vector for different extrema. They are not independent observations.

The second calculation uses four blocks with separate closed-form calendars. The first three jobs finish before I04’s earliest start under standard hours. Under staggered hours all three departures precede opening, fixing the third completion at 600 plus three job lengths. I04 can obstruct I05 only at staggered 60, when it always finishes at 840. I05–I07 can then be evaluated jointly. I08 is isolated. Adding the block outcomes with multiplicities reproduces **every** distribution row. An additional direct calendar checks the 256 combinations of per-visit lag endpoints in each setting and every displayed witness. Both departure columns, all 96 original room lines and the 12 original summaries reconcile. No source calculator was imported.

Run from this folder with standard Python 3.9 or later. The optional rebuild requires a fresh folder.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c checks.sha256
python3 -B -m unittest discover -v
python3 -B room_clock.py replay
```

## Distinctness and open checks

This sensitivity question concerns a physical room before its next use. [Cudney et al.](https://pubmed.ncbi.nlm.nih.gov/31017064/) already tested turnover in a hospital simulation. [Chartier et al.](https://bmjopenquality.bmj.com/content/5/1/u206156.w2532) measured multiple intervals beyond physical cleaning. [Hosteins et al.](https://doi.org/10.1016/j.orhc.2023.100408) compared a simulated circulating bed inventory with operational observations. They do not calibrate this ward. A signed endpoint discrepancy and a closure threshold are useful audit targets. No novelty or digital twin validation has been established.

* The [ward reuse analysis](../shared_ward/README.md) and [placement study](../ward_chain/README.md) share the same initial visits. Do not treat these eight as an independent sample or carry the summed minutes into an admission or workforce effect. [Office posting](../../center/feedback/README.md) and [payment timing](../../center/payment_close/README.md) have separate endpoints. Costs, new arrivals, protected beds, employment decisions and observed time until the next admission are outside this calculation.
* [FS-01 and FS-05](../facility_plans/README.md) use other synthetic routes and maintenance schedules. Neither identifies travel paths or unavailable crews in FS-02. The 300 m, 900 m, 50 m/min and constant job durations remain assumptions. A real comparison would require matched physical routes and timestamps, observed task overlap and prerequisites, actual crew breaks and end-of-shift rules, authorized signoff, overnight carryover and independent days for checking errors near boundaries. Human reviewers must verify event definitions and whether a separate contribution remains after accounting for A01 and G03.
* This evidence is a computational exercise only. No institutional confirmation, permission, manuscript or operational recommendation. The [two title-specific instruction pages](routes.md) could not be verified, and human code and publication review remain open.
