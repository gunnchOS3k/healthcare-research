# Answer key · Two clocks

## 1–2 · Expected work

The threshold is 57 of 60 packets. All six absent and six partial minutes require review. Both batching widths hold the same 12 minutes. A two-slot review costs 25 seconds when clean and 75 seconds with two holds. Its first held endpoint is due 180 seconds after that endpoint.

## 3 · Arrival-order trace

| Job | Ready | Start | Work | Finish | Earliest due |
|---|---:|---:|---:|---:|---:|
| Review 1 | 120 | 120 | 75 | 195 | 240 |
| Review 2 | 240 | 240 | 75 | 315 | 360 |
| Assignment 1 | 360 | 360 | 120 | 480 | 720 |
| Review 3 | 360 | 480 | 75 | 555 | 480 |
| Review 4 | 480 | 555 | 25 | 580 | 3960 |

Review 3 holds minutes 5 and 6. Lags are 555 − 300 = 255 and 555 − 360 = 195 seconds. Both breach 180 seconds. A 180-second lag itself passes.

## 4 · Review priority

The first two reviews are unchanged. Review 3 finishes at 435 and produces lags of 135 and 75 seconds. Assignment 1 uses 435–465 and 465–495. Review 4 becomes ready at 480 and waits until 495. It finishes at 520. Restart occupies 520–525, followed by fragments 525–555 and 555–585. Assignment 1 finishes 225 seconds after release, before its 360-second limit. The single intervening review causes one restart. Consecutive fragments incur none.

## 5 · Active time

At width one use 60 × 15 + 60 × 5 + 12 × 25 = 1500 seconds of review. Width two changes the first term to 30 × 15 and gives 1050. Ten 120-second assignments add 1200 seconds in either case. Across all phases, the two-minute 30-second checkpoint policy with five seconds per restart has at most four restarts, for 2250 + 20 = 2270 seconds. All phases pass. At fifteen seconds per restart, 18 of 600 assignments miss even though every held review remains timely. Counts use the same loss trace at different clock alignments.

## 6 · Local overload

Assignment 5 is released at 1800 and due at 2160. Review 16 holds minutes 31 and 32, so it is ready at 1920 and due at 2040. Review 17 holds minutes 33 and 34, so it is ready at 2040 and due at 2160. Review 18 is due later. The three jobs require 240 + 75 + 75 = 390 seconds. Only 360 are available. Pausing changes the order but cannot create 30 seconds. At other phases the overfull interval may move. Search all release-to-deadline intervals before interpreting a negative check of this one window.

## 7 · Oral defense

A reviewer can protect the observed queue by transferring delay elsewhere. A perfect planner can wait deliberately for imminent exceptions whose occurrence the actual reviewer cannot know. A five-second spare margin could disappear under an unmeasured restart burden. Validate both queues' timely and accurate completion, interruptions and staff experience using authorized observations. Active seconds alone cannot establish payroll savings.
