# A05 · Financial and Operational Evaluation of Emerging Healthcare Technologies

**Working protocol for a candidate manuscript**

Linked reference case [HF-01](README.md). The teaching results were available when this protocol was drafted. This document makes no claim of prospective registration, novelty, authorship or publication.

## Question

For a fictional hospital choosing how to coordinate bed availability, how do digital adoption, conversion of released time into avoided overtime, and spending ceilings change the preferred investment? A secondary question asks how much operational time can be freed while a contract still loses money.

## Design

Use a deterministic, incremental budget comparison from the hospital's perspective. Compare current manual coordination with subscription and purchase of a digital board. One observation is an option in one scenario over five years. The [inputs](inputs.json) are entirely synthetic. These scenarios do not constitute independent clinical observations.

The primary outcome is the highest five-year NPV among options within both gross budgets. Report the unconstrained ranking alongside it. Secondary outcomes include year-by-year cash flow, peak gross operating cost, capital shortfall, hours released, overtime hours removed and break-even conversion. Hold workflow effects equal across the two digital options to isolate contract structure. Use the [specified cash-flow rules](README.md#follow-the-money) and report all options, including negative and infeasible ones.

## Reference analysis and next test

The existing seven scenarios are exploratory demonstrations. The [comparison table](results/decisions.csv) and [annual ledger](results/budget.csv) document the model outputs. Validate by hand calculation, zero savings, equal budget boundaries, a binding overtime cap and a repeated run.

For an extension, freeze the design before executing a new grid. Cross two uptake paths (50% then 80%, 25% then 65%), conversion from 0% through 100% in five-point steps, three capital limits ($70,000, $88,000, $90,000) and two operating limits ($30,000, $35,000). The resulting 252 scenarios include duplicates of some reference settings. Identify the first feasible positive-value option as conversion rises and mark regions where no investment qualifies. Reconcile apparent switches with the continuous break-even calculation. Report the grid as conditional outcomes without interpreting cell frequencies as probabilities.

## Evidence and limits

- The [ISPOR task force report by Sullivan and colleagues (2014)](https://pubmed.ncbi.nlm.nih.gov/24438712/) informs the choice of decision maker, uptake scenarios, comparators and reproducible reporting. This exercise adapts those ideas to administration. It has no local evidence or budget-holder validation.
- [HM Treasury's Green Book (2026), chapter 6](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026) provides background on discounting and switching values. This exercise uses fictional hospital cash flows and an invented 5% rate. It does not estimate social value or apply UK policy to a US institution.

A real-world study would need a literature and overlap review, especially against HF-02 and G03, a defensible comparison design, evidence on technology use and price, validated payroll effects, operational and safety measures, relevant data permissions and appropriate review. Without these, no claim about actual performance, clinical benefit or readiness for submission is warranted. Human contributors would need to document their own intellectual work, verify the analysis, review disclosures and approve any release.
