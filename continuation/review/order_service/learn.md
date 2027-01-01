# Can the warehouse make this promise?

This exercise concerns one fictional item over 60 days. No clinical priorities, actual suppliers or patient records are involved. For a first attempt with no answer material, extract [the practice kit](practice.zip) in a new folder. Save your work before opening the solved chart or key. The historical [SC-01 lesson](../../../projects/SC-01/learn.md) is separate.

## 1 · Explain the choice

Sketch a shelf, an inbound truck and a list of unfilled requests. Label the two quantities that determine whether to buy. Circle the quantity that can meet demand now. In your own words, define a blocked purchase, a lost unit and a shortage day. Draw a timeline for a lot bought on day 58. Mark which units can still matter.

## 2 · Work on paper

Take a four-day warm-up with 100 units, a $420 cap, point 90, split lot 40, daily requests 28, 28, 28, 28, ordinary A and late B throughout. Only days 1 and 2 allow orders. In the blank ledger record morning receipts, served units, lost units, stock, position before ordering, order, blocked indicator, inbound after ordering, cumulative spend and daily holding cents. Reconcile the last day with the starting units and purchases.

Then consider seasons serving 99 of 100 and 9 of 10 requests. Compute pooled fill, the unweighted average season fill and the share of seasons reaching 98%. Explain which question each answers.

## 3 · Build one historical check

Use the input file and the historical specification under Rebuild in the kit. Generate the same demand and pair of labels for every policy on a given calendar. Choose one row for a daily ledger. Before averaging over 100 calendars, check the stock identity and that commitments are whole lots. Repeat for every trigger and source with a $12,000 cap under independent and shared delays. Among options with at least 98% pooled fill, identify the lowest holding cost and the fewest days with shortages. Explain why the choices can differ.

## 4 · Freeze the new decision

Implement the five independent streams in design.md. Check that the A path stays identical when you change only the copy probability. Generate the selection panel. For each policy, accumulate total demand, total lost units, each season’s exact pass indicator and mean costs. Keep every row, including failed choices. Write separate pooled-only and stricter selections to a dated file. Have a second person or an immutable local copy preserve that file before scoring.

## 5 · Test on unseen inputs

Use the new seed range and the selected rows only. Calculate the pooled and season rates again. For the independent primary case make a two-by-two table of pass and fail, matching the two rules by season. Subtract the discordant counts, divide by calendar count and compute a standard error using one difference per calendar. For a binary rate, invert the binomial upper tail at the specified one-sided tail probability. Report both the observed rate and its lower limit. Compare your records with the saved tables only after writing the result.

## 6 · Rebuild and challenge

Close the reference windows. In a fresh sheet or script use a second method. Compute cumulative demand less opening stock and cumulative receipts. Carry the largest positive deficit to date as cumulative losses. Reconstruct closing stock, then position and future orders. Compare day by day. Try a cap just below a full lot. Design a counterexample to the assertion that an earlier trigger always improves service in every season. Submit the first mismatch if any, including the day and which event you processed first.

## 7 · Defend your answer

In 90 seconds tell a purchasing committee which requirement you could defend and where it fails. Then answer without opening the model.

1. If two options have the same purchase cap, what could make their realized expenditure differ?
2. If the A-only result repeats at two copy rates, how many independent experiments is that?
3. If a one-sided lower limit is below 90%, what conclusion is still unavailable?
4. What would you request before using this with an actual item? Why might the demand field be biased?

Save your ledger, selections, seed notes, discrepancy log and recommendation. Record help received. Ask a human reviewer to change one input and observe a reconstruction. Opening this guide or passing automated checks cannot certify learning.

[After an attempt, compare the key](answers.md) · [Inspect the interactive chart](index.html)
