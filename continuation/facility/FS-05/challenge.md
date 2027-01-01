# Rebuild the cart schedule

Use identical weekly draws for each policy over 200 independent 52-week years. Inspect at week 1 and every 1, 2, 4, 8 or 13 weeks thereafter. Each inspection costs $150 and two lost hours. Set age to weeks since inspection. A threshold draw at most 1 plus slope times age triggers a $400 repair and repair_h additional hours with age unchanged. Cross slopes 2 and 5 with lost-hour prices $0 and $75.

Compute annual counts, unavailable hours, bills and bills plus lost-hour costs. Report means and average paired change in total versus four weeks with bounds of ±1.96 times the sample standard deviation of differences divided by the square root of the calendar count. Flag the cheapest mean in each comparison, preferring shorter intervals on ties.
