# Two separate commitment exercises

[Practice problems](lesson.md) · [Worked answers](answers.md) · [Frozen design](design.md)

Both exercises are private and fictional. They use separate inputs. The evening visits have no relationship to vendor task volume, and the dollar amounts cannot be combined. These results establish neither a purchasing requirement nor a forecast of real demand.

## HS-02 · Would an evening schedule survive one lost week?

At $80 collected per evening attendance and $4,200 fixed each month, a two-switch weekly cap leads the tested options when at least one eligible daytime refill is available weekly. It produces at least 1,051 additional visits after any single closure, with a lowest annual contribution of $2,670 and exactly 52 displaced daytime visits over the year. The comparison assumes a refill costs nothing extra. Without refill capacity the selection changes to protecting all day slots. At $65 collected or $5,000 monthly fixed cost, no tested schedule meets both the contribution floor and displacement cap.

| Weekly switches allowed, one possible refill | Daytime visits lost | Annual contribution before closure | Lowest contribution after one closure | Lowest added visits | Within both limits |
|---|---:|---:|---:|---:|---|
| 0 | 0 | $1,600 | $300 | 1,014 | Yes |
| 1 | 31 | $2,660 | $1,310 | 1,028 | Yes |
| 2 | 52 | $4,070 | $2,670 | 1,051 | Yes |
| 4 | 156 | $3,760 | $2,410 | 1,025 | No |
| 30 | 229 | $2,890 | $1,540 | 993 | No |

**A positive year can still need interim cash.** At the selected two-switch cap and one weekly refill, losing week 27 leaves the smallest annual contribution. Losing any of weeks 18–21 produces the largest funding need, $2,690 from a zero opening balance. The contract remains fully payable and the daytime changes have already occurred in each closure scenario. A different cancellation policy could shift both results.

[100 policies](results/HS-02.csv) · [20 choices](results/clinic_choices.csv) · [Base months](results/clinic_months.csv) · [5,200 separate closure scenarios](results/clinic_closures.csv) · [Original queue](../../growth/HS-02/inputs/appointments.csv)

The four leading policy keys are collection per attendance, monthly fee, weekly refill capacity and weekly switch cap. The chosen policy maximizes its lowest net added visits among those losing no more than 52 daytime visits annually with annual contribution at least zero after every single closure. The original weekly floor assumes full operation and no displacement. The new minimum receipt also covers displacement and a worst-week closure. Week numbers refer to the supplied synthetic calendar. No outcomes were used to decide who gets a place. The 52-visit ceiling is hypothetical. The model does not reveal which individuals would lose access or whether unused daytime slots could actually be refilled.

## DH-02 · What happens when failed tasks need fallback service?

Compare equal volume over ten years with full setup and exit at every two- or five-year contract boundary. Under the original 90-day documentary test, A and B pass. At 400 tasks a year, five-year contracts and normal maintenance, the assumed scripted mix requires 120 fallback tasks for A versus 40 for B each year. At capacity 300 the cost ordering changes at about $32.3172 per fallback. A is cheaper below that price and B above. With only 40 fallback slots, B alone can cover 400 tasks. At 1,000 tasks and capacity 40 neither eligible offer covers the workload.

| Annual tasks | Fallback limit | Cost per fallback | Term | Least-cost eligible offer | Ten-year present cost |
|---|---:|---:|---:|---|---:|
| 400 | 300 | $25 | 5 years | A | $125,611.73 |
| 400 | 300 | $100 | 5 years | B | $153,297.07 |
| 400 | 40 | $25 | 5 years | B | $130,131.87 |
| 400 | 300 | $25 | 2 years | B | $160,932.26 |
| 1,000 | 40 | $25 | 5 years | Hold | — |

[216 comparisons](results/DH-02.csv) · [864 offer ledgers](results/vendor_ledger.csv) · [Original offers](../../transfers/DH-02/inputs/bids.csv) · [Evidence matrix](../../transfers/DH-02/inputs/evidence.csv)

The six leading keys are maximum document age, contract years, maintenance multiplier, annual original tasks, annual fallback capacity and unit fallback price. Hold leaves the selected cost blank. The tie price is shown only when A and B both qualify. A negative value means B is already cheaper at zero fallback cost and has fewer failures. Component display rounding can differ by a cent from rounding the exact total. The conditional cost of an excluded offer remains visible for diagnosis. Original script counts repeat as an assumption. The fallback always succeeds once and fits within the year if enough slots exist. No retries, volume discounts, price escalation or new proof at renewal have been observed. Actual performance, evidence validity, access and future terms remain unknown.

## Reproduce

The [frozen time](frozen.txt) and [source hashes](inputs.sha256) predate the extensions. [Controls](results/controls.csv) match all 16 original annual clinic rows, 192 months, 60 original weighted decisions and 240 bid comparisons. [Five checks](checks.txt) include independent queue filtering, all closure accounts, reverse discounted cash-flow calculations, incomplete evidence cases and a fresh byte comparison. The controls and current code share synthetic data and a developer. Independent human review remains open.

From this directory use Python 3.9 or newer and its standard library. Use a new path for a retained replay.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```
