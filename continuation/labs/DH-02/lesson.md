# DH-02 | When should a low bid lose?
1. **Explore.** Select 90 days, five years and maintenance 1x. Vary only price weight. Then reduce allowed age.
2. **Explain.** Bid B completes 18 of 20 scripted tasks, earning 90 ease points. Over two years its cost is 10000 + 13000/1.05 + 16000/1.05². The final payment includes exit.
3. **Reproduce.** From transfers run `python3 -B run.py bid-copy`. Filter bid-copy/bid-audit.csv by the first setting and compare each exclusion with evidence.csv.
4. **Guided rebuild.** Put each control in a column. Require a promise, verified unique evidence and age within limit. Calculate annual cash flows separately. Discount each year, then convert total cost to points. Multiply by price weight as a fraction and add the complementary ease share. Keep rejected bids visible for audit and remove them from ranking. If the cost differs, check whether maintenance alone received the multiplier.
5. **Alone.** Use only the independent kit. Reconstruct one short and one long term first. Expand to all 60 combinations before checking.
6. **Extend.** Replace the fixed normalization cost with a justified alternative and see whether the weight threshold changes.
7. **Defend.** Give the committee a shortlist and a reason to defer. Describe how to evaluate accessibility independently of scripted successes.

Check yourself. Which control excludes C? What happens at 30 days? Who wins at 50% and 75% price weight in the first five-year comparison?

## First practice session · read a comparison
Open Experiment. Select setting = 90d 2y maint 1x price 0%. Choose Keep for comparison. Find qualified. Write down the reading and what one row represents.
Select setting = 60d 2y maint 1x price 0%. Read the labels as printed, keeping any numeric codes as text. Both cases use two years, maintenance 1× and zero price weight. The reading represents qualified bids.

1. Identify the change in evidence age limit. Give both values and the units or categories. Which features stay fixed?
2. What happened to qualified? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Compare lifecycle support as well as purchase price. Would a cheaper offer leave an accessibility requirement unresolved?

## If you get stuck
Use All settings to check lines 2 and 22, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect bids.csv, evidence.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
