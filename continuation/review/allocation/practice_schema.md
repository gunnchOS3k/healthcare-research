# Executive allocation · Independent reconstruction

Open a new private workbook or blank local script for each exercise. The four CSV files here are the only data required. Keep dollar scales, time periods and populations separate. Each case is fictional. No site, budget commitment, personal experience or service decision is represented.

Preserve an initial prediction, a calculation trail, a corrected attempt, a chart or table and a one-minute defense. Complete each track without referring to previous reports. Use whole counts and exact money throughout. Leave outcomes blank on infeasible choices, with an explicit feasibility flag. Record a real zero when a feasible option has no activity. Check the source keys before joining tables.

## 49 · HF-05 · How frequently must a district promise hold?

**Input schema.** In `HF-05/inputs/districts.csv`, `district` is the unique district key. `capacity` is the upper limit on weekly slots. `visit_usd` gives dollars per slot. `staff_h` gives staff hours per slot. `setup_h` is a one-time charge in hours in each week with any slots for that district.

**Build two output tables.**

- Record each decision using `budget_usd, teaching_h, floor, lost_h, window` as controls. Include feasibility, week-one and week-two A/B/C counts, hours, weekly spending, total slots, combined spend, loss versus floor zero, number of district-weeks short of the weekly floor and the largest shortfall.
- For the frontier use teaching hours, time lost, floor, window and minimum equal weekly cap as keys. Record best two-week slot count and district allocations. Keep the first feasible cap and each cap at which the best total increases.

1. Predict how the accounting window will affect continuity. Test weekly budgets of $500, $800, $1,400 and $2,200. Begin with 16 staff hours each week, reserve 0, 3 or 6 hours for teaching each week and remove 0 or 3 further hours in week two only.
2. Enumerate whole slots from zero through each district's weekly limit. Compute costs and hours independently. Charge each active district's setup once. No transfer of resources, unused budget or setups across weeks.
3. Construct ordered pairs of weekly plans. Each week must fit its own spending and time limits. Try a per-district floor of 0, 1, 2 or 3 slots. The weekly rule tests both weeks separately. The fortnight rule requires twice the floor per district over the fixed pair of weeks.
4. Among feasible pairs maximize total slots, then maximize the smallest district-week allocation. Next minimize combined spending and then the absolute difference in weekly slot totals. Break remaining ties by progressively larger A, B, C counts in week one, then week two.
5. Rebuild the full decision table. Calculate slots lost against floor zero with the same other controls. Build the frontier from each admissible pair's higher weekly cost, including costs outside the four fixed budgets. Plot both windows for floor two with three teaching hours and each week-two loss.
6. Independently check the $1,400 cap, three protected hours and floor two. Repeat at $800 and floor one. Verify every weekly constraint and inspect individual district-weeks even if the block passes.
7. Explain what a manager could promise from a fixed two-week total. Distinguish a bookable slot from evidence of an attended visit. Identify what evidence is missing.

## 50 · HS-01 · When can a phase begin?

**Input schema.** In `HS-01/inputs/phases.csv`, `phase` is the unique sequence number and `name` labels the milestone. `capital_kusd` is a one-time purchase and `annual_kusd` is a recurring commitment starting the next year. All cash amounts in this track use **thousands of dollars**.

**Build a ledger and a summary.** Key each scenario by `base_kusd, dip_kusd, timing, policy`. Add year to the ledger key. Record opening, receipt, recurring payment, cash before capital, pending phase, required cash, action, restart gap, capital paid, closing cash, next annual obligation and gap to reserve. Summarize phase years using zero for any unfunded phase. Record total five-year receipts, years below reserve, year-five obligations, closing balances for years five to seven, stress gaps and the separate prolonged-loss boundary.

1. Predict how the timing of a loss affects a sequential investment plan. Start at zero. Cross annual base 40, 60 or 85 with dip 30 or 40. Apply the full dip in years 2 and 3 for early loss, in years 4 and 5 for late loss or half the dip in every year from 2 through 5 for level loss.
2. Each year credit the receipt and pay existing annual obligations. Consider only the first unfunded phase. Permit at most one purchase in any year. A delayed phase is reconsidered the following year.
3. Compare Run, Buffer and Bridge. Their required cash is the next capital cost plus 20 plus a multiple of all annual commitments after that purchase. The multiples are 0, 1 and 2 respectively. Purchase at equality. The reserve and extra buffer stay in the balance. A negative close represents unmet funding.
4. Fill years 1 through 5 for every combination. Reconcile closing cash to cumulative receipts less capital and actual annual payments. Count each closing below 20. Report the extra cash needed at any deferral. Use zero for a gate when no decision remains.
5. Freeze the funded portfolio for years 6 and 7. Use zero receipts, no additional capital and unchanged annual commitments. Record both reserve gaps and the smallest one-time top-up needed at the start of year 6 to hold both closes at or above 20.
6. In a separate exploratory extension continue the same stress. Calculate the number of complete years after year five preserving 20, the first breach year and its close. Cross-check by repeated subtraction. Treat an existing year-five breach separately. If there is no recurring obligation and the reserve holds, record no finite crossing.
7. Compare all loss timings for base 60, dip 40 under Buffer. Defend the cash gate and identify information needed to judge the value of the service itself.

## 51 · HS-04 · What is a backup hour worth?

**Input schemas.** The service table `HS-04/inputs/calendar.csv` contains `provider, zone, day, start, end`. Hours are whole local hours from start inclusive to end exclusive. `Current` labels existing hours. In `HS-04/inputs/partners.csv`, `provider` is the unique candidate key and `usd` is the price in dollars per contracted offer. Multiple calendar rows can belong to one offer. Only candidates are priced.

**Build three output tables.** Map existing and candidate coverage using end cutoff, zone, day and hour as the key. Record a separate state ledger keyed by end cutoff, stress, contracted offer, provider removed and shared closure. Preserve additions by zone and simultaneous priority total. For the selection table use `end_hour, budget_usd, stress, zone_floor` as controls. Include feasibility, selected partners, price, listed additions, listed priority hours, guaranteed priority hours, each priority zone's minimum and cost per guaranteed hour when positive.

1. Draw one cell for each zone, weekday and hour. Use both end cutoffs 20 and 21, dropping starts at or after the cutoff. Mark Current first. A priority zone has at most one distinct usable Current hour.
2. Enumerate every candidate subset including the empty offer. Pay each contracted price once, even during a cancellation. Compare caps of $240, $300, $450, $510, $540 and $750.
3. Test four stress families. Listed uses the normal calendar alone. Provider permits normal service or the loss of one contracted provider. Closure permits normal service or removal of partner slots starting at or after 19 on Tuesday. Both crosses all permitted provider and closure states. Current remains unchanged after applying the common end cutoff. No replacement purchases.
4. Union surviving partner hours at the cell level. Subtract Current before counting new hours. Track each zone separately and compute the smallest simultaneous priority total over the allowed states. Test floors of zero or one **new** hour in every priority zone in every state.
5. Among affordable feasible offers maximize guaranteed priority hours, then listed priority hours, then listed additions across all zones. Next minimize committed cost. Break any tie by alphabetical order of contracted names sorted and joined by a plus sign. Use None for the feasible empty offer. Leave the cost ratio blank when the guarantee is zero or the choice infeasible.
6. Independently test the $510 and $750 caps at cutoff 20 under provider and combined stresses. Compare the minimum of the simultaneous total with the sum of individual zone minima. Explain when counting overlap twice would change a conclusion.
7. Write a proposed measurement agreement naming an accountable role, metric and escalation trigger. Explain what the service hours can establish and how one would separately measure delivered service and community reach.
