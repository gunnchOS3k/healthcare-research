# Can later coverage help the morning?

1. Explore results.csv for a 300 m route and 45 minutes of work. Predict how the later roster affects I01.
2. Explain service versus waiting. A room vacated at 490 and started at 600 has already waited 110 minutes.
3. Reproduce I01’s ready times with both rosters. Compare rooms.csv.
4. Sort releases.csv by departure, then ID. Track each crew’s next opening and shift end. If the entire job cannot fit, try its next shift. Take the earlier feasible start across crews. Mark that crew busy and record room readiness.
5. Rebuild the grid without consulting the model.
6. Extend with a departure just after the last feasible start. Estimate the penalty for missing the shift.
7. Propose a third equal-hours roster. Defend it against a longer route and uneven morning demand.

Checks. Who waits behind I03 at baseline? How many productive hours are used? Can a longer route reduce measured cleaning delay? If a job crosses a break, check the entire block before assigning it.
