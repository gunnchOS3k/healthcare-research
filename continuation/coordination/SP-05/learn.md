# Can families get home in time?
1. Explore. Test middle and late, 45 minutes and zero delay. Compare greedy and optimized placements.
2. Explain. F8 can start at minute 120, finish at 165 and arrive home at 185 before minute 200. Starting at 180 fails the same test.
3. Reproduce. Run `python3 -B run.py family-copy` from coordination. Compare F6 and F8 in SP-05-trace.csv.
4. Guided rebuild. Subtract return and duration from the home deadline. Cross out starts outside each family's interval. Assign once per family. Try moving flexible households later to restore access.
5. Alone. Reconstruct both schedules from raw inputs. Verify no window exceeds three places.
6. Extend. Change the tie rule. Compare excluded households and travel burden.
7. Defend. Present a schedule under a 45-minute bus delay and explain what the script leaves out.

Check yourself. Can F4 finish even at the early start? Who moves in the first example? Does eligibility guarantee a place?
