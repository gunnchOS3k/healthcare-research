# A04 and G14 · Same employer, different job

**Internal overlap decision.** Keep one paired teaching package with two separate questions. A04 concerns which employee events can be identified from totals. G14 concerns the vacancy and hiring calendar conditional on two employees staying. Holding the number retained fixed still changes financial exposure, so G14 can ask a question beyond multiplying A04's departures by a price. Evidence for two standalone papers remains insufficient. Keep both IDs open for a human consolidation decision.

[Practice archive](Practice.zip) · [Seven stages](learn.md) · [Separate key](answers.md) · [Design before calculation](design.md) · [Comparative full-text notes](evidence.md) · [Live route and AI review](routes.md)

## A04 · Knowing both margins still leaves a choice of denominator

[768 settings](results/A04.csv) · [4,488 weighted tables](results/allocations.csv) · [32 hypothetical survey checks](results/item.csv)

The original voluntary exit count has no explicit employer boundary. Assume for this exercise it counts employer departures. Staff staying with the employer can still change position. Suppose ten staff change positions in each unit, with ten moves in each overtime group. Keeping the same counts, assign those moves differently across the four cells. All outcomes below compare higher minus lower overtime departure rates in percentage points over 90 days.

| North high-band moves | North job gap | South job gap | Both bands 50% North | Both bands 75% North |
|---:|---:|---:|---:|---:|
| 0 | −11 | +9 | −1 | −6 |
| 9 | +0.25 | −2.25 | −1 | −0.375 |
| 10 | +1.5 | −3.5 | −1 | +0.25 |

The pooled job gap remains +2.6 points in all three examples. The employer gap under either common mix remains −1. For a target workforce with 75% North representation, the same known margins support **opposite directions** for job departures. The equal weighting cancels the unknown allocation under this particular symmetry. It does not resolve the question for a different target.

Select moves per unit, high-band moves overall and North weight. The witness columns give the number x of high-band moves in North attaining each extreme or a tie. The tie marker −1 means exact equality cannot be attained. The interval alone cannot establish a tie with integer data.

The separate survey calculation asks what would happen if 17 or 33 of the 65 employer departures had an affirmative classification. Those hypothetical counts identify a strict direction under the earlier employer definition. Adding just one unknown internal mover in each unit leaves both directions possible under the job definition. Missing responses and joint classifications remain unresolved. Neither an exhaustion item nor departure establishes burnout. No individual histories were reconstructed.

## G14 · The same retained employees can leave a replacement bill

[1,008 policy rows](results/G14.csv) · [336 matched contrasts](results/matched.csv) · [Weekly vacancy ledger](results/calendar.csv)

Keep B and D with the same employer. Compare both staying in their posts against B moving into vacant A while D stays. For a six-week recruitment cycle, 40 shared relief hours, 40 training hours per new hire and per internal transfer and a $16,000 upfront charge, the week-52 reference is $66,100. The two transfer cases differ only in whether the external hire due for A can fill B on the original date.

| Policy | Avoided employer exits | Avoided job exits | Cost before program | Net after program |
|---|---:|---:|---:|---:|
| Stay | 2 | 2 | $45,500 | +$4,600 |
| Reuse hiring process | 2 | 1 | $47,300 | +$2,800 |
| Restart hiring | 2 | 1 | $52,900 | −$2,800 |

Restarting adds a $3,200 recruiting charge and 80 agency hours at $30, turning a $2,800 surplus into a $2,800 shortfall. The earlier recruiting fee for A remains in each ledger. In 104 of the 208 matched settings covering the stipulated price under stay, restarting changes the sign to negative. This counts scenarios, many with shared schedules. It gives no probability that a program pays for itself.

Select source, destination, second retained post, weeks to hire, weekly relief hours, transfer training hours, price, last included week and policy. Staffing premiums cover all eight posts jointly. Separate training charges neither consume relief hours nor alter vacancy lengths. The ledger lists post IDs assigned to the internal pool and agency each week, with prices applied outside that ledger. The two avoided departures are conditional on the entire policy. The file includes no observed preventability, job suitability, worker benefit, discounting, service loss, contract evidence or payroll data.

## Human decisions and limits

[Earlier totals](../workforce/README.md) and [partial identification](../workforce/linkage/README.md) remain unchanged. No economic inputs were joined to survey totals. Further evaluation requires an approved, time-ordered measurement design, verified outcome definitions, actual hiring and transfer costs and a justified target workforce. Establish any manuscript overlap and distribution history and human contributions independently. The [JHM instructions](https://journals.lww.com/jhmonline/pages/informationforauthors.aspx) could not be verified at title level. Both outlets remain on hold. Only private exercises and an AI-use record were prepared.

## Restart

With standard Python 3.9+ in this folder, keep the earlier source tree in place. Choose a fresh export path.

```
shasum -a 256 -c inputs.sha256
shasum -a 256 -c additional.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py fresh-output
```

The [primary ledger](results/controls.csv) matches 4,804 rows including historical limits, linkage bounds, previous vacancy costs and weekly paths. [Additional checks](extra_checks.md) match 489 earlier summary and sensitivity rows separately. This count includes repeated presentations of the same controls. [Tests](test_overlap.py) use an alternative move enumeration, integer survey comparisons and calendar edits against the baseline, including an equality boundary. They also rebuild all outputs and the answer-free packet. [Earlier grids](test_historical.py) · [Run log](checks.txt) · [Fingerprints](proof.sha256). Computational checks share a developer and do not establish independent human review.
