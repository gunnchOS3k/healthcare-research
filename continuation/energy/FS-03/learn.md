# Lunch cutoff
1. Explore. Mark the orders active at minute 30 and compare to noon demand.
2. Explain. Day one has 56 batched then. Eleven cancel. Of 73 final requests only 45 are in that batch.
3. Reproduce. In energy run `python3 -B run.py kitchen-copy`. Match FS-03.csv.
4. Guided rebuild. Build two lists by day for cutoff and noon. Count overlap. Calculate batch finish before counting late deliveries. Verify prepared equals final demand plus waste.
5. Alone. Prepare a three-day comparison across nine settings.
6. Extend. Add five minutes to every finish and retest the slowest line.
7. Defend. Why might averages conceal a bad day for one group?

Check yourself. Why exclude day two group b at minute 30? How many are late at the slow final cutoff? When does minute 90 reduce both waste and delays?
