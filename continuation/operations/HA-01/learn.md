# Is the crossing meaningful?

1. Explore results.csv at rate 1. Change only uniform duration scale from 1 to 0.8. Predict which queue becomes costly.
2. Explain two clocks. An arrival at 20 with a free desk at 25 starts at 25. Ten minutes of work finishes at 35. If a bay opens at 42, total waiting equals 5 + 7.
3. Reproduce the first visit with visits.csv. Add arrival and service, then stay, then turnover. Confirm in day1.csv.
4. Build one column per desk with a next-free time initially zero. Replace the smallest with the finish time. Sort finishes. Repeat with bays and turnover. Subtract service and stay from exit minus arrival. Check against daily.csv.
5. Close the guide and attempt challenge.md from a blank sheet.
6. Extend by recomputing the paired difference for long waits from daily.csv. Subtract desk from bay within each day before estimating uncertainty.
7. Propose a spending limit and defend a different allocation for shorter stays. Identify an unexpected harm.

Check yourself. How many remain at minute 600 on day one with a desk? Does a 60-minute wait count as long? Does usual uniform 0.8 clear the decision threshold? If values differ, sort by intake completion and exclude turnover after departure from waiting.
