# Worked lesson • Why one more five-minute delay matters

The task is an arithmetic audit. The historical rows below do not establish a working route.

## Try it

Use [the retained timetable](../../extensions/people/itinerary.csv). Its units are local minutes after midnight. Pick outbound row 2 and return-direction row 3. Allow 30 minutes of inbound delay, 5–30 minutes for each transfer, a 120–180 minute visit, and 10 minutes each for check-in and boarding. Require each idle wait to be at most 90 minutes. Assume for this exercise only that both transfers exist.

1. Find the earliest and latest arrivals at the hypothetical site. Determine the earliest nominal start that would allow check-in after even the latest arrival.
2. Find the earliest start that avoids an excessive wait before the return stop under the quickest visit and transfer. Which lower bound governs?
3. Impose the longest visit, return walk and boarding buffer. Compare that upper limit with Tuesday closing at 840 and Wednesday closing at 1020. Which quarter-hour start survives?
4. Add up to five minutes of service-start delay while keeping check-in due by the original nominal minute. Recompute both day windows. Compare a one-minute grid with a quarter-hour grid.
5. Check the four corresponding rows in [the interval table](tables/windows.csv). Explain what would happen if the return link were unavailable.

## Answer key

1. Outbound time 582 gives arrivals from 587 through 642. The latest arrival needs a nominal start at or after 652. Opening plus check-in is 550.
2. The return row is 882. With a quick visit and transfer, idle time is 882 − s − 120 − 5 − 10. Keeping that at most 90 requires s ≥ 657. This is stricter than 652.
3. Boarding requires s ≤ 882 − 180 − 30 − 10 = 662. The first idle limit gives s ≤ 587 + 10 + 90 = 687. Closing requires s ≤ 660 Tuesday and s ≤ 840 Wednesday. The resulting ranges are 657–660 and 657–662. Minute 660 is the only multiple of 15 in either range. At that minute the maximum waits are 63 minutes before the visit and 87 before boarding.
4. The quickest scenario still allows zero delay. Its lower limit remains 657. The upper limits fall by five to 655 Tuesday and 657 Wednesday. Tuesday's interval is empty and Wednesday retains only 657. Neither day offers a multiple of 15.
5. The two-direction assumption is essential. An unavailable link invalidates the arrangement regardless of the arithmetic. An unresolved link requires withholding any real-route conclusion.

## Oral defense

* Why can a quicker visit make the screen fail? A fixed later return row can impose too much idle time after a short visit. A policy with a different return option would require a different calculation.
* Why does a zero count of verified routes differ from proof of no service? The input verifies neither physical link nor the full return. Inadequate evidence cannot establish absence.
* Why omit the regional counts of households without vehicles? The schedule exercise has no observed connection between a household and this departure point, intake eligibility or journey. Attaching those counts would imply a population reach the inputs cannot support.
