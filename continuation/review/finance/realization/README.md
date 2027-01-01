# HF-01 / A05 · When can released time reduce payroll?

Private administrative simulation, 1 January 2027. Two fictional roles share a fixed overtime calendar. This is a worked sensitivity study of the [original five-year terms](../../../finance/HF-01/inputs.json). All shift assignments and cancellation rules were constructed for this exercise. These estimates cannot establish savings at a real site or support purchasing advice.

**The same hours by shift and the same annual hours by role can support different choices.** At $90,000 capital and $35,000 gross annual authority with one-hour cancellation blocks, both offers have positive five-year net present value if more of each shift's released time goes to the role scheduled for overtime. Reverse that allocation and both values turn negative. Purchasing leads subscription by only $343.72 when both match well.

## What changes the comparison?

The two options face the same calendar. Subscription has 50% first-year adoption, purchase 30% and both 80% thereafter. There is no delay or downtime. One unit equals six minutes freed from an eligible administrative task. In each of 250 shifts per year the two roles have 36 tasks apiece. All four paid overtime hours go to role A on odd shifts and role B on even shifts. Each role has 500 overtime hours annually. Each shift has the same number of released units across the two patterns.

In the aligned pattern, the role with overtime gets the larger share of released time, close to five eighths. Crossing the pattern exchanges the two roles' releases within each shift. Both maintain the same annual and per-shift margins. Different contracts can have different alignments. In each role and shift, the highest possible cancellation is the smaller of paid and freed time rounded down to a whole cancellation block. It assumes perfect use within the role and shift. No minimum staffing floor, notice window, cancellation fee or added implementation task reduces this ceiling further.

The table shows **conditional five-year values in fictional USD** when the same pattern applies to both offers. The last column applies both spending limits above. Manual has zero incremental value. Net savings never relax gross approvals.

| Constraint | Subscription | Purchase | Best eligible value |
|---|---:|---:|---|
| Prior annual assumption, 55% conversion | 18,610.60 | 21,430.51 | Purchase |
| Interchange roles within shift, 6-minute units | 73,018.10 | 68,123.73 | Subscription |
| Retain role and pool two consecutive shifts, 6-minute units | 73,018.10 | 68,123.73 | Subscription |
| Aligned, 6 minutes | 39,942.15 | 41,476.35 | Purchase |
| Aligned, 30 minutes | 32,863.64 | 33,207.36 | Purchase |
| Aligned, 60 minutes | 11,756.79 | 12,100.51 | Purchase |
| Crossed, 60 minutes | −42,361.67 | −42,017.94 | Manual |
| Aligned, 120 minutes | −30,456.91 | −42,017.94 | Manual |

The two relaxations coincide because each consecutive pair mirrors the role assignment. Their equality depends on the constructed calendar. Both allow all first-year released hours to displace overtime, exceeding the earlier 75% gross ceiling. They serve as optimistic checks outside that prior range. With one-hour blocks, aligned subscription and crossed purchase favor subscription. Exchanging the patterns favors purchase. The [complete choices](results/choices.csv) retain all four permission pairs and every joint pattern, including redundant controls.

### Where the hours go

At 80% adoption both options release 1,440 hours in each later year. Even perfect annual pooling could displace only 1,000 paid hours. Matching by role and shift leaves at most 900 hours aligned or 540 hours crossed. Whole-hour cancellation lowers those maxima to 750 or 500 hours. The aligned gap from 1,440 to 750 comprises 440 hours above annual paid overtime, 100 hours lost to matching and 150 to block size. The crossed gaps are 440, 460 and 40. Unconverted time may still have operational value. Assigning it a payroll benefit would require separate evidence.

### Relating the earlier thresholds

The [prior uptake analysis](../README.md) reports 24.0184% first-year purchase uptake to tie subscription under shared 55% conversion, full availability and the same 80% later uptake. At 30% uptake purchase leads by $2,819.92 before rounding the individual values. Subtracting the displayed cents gives $2,819.91. A single constant rate no longer describes the payroll model. With one-hour blocks the aligned purchase plan converts 250 of 540 first-year hours and 750 of 1,440 later hours. Aligned subscription converts 500 of 900 and 750 of 1,440.

At the fixed adoption paths, discounted cancelled hours divided by discounted released hours must exceed 47.0293% for purchase and 48.4930% for subscription to beat manual. Divide discounted cost by the dollar value of all discounted released hours at $50 per hour to obtain each break-even share. The aligned one-hour shares are 51.5299% and 52.6036%, respectively. Crossed shares are 31.4014% and 33.6816%. The break-even test alone does not rank two positive options.

The [regret audit](../thresholds/README.md) varied an assumed floor on gross conversion over 24 purchase paths. Its shared and separate minimax switches at both high authorities were 22.4265% and 48.4930%. The matching number for subscription above is also its break-even share. The earlier statistic concerns a worst-case choice over a specified set. Here the payroll shares are outcomes after caps, potentially different by offer and year. For example, crossed purchase cancels no first-year paid hours in the one-hour model. A positive uniform floor needs evidence that rules out such states. These constructed paths provide no empirical lower bound and no probabilities.

**Additional arithmetic check after the grid.** Holding everything else fixed, suppose cancellation fails on a few of the 250 first-year purchase shifts with one aligned hour each. Seven lost one-hour cancellations leave a $10.39 purchase advantage. Eight produce a $37.23 subscription advantage. This local comparison assumes no later change and both offers eligible. It is separate from the frozen grid.

## Rebuild or audit

Read the [local design](design.md), [input fingerprints](freeze.sha256), [freeze time](frozen.txt), [lesson](learn.md) and [separate key](answers.md). The timestamp and hashes support comparison on this machine. They do not constitute independent registration.

- [Calendar](results/calendar.csv) records all six ten-shift templates in six-minute units. Each ten-shift sequence repeats 25 times per year.
- [Annual flows](results/annual.csv) gives each year type, in hours per year. The row for years 2–5 describes one such year. The pooled cap is min(freed, paid). Matching and block losses come out of that cap. Avoided dollars precede all costs. The two diagnostic rules pool roles or paired shifts as labeled.
- [Values](results/values.csv) contains five-year discounted totals, unitless shares and net values. [Controls](results/controls.csv) matches both previous contract values within half a cent, both approvals and each choice for 16 comparison rows. Values are compared before rounding. [Choices](results/choices.csv) gives unrestricted values even for barred options, followed by permission flags, the best eligible choice and its value.
- [Nine local checks](checks.txt) include independent enumeration on small integer cells, hand-specified shift counts, full cash accumulation to year five, comparison of each generated value and choice, the first-year boundary and byte regeneration. [Source](payroll.py) and [tests](test_payroll.py) use only the standard library. Independent human verification remains open.

From this directory on Python 3.14.7 run the following. The last line is an optional fresh export requiring a new folder.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B payroll.py fresh-run
```

## What would establish local relevance?

Before using real information, obtain applicable permissions and confirm an accountable budget owner. With appropriately minimized records, reconcile paid overtime before and after deployment with released task durations by shift, role and timing. Check skill substitution, actual cancellable blocks, notice deadlines, wage premiums, minimum coverage, displaced work and distribution of workload. Evaluate alternative explanations such as changes in demand, vacancies and scheduling policies. Verify go-live, disruption, implementation costs, contract quotes, local price year and payment dates. Repeated shift templates omit uncertainty and interdependence. The model assumes fixed price and perfect substitution inside eligible blocks. This work resolves none of the earlier journal, human review, authorship or release gates.
