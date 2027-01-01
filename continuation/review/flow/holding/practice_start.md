# Independent reconstruction · A desk, a bay and a waiting area

Private, synthetic administrative exercise. Begin from a blank worksheet or program. Keep a prediction and save your work before comparing with the instructor. The packet contains the study plan and inputs only. It supplies neither the simulation nor any expected numerical outcome.

## Files

- **design.md** records the question, primary setting and scope. The earlier recorded comparisons it mentions are deliberately withheld here.
- **cells.csv** defines the four workload settings. The study draws a day once per setting and reuses it for all resource comparisons and waiting capacities.
- **requests_control.csv** supplies the independent opening-study stream for a control replay. Use unlimited waiting only. Keep these days out of the new comparison.
- **requests_new.csv** supplies the new study. Use all waiting capacities in each setting.

Each requests file contains one row per arrival with rate, day, ident, arrival, intake, uniform and mixture. Times are minutes. Preserve decimal precision. Ident is zero-based order within rate and day. Select rows matching the rate from cells.csv, then use the column named by shape **multiplied by scale once** for actual bay duration. The two columns are alternative unscaled stays for the same arrival. Do not add them or combine workloads. All days start empty with resources available at minute zero.

## Seven stages

1. **Predict.** Draw one desk, one bay and a waiting chair. Explain when another person can take the desk. Compare removing the chair with allowing unlimited places. Make a prediction for the primary case.
2. **Hand check.** Use three simultaneous requests in ID order. Give each five minutes of intake and twenty minutes in a bay. Each departure is followed by ten minutes of bay reset. Work through the three desk starts, bay entries, departures and resets for one desk, one bay, zero places and unlimited places. Apply a strict over-60 threshold.
3. **Record the clocks.** For day one of the new primary case, hold the request list fixed across both contracts. Record arrival, intake start, intake completion, desk release, bay entry, departure and reset end for every ID. Distinguish desk holding from time in the waiting area.
4. **Reconstruct.** Accept arrivals before minute 480. Serve arriving requests by time then ID and transfers by intake completion then ID. At a shared timestamp process all incoming arrivals, intake completions and reset ends before reusing capacity. Give existing queued transfers priority. No priority change, abandonment or delay after a free place appears. Keep a bay occupied until reset ends. Drain the full day.
5. **Verify.** In the control stream compare both contracts at unlimited waiting for each day in each setting. Save visit counts, the two paired differences and each contract's overrun. Separately reconstruct every new day. Verify that starts never precede arrivals, capacities hold, every ID exits exactly once, and departures by minute 600 plus visits remaining at that minute equal all requests. Track occupied desk and bay minutes, including holds and resets respectively. Overrun is the positive part of final reset time minus 600.
6. **Compare.** Total queue time is the time before intake plus the full interval from intake completion to bay entry. Do not count holding twice. Average over each day's requests. Compute the daily percentage with total waits strictly over 60 minutes. An empty day contributes zero to both measures. Subtract desk from bay within each day. For changes subtract the corresponding unlimited contrast on the very same day. Average days equally and use sample standard deviation divided by the square root of the number of days as the standard error. Use the critical value in the design. Retain full precision.
7. **Defend.** Classify a level as favoring the bay only if its upper minute limit is below −3, favoring the desk only if its lower limit is above +3, within the band if both limits are in [−3,3], otherwise unresolved. Flag a contrary tail if a favored bay has a lower percentage-point limit above +2 or a favored desk has an upper limit below −2. Never apply this rule to a change between conditions. Explain how the two endpoints could disagree and what the synthetic model cannot establish.

## Optional independent generation of inputs

For days 1 through 900, create four independent Python Random streams using seeds base + 4 × day + index. Use base 2027010100 for control and 140602700 for new. Index 0 handles counts, 1 handles arrival times, 2 handles intake times and 3 handles bay duration. Restart the streams for each rate, carrying them across all blocks within a day.

The three half-open blocks start at 0, 120 and 360 and end at 120, 360 and 480, with hourly intensities 4, 6 and 4 multiplied by rate. Generate a Poisson count by starting at product one and multiplying consecutive uniform draws until the product is at most the exponential of negative expected count. The count is the number of draws before the terminating one. Use that many uniform times in the block, ordered ascending. Assign service draws in that order. Intake is 12 plus 12 times a draw. For the same bay draw v, unscaled uniform stay is 30 + 60v and the alternative mixture is 40 when v is below 0.8 or 140 otherwise. Use unrounded binary floating point when checking the supplied files.
