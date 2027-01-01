# Worked key · Two separate studies

## OR-02

Day 1 job 4 has original minute zero. Without spacing it enters reception at 0, finishes there at 8, completes processing at 19 and finishes review at 26. Both clocks show 26 minutes. At six-minute spacing its release becomes minute 18. Reception runs 24–32, processing 32–43 and review 43–50. The post-release clock shows 32 minutes. The original-request clock shows 50. The observed 18-minute difference is its own upstream hold.

Across each group the holds are 0, 6, 12, …, 54. Their mean is 27 minutes. Adding that to the mean release elapsed time of 34.39 gives 61.39 minutes from request. The same operation on P95 would give 69.47 rather than the true 89.72 because order and tail membership change.

From request, six-minute spacing without relief gives an average daily P95 difference of +6.567 minutes against batches. The paired standard error is 0.354 minute. The simultaneous normal screen spans +5.428 to +7.705 minutes. The four slowest jobs overlap in 27 of 240 daily positions in total. With hourly batches and processing relief starting at minute 180, the change is −3.883 minutes with limits −5.155 to −2.612. Check server indices against [the first-day ledger](results/lab_example.csv). No salary or competence equivalence follows from equal reserved minutes.

## OR-03

Day 2 booking 2 occurs Tuesday at 09:12, minute 1,992. The 72-hour response arrives Saturday at 09:12, minute −2,328. The 48-hour cutoff is Sunday at 09:12, minute −888. A weekday desk cannot begin until Monday minute 540. It finishes at 555 and misses the cutoff. A Sunday review beginning at 09:00 would still miss the 09:12 cutoff if it takes 15 minutes. Coverage alone does not guarantee timely processing.

At a 48-hour lead, immediate replies are exactly at the 48-hour cutoff. Any positive verification time makes them late. With a 72-hour reminder and the weekday desk, 453 simulated absences include 111 without a channel and 168 reachable absences outside the response window. The 174 replies are timely at receipt. Processing removes 37 opportunities and the daily cap removes another 27. That leaves 110 replacements. Empty slots total 111 + 168 + 37 + 27 = 343, or 5.72 per day.

For immediate responses with 24-hour notice the best weekday lead is 72 hours and the best Sunday–Thursday lead is 48 hours. With 48-hour notice and six-hour replies both staffed calendars select 72 hours. The weekday desk then leaves 366 empty slots versus 348 on the shifted calendar. This comparison assumes perfect attendance by every replacement and no unscheduled desk work.
