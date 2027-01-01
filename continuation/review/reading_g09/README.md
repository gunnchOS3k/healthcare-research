# Should a committee pay $15,000 more for a 43-unit lead?

**G09 • CP-02 • private exercise, 1 January 2027 UTC.** [Original comparison](../benefit_overlap/README.md) · [source checks](sources.md) · [venue holds](routes.md) · [pre-run design](design.md) · [corrections](amendments.md)

**Defer the premium in the exercise if a demonstrable gain is required.** At 3,000 slots per site, A+C costs $90,000 and credits 4,707 units of household weight. B+C costs $75,000 and credits 4,664. The exact historical model still favors A+C for maximum reach. Survey uncertainty allows a tie. No actual households were served, and the model assigns no value to the funds left over. A committee prioritizing the point estimate could still choose A+C.

## Reconstruct the arithmetic

1. Subtract the three existing catchments. Keep one planning unit per estimated household without a vehicle. Use the original daytime 30-minute model. The current sites account for 3,283 units of estimated weight. The 201 populated tracts in the three counties have 18,435 units in total. All prices, limits and locations are fictional.
2. Include C in both plans. C covers 1,707 incremental units. A shares none with C and has 3,901. B covers 3,055, but 98 are already in C. With C below capacity, compare the smaller of A and capacity to the smaller of 2,957 and capacity. The point comparison is tied through 2,957. A+C wins by one at 2,958. [Check 24 capacity settings](capacity.csv).
3. Ask whether the 3,000-slot limit exceeds the B-only weight, where B-only here means outside C. The difference is +43. Its approximate 90% margin is 415.65 units, giving −372.65 through +458.65. This statistic allows negative values. It measures slack before applying the capacity limit. Negative slack alone does not mean A+C loses. [Matched survey estimates](bounds.csv).
4. Combine the simultaneous component ranges. At 3,000, A has enough estimated weight to fill its slots throughout the rectangle. C remains below the limit. B outside C could fill its slots too. The resulting gain ranges from 0 to 580.70 units. This conditional envelope is distinct from the uncapped slack interval. It covers neither travel error nor partner performance.

## Why two ways of carrying uncertainty differ

The [original three-component check](capacity.csv) cannot establish a strict lead at any tested limit. Its lower bound for A and upper bound for B outside C overlap. After seeing this, the [paired extension](paired.md) compared their difference directly. Shared weights cancel. The estimated difference is 944, with a simultaneous lower bound of about 143. The upper bound for B outside C is 3,494.70. The [paired check](paired.csv) therefore supports a positive gain at the six grid limits from 3,500 to 4,000. At 3,500 the guaranteed difference **within that rectangle** is only 5.30 units. This second result is exploratory. It cannot justify 500 extra slots, prove a return on investment or select a real partner.

## Reproduce and challenge

Run `python3 -B -m unittest discover -v` here. Nine tests reconstruct the historical totals, independently enumerate ways to allocate overlap, test the component bounds and rejected data errors, and check all output bytes. Run `python3 -B compare_g09.py` and `python3 -B paired_g09.py` to compare without overwriting. For a fresh copy without outputs, use `python3 -B compare_g09.py --write` followed by the paired check. Only Python's standard library is needed. [precision.csv](precision.csv) contains diagnostic variance arithmetic on nonlinear estimates. Do not use it to attach a confidence interval to a selected maximum.

**Defense prompt.** Why can the interval around 43 include negative numbers while the first envelope begins at zero? Give a price-sensitive decision under the original inputs. Identify a condition outside the survey that could reverse it. **Answer.** One statistic subtracts an uncapped count from 3,000. The other compares two capped allocations. A lower-cost tie favors B+C, and a 44-slot loss at A would give B+C an outright lead under the original point counts. Actual hours, capacity, geography, repeat visits and uptake need separate evidence and community review. No decision has been authorized.
