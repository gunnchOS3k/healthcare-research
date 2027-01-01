# Lighting choices • independent practice

All prices and equipment are fictional. Build a year-one lighting budget with the supplied **lighting.csv**. You can use a calculator, spreadsheet or code. Save each step. No external data, accounts, software services or solutions are required.

## 1 · Explain the measure

State which five areas are included, which loads are omitted and why a dollar of annual avoided charge differs from a dollar of capital. Each job replaces all lamps in one area. Hold lamp counts, lighting service and area hours fixed in the before and after versions of a single case.

## 2 · Reconstruct one ledger

Read watts per lamp and hours per year. Calculate each row’s current annual kWh as lamps × old watts × hours ÷ 1,000. Repeat with new watts for upgraded areas only. A kWh costs 15 cents. Reconstruct the full-hours budget if only the garage and records area change immediately. Show both energy totals, both charge totals and separate capital. Do the same again at half garage hours. Explain why the comparison baseline changes.

## 3 · Build the choice set

List every subset, including no change. Add its job IDs for the mask. Use cap choices $3,500, $6,500, $9,500. Use shared fees $0, $500, $1,000 charged once per selected set with at least two areas. Subtract committed capital including the applicable fee from cap. Keep over-cap choices visible but leave their rank blank. For each fee and cap cross four paths, full or half hours in garage and entry independently. Record divisor 1 for full or 2 for half. All other areas retain the given hours.

## 4 · Rank with known hours

Start with simultaneous upgrades. Rank eligible masks by highest saved kWh then lower capital then smaller mask. Give consecutive ranks and count masks tied in savings before breaking ties. Find a switch at $6,500 with zero fee as garage hours change. Ensure every choice includes all five areas in the post-upgrade total.

## 5 · Stress the start dates

Repeat with one or two quarters between starts. Annual hours are evenly spread across quarters. Jobs start in turn. For position i from zero apply new wattage for max(4 − spacing × i, 0) quarters and old wattage the remainder. Capital counts in full even for selected jobs that start beyond year one. Test every sequence for each mask. Under known hours use highest savings then lexicographically smallest numeric ID sequence. Compare spacing two to zero for all four $6,500 zero-fee paths. Track unrealized year-one kWh against the same mask if all jobs had started immediately.

## 6 · Commit before learning the hours

Pick one sequence per mask across all four paths. Repeat separately for three rules. Nominal maximizes full/full savings. Floor maximizes minimum savings. Regret minimizes the maximum across paths of the known-path winner’s savings less this sequence’s savings at the same cap, fee and spacing. Resolve within-mask ties by smaller numeric ID sequence and across-mask ties by lower capital then smaller mask. Record every feasible mask’s rank, each winner’s four outcomes, the count sharing its primary score, and the largest path shortfall. Count changed masks separately from resequencing the same mask as spacing moves from zero to one or two.

## 7 · Defend and reconstruct

Rebuild the $6,500 cases from the original file on a blank page. Check one winner by separately summing lamp watt reductions times active hours. Reconcile before less after in kWh and cents. Test the empty plan and a multi-area plan subject to an added fee. Report whether a fixed order can use a different first area after observing hours. Explain what commissioning, tariff, equipment and operating evidence would be needed before interpreting the exercise as a real budget. Keep your proposed decision, calculations and verification log together.
