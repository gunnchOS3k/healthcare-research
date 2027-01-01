# Administrative continuity under shared limits

Frozen design before additional calculations, 1 January 2027 UTC. Prior results known. Use the four earlier fictional energy-module fixtures independently. Reproduce the twelve, twelve, nine and twelve historical decisions respectively and all historical traces. Each new grid is an exact scenario inventory, with no assumed prevalence or inferential intervals. The numbers are deliberately small enough to check independently. A point, kit, meal and kilowatt-hour cannot be pooled. No clinical guidance or real facility decision.

## 109 · EX-02

Six consecutive one-hour blocks. Each service has a power-of-two ID, hourly kW load and points. Count active service-hours and points. Original scenarios use the regular or heat limit, total 12, 20 or 40 kWh, maximizing hours or points, then minimum energy and lexicographically smallest sequence of summed IDs. Extend with a limit of 1, 2 or 4 newly started services each hour and a charge of 0, 0.5 or 1 kWh per start. All start off. A service counts as a start whenever on now and off immediately before. Charge the entire start inside the same hour against both limits. Use half-kWh integer arithmetic. Empty schedules remain feasible. Track distinct services ever reached, starts, idle blocks and starts under each ceiling. Primary comparison heat, 20 kWh, points, four permitted starts, zero versus one kWh per start.

## 110 · EX-05

Four hourly deliveries. Original orders arrive at the start of each hour. Add carryover demand and central stock. Test opening 0 or 12 and usual, delayed second delivery moved to hour three, or B receipt limits halved rounding down. Allocate integer kits one at a time to the eligible site with the fewest current-hour issues (equal) or largest outstanding request (gap), A on ties. Also compare oldest outstanding request first across sites, A on ties. Honor receipt limits. Fulfill oldest first at each site. Reserve 0, 4 or 8 kits from central stock at each of hours one to three, releasing everything possible in hour four. Record demand by arrival cohort, final unfilled orders, oldest open age, cumulative backlog, and number still waiting after their second opportunity (arrival hour and next hour). Exclude hour four arrivals from this last denominator. Main contrast gap versus oldest with no reserve, no opening inventory and delayed delivery.

## 111 · FS-03

Use all three fictional days. An order counts at or after its timestamp and strictly before cancellation. Batch at 30, 60 or 90 minutes after 09:00. One batch as before, or a second sweep 15, 30 or 45 minutes later. Never reprepare an earlier order. Lock the manifest at each sweep including cancellations known then. One production line, no interruption, each nonempty batch starts at the later of lock and prior finish and takes setup plus ceiling(count/rate) minutes. Setup 12 or 24 and rates 1, 2 or 3 per minute. Late means a final retained order with no batch or finishing after minute 180. Discards are prepared cancellations, even if a batch waited to start. Count late, discarded, unassigned final and prepared batches. Earlier pilot's prepared outcome equals final demand plus discards, assuming eventual completion, even for late orders. Keep that assumption separate from assigned quantities. Contrast one batch versus a 30-minute repeat at cutoff 60, rate 1 and setup 24.

## 112 · FS-04

Whole lighting projects only. Power saving equals lamps times wattage difference. Annual hours for garage and entry, each independently full or halved. Compare a single plan at the original full-hour assumptions with a fixed plan maximizing its own minimum realized saving across all four paths, and a fixed plan minimizing its largest gap from the best feasible set in each path. Ties prefer less capital then smaller summed IDs. Primary outcome annual energy (kWh). Record realized usage charge avoidance in cents at 15 cents per kWh. No return or lifecycle inference. Use original 3500, 6500 or 9500 capital limits. Stress 0, 500 or 1000 paid once if two or more projects are installed together. The charge is hypothetical coordination expense, counted within the same limit. Primary contrast nominal and minimax regret at 6500 with no surcharge. Keep ties and null results visible.

## Checks

Recheck every historical export, tie and unit. Test a second numerical solution for service choices, temporal allocation conservation by cohort and strict batch edges. Reconstruct upgrade options and losses separately. Report failed assumptions. No calibration to real costs, reliability, safety, staff performance or populations.

Input reconciliation before the first run. The initial design described two days after a partial preview. The source contains three. Include every day and retain the same contrasts and controls. The earlier wording and its fingerprint are preserved as initial.md and initial.sha256.
