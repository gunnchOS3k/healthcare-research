# Practice · Two short gaps in a long shift

Use a blank page, calculator and the [fixed starts](results/decisions.csv), [paired starts](results/pairs.csv), [office events](results/office.csv), [group totals](results/groups.csv) and [visit timeline](results/episodes.csv). Only fictional records appear here. Save a first answer before consulting the [key](answers.md).

## 1. Build a clock

A two-hour shift starts at 19:00 every day. A 30-minute desk assignment must stay inside it. List all valid quarter-hour start times. For 16 early arrivals, no outage and both offsets equal to 75, find case 16-19-30-0-75-75. The second relief shift begins at absolute minute 1,440 + 19 × 60 = 2,580. Add the offset and the duty duration. Mark the entire reserved interval on a line that ends at minute 2,700.

In the office table, find the final four posts on day 1, the second day. Each lasts 15 minutes and an audit requires 30 uninterrupted minutes. Compute the two idle gaps after the last post. Could a complete audit fit? Slide only the second reservation 15 minutes later. Check the posted count, audits, placement wait and the cost difference in the paired table.

## 2. Defend an academic target

Select nine early requests, relief at 16:00, duty 30 and outage 120. Compare repeated offsets 0 and 90. The 13 new requests form the placement denominator. All 21 visits including eight initial visits form the posting and audit denominator. Compute both placement means and the two audit gaps. Locate the late request whose last post changes. Determine whether it has actually been placed. Explain why 13 audits alone cannot certify a zero backlog.

Check [the feasibility limits](results/bounds.csv). Does allowing a different day-two offset produce any schedule with all posts complete, at least 13 audits and mean placement waiting no greater than 600 minutes? Who would need to decide whether to relax an objective or model more capacity?

## 3. Reconcile a missing event

For case 16-16-60-0-60-60, L20 arrives at minute 1,140 and is still waiting at 2,880. How many minutes count now? The [earlier capacity timeline](../capacity/results/episodes.csv) reports placement at 3,375 for the corresponding last-duty setting. How many minutes would be added if following this request to placement? Reconcile the two total wait values. Explain why that extra time cannot be included only for this case in a common-horizon comparison.

## 4. Challenge the decision

Use a hypothetical 20 new requests including four late arrivals. All placements and posts finish by the cutoff. The combined wait is 12,000 minutes, of which 4,000 are late-group minutes, and exactly 13 files have audits. Check both rules. Then vary each number by one in the unfavorable direction, holding the others fixed. Which test fails first? Give a 60-second explanation of why the same total staffing can yield different outcomes and why this exercise cannot set a real service threshold.
