# Independent reconstruction · Three separate executive exercises

Use a new private worksheet for each study. Begin only with the linked input tables and [design](design.md). Keep a prediction, original calculation, corrections and assistance for each attempt. Use a separate denominator for each case. Do not read the [worked key](answers.md) until stage seven.

## HF-05 · Why can a weekly promise fail?

1. **Predict.** From [districts](../../planning/HF-05/inputs/districts.csv), predict whether a $1,400 weekly cap and three protected teaching hours can support two slots per district each week. Then remove three hours from week two.
2. **Translate.** Write a row with A, B and C slot counts. Multiply by unit prices. Sum service hours and add C's setup exactly once if C is active.
3. **Rebuild.** Enumerate counts from zero through each capacity. Keep only rows within the weekly cap and the week's available hours. Verify the minimum row by hand.
4. **Compare.** Cross the two weekly lists. Test every district-week against two, then replace that test with three separate two-week totals of at least four. Apply the ranking in the design. Count individual district-weeks that miss two.
5. **Challenge.** For each pair use its higher weekly cost as the required cap. Sort caps ascending. Keep the first feasible point and every increase in best visits. Compare with no minimum. Explain why a larger budget might not help.
6. **Transfer.** Repeat at $800 per week, three teaching hours, floor one, no lost hours. State the additional slot, extra spending and which district misses a week under the longer window.
7. **Defend.** Present both calendars and a decision rule for preserving teaching. Answer “Could we guarantee continuity from the two-week total alone?” Name one local measurement necessary before changing policy.

## HS-01 · What changes when the same loss arrives later?

1. **Predict.** Inspect [phases](../../planning/HS-01/inputs/phases.csv). For base 60 and dip 40, set out early, level and late receipts. Predict the training-room year under Buffer.
2. **Translate.** Give every row an opening balance, receipt, prior recurring charge, gate, payment, closing cash and next annual charge. Keep the 20 reserve in closing cash.
3. **Rebuild.** Start with zero. Subtract existing charges from the opening plus receipts. Add capital, 20 and all annual obligations after purchase to compute the Buffer gate. Buy exactly one pending phase if available funds meet that value. Otherwise carry the funds and retry.
4. **Compare.** Fill five years for each timing. Verify receipts match. Explain any difference in closing cash using the number of years each commitment has been active.
5. **Challenge.** Stop capital purchases, set receipts to zero for years six and seven, and carry the same obligations. Separately calculate the first reserve breach if that stress continued indefinitely. Label this latter calculation exploratory.
6. **Transfer.** At base 85 with the same level loss, compare Run and Buffer. Which milestone moves, and when would cash first fall below 20 under prolonged stress?
7. **Defend.** Show the finance chair an exact restart gate and current gap. Explain why the model cannot rank the educational value of earlier opening.

## HS-04 · What is a backup hour worth?

1. **Predict.** From the [calendar](../../planning/HS-04/inputs/calendar.csv) and [prices](../../planning/HS-04/inputs/partners.csv), estimate the best single partner for zones with at most one Current hour.
2. **Translate.** Draw separate cells for zone, day and hour. Mark every occupied slot before 20, excluding the interval end. Label Current first and remove any duplicated hours before counting additions.
3. **Rebuild.** Enumerate all subsets, including none. For each, calculate cost once per partner. Count Hill, Park and total additions. Repeat once for each possible provider cancellation at full contracted cost.
4. **Compare.** At $510 and $750, retain the worst priority total for each offer. Separately test one required new hour in each priority zone for every state. Explain any change of preferred suppliers.
5. **Challenge.** Reconstruct the three-provider cancellations. Which two different outages minimize Hill and Park? Can those minima be added to determine the worst weekly total?
6. **Transfer.** Also remove partner hours starting at or after 19 on Tuesday. Evaluate a simultaneous East cancellation. Identify the inaccessible zone and test whether adding money alone could restore the guarantee.
7. **Defend.** Draft a three-sentence agreement identifying a measure, accountable role and escalation trigger. Explain why delivered hours do not measure household reach.
