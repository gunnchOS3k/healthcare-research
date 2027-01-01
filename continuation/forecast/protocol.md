# Two synthetic audit designs · 27 December 2026

Frozen before generating results. No real medical inputs or model for decision use. The fictional events only test administrative timing and forecasts. Complete every declared scenario once. No post hoc tuning. Keep zeros, negative gaps and all scheduled service days. Missing held-out days, repeated keys and invalid outcomes stop execution.

## AI-02

Build 300 days with ten simulated departures daily. The artificial binary event is a second administrative record within 30 days. Compare a smoothed frequency model with access to the queue band at departure to an intentionally invalid model that also uses the later reconciliation flag. The flag is set at day 31 using subsequent information and is never available at the decision. Generate two equally likely bands with event chances 10% and 30%. Add ten percentage points after day 230. Simulate the future flag with 90% sensitivity and 10% false positives to expose circular evaluation.

Train through day 120. Exclude days 121–150 to allow event observation. Day 151 begins after training flags have been recorded at opening. Score days 151–230 and 231–300 separately. Fix predictor estimates as (events+1)/(records+2) in each training cell. No updates. Report mean squared probability error, overall forecast minus observed share, and size-weighted absolute calibration error using five or ten equal-width bins, lower edge inclusive. Save calibration points. The second window tests drift. These scores have no diagnostic interpretation.

## AI-03

Independent synthetic area series of 196 days. Each area has 28 initial days, a first evaluation of 84 days, then a separate final evaluation of 84 days with altered volume. Freeze next-day rules for both windows. Compare prior week and mean of up to four preceding scheduled same weekdays. Use only past actuals, updating after each measured day. Four areas have unequal operating days and scales. For each area-window-rule report fraction of open days with actual strictly above forecast and sum positive shortfalls in visits. Ties do not count.

Compute Wilson 95% limits using 1.96 assuming independent days. Also resample whole weeks in paired-area blocks to preserve within-week association, using 1,000 replacement draws of 12 weeks. Sort resampled frequencies and take positions 25 and 975, one-based. Seed 12003 for both windows. Compare rank by largest frequency, then rank by largest lower block limit, alphabetic tie-breaks. Interpret cautiously with 12 weeks, sparse days and changing trends. This design tests uncertainty and denominator dependence, not fairness of individual treatment. No external calibration or human evaluation.
