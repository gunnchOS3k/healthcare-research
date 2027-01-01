# When should stock move?
1. Explore. Highlight the busiest hour separately for each site.
2. Explain. With twelve available and 14 versus eight requested, gap-first sends six to A to equalize, then three each.
3. Reproduce. From energy run `python3 -B run.py supply-copy`. Match EX-05.csv.
4. Guided rebuild. Create opening stock plus receipts, new demands plus backlog and two site ledgers of cumulative issues. Reset receipt limits hourly. Subtract issues from stock and demand. If delayed stock disappears, check hour three.
5. Alone. Reconstruct twelve paths and compare the two rules.
6. Extend. Add one receipt slot to B at its peak and retest all paths.
7. Defend. Can the rule that best balances current needs worsen a later peak?

Check yourself. Which rule wins with usual deliveries and no reserve? Is cumulative burden lower? What happens with delayed delivery and twelve extra?
