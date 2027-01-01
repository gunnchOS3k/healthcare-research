# Shift coverage

1. Explore. Set one required trainer, no absences and one relief. Toggle night eligibility.
2. Explain. C has two on day, one evening and none at night. Its day surplus cannot cover another shift.
3. Reproduce. Run `python3 -B run.py --output check` in readiness. Inspect coverage.csv.
4. Guided rebuild. Subtract an absence first. Calculate positive shortfalls for nine cells. Remove ineligible shifts from assignment choices only. Assign one relief person and recalculate before assigning the next.
5. Independent. Rebuild the assignment from the raw roster. Record unused relief.
6. Extend. Restrict an additional shift and test a different tie order.
7. Defend. Explain what remains open if training is scheduled only in the daytime.

## Self-check
1. Which shift fails at one required with no relief or absences?
2. Can three daytime relief trainers solve it?
3. With A night absent who receives one unrestricted relief trainer?
