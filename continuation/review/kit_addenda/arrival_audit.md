# Independent reconstruction · HI-01, AI-02 and AI-03

Open the [seven-stage exercises and links to four source tables](lesson.md). For the baseline comparisons use the [historical pilot rules](pilot.md) together with the precise conventions below. Use the [extension design](design.md) separately. All records are fictional. Keep the source tables unchanged, work offline and save first calculations, negative controls, a second independent calculation and a short oral defense. No fitted results, operational recommendations or human evaluations are supplied.

## HI-01 · Linkage at a fixed snapshot

For the earlier controls use **3 May 2026 at 00:00 UTC** with zero feed delay. Include the imported numerator separately. Construct the linked cases by taking unchanged visits and setting the encounter on slot s4 to blank, v1 or v0 in three separate copies. Use an empty slot list for a fourth linked case. Compare identifiers only for booked slots. Use booked slots as the denominator, and state the reason whenever a rate cannot be calculated. Keep the nonreduced numerator and denominator. When the linked point is reportable, record disputed slot IDs in input order. Distinguish duplicate claims on a single visit from a repeated visit row. For the extension move to the May 2 snapshots in the design. Examine the original assignment only after fixing the received-data classification.

## AI-02 · Clocks and calibration

The original fit occurs at opening on day 151, with exactly 120 training days and 31-day label delay. Fit one rate per band or per band and future reconciliation flag. The latter is intentionally inadmissible at departure. Save the original estimates for both evaluation periods. Use the five- and ten-bin comparisons in the pilot. In the extension use ten bins and anchor the refit sequence at 151 through both evaluation windows, including a refit exactly on a scoring day. For each window count each applicable fit once in its training-exposure totals. A continuing fit can contribute to both windows.

For B bins use the integer part of B times the probability, capped at B − 1. Save only nonempty bins, with counts, mean predicted probability and observed share. Use the count-weighted mean of absolute differences across bins. Keep the separate signed overall difference and mean of squared individual errors. Round only the historical output comparisons to eight decimals. Event and flag columns are intentionally present to evaluate timing errors. Restrict their use to the stated procedures.

## AI-03 · Original weekly resampling

Week one starts on day 1. In each week Atlas is scheduled on its first seven days, Birch five, Cove two and Delta one. Each area retains its own earlier observations for one- or four-week matching-weekday forecasts. Start scoring at weeks 5 and 17, for twelve weeks each. A tie with actual demand is a nonmiss. Let n be the number of scheduled scoring days, k the number of strict misses, and z = 1.96. The original Wilson center is (k + z²/2) / (n + z²) and the radius is z times the square root of [k(1 − k/n) + z²/4] divided by (n + z²). Clip endpoints to [0,1].

Use **one** Python standard-library random.Random stream initialized with **seed 12003**. Create **1,000 draws** in order. In each draw call randrange(12) twelve times, retaining the resulting ordered indices from 0 through 11, with replacement. Generate this matrix once. Reuse exactly the same draw rows across both windows, all four areas and both histories. Index zero means the first scoring week of the current window. Do not reseed within the matrix or substitute a spreadsheet's default random generator. For each draw sum the selected weekly miss counts and divide by the original n. Sort the 1,000 rates before rounding and report sorted positions **25 and 975**, one-based. Preserve the daily forecasts and round the historical comparison outputs to eight decimals.

The extension uses exact block multiplicities, so no random stream is needed for its intervals. Keep historical fractions separate from extension percentages and percentage-point gaps. For the leave-one-week-out check remove only that week's contribution to the score, preserving later forecasts. Recompute the denominator.

## Optional source replay

The archived tables are the inputs. To check provenance only, the two source-generation seeds are distinct from the bootstrap seed. Each uses a fresh Python random.Random stream.

- AI-02 uses seed 12002. For each day 1–300 and ID 1–10, in that order, draw the band with randrange(2). Use a new randrange(100) below 10 + 20 × band + 10 × indicator(day > 230) for the binary event, then a new randrange(10) below 1 + 8 × event for the reconciliation flag. The flag day is departure day plus 31.
- AI-03 uses seed 12004. Each week draw one common inclusive integer from −2 to 2. Visit Atlas, Birch, Cove, Delta in that order with base demand 45, 12, 6, 3 and increments 2, 3, 2, 0 from week 17 onward. For each scheduled day i starting at zero add the common term, i modulo 3 and a fresh inclusive integer from −3 to 3 to the applicable base plus increment. Floor demand at zero. Continue through week 28.
