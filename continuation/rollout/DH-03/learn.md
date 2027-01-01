# When is recovery complete?
1. Explore. Set two people, six minutes and a two-day outage. Predict how many reports wait when service resumes.
2. Explain. Two days generate 85 + 80. Day three adds 70. Each person has 180 free minutes for 30 reviews. The queue closes at 175.
3. Reproduce. Run `python3 -B run.py monitor-copy` from rollout. Compare queue.svg and DH-03-trace.csv in the new folder.
4. Guided rebuild. Carry the last closing queue forward. Add today's demand and subtract the smaller of available reports and staff capacity. Preserve arrival days to calculate waits. Check whether the first empty day stays empty.
5. Alone. Rebuild from week.csv and the challenge. Verify all arrivals against handled and pending.
6. Extend. Delay the first available shift by a day. Identify where capacity is most useful.
7. Defend. Explain why an average service rate cannot guarantee timeliness.

Check yourself. How many arrive over three weeks? What remains in the opening setting? What changes at five minutes?
