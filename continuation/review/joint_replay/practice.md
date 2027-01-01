# Recover a decision from two short reports

Use only the two CSV reports and two source inputs supplied with this exercise. Work offline, privately. Both cases are synthetic. No person, institution or actual program is evaluated. Preserve your first answer before comparing with any reference. Treat an unavailable or repeated key as a failed reconstruction.

## 1. Scope the two questions

* **EX-01** asks whether an extra reset worker merits further budget study compared with an extra bay. The scheduled-pay ceiling and the realized-pay ceiling are both $3,600. For each demand × reset-duration pair, require at least one quarter of the extra-bay breach days to be within budget under the extra worker. Permit at most five new breaches per 100 days that occur under the extra worker only. Try zero and ten as sensitivity limits. Screen for budget exposure only. Do not choose a daily plan after observing arrivals.
* **HI-03** considers routing receiver disagreements to a reviewer. At most one eighth of all transformed windows may require review, shared misses must equal zero and at most one third of clean windows can be jointly flagged. Try a one-quarter shared false alarm limit, then return to one third and loosen review capacity to one third. The exercises have separate denominators.

## 2. Audit the reports first

Identify EX-01 rows by demand factor, plan and reset duration. Expect four plans for each of two factors and three durations. Identify HI-03 rows by receiver and transformation. Expect four receivers and seven transformations plus a total for each receiver. Check faulty = detected + missed and clean = false alarms + quiet clean. The total row is a sum, never an extra transformation. Save a list of any missing identities or invalid class counts before interpreting a zero.

## 3. Reason from marginal totals

Draw a 2 × 2 table. If a and b count events in the same n opportunities, let x be the number of simultaneous events. The remaining cells are a−x, b−x and n−a−b+x. Try every integer x that keeps the cells nonnegative. Use one table for EX-01 over-cap days, with the extra bay first. Use two for HI-03, one for misses among faulty windows and one for false alarms among clean windows. Count a disagreement when exactly one receiver is wrong. Add both classes to compute review workload.

For factor 1 at 10 minutes, do total payroll breach counts alone determine whether the alternative passes? For strict versus reconcile, first use only pooled error counts and then use transformation-specific counts. Ask if any single table satisfies all applicable limits simultaneously. Mark a forced pass if every admissible table passes, a forced fail if none passes, otherwise unresolved. Distinguish an unknown pairing from missing input.

## 4. Reconstruct the EX-01 keys

Read assumptions.json. Base counts and pay are under roles. A plan adds one unit of the named role except base. For each factor 1 and 1.25 and day index 0–99, start Python random.Random(9200000 + index). Reuse exactly the same visits across plans and durations within a day. Generate blocks starting at minutes 0, 120 and 360, ending at 120, 360 and 480, with rates 4, 6 and 4 per hour. Start the clock again at each block boundary. Draw U from random() and advance by −log1p(−U) × 60 / (rate × factor). If at or beyond the block end, move to the next block. Otherwise draw independent intake 12 + 12U and observation 30 + 60U in that order, then repeat.

Assign intake stations by first availability, ties by lowest number. Send completed visits to bays in intake-end order, ties by arrival index. At departure reserve the earliest free reset worker, ties by lowest number. Each used bay reopens after reset, including the final use. Fill freed bays in readiness order with waiting visits, tie by earlier departure then bay number. A visit waits before intake and after intake before bay entry. Take the mean wait per day, zero on an empty day, then average daily means equally.

Scheduled pay covers the staffed resources. For each intake station use its final intake end. For each bay and worker use final reset end. Add positive excess minutes past 600 for each staffed resource at 1.5 × role shift pay / 600. Exclude kits. Count days whose unrounded realized pay exceeds the ceiling. The separate split-model columns are outside this exercise. Compare linked mean wait, scheduled pay, mean overtime and breach count to the report. Compare counts exactly and means within half a sixth decimal place plus 10⁻¹¹.

## 5. Reconstruct the HI-03 keys

From clean.csv group device A–D by minute 1 + floor(seq / 10). Expect exactly sequences 0–119 per device. Each original time is judged against 3,000 + 6,000 × seq ms. For each group reset to the original before every transformation.

| Transformation | Truth | Operation |
|---|---|---|
| original | clean | Keep ordered rows |
| reverse | clean | Reverse the rows |
| converted | clean | Convert radians to degrees where needed, multiply all rates by 60 and label deg/min |
| mis_scaled | faulty | Convert radians to degrees where needed and relabel deg/min without multiplying |
| cycles | faulty | Relabel all rows cycles |
| swapped | faulty | Exchange the first two timestamps |
| slots | faulty | Replace positions 2 and 4 with identical copies of positions 1 and 3, indexing from zero |

The rows rule flags a length other than ten. The remaining rules flag missing or repeated sequence identities, bad units and clock residuals beyond their limits. Strict permits deg/s only, up to 50 ms. Reconcile permits deg/s or rad/s, up to 250 ms. Expanded additionally accepts deg/min by dividing its value by 60 and changing its label to deg/s before reconciliation. The receivers have no external source reference. Verify alarm counts by class and variant, including aggregate sums.

## 6. Pair the decisions and test the evidence

For EX-01, pair by factor, reset minutes and day. For HI-03, pair by device, minute and transformation across all six rule pairs. Repeat the screens with the actual intersections. Suppress a result if one side has a missing or repeated key, an impossible denominator, inconsistent intervention truth, or a changed input setting. In a separate scratch copy, remove one key and verify the stop. Restore it, then confirm that reversing file order preserves keyed decisions.

## 7. Defend the result

Show two four-cell budget tables with identical margins where possible, then identify what the matched observations establish. Explain how a workload limit and an error limit might each be attainable on their own yet incompatible together. Which missing information would you request before trusting either answer? Why can neither exercise measure human reproducibility, real financial results or receiver safety?
