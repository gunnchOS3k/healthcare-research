# Practice · Defend a budget under pressure

Keep your work in a separate personal folder. Label borrowed assumptions and reference code. Use only invented values. A reproducible change you can explain is more useful than a copy of the reference answer.

## First pass · Read and reproduce

1. **Predict.** In the [calculator](calculator.html), leave the budgets unchanged. Before moving the conversion slider, write down what you expect at 0%, 35% and 75%. Check the three results. Which contract is disqualified in all three cases, and why?
2. **Trace a year.** Start with 18,000 tasks. Half move to the board. Each saves six minutes. Convert minutes to hours, multiply by 55%, then by $50. Deduct $30,000 in fees and $4,000 for training. Verify the subscription row for year 1 in [the cash ledger](results/budget.csv).
3. **Reproduce.** Use the [run instructions](README.md#reproduce-the-reference) or check all six subscription cash flows with a calculator. Record one discrepancy or a rounding rule you had to resolve.

## Guided rebuild · A blank sheet

Create six rows for years 0 through 5. Use columns for year, adoption, hours freed, avoided overtime, savings, capital, operating spending, net cash and discounted net cash.

- Year 0 contains only the equipment payment. Make all outlays positive in their own columns and subtract them once in net cash.
- In years 1–5, cap avoidable overtime at 1,000 hours. Include training only in year 1. Divide net cash by `1.05^year`.
- Sum the last two columns separately. Check subscription totals of $24,150 undiscounted and $18,610.60 discounted.
- Copy the sheet for purchase. Before ranking, compare the equipment payment to $70,000 and maximum annual spending to $35,000. Explain why savings cannot pay for a budget overrun in this exercise.

## Independent rebuild · A different board meeting

Close the reference files. Starting with a blank sheet or script, evaluate **a four-year contract** with 15,000 tasks a year, five minutes released per task, 60% adoption in year 1 and 85% afterward. Assume 70% conversion, at most 750 paid hours avoided per year, $52 per hour and a 4% real discount rate. Equipment and annual fees are $6,000 and $24,000 for subscription, $65,000 and $6,500 for purchase. Both require $5,000 of training in year 1. The limits are $65,000 capital and $28,000 annual gross operating spending. Retain manual as a comparator.

Submit a cash table, one sensitivity test that changes your recommendation and a 150-word memo. Include one check a second analyst can repeat. Defend your answer aloud in 90 seconds.

<details>
<summary>Check only after rebuilding</summary>

Subscription exceeds the gross first-year operating limit by $1,000. Purchase fits exactly under the capital ceiling. Its first-year net operating benefit is $15,800 and its annual benefit thereafter is $32,175. Verify these amounts independently before discounting. Setting conversion to zero should return the decision to manual coordination.

</details>

## Extend and originate

Choose a question the model cannot answer, such as whether fragmented minutes can ever eliminate a paid shift. Specify the unit of observation, a competing explanation, the smallest synthetic dataset that distinguishes the two explanations and a result that would change your mind. Keep a dated note identifying the new assumptions, the code or analysis you produced, any assistance and a limitation you would disclose in an interview.
