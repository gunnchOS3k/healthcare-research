# Academic center · How much can be committed before settlement?

[Committee memo](memo.md) · [Practice packet](Practice.zip) · [Seven-step challenge](learn.md) · [Instructor key](answers.md) · [Frozen design and policy checks](design.md)

**The payment trigger changes the staffing decision without changing any room or audit events.** With office posting required by 16:00, two banking days to settle and $2,400 of additional reserve, committing the full $600 workshop deposit leaves the regular office as the only eligible option under linked room release. The same extended plan that fits with earlier arrival-based funding requires as much as $2,526 if actual payment follows posting. Reducing the deposit to $474 or postponing it would keep extended coverage feasible across the development streams.

## Reconcile a run

1. Use the **linked** gate, **relief** plan and **seed 0**. The [inherited desk history](../desk_window/results/daily.csv) starts with $1,145 and $1,074 in charges. [Intake day records](../intake/results/days.csv) add four funded days. [Operating counts](results/operations.csv) combine them without repeating the opening expense. Operating days are one-based here. The inherited desk ledger starts at zero.
2. Check the [simulated events](results/events.csv) against [individual receipts](results/receipts.csv). Apply one term to all visits. The same ID repeats across payment alternatives. Each receipt is $100. A term's trigger is the arrival proxy or office post. The acceptance day accounts for cutoff and weekends. The credit day controls cash.
3. Follow [daily balances](results/balances.csv) through the last receipt. Before and close are balances without a deposit. Before600 and close600 include the deposit from day 3. Trigger unpaid counts eligible but unpaid events, including work awaiting a cutoff batch. Posted unpaid and paid unposted use completion status. These fields overlap and should never be added together.
4. Compare [all timing runs](results/streams.csv) by gate, plan, seed and term. Cost and settled exclude the optional deposit. Need0 and need600 are the maximum advances required, with no double counting of their subsequent repayment. The original charge schedule is the same for all terms within a run. The 30 new arrivals alone enter the placement wait mean.

## Decision evidence

[Choices](results/choices.csv) covers 84 settings. The development screen selected regular coverage 37 times, extended coverage 25 times and held 22 commitments. None of the selected options failed its own terms on the subsequent sample. The same arrival streams and operating plans recur across terms, so these counts are dependent. [Boundary table](results/limits.csv) gives 126 plan-specific ceilings, with blanks when even zero is infeasible. [Wrong-trigger replay](results/misclassification.csv) retains the choice made under booking terms and tests pricing against posting. It contains only combinations where a plan was selected, separately for each sample.

The earlier [intake model](../intake/model.py) supplies the event engine. This analysis reconciles 1,536 original runs and all 3,072 matching operating simulations in the earlier [reserve evaluation](../intake/evaluation/streams.csv), retaining only the 30-minute cart and the ordinary 45-minute cleaning rule elsewhere. It checks both legacy payment lags and [14 earlier reserve choices](results/controls.csv). The new payment layer overlays seven terms, giving 21,504 timing rows. Development uses seeds 0–255 and transfer uses 256–511. Detailed events, receipts and cash balances are retained for seeds 0, 255, 256 and 511. The full daily operating counts support all streams.

## Reproduce locally

Use the private continuation tree and standard Python 3.9 or newer with assertions enabled. Choose fresh names for regenerated files. Give the learner just the practice ZIP, which includes the operating inputs and no decisions.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py replay
diff -r results replay
python3 -B packet.py fresh.zip
cmp Practice.zip fresh.zip
shasum -a 256 -c proof.sha256
~~~

[Seven tests](checks.txt) passed, including byte regeneration, weekend and equality boundaries, duplicate rejection, ceiling checks and a constructed receipt before posting. The [separate verifier](independent.py) imports no simulation code. It checks 4,872 payment dates and 1,100 balances directly from the original two trace seeds and charges. It reconstructs every stream's receipt profile from daily counts and reselects all 84 choices. This independently checks the payment logic. It shares the underlying synthetic operations with the model. No independent human reproduction or external review is recorded.

All clocks, terms and thresholds are illustrative. The initial payment proxy, common rate, workshop deposit and fixed opening day are assumptions. Every audit finishes. The model omits denials, refunds, financing cost, holidays, actual booking records, subsequent workload and effects of a cash shortfall on service. A failing stream measures exposure under continued operation. No staff, service, payment or research commitment was made.
