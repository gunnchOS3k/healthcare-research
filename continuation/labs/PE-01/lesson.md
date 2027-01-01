# PE-01 • Decide whose responses carry weight

1. Explore. Compare Wave 1 Equal Returns with Wave 1 Pooled Returns. Predict which site depends more on its larger responding unit.
2. Explain. Site A East records 81 favorable of 90 responses, or 90%. West records four of ten, or 40%. Giving the units equal weight means averaging these percentages.
3. Reproduce. Run `python3 -B run.py --output check` from outcomes. Compare return and invitation weights in check/representation.csv. Inspect the two Wave 1 rows labeled Returns.
4. Guided rebuild. Sum returns and favorable counts separately within each site. Divide the sums. For equal units average the two unit percentages instead. For a sensitivity cell add the site's assumed share times invitations minus returns, with the subtraction in parentheses. Divide by invitations. Recompute both site scores.
5. Independent. Close the guide and start from the challenge and raw counts. Show one tied or reversed comparison.
6. Extend. Give nonrespondents in the least represented unit a different assumed share. Test whether the ordering survives.
7. Defend. Propose an accessible feedback method and a rule for deciding which summaries to show the board.

## Self-check
1. What is the Wave 1 equal-unit gap?
2. Does pooling responses reverse it?
3. Across both waves, how much weight does A West lose when responses replace invitations?

## First practice session · read a comparison
Open Experiment. Select setting = Wave 1 Equal Returns. Choose Keep for comparison. Find gap pp. Write down the reading and what one row represents.
Select setting = Wave 1 Pooled Returns. Read the labels as printed, keeping any numeric codes as text. Both cases use first wave, returns only. The reading represents favorable response gap in percentage points, A minus B.

1. Identify the change in weighting. Give both values and the units or categories. Which features stay fixed?
2. What happened to gap_pp? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include non-digital follow-up. Would returns from the least represented group overturn the service comparison?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect survey.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
