# Practice decision • July 28 in the fictional calendar

## Try before revealing the answer

Work with seed 4100, shift path, primary reporting lag and the 100% budget. The four columns always mean Meadow, Harbor, Central and Market in that order. Use the [original calendar](../../../projects/AI-01/demand.csv) and [new paths](tables/paths.csv). Read the [design](design.md) first. Set aside all other output tables.

1. Locate target day 29. Write down the last date available to the team. Which recent low-volume observations are provisional? Determine which earlier rows form the frozen Monday budget.
2. For each service, sum the seven visible days before the target. Compare this with the seven days preceding each of the eight prior Mondays. Rank by absolute distance and take the three nearest, preferring the more recent Monday on a tie. Average the visible counts on those three Mondays. Keep the numerator.
3. Allocate Monday's ticket budget in proportion to those four numerators. Round down. Give the remaining tickets to the largest fractional remainders. Confirm the exact budget.
4. Only now open the day 29 demand row. Apply the two transfers. Calculate each area's raw shortage, the pooled minimum and the avoidable amount.
5. Explain whether a smaller system loss would establish that each service improved. Check the day against [example.csv](tables/example.csv). Repeat for the four-weekday rule and compare the distribution.
6. For a longer challenge, reconstruct the primary comparison from [seeds.csv](tables/seeds.csv). Restrict to shift, lag7low, 100 and all. Pair by seed. Subtract weekday4 from neighbors3 for low_short, high_short and avoidable. Check that the first two differences sum to the third for every seed.

## Worked key

**1. Timing.** July 28, 2025 is the first day of the transfer. At the end of July 27, only July 21 through 27 are provisional for Meadow and Harbor. Use floor(3y/4) on these seven dates. July 20 has already finalized. For the frozen budget use Mondays from April 28 through June 16 inclusive. The historical sums are 51, 88, 631 and 450. Their total of 1,220 divided by eight is 152.5. Half-up rounding gives 153 tickets.

**2. Forecast.** The three retained lags, in order of distance and recency, are 56, 7, 28 for Meadow, 28, 7, 49 for Harbor, 14, 7, 56 for Central and 49, 42, 21 for Market. Their count sums are 18, 25, 225 and 165. Each forecast divides by three. This common denominator cancels from the ticket proportions. Their numerator sum is 433.

**3. Allocation.** Divide each product by 433.

| Area | Numerator × 153 | Floor | Remainder in 433rds | Tickets |
| --- | ---: | ---: | ---: | ---: |
| Meadow | 2,754 | 6 | 156 | 6 |
| Harbor | 3,825 | 8 | 361 | 9 |
| Central | 34,425 | 79 | 218 | 80 |
| Market | 25,245 | 58 | 131 | 58 |

The floors sum to 151. Harbor and Central receive the two remaining tickets.

**4. Reveal.** Stable counts 5, 9, 87 and 61 become 11, 13, 81 and 57 after the transfers. These sum to 162. Positive gaps above the allocation are 5, 4, 1 and 0. The raw shortage is 10. The shared-pool minimum is 162 − 153 = 9. The difference is one ticket, also the idle ticket in Market.

**5. Comparator.** The matching-weekday numerators are 21, 38, 308 and 222. With the same budget their allocation is 5, 10, 80 and 58. The positive gaps are 6, 3, 1 and 0. Total and group losses agree on this date. Meadow and Harbor differ by one in opposite directions.

**6. All dates.** Average differences over the 32 seeds are +35.0625 low, −68.4375 high and −33.375 avoidable units. The daily shared-pool term cancels inside each paired comparison. The identity depends on keeping actual demand and budget identical across methods.

## Oral defense

* Why can the historical schedule look unusually good? The generator uses the same weekday levels and bounded deviations. It gives the frozen rule information about the structure of synthetic demand.
* Why not make every recent count final in the backtest? A report revised after the forecast origin was unavailable when the ticket decision was made. Replacing that vintage answers a different question about a faster feed.
* Why report the low-volume denominator? The same absolute shortage has a larger relative impact when there are fewer total arrivals. These are fictional services with no information about protected groups or individual outcomes.
* What real-world assumption makes one ticket avoidable on day 29? The calculation assumes every ticket can be moved to any service before demand occurs. If staff skills or schedules prevent transfers, that lower bound may be unreachable.
