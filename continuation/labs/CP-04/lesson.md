# CP-04 • Who accepted the referral?

1. **Explore.** Compare the two directory-age limits under 120 work minutes.
2. **Explain.** For Q2, unit B has a 48-day record. Under the 90-day limit it rejects at minute 40. Unit C accepts 115 minutes later. The total is 155 minutes. A 30-day filter skips B without spending reply time.
3. **Reproduce.** Run `python3 -B run.py --output check` from community. Filter check/trace.csv to Q2.
4. **Guided rebuild.** Match first and backup to unit. In the baseline ignore age and try only the first. Otherwise skip units older than the limit. Always require exact group and language. Add delay for each attempted contact. Stop at a yes with named owner even if late. After failure try the backup if enabled. A missing reply owner leaves responsibility unconfirmed. Check that timely, late and unresolved sum to ten.
5. **Alone.** Use only the fictional tables and assignment.
6. **Extend.** Replace the age limit with 100. Check Q4 first. Keep invented inputs separate from public names.
7. **Defend.** Explain which case a strict freshness rule newly misses.

Check yourself. Does sending prove acceptance? Which clock governs Q2? What happens when delay equals the limit?

## First practice session · read a comparison
Open Experiment. Select setting = Fallback, 30 days, 480 minutes. Choose Keep for comparison. Find on time. Write down the reading and what one row represents.
Select setting = Fallback, 30 days, 120 minutes. Read the labels as printed, keeping any numeric codes as text. Both cases use fallback and a 30-day listing age limit. The reading represents referrals with an owner by deadline.

1. Identify the change in deadline. Give both values and the units or categories. Which features stay fixed?
2. What happened to on_time? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price each extra contact. Which unresolved referral lacks a named person responsible for the next attempt?

## If you get stuck
Use All settings to check lines 3 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect referrals.csv, routing.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
