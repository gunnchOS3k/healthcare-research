## VC-03 · When is a missing field actually checked?

1. **Predict.** Draw the time from day zero to a closed file. Which event can the reviewer observe?
2. **Read.** In requests.csv zero means missing. In repairs.csv order determines serial priority and days run from repair start to readiness. Complete files close at day two. Every prevented field is present from the start.
3. **Trace.** Pick one file with two missing fields. Start work at day two. For each field log readiness, due check and actual check. Use an interval of two days. A check on or after readiness closes the field. One round means a distinct repeat-check day for that file.
4. **Rebuild the comparison.** With unrestricted daily slots compare serial and parallel repairs, three intervals and no prevention or guaranteed capture of exactly one of the three fields. Serial launches the next repair on closure. Parallel closes the file at the latest field closure. Sum elapsed days from zero, checks and rounds.
5. **Work independently.** Apply design.md to a shared queue with calendar constraints. Keep deferred time as actual check day minus due day. Compare each preventive change to no prevention under that same schedule. Show channel totals separately.
6. **Challenge.** Check a field due on a weekend, a first check exactly at readiness and two checks due on the same file. Compare checks to rounds.
7. **Defend.** Explain the tradeoff between elapsed time and check volume. Which cost of prevention remains absent?

## VC-04 · Which party bears the next dollar?

1. **Predict.** Draw the gross loss split and a separate credit transfer. Predict whether a fixed transfer affects the next dollar.
2. **Read.** Each losses.csv row is a separate annual exposure. Use each band in terms.csv. The provider bears all dollars through lower, 0%, 20%, 50% or 100% of the band through upper and 0% or 20% above upper. The insurer takes the residual.
3. **Trace.** For one exposure above the upper threshold calculate each band. Repeat with one more dollar. Apply a cap to the insurer share and then transfer any credit from insurer to provider.
4. **Rebuild the comparison.** Cross the three bands with every middle and tail share using no cap or credit. Report both parties' averages and maxima, provider rank 18 and next-dollar allocation.
5. **Work independently.** Apply all cap and credit terms in design.md. Count a cap hit when gross insurer payment would reach or exceed the limit before capping. Compare provider burdens to the same uncapped split. Compute the fixed credits required for the two protection criteria. Plot the specified ordered values.
6. **Challenge.** Test the lower and upper boundaries and the dollar after cap exhaustion. Check gross and net sums against every loss.
7. **Defend.** Explain why a mean-based credit need not satisfy every scenario. Name the unavailable evidence for pricing.

## VC-05 · Which receipts fall inside the decision horizon?

1. **Predict.** Draw years zero through six and mark the decision boundary. Which cash flows could move across it?
2. **Read.** Use assumptions.csv and profiles.csv. A 1 indicates an active year. The same whole annual count applies in each active year. Conversion of the visit amount to receipts is 0%, 50% or 100%. Annual discount rates are 0%, 5% or 10%.
3. **Trace.** Choose a profile, count and rate. Log the outlay at zero, costs at each active year's start and receipts at year end. Discount a time-t amount by dividing by one plus the rate raised as a whole to power t.
4. **Rebuild the comparison.** At zero annual cost and no payment lag test every profile, conversion and rate. Compare the smallest whole annual count covering outlay with capacity. Also show total active-year count and net value at 40 and at capacity.
5. **Work independently.** Cross the extra costs and receipt lags in design.md. Compare two present-value ledgers, one through year five and one through final receipt. Solve thresholds without rounding intermediate values. Plot the requested counts.
6. **Challenge.** Test no active years and zero conversion. For each finite threshold verify coverage and test the preceding whole count. Count the final delayed receipt only when inside the chosen horizon.
7. **Defend.** Explain which assumptions would need confirmation before attaching financial meaning to a hypothetical visit count.
