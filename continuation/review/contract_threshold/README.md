# A05 • When a cancellation misses payroll

Private arithmetic exercise · 1 January 2027 UTC · [Venue checks](routes.md) · [Local design](design.md) · [Results](results/limits.csv) · [Worked practice](learn.md) · [Checks](verification.txt)

**Three missed cancellations can overturn a $343.72 purchase lead if only purchase is exposed. A common deadline requires at least 89 misses to change the decision.** In the second case both contracts lose their advantage over manual work. A miss means one paid role on one shift occurrence with its full modeled cancellation lost. The numbers are minimum counts permitting a switch under the specified rules. They say nothing about how likely payroll exceptions are.

## One case, three clocks

Start at [choices.csv line 69](../finance/realization/results/choices.csv) with 60-minute cancellation blocks, both patterns aligned, $90,000 capital and $35,000 annual authority. Five-year incremental discounted amounts are $12,100.51 for purchase, $11,756.79 for subscription and zero for manual. The [annual controls, lines 34–35 and 38–39](../finance/realization/results/annual.csv), allow 250 purchased and 500 subscription hours of first-year offset. Both options offset 750 hours annually in years 2–5. Each year contains 250 paid occurrences.

| Treatment of missed offsets | First switch if purchase alone misses | First switch if both miss the same occurrences |
| --- | --- | --- |
| Irrevocable pay, launch year alone | 8 → subscription | None through 250 |
| Irrevocable pay, any year | 3 → subscription | 89 → manual |
| One annual interval later, include year 6 receipts | 54 → subscription | None through 1,250 |
| Same delay, stop counting after year 5 | 3 → subscription | 103 → manual |

See [limits.csv lines 422–433](results/limits.csv). Each row answers a separate conditional question. No year 6 contract fees or work are assumed. Delayed settlement requires a recoverable offset. If pay can never be reversed, use the irrevocable row. The model's annual time step cannot resolve actual monthly or biweekly deadlines.

**Why the boundary moves.** A second-year paid occurrence releases three cancellable hours for either contract. Losing its $150 offset costs $136.0544 in present dollars. With purchase alone exposed, two such misses leave $71.62 of its advantage, three leave a $64.44 deficit. A common loss removes equal value from both. In the first year the common loss actually costs subscription more. Purchase keeps its lead over subscription, but after 89 second-year misses its value falls to −$8.33 and manual wins. All 250 shared launch-year misses still leave purchase worth $195.75.

**A reporting artifact can change the decision.** If all offsets settle one interval later, the maximum purchase discount loss is $138,545.85 divided by 21. Its remaining value is $5,503.09. Under common exposure it also retains its lead over subscription. Dropping receipts past year 5 instead makes 103 delayed fifth-year offsets enough to favor manual. This is sensitivity to where accounting stops, without any extra operating losses.

## Reading and checking the files

Use the first eight columns of [limits](results/limits.csv) and [witnesses](results/witnesses.csv) to join. They specify block minutes, both work alignments, both authorities, years exposed, who is exposed and timing. A blank first switch means the decision survives every permitted subset. The prior and final margins compare the incumbent with the indicated challenger along a single worst-case sequence. The final two amounts show the incumbent and actual chosen alternative after those same misses. Witness copies count from 1 to 25 per year, shift and paid role. Trace dollars are rounded independently. Compute with full precision before adding.

For each eligible alternative, the sharp bound follows by exchange. Replacing any selected smaller loss in the incumbent's lead with a larger unselected loss cannot improve that lead. With at most a given number of misses, discard nonpositive losses. The shortest resulting sequence that overturns a comparison establishes the bound across eligible alternatives. This allows misses to concentrate on particular shifts. A real rule requiring clustered misses or fixed rollout dates could restrict the set.

Across 768 arithmetic settings, 516 start at manual and cannot be displaced by reduced benefits. Of the remaining 252, 100 permit a switch and 152 retain the initial choice. These are repeated stress settings of 64 old controls. They cannot be interpreted as risks, incidence, financial advice or procurement recommendations.

## What remains open

The [role and shift analysis](../finance/realization/design.md) determines cancellable blocks. [Payroll rounding](../finance/benchmarks/README.md) varies slack before cancellation. Here the original zero-slack controls remain fixed, and commitment changes whether or when the offset survives. The [approval overlap audit](../reading_a05/README.md), commissioning delay in [HF-01](../../finance/protocol.md), and renewal or expiration decisions in G12 use different constraints. This exercise does not establish external novelty.

The [earlier primary evidence review](../finance/benchmarks/evidence.md) distinguishes worked, claimed and avoided labor. See [Chan et al., Baseline measurement and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC4645715/) for the worked versus claimed distinction and [Piasecki et al., Methods and role table](https://pmc.ncbi.nlm.nih.gov/articles/PMC1560694/) for staffing attribution. Neither calibrates these deadlines. Human review would need approved aggregate evidence of when changes become irrevocable, which work can be reassigned safely, what amounts clear payroll, which delays are shared and whether the reporting horizon includes recoverable credits. Keep the existing hold on both publication routes and all institutional action.

## Offline reproduction

Run here, retaining the original relative directory layout. Standard Python only.

```sh
shasum -a 256 -c inputs.sha256
python3 -B run_a05.py
python3 -B -m unittest discover -v
shasum -a 256 -c audit.sha256
```

The build checks 252 historical pooled cases, 384 extension cases and their 384 board rows, 120 calendar entries, 32 exact annual rows, 16 offer valuations, 64 choices and 16 zero-gap benchmark controls before computing boundaries. The tests revalue each scenario in integer units, expand all 25 copies, check every challenger and replay each witness. The test rebuild uses a temporary directory. The hashes establish byte agreement only.
