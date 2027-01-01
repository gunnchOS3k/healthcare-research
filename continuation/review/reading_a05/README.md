# A05 • How much of a budget request is counted twice?

Private arithmetic check · 1 January 2027 UTC · [Design](design.md) · [Publisher restrictions](routes.md) · [Public evidence](sources.md) · [Paired choices](results/paired.csv) · [Practice](learn.md) · [Key](answers.md)

**Use the gain from the second approval only after accounting for the first.** In the original HF-01 base path, capital relief alone opens a $30,859.08 purchase. Operating relief alone opens an $18,610.60 subscription. With both permissions the best investment is still worth $30,859.08. Adding both standalone gains would claim **$18,610.60 twice** because the contracts are alternatives. These are five-year discounted modeled values, with no assertion of money received or real purchasing authority.

## Read four existing decisions together

The [historical budget](../../../projects/HF-01/results/budget.csv), lines 8–19, separates gross charges from offsets. Subscription requires $5,000 now and up to $34,000 annually, including training. Purchase needs $88,000 now and up to $12,000 annually. The $30,000 subscription fee alone misses the first-year $4,000 training obligation.

| Key | Capital | Gross annual | Eligible beyond manual |
| --- | ---: | ---: | --- |
| LL | $70,000 | $30,000 | Neither |
| HL | $90,000 | $30,000 | Purchase |
| LH | $70,000 | $35,000 | Subscription |
| HH | $90,000 | $35,000 | Both |

Take these four saved choices under one path. If P and S are the positive parts of the two reported offer values, LL is zero, HL is P, LH is S and HH is their maximum. The sum of the two gains measured from LL exceeds the combined gain by **min(P,S)**. The gain from raising capital after annual relief is max(P−S, 0). Reversing the order makes the second gain max(S−P, 0). Either sequence ends with the same feasible value. The larger standalone gain identifies a priority only when comparing modeled value alone. The requested authorizations differ in size, duration and opportunity cost.

**A single changed control reverses that priority.** In the [extension](../../finance/results/HF-01.csv), use first-year uptake 50%, subsequent uptake 80%, zero delay and 55% conversion. Subscription performance is fixed. Match the four source lines in LL, HL, LH, HH order, counting the header.

| Purchase downtime | Source lines | Higher standalone gain | Lower standalone gain | Capital after annual relief | Annual after capital relief |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0% | 330, 332, 331, 333 | Capital $30,859.08 | Annual $18,610.60 | $12,248.48 | $0.00 |
| 10% | 346, 348, 347, 349 | Annual $18,610.60 | Capital $15,128.64 | $0.00 | $3,481.96 |

At 10% downtime, an executive considering a capital request after securing annual relief should ask what extra outcome justifies that request. The saved values show no additional return from granting it within this single choice. A separate need for capital elsewhere, different costs of approval, service quality or multiple simultaneous purchases would require a different comparison.

## What matched

* [Historical grid](../../../projects/HF-01/results/grid.csv). All 252 records were checked. Each of 42 settings had two operating limits and three capital limits. The 84 rows at $88,000 duplicate the permissions and choices at $90,000. The paired audit keeps the latter. Capital relief had the larger initial gain for 21 settings and neither helped for 21. In 19 settings both standalone gains were positive. The largest overlap was $73,018.10 at lines 22, 106, 43 and 127.
* [Extension grid](../../finance/results/HF-01.csv). All 384 records matched the [board results](../finance/results/board.csv) on case, chosen option, eligible alternative and signed purchase advantage. Of 96 matched groups, annual relief had the larger gain in 43, capital in five and neither helped in 48. Both gains were positive in 36. The largest overlap was $62,303.82 for lines 334–337 and 350–353. These frequencies describe a chosen grid. No probabilities, sums of returns across settings or forecasts.
* [Named cases](../../../projects/HF-01/results/decisions.csv). All 21 option records matched historical eligibility, value and choice. Four groups overlap across grids on both uptake paths, timing and conversion. Their 16 matched decisions agree. The historical slow path slows both offers, while the extension keeps subscription fixed. Do not pool the grids or interpret the shift in counts as a causal result. Arithmetic uses recorded cents. An exact difference rounded afterward can differ by a cent.

## Evidence that changes the review

The [public record analysis](sources.md) traced a Sheffield EPR business case from projected funding to subsequent reports. An overall £2,481,633 capital margin coexisted with a £179,979 first-period shortfall before supplemental funding. The reported nominal income and expenditure totals imply 92.694212% benefit realization for balance at unchanged cost. The return presentation includes noncash benefits and leaves a £939,714 difference under a simple three-deduction check. Resolve its adjustment definitions before relying on that figure. A later EPR capital increase had separate authorization. None of these quantities calibrate HF-01.

The selected US study gives three hospital-year totals. The [calculation log](results/printed.csv) retains the third total found in Methods after the first arithmetic run. The [older review](../finance/README.md), [conversion bounds](../finance/thresholds/README.md) and [paid-time audit](../finance/benchmarks/README.md) remain unchanged. This check evaluates mutually exclusive budget gains on existing records. It establishes no conversion rate, contract performance, purchasing recommendation, external validation or submission eligibility.

## Verify locally

[Calculation code](verify.py) · [Independent checks](test_reading_a05.py) · [Eight test results](tests.txt) · [Local freeze time](freeze.txt). Run in this directory with the retained private tree and standard Python. Test discovery rebuilds the two audit files temporarily. Running the verifier directly replaces only those two derived files here.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B verify.py
shasum -a 256 -c checks.sha256
~~~

**Human decisions remain open.** Verify actual approval scope and dates, costs of funding and competing uses, invoice terms, current service alternatives, clinical and operational constraints, migration, staffing and verified cancellation of paid time. Check the public-source discrepancies, provenance of the old fictional inputs, authorship and prior distribution. SMDM's restrictions on prompt-generated data and submissions remain unresolved for the historical material. No new scenario, case observation or journal text was produced.
