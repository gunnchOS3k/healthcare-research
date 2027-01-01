# Answer key · Opening conditions

## 1–3 · Work a six-visitor example

The desk arm finishes intake at 15, 15, 15, 30, 30, 30. The bay arm finishes at 15, 15, 30, 30, 45, 45. Intake starts 15 minutes before finish. Every arrival is zero. Total wait simplifies to start + entry − finish = entry − 15. Exit is entry + 40. Reset ends at entry + 50.

| Arm | Initially held bays | Bay entries in ID order | Waits in ID order | Mean |
|---|---:|---|---|---:|
| Desk | 0 | 15, 15, 15, 30, 30, 30 | 0, 0, 0, 15, 15, 15 | 7.5 |
| Bay | 0 | 15, 15, 30, 30, 45, 45 | 0, 0, 15, 15, 30, 30 | 15 |
| Desk | 6 | 60, 60, 60, 60, 60, 60 | 45, 45, 45, 45, 45, 45 | 45 |
| Bay | 6 | 15, 60, 60, 60, 60, 60 | 0, 45, 45, 45, 45, 45 | 37.5 |

The contrast switches from +7.5 to −7.5 minutes. For example, visitor 6 with the extra bay and a six-bay hold starts intake at 30, finishes at 45, enters at 60, leaves at 100 and clears at 110. The two waits add to 30 + 15 = 45.

## 4 · Solve for the switch

Let A, B and C be the respective maxima of r with 15, 30 and 45. Total bay entry times in the desk arm equal 3A + 3B. With the extra bay they equal 15 + A + 2B + 2C. Subtract and divide by six. Identical intake duration cancels. The mean wait contrast is (15 − 2A − B + 2C) / 6.

| Release r | Difference in minutes |
|---|---|
| 10 to 15 | 7.5 |
| 15 to 30 | (75 − 2r) / 6 |
| 30 to 45 | (105 − 3r) / 6 |
| 45 to 60 | (15 − r) / 6 |

At 10, 30, 45 and 60 the differences are +7.5, +2.5, −5 and −7.5. Equality occurs at 35. The ±3 limits are reached at 28.5 and 41 respectively. The [test](test_validation.py) checks 101 half-minute release settings against the event calendar. This deterministic switch applies to these six arrivals only. A full day includes subsequent arrivals and recycling.

## 5–6 · Verify pairing and reconstruction

Day 1 has 46 requests. Subtracting the empty difference from the six-occupied difference gives −3.825676388 − (−2.981956729) = −0.843719659 minutes. The 900 matched changes average −3.132 minutes, with a Monte Carlo standard error of approximately 0.143 minute and simultaneous limits of −3.62 to −2.64. Subtracting two separately calculated interval endpoints would discard pairing. Use [the calendar](opening.py) only after your own reconstruction. Confirm a younger arrival can finish intake first and enter the transfer line ahead of an earlier arrival. A wait of exactly 60 falls outside the strict long-wait count. A departure at minute 600 counts as complete even if reset extends past close.

## 7 · Oral defense

A small precisely estimated difference can be below the assumed value needed to favor a purchase. A rush can make intake limiting, while occupied bays can leave faster intake unable to reduce total wait. Retiming also pulls later visitors forward, potentially shortening later queues. Observed staggered turnover would challenge the common release assumption. An application would require credible staffing and cost equivalence, a locally defensible threshold, permitted validation data and review of the model by people familiar with the operation.
