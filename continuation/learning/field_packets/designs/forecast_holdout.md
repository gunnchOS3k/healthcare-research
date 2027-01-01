## Calendar and forecast rules

Use inputs/demand.csv. The 175 consecutive dates run from 6 January to 29 June 2025. Each column after date counts fictional demand in one service. Preserve the order Meadow, Harbor, Central, Market. The first two form the low-volume group. Check dates for gaps or duplicates and each count for whole nonnegative values. Keep zero observations.

Predict separately by area at the start of each day. Take only the previous 63 days as visible at that moment. The lag7 forecast uses the observation seven days earlier. Mean7 averages the preceding week. Weekday4 averages days 7, 14, 21 and 28 before the target. For neighbors3 divide the 63 days, oldest first, into nine full consecutive weeks. Compare each of the first eight weekly sums with the ninth using absolute distance. Choose the three closest, preferring the more recent week on ties. Average the observations on the first days following those chosen weeks. Retain those lag choices for checking.

For historical practice use the first 63 rows as context and predict each remaining date with the four methods and final prior data. Separately extend the last training date by 56 hypothetical days using the half-up rounded same-weekday averages of the last 28 training days. In one extension add six to each low-volume area on days 15–28. In another add 20 to each higher-volume area on every fifth day starting at day 5. Score full periods and both extension halves for each extension separately. Record mean absolute error, total absolute error divided by total arrivals, mean forecast minus actual, fraction of observations with a shortfall and total positive actual-minus-forecast gap as a share of arrivals.

## Paired practice paths

Day one is Monday 30 June 2025. Freeze eight-week levels per area and weekday using days −63 through −8 inclusive relative to day one at offset zero. Use each weekday’s eight-count mean as a fifth, static forecast. Multiply the sum of those four unrounded weekday levels by 90%, 100% or 110% and round half up once for the daily whole-ticket budget.

Generate one 84-day stable path for each integer seed from 4100 through 4131. For exact repetition use a fresh Python standard-library Random instance per seed and draw one random() value u per day and area, in chronological and then column order. With r respectively 2, 3, 8, 6 add floor((2r + 1) × u) − r to the half-up rounded frozen area level for that weekday. Clamp below at zero. Create a paired shift path from the same draws. Only during days 29–56 inclusive transfer up to six units from Central to Meadow and up to four from Market to Harbor, limited by each source’s realized demand.

Start each path with the last 63 historical days. Compare two feeds. One uses final counts through yesterday. In the other the most recent seven completed days for the two low-volume areas show floor(3y/4), including the end of training when applicable. Older days show final counts. Recreate provisional views afresh at each origin from final history. Reveal the target only after fixing decisions. Never revise an allocation.

## Allocate and score

Distribute each budget proportionally to the four forecasts. If all vanish use equal weights. Floor each quota, then award one ticket each in descending order of fractional remainder until none remain. Rotate the tie priority daily through the original area order, beginning with Meadow on day one. Keep unrounded forecasts for error scoring. No ticket can move after assignment.

For each area shortage is positive unmet demand after allocation. Daily avoidable shortage equals total area shortages minus the positive part of total demand less total tickets. Compare each path’s cumulative avoidable shortage to weekday4, using method minus reference. The main comparison uses neighbors3, shift path, provisional feed, 100% budget and all 84 days. Retain both feeds, both paths, all budgets and methods, all days and three separate 28-day blocks.

Report paired means, extrema and wins, ties and losses by seed. Keep total arrivals, tickets, shortage, pooled shortage, avoidable shortage, absolute errors and low- and high-volume shortage differences. For each service and group use total shortages divided by total finalized arrivals, with undefined rates blank. Average absolute forecast errors over area-days. Record illustrative explanation scores of 0 for lag7, 3 for neighbors3 and 1 for the others. Preserve the seed-4100 daily decision trace under the main conditions. Paths are simulated alternatives with no claim of measured real-world forecast performance.
