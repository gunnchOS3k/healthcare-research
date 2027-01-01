# D02 and G09 • internal methods review

**Status.** Independent arithmetic implementation on the original 2020–24 ACS extracts and hypothetical locations. The same AI-assisted workspace supplied the prior analysis. No independent human review, real destination validation, mode observations or causal inference. Keep the original results intact.

Run `python3 -B run.py --output replay && python3 -B -m unittest discover -v` from this directory with Python 3.9 or newer. [Design](design.md) and [input hashes](freeze.txt) precede this extension. No original analysis module is imported. [Tests](tests.log) include integer enumeration, a second bound for a contested decision, nested cutoff checks and regeneration. During testing a hand expectation included a 9 km point at the 8 km cutoff. Correcting the test retained that point only in possible membership under movement. No report calculation changed.

## Source and denominator checks

[Source audit and Census method links](../../community/README.md) document earlier acquisition. [PH-01](../../../projects/PH-01/tracts.csv) and [CP-02](../../../projects/CP-02/tracts.csv) vehicle extracts are byte-identical. B08201 line 1 is total households and line 2 households without a vehicle. The [PH-02](../../../projects/PH-02/tracts.csv) B28001 household totals and corresponding margins, identifiers and coordinates agree for all 206 tracts. The analysis retains 201 populated tracts, 307,402 estimated households, 18,435 without a vehicle. Lake, Porter and LaPorte counts reconcile separately. Chicago remains descriptive only. The three estimated county centers match the daytime existing partner coordinates exactly after rounding.

The audit reproduces tract, household and no-vehicle counts for all twelve PH-01 scenarios, and base, incremental, duplicated and final counts plus cost across 144 CP-02 plans. It checks the selected labels for all 72 CP-02 budget and objective combinations. This establishes internal arithmetic consistency. It supplies no new evidence that the sites exist or can be reached.

## D02 • waiting and route uncertainty

[D02 table](results/D02.csv) uses a 30-minute cutoff. Short and long mean ten and twenty minutes waiting, and lost is the difference. At factor 1.25, short includes 40 tracts and long includes six. The 34-tract difference contains an estimated 19.375% of all households with conditional 90% margin 0.354 percentage points. That margin comes from recomputing the ratio in each [paired household replicate](../../community/replicates.csv) while holding the geographic mask fixed. Hubs were chosen with estimated household weights. This conditional calculation omits the resulting location uncertainty. The local replicate file supplies no B08201 no-vehicle variance estimate.

|No-vehicle counts at 1.25|Original|Count stress only|Count and route stress|
|---|---:|---:|---:|
|Car|17,636|16,955–18,287|16,540–18,287|
|Short|3,283|660–6,066|189–9,752|
|Long|462|85–853|78–2,085|
|Lost|2,821|575–5,213|66–9,002|

For loss at multiplier f the nearest grid distance d must satisfy 4/f < d ≤ 8/f km. This evaluates both waits on one trip distance. Membership is certain when the full shifted distance interval lies inside that band, possible when it intersects. Because shifts can vary by tract and counts are nonnegative, minimum weighted membership uses the certain set and maximum uses the possible set. Do not subtract separate marginal worst cases. Across multipliers 1, 1.25 and 1.5 the corresponding original losses are 5,531, 2,821 and 1,141. Longer waiting can only decrease reach by construction. Neither the absolute loss nor the route multiplier has been estimated from journeys.

## G09 • choosing before conditions are known

Each [route-specific result](results/G09.csv) deducts existing catchments and counts the union of newly covered tracts. Scores give either full weight solely to no-vehicle households, or full weight to them plus 0.25 to each other household. Efficiency divides by cost in units of USD 10,000. The limit is USD 90,000. Regret measures how far a choice could trail the best affordable alternative under the same household allocation. A zero indicates no strictly better challenger within that set. It does not establish uniqueness.

- Day, 30 minutes, multiplier 1.25 and wait ten. A+C maximizes estimated no-vehicle reach, adding 5,608 above the 3,283 baseline. B+C loses 98 duplicate counts. B alone has greatest estimated efficiency at 763.75 additional no-vehicle households per USD 10,000. Although A+C minimizes worst reach shortfall in this setting, B+E can exceed it by 4,110 under a shared count perturbation. This concerns weight instability and differs from [an individual site closure](../../extensions/people/README.md).
- The nominal and minimum-worst-shortfall decisions differ in 23 of 144 settings. Twenty-four rows have cutoff equal to waiting time with zero gains for every plan. Empty selection wins their tie-break. These counts describe a designed grid with repeated circumstances.
- Across the [24 decisions before route conditions are revealed](results/committed.csv), nine differ from the reference point choice. Daytime at 20 minutes with no-vehicle reach changes from A+C to C+E. The maximum shortfall falls from 3,573 to 2,999. At 30 minutes the same objective retains A+C, yet a 4,871 shortfall remains possible. These are bounds under stated assumptions, without a probability distribution over scenarios.

## Why the bounds hold

Fix each tract's household estimate n. The variable count x without vehicles can move one reported count margin in either direction, clipped to [0,n], with the original county totals fixed. No assumption of independent survey errors enters. A linear score has the form constant plus a sum of coefficients times x. Start at lower limits and add the remaining county total to the highest coefficient first until its upper bound, then continue. Moving one unit from a lower to an unsaturated higher coefficient cannot decrease the score. This proves optimality for integer counts. Negate coefficients for minima. The admissible set can be severe and is neither a joint confidence region nor a description of actual ACS covariance.

For each challenger subtract the incumbent's coefficients and constant **before** optimizing. Shared tracts cancel at equal score weights. Distinct costs can leave a nonzero difference for shared tracts under efficiency. Integer scaling uses the common multiple of fictional costs in USD 5,000 increments. The denominator converts the score back to reach or reach per USD 10,000. Ties in worst score use the nominal order at the given route, or at reference settings for commitment. Equal worst-case witnesses display one deterministically. The test also bounds a county score by pricing its fixed total at each distinct coefficient and maximizing remaining terms independently. The least such upper bound agrees with the constructed 4,110 advantage.

## Overlap and review decision

|Candidate|Distinct question to retain|Material that cannot count as separate evidence|
|---|---|---|
|D01 / PH-02|Which digital indicators change a limited outreach list? See [digital review](../access/README.md).|Same tracts, denominator and coordinates. No linkage of household vehicle, computer and broadband responses.|
|D02 / PH-01|What travel opportunity changes under a common waiting shift?|All daytime baseline hubs and vehicle counts recur in G09. Reusing that geography adds no replication.|
|G09 / CP-02|Which affordable new sites limit shortfall across plausible weights and hours?|D02's daytime ten-minute shuttle coverage is the starting condition. The same travel formula and thresholds cannot support a second independent access claim.|

Keep D02 and G09 linked as one methods package pending a decision on consolidation. Separate papers require distinct external validation. D02 needs dated origins, multiple departure times, route geometry, feasible connections, destination confirmation and comparison with observed times. The [prior timing screen](../../extensions/people/README.md) found a stop and provider address discrepancy. It cannot validate these hubs. G09 needs verified operating windows, capacity and cost data, independent priorities and new settings to test the committed rule. D01 needs separate indicator and decision validation. For all three, distinguish coverage from use, document prior public overlap and obtain human methods, ethics, authorship and outlet review before any submission.
