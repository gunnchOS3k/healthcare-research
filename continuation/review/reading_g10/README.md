# G10 | What can the dispatcher see?

Private reading room • v1 • 1 January 2027 UTC • [decision](../dossiers/G10.md) · [sources and printed calculation](sources.md) · [publisher limits](routes.md) · [frozen comparison](design.md)

**A one-hour delay in reporting can reverse which way stock moves.** In one EX-05 case, coordinating with current reports cuts the worst site backlog from 19 to 16 kits. Coordinating with prior-hour reports raises it to 21. All three have exactly 91 kit-hours of backlog. The total hides both the change of direction and the change in who is still waiting. This is a fictional administrative exercise.

## Reconstruct the reversal

Use 12 opening kits, the second external delivery delayed until hour 3, an eight-kit transfer cap and immediate transfers. The first external delivery adds 12. Each site starts hour 1 with 12 available. Site A issues 9 of 14 requested and B issues 8 of 8. So at hour 2, with no external delivery, only 3 and 4 kits remain on hand. New orders are 10 and 23. Local desks have 15 and 23 requests pending. The coordinator can see either those true numbers or only the preceding 5 and 0, depending on the reporting clock.

| Allocation rule | Hour 2 movement | Hour 2 gaps A and B | Peak site gap | Kit-hours | Final gaps A and B | Through-hour-2 orders cleared |
|---|---|---|---:|---:|---|---|
| Local | None | 12 and 19 | 19 | 91 | 6 and 18 | Hour 4 |
| Throughput, current | None | 12 and 19 | 19 | 91 | 6 and 18 | Hour 4 |
| Protect, current | 3 from A to B | 15 and 16 | 16 | 91 | 9 and 15 | Hour 4 |
| Protect, late | 2 from B to A | 10 and 21 | 21 | 91 | 4 and 20 | Still waiting after 4 |
| Protect, current, travel takes an hour | 3 from A to B | 15 and 19 | 19 | 100 | 9 and 18 | Hour 4 |

At the previous-hour view, moving two to A clears every visible request. Local desks still serve actual orders. Under immediate transfers the three nonlocal rows above each use seven kits at hour 2. Protection with late reports ultimately issues 29 at B against 31 orders through hour 2. Two of those early requests are still open. The transfer lag in the final row independently delays three receipts. [Hourly ledger](results/hours.csv) · [102 complete decisions](results/plans.csv). Positive movement means A to B.

## What the full comparison allows

* The [input](../../energy/EX-05/inputs/shocks.csv) sums to 48 and 49 orders against 72 incoming kits. No branch can eliminate the full queue. Even perfect allocation leaves at least 25 kits unmet with no opening stock and 13 with 12 opening kits. When B's limits are halved, at most 18 can be issued there, leaving at least 31 at B alone. Across the 102 simulated decisions, the cohort through hour 2 clears in hour 4 in 43 cases and remains unresolved in 59. No recovery date is imputed.
* In the [primary diagnostic](results/changes.csv), filter transfer cap 8 and travel lag 0. Under protection, replacing current reports with late ones raises the peak in one of the six opening and stress cases, lowers it in three and leaves two unchanged. Under throughput the peak rises in one and ties in five. Under each rule kit-hours increase in four and tie in two. A short-sighted protective rule can use current information poorly. A planner free to ignore new information would have a different choice set. These six branches have no empirical weights.
* [Planning bounds](results/bounds.csv) count 48,274 feasible paths across 24 conditions, once per condition before scoring two objectives. With zero opening, delayed supply, cap 8 and immediate transfers, 493 paths are feasible. Peak first gives 22 kits and 131 kit-hours, sending 3 from A to B at hour 1 and returning 2 at hour 3. Hours first gives 23 and 130, sending 2 in each direction at the same times. Pairing the two best marginal values would claim an unattainable outcome. With 12 opening instead, 16 and 89 can be attained together. These benchmarks use future knowledge.
* The [older pooled study](../../energy/EX-05/challenge.md) permits reassignment through hour 4. The [reserve exercise](../continuity_costs/design.md) also studies age and second opportunities. The new comparison assigns identical opening shares and incoming deliveries to both sides, then varies central movement authority, lags and objective. Prior pooled outcomes are replay controls, outside the matched local comparison. This uses the same demand rows as the historical work and supplies no independent empirical sample.

## Read the evidence conservatively

[The published comparison](sources.md) already evaluates limited and full sharing with lead times. Reconstructing its printed percentage changes tests arithmetic only. Here the narrower result is a counterexample about information, queue location and a fixed inventory. The two fictional sites need independent validation of order timestamps, issue records, stock ownership, receipts, transport capacity and delays, cancellation, returns, costs, decision cutoffs and the feasibility of local and central control. The coordinator always sees the true on-hand balance and past issues even when orders lag. The travel test stresses an immediate-receipt decision rule. It cannot determine what an adaptive logistics policy would do. The four-hour window is short and end effects matter.

Keep [leadership assessment](../dossiers/A07.md), [record reconciliation](../dossiers/E05.md) and [transfer definitions](../dossiers/G18.md) separate. This ledger assumes compatible definitions and accurate stock. Reusing it elsewhere would reuse these same scenarios. Human decisions on overlap, authorization, reporting quality and independent reconstruction remain outstanding. Both venue routes remain on hold.

## Reproduce and challenge

From this folder, standard Python 3 only.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B inventory.py
shasum -a 256 -c checks.sha256
~~~

The [control record](results/controls.csv) checks 1,410 earlier rows including traces and all cohort counts using cumulative order ranks. [Tests](test_inventory.py) use separate item queues, alternative selection logic and a forward calculation of reachable states that verifies both objectives and feasible counts. They check inventory and demand conservation, every action and all six output files byte for byte. [Run record](tests.txt). During implementation, a preliminary summary selected an issue column and one queue, leading to impossible totals below the planning bound. It was corrected to read both named queue columns. The independent item checks cover all 408 hourly rows. Inputs, objectives and design stayed fixed.

For an independent exercise, hide the results and reconstruct hour 2 from the [rules](design.md). Verify why both directions use the same seven kits. Next let the shipment take one hour while keeping reports current. Track where the three units sit at closing and why counting them as both fulfilled and in transit would break reconciliation.
