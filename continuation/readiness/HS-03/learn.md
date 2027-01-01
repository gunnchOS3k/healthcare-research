# Score versus minimum standards

1. Explore. Compare 25% and 50% training weight at training 85, quality 80, missing fail.
2. Explain. Team A has training 90% but quality 70%. Quality must gain ten points even when its weighted score looks acceptable.
3. Reproduce. Run `python3 -B run.py --output check` in readiness. Open scores.csv and locate A.
4. Guided rebuild. In a sheet separate weighted scores from pass flags. Filter passing teams, then sort descending. Divide each shortfall by five, round up and take the maximum.
5. Independent. Use only teams.csv and the assignment. Save a reversed decision and a missingness check.
6. Extend. Halve the improvement rate and price each additional training week.
7. Defend. Set an alternative gate before scoring a new team. Explain what evidence would justify it.

## Self-check
1. At equal weights and the initial floors, which team passes under missing fail?
2. Who leads before filtering at 25% training weight?
3. How long until all pass?
