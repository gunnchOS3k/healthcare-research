# Four separate decisions • blank reconstruction

Open design.md and the inputs. Keep quantities in their original units, label every assumption and use a fresh sheet for each experiment. Save your attempt before looking at results. Each task involves fictional administration. Build an alternative from inputs and record what would change your recommendation.

## 109 · Which services continue?

1. Explore services.csv and capacity.csv. Write each service ID in binary. Mark its point and energy requirement, then compare both hourly ceiling paths.
2. Explain why activating two services for one hour earns two service-hours. Separate instantaneous power, energy per block, start energy and subjective points.
3. Reproduce the no-charge plan by listing all combinations for each hour. Discard over-budget choices. Keep an empty combination.
4. Rebuild with guidance. For each combination and previous combination, count the newly appearing IDs. Multiply by start charge and add load for this hour. Store the best partial sequence per energy spent and current combination. Resolve ties using the design.
5. Start over. Create the full table and an hourly log. Verify each ceiling, accumulated energy, service-hours, total points, number of starts and services reached. If lower start allowances improve an optimal score, inspect the previous-state key and units.
6. Extend. Hold heat and 20 kWh fixed. Compare point optimization to hour optimization under a one-kWh charge. Propose a minimum for one service and determine if the old plan survives.
7. Defend. Could a higher point total leave a service idle? Which inputs came from measurements? How would a minimum coverage requirement alter the problem?

## 110 · Who waits through two deliveries?

1. Explore shocks.csv. Label demand, incoming kits, central inventory and site-specific receipt limits separately for every hour.
2. Explain why stock may remain even with requests pending. Draw a queue per site and label each request by arrival hour.
3. Reproduce the first hour, starting empty, under both original rules. Issue a kit only to a site with an eligible request and room to receive it. Break ties toward A.
4. Rebuild with guidance. Use a running stock balance and carry requests to the next hour. Protect any reserve before dispatch, then release the constraint in hour four. Serve the oldest request within each site. Count cohort t−1 still open after hour t once.
5. Reconstruct all settings and the full queue histories. Verify the delivery and request identities at both sites. If the two-opportunity denominator varies with dispatch, recheck whether you included hour four arrivals.
6. Extend. Compare gap to oldest with delayed delivery, then repeat under the usual schedule. Keep ties visible. Introduce a severe receipt limit only in hour four.
7. Defend. Can stock and unmet requests coexist? Which cohorts have a second chance? Can the same cumulative backlog hide unequal waits?

## 111 · Can a second sweep reduce lateness?

1. Explore order_groups.csv. Split the three days. Mark group size, order minute, cancellation minute and empty cancellation. Identify cancellations exactly on a cutoff.
2. Explain why the accepted list is locked at a sweep even if production starts later. Define discarded, unassigned and late separately.
3. Reproduce one sweep using rate one and cutoff 60. For each day compare the list at the cutoff with the final list at 180. Calculate preparation and completion separately.
4. Rebuild with guidance. Lock the second list 30 minutes after the first. Remove already assigned groups. Start each nonempty batch when the line is free. Count the additional queue minutes and check noon.
5. Generate all settings and both day and batch records. If a retained group appears twice, key by day and group. If late is smaller than unassigned, check the denominator.
6. Extend. Shorten setup or permit a hypothetical second line. Price that extra capacity separately. Explain how a cancellation after lock could alter waste.
7. Defend. Does assigning more orders imply they finish on time? Which cancellations count? What staffing or timing evidence is missing?

## 112 · Which upgrade is robust to fewer hours?

1. Explore lighting.csv. Convert watts saved times lamps times annual hours to kWh by dividing by 1,000. Sum upfront costs only for selected areas.
2. Explain the difference between nominal saving, minimum realized saving and largest shortfall from the best choice after the operating hours become known.
3. Reproduce all 32 project sets including none. Record each path-specific winner ignoring coordination fees.
4. Rebuild with guidance. For a fixed feasible set, find four differences by subtracting its savings from each path-specific winner. The greatest difference is its worst regret. Minimize that value across fixed plans. Apply the fee once for a set of at least two areas.
5. Recreate all caps, fees and rules. Report selected masks, expenditures, kWh and gross cents. If a gap is negative, check whether the benchmark used the same fee and cap.
6. Extend. Add a different hourly assumption and recompute the plan. Verify whether the winner stays affordable. Separate commissioning, useful life and maintenance from energy accounting.
7. Defend. When do points of regret matter more than average savings? Does a high worst-case saving imply positive cash return? What could overturn the selected schedule?

Apply a ten-point rubric per exercise. Two points each for clear units, correct original baseline, independent trace reconciling all totals, a counterexample and an oral defense that names the decision and what is still unknown. Keep the answers and learner record separate.
