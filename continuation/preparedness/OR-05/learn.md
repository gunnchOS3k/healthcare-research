# Counting time across sites
1. Explore. Diagram each origin's local queue before allowing travel.
2. Explain. With B free and one-hour travel, request two can start at B at hour one instead of A at hour three. B is now booked through hour four.
3. Reproduce. From preparedness run `python3 -B run.py network-copy` and match OR-05.csv.
4. Guided rebuild. Track two slot clocks and one optional return clock. Include travel exactly once. For each comparison align initial conditions. Negative savings call for inspecting B's later waits.
5. Alone. Recreate 24 paths. Document who gains and loses.
6. Extend. Use three simultaneous A requests with durations ten, one and one. Test two-hour one-way transport.
7. Defend. How would you question a proposal reporting only average network savings?

Check yourself. What does sharing save with B initially free and a one-hour trip? How much extra wait falls on B? What changes at four hours of travel?
