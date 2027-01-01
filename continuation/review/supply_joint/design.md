# SC-01 / G01 · Equal commitments and persistent joint interruptions

Local exploratory design, 1 January 2027. The original and previous extension results were known before this exercise. Freeze this file and prior inputs before computation. Fictional generic inventory. No new observations, procurement advice or submission work.

## Decision and control

At the same purchase dates, quantities and committed dollars, how does splitting each order change shortage days when simultaneous supplier delays can persist into the next order? This changes the purchasing rule intentionally. First reproduce the 400 earlier 60-day trials at the $12,000 cap and trigger 70 across both source modes and both original shock assumptions (100 runs each). Verify all eight reported outcomes using original prices. Also reproduce all 18 prior sensitivity cells under the original lost-sales reorder rule with independent random streams, comparing displayed summaries within 0.00000051. No new comparison on failed controls.

## Common request-based order rule

Start both options with 100 units and no prior orders. On each of 60 days receive deliveries, satisfy current demand only, mark shortages and charge four cents for each unit remaining. Unmet demand is lost. Unlike the previous policy, keep a separate planning balance of 100 plus units already committed minus all cumulative requests through today, including earlier unmet demand. At a balance of 70 or below on days 1–58, commit one whole 40-unit order if $400 remains under a $12,000 purchase cap. Thus both options commit exactly the same units and dollars on the same dates without access to future demand. The rule may accumulate unused stock after losses. Keep closing units, holding expense and orders arriving after day 60 visible. No terminal sale or offset.

Order either 40 units from A or 20 each from A and B. As in the earlier matched-price sensitivity each unit costs $10, without shipping or transfer fees. Equal purchase outlay does not equal total cost. As a secondary affordability diagnostic, reprice unchanged split calendars at the earlier $11 for B. Report the fraction exceeding the original cap. Do not treat unavailable funding as permission to simulate that order at the new price.

## Matched synthetic streams

Take 1,200 fixed replications, r = 0 through 1199. For each replication seed independent Python Random streams with 12100000 + 5r + j for j = 0…4 in order of daily demand, A delay, independent B delay, copy and persistence. Draw one integer demand uniformly from 12 through 28 each day. Generate four independent uniforms at each committed order, consuming all draws including unused branches. Reuse innovations and the same order calendar over all settings and across source options. No run selection or pooling across settings.

The first order starts with a fresh pair. At each subsequent order retain both preceding delay flags with probability h in {0, 0.5, 0.9}. Otherwise draw a fresh pair. A is delayed if its uniform is below 0.25. With probability c in {0, 0.5, 1} B copies A on a fresh draw and otherwise takes its own 0.25 delay event. On-time orders arrive in two days and delayed orders in six. Retention concerns consecutive orders, with no updates on non-order days. At every order both marginal delay probabilities are 0.25 and joint delay probability is 0.0625 + 0.1875c. Even at c = 0 the shared retention indicator couples timing of refreshes when h > 0. Full copying must produce exactly identical paired outcomes.

## Outcomes and checks

Primary comparison is split minus single shortage days per path. Also report lost units and percentage-point change in paths falling below 98% fill, distinct from a pooled unit fill target. Report both arms' pooled fill, average holding cost, committed purchases, ending stock and pending orders. Retain pair-level results. For the three contrasts at all nine settings and their within-replication changes from h = 0 at the same c for all six positive-retention settings, use paired sample standard deviations divided by sqrt(1200) and two-sided normal multiplier Φ⁻¹(1−0.05/(2 × 45)). These 45 simultaneous approximate intervals express simulation error only.

Verify every purchase and stock balance including the terminal pipeline. Record empirical marginal, joint and retention frequencies with actual denominators, a full first-replication trace and price diagnostic. Check a small manual ledger, timing of an order placed on day 58, strict 98% boundary, independent calculation on selected paths and byte reproduction. No local assumptions are validated. A realistic decision requires permitted supplier histories, order calendar evidence, cost terms and an agreed service objective.
