# What does protection cost?

1. Explore results.csv at 300 m with standard crews. Start with eight early requests and increase by one. Record your prediction first.
2. Explain why a departure alone cannot admit someone. I01 leaves at 490. With 45 minutes of cleaning, room 1 becomes available at 535.
3. Reproduce the first early request at 540. Under pooling the room is ready. Protection keeps both the first and second free rooms unassigned until another opens. Verify in episodes.csv.
4. Make a minute ledger. Finish scheduled cleans, admit eligible requests, append departures using placement plus stay plus the longer task. Schedule cleans in departure order. Count occupied, dirty, cleaning and clean rooms after each transition. Check census.csv and price the crew shifts in accounts.csv.
5. Rebuild independently from both input files and challenge.md.
6. Move coverage to 10 and 17 with the same shift lengths. Recompute the first divergence. Then add 12 minutes to every transport duration.
7. Propose another release rule and defend the trade between early and late waiting.

Checks. How many spare rooms exist initially? Which placement time leaves 465 minutes of overnight waiting? Does protection always help late requests? If totals differ, check the 19:00 priority and same-minute completions.
