# Rebuild the delay frontier

For an independent attempt open only this guide, cases.csv and new_cases.csv. Work offline with fictional administrative lists. Keep new_cases.csv closed until stage six. Produce your own calculations and explanation. No patient guidance or actual appointment promises are implied.

## 1 · Draw the decision

One room opens at minute 0 and regular room time ends at 480. Recovery takes place in a separate bed. You have six candidate gaps beyond an 80-minute spacing, namely 0, 5, 10, 15, 20 or 25 minutes. For each of one, two and three available beds compare all six gaps within that bed count. Explain why changing beds would require a separate resource judgment. Predict how increasing spacing could affect cancellations and start times. Write your prediction before inspecting results.

## 2 · Check the inputs

Each file gives day, position starting at 1, procedure minutes and recovery minutes. Keep files separate. Verify 200 days in each, 4–6 bookings per list, consecutive positions and positive integer durations. Keep order fixed. Linked uses the supplied pairing. For rotated, give position 1 the second recovery, position 2 the third and so on. The last position uses the first recovery. Show that each day's duration totals remain the same.

## 3 · Work one list by hand

Use original day 1, linked, one bed, 15 extra minutes. Start every list with room and all beds available at zero. Record the following for each booking in position order.

1. Subtract one from position to get j. Fixed slot is 80j. Current appointment is (80 + buffer)j. Candidate is the later of appointment and room readiness.
2. Cancel for cutoff if candidate exceeds 410. Otherwise cancel for lateness if candidate exceeds the appointment by more than 45. Accept equality. A cancellation leaves room and beds unchanged. An unstarted booking has no actual start.
3. Otherwise start at candidate, add procedure duration to get finish. Choose the bed with earliest release, using lower bed number for equal releases. Transfer at the later of finish and that release. The room stays blocked from finish to transfer.
4. Set the selected bed's release to transfer plus recovery. Room readiness becomes transfer plus 10, even after the last procedure. Record lateness against the appointment and displacement against the fixed slot.

Repeat at zero extra minutes. Identify a booking that completes under one schedule only. Test equality at each time limit.

## 4 · Build the comparison

Automate the same ledger over all original days. Total room overtime O as the sum of each day's positive final readiness beyond 480. Count canceled C and completed bookings. Sum blocked minutes B on completed cases. For completed cases only, sum start minutes beyond the current appointment, then repeat against the fixed grid. Call the selected total D. For both clocks show the identity linking the totals using j and the buffer. Track day and position to find cases completed under both the selected schedule and zero buffer. Compare actual start changes for this intersection only. Also count gains and losses of completed cases.

## 5 · Find the boundary

Calculate (O + cC + wB + vD) / N where N is all scheduled bookings. Lower is preferred. Start with one bed, linked, c = 60 points per cancellation, w = 0 and v = 0.25 points per start minute. Compare both D definitions. Vary w and v separately over 0, 0.25 and 1. For c from 0 through 240 derive each schedule's winning interval by requiring its score to be no higher than each rival's. Include ties. Check your intervals at 15, 60 and 120. Identify all schedules that no rival improves on at least one measure without worsening another, first using O and C then using O, C, B and D.

## 6 · Test without changing the selection

Record a dated choice at each weight based only on the original lists. At a tie take the smallest winning buffer. Open the second file. Repeat every calculation on the new days and compute the original pick's extra score per new booking above the new minimum. Count new days where keeping the original pick gives a lower, equal or higher total. Explain the difference between a comparison with the best choice in hindsight and a prospectively known result.

## 7 · Defend your recommendation

Submit to your own practice folder a one-page decision memo, the day-one trace, one six-row comparison, your exact cancellation thresholds, a new-list scorecard and a reproducible command or workbook. Give a two-minute oral explanation followed by these objections.

* Could a shorter measured delay simply reflect a later promised appointment?
* Would adding blocked time count the same resource twice?
* Could the smallest start delay result from canceling many bookings?
* What changes if a canceled booking is attempted the next day?
* Whose judgment would be needed to choose the weights or the timing baseline?

Score each objection out of two. Award one point for a correct mechanism and one for a numerical check or precisely identified missing evidence. Record a question to revisit even at full marks.
