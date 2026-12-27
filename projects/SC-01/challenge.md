# SC-01 · Independent brief

Starting with inputs.json and a blank file, decide which policy minimizes average holding cost while meeting the unit fill requirement for one generic hospital supply. Also identify the policy with fewest mean shortage days. The inputs describe a hypothetical exercise. Do not use prior code, results or the key until you have written your interpretation.

## Generate the demand paths

Use the standard Python random module. For run i from 1 through runs, create random.Random(seed + i − 1). For each day in order draw u, v and w with three successive calls to random(). Compute demand as `demand_low + int((demand_high - demand_low + 1) * u)`. A is late when v is below delay_probability. For independent delays use w below that probability for B. For shared delays copy A's flag. Always consume three draws, even without orders. Reuse each dated path for every comparison.

## Simulate each decision

Cross every budget, delay pattern, reorder point and source. The single choice orders a full lot from A. Split commits half from A and half from B. Start each path at initial_units with no open orders. Day numbers start at 1.

1. Receive every shipment due that morning. Serve today's demand up to stock. Unmet requests are lost. Record a shortage day if any units went unserved.
2. Charge holding_cents_per_unit_day on closing stock. The procurement cap covers only orders committed during this run.
3. Compute closing stock plus all outstanding units. At or below the point, if day plus normal_days is no later than the last day, try one full lot. If unaffordable, count one blocked day. Otherwise commit the full charge now and schedule each portion for the order day plus normal_days plus extra_days when its ordering-day flag is late.
4. Keep any late shipments outstanding at the horizon. Verify that starting stock plus units committed equals units served plus terminal stock plus terminal open orders. Verify all purchase limits.

## Deliverables

- A daily ledger for run 1 at point 70 and $12,000 for both source choices under both shock settings. Include orders, receipts, closing stock, pre-order position and commitments.
- One row per trajectory with total demand, lost units, shortage days, holding dollars, committed dollars, blocked days, ending stock and open units. Summarize each policy using means for the last seven measures and 100 times total served divided by total requested for fill.
- Within each budget, delay setting and point match paths by run. Calculate split minus single shortage days, the mean difference, sample standard deviation divided by the square root of the run count, mean plus or minus 1.96 standard errors and win, tie and loss counts.
- For each budget, delay setting and minimum fill percentage, screen on the unrounded pooled fill. Separately minimize mean holding and mean shortage days. In a tie prefer the other objective, then lower mean commitments, lower trigger and alphabetical source name. Report none for an empty eligible set.
- Explain the $12,000, 98% comparison, the consequences of dependence and at least two assumptions that would need local validation.

## Unseen eight-day case

Replace the random path with demands 12, 10, 12, 10, 10, 8, 15 and 5 in that order. Start with 30 units. Use point 20 and a cap of $420. A is late on day 1 only. B is always on time under independent shocks and shares A's delay under shared shocks. Keep the original lot size, delivery durations and costs. The last possible order date is day 6. For both sources under both delay settings, give the closing stock sequence, lost units, shortage days, holding dollars, commitments and blocked days. Explain the role of the two delivery dates.
