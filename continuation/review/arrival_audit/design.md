# Arrival and availability audit · Private exploratory design

The original pilots and results were already visible. Use only the existing synthetic inputs. Freeze this plan before computing the new scenarios. Preserve the original studies and scores. Rebuild all five HI-01 audit rows, both original AI-02 tables and both original AI-03 tables. Use the original pilot protocols for those controls. No identities, clinical decisions, prediction service, fairness determination or real-world validation.

## 61 · HI-01 · What had reached the report?

Hold the six original appointment rows fixed, four booked. Require a unique encounter key among booked slots and a single received visit for that key with a positive elapsed time matching the recorded minutes. Normalize timestamp offsets to UTC. Assume visits become visible at end plus a uniform delay of 0, 1 or 60 minutes. Use inclusive May 2, 2026 UTC snapshots at 05:10, 10:45, 14:01 and 16:00. These are report clocks, never service dates for the denominator.

Compare unchanged records, omission of v2 from the visit feed, duplicate delivery of v1, a second claim on v1 in slot s4, an unknown key v0 in s4, and swapped encounter references for s1 and s2. Keep separate source truth for a retrospective field check after each scenario. A visible visit with an ambiguous ID or multiple claimants receives no credit pending review. A blank claim counts as no documented link. A nonblank unresolved claim is pending. It may be missing, late or invalid. Never use the original truth to tell these apart during processing.

Report imported positives, uniquely supported slots, traced minutes and a range for documented links on the booked denominator. For a fixed set of claim identifiers, allow at most one eventual supported slot per distinct pending key, and no additional links from blanks. This range describes possible link counts if pending claims can be resolved. It cannot guarantee true attendance. Withhold a point whenever pending claims remain. Count imported disagreements only on decided rows. Separately compare the received key and supported minutes against the original slot-to-visit assignment to reveal plausible swaps missed by aggregate checks. Preserve field lineage for all slots including exclusions.

## 62 · AI-02 · Training too early

Keep the fictional repeat administrative record within thirty days. The departure band is available at opening. The reconciliation flag is known on day d + 31 only. Preserve the original training through day 120, evaluation days 151–230 and 231–300, both grouping rules and five or ten bins for controls.

For the new comparison refit at opening on day 151 then every 7 or 28 days without resetting at the window boundary. Treat event labels as final at opening on departure day plus 31 or 45 days. The extra 14 days affect event labels only. Simulate five prespecified procedures.

1. **mature** uses the latest 90 fully mature days including the release boundary.
2. **drop** takes the previous 90 calendar days, dropping rows still awaiting final labels.
3. **zero** takes those same previous 90 days and enters pending labels as negatives. Flag as an invalid target definition even though the imputation itself is available.
4. **oracle** reads true labels for pending rows in that window. Mark these as unavailable training data.
5. **future** uses exactly the mature window but also groups by the future reconciliation flag at scoring. Mark every such prediction as temporally invalid.

Use one plus positive labels divided by two plus training count within each group. Record each fit's bounds, mature, pending, used, imputed and prematurely read training rows. Count each training exposure again at every refit, and distinguish that count from unique prediction rows. Evaluate all 800 early and 700 late examples in each schedule after full follow-up. Compute mean squared probability error, forecast minus observed share, record-weighted absolute calibration error over ten equal-width bins and a calibration plot at seven-day refits and 31-day label delay. No tuning or performance recommendations.

## 63 · AI-03 · Compare like schedules

Rebuild the original strict misses, forecasts and sensitivity intervals with the original seed. For the extension use all four areas, both 12-week windows beginning weeks 5 and 17, and the same rolling 1- or 4-week matching-weekday means updated after actual observation. Keep original histories. Compare all scheduled days versus only the weekday open in every area, the first day of each week. Exclude other days only from scoring. Do not add zeros for closed days. Preserve ties as nonmisses.

Compare all six alphabetically ordered pairs by left minus right miss share in percentage points. For each area also report open days, misses, summed positive shortage and an interval. To quantify weekly dependence, partition each window into fixed consecutive blocks of 1, 2, 3 or 4 whole weeks, starting at the window's first week. With B blocks sample B times with replacement from those blocks, using identical block indices for both areas. Compute exact multiplicities of resampled miss totals and paired gaps by repeated discrete convolution. Use nearest-rank 2.5th and 97.5th percentiles. Only quantile extraction is exact conditional on the artificial resampling distribution. No empirical coverage, independent-week guarantee or multiple-comparison finding is implied.

Separately omit each one of the 12 scoring weeks while retaining the original forecast histories. Record the smallest and largest paired gap and the number of deletions changing its sign, including changes to or from a tie. Plot a subgroup comparison of open-day and common-day scores with two-week block intervals. Interpret alongside group sizes and workload. This is an exploratory stability audit on synthetic administrative series.

## Checks

Require consistent source identities and positive denominator checks, explicit invalid negative controls, paired clock boundaries, count and probability arithmetic, independent direct resampling checks, original control comparisons and byte-for-byte temporary rebuilds. Preserve an answer-free practice package separately from the key. Real field semantics, data vintages, grouping, interpretation, calibration and independent human reproduction remain unresolved.
