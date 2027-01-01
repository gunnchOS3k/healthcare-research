# Instructor key · Payment and the office clock

## 1–3 · Match the correct dates

The center can have enough money at settlement and temporarily lack spending capacity. The acceptance date controls when credit is available. The optional workshop deposit is a single outflow. A hold on the workshop leaves operating decisions open.

In linked relief seed 0, every visit has one arrival, one post and one audit. Day 1 has 28 arrivals but only seven posts. Twenty-three arrivals and six post completions qualify by 16:00. Day 2 has 12 more posts, ten by 16:00. The booking comparator treats the eight initial stays as if their payment events occurred at time zero. There is no actual booking timestamp or contract.

| Visit | Absolute posting minute | Local post time | Accepted | Credited |
|---|---:|---|---|---|
| I05 | 960 | Monday 16:00 | Day 1 | Day 3 |
| E02 | 1,005 | Monday 16:45 | Day 2 | Day 4 |
| N301 | 7,695 | Saturday 08:15 | Day 8 | Day 10 |

At a 16:00 cutoff a hypothetical Wednesday 16:00 completion qualifies for Friday credit. One minute later pushes acceptance to Thursday and credit to Monday. No weekend settlement intervenes.

## 4 · Reconstruct the same day under two triggers

[Balance trace](results/balances.csv), gate linked, plan relief, seed 0. All figures below are dollars and include the optional deposit. Morning lows assume expenses before credit. Negative balances show how much temporary funding would be needed. No borrowing is inserted.

| Day | Operating charge | Deposit | Booking morning | Booking credit | Booking evening | Posting morning | Posting credit | Posting evening |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1,145 | 0 | 655 | 0 | 655 | 655 | 0 | 655 |
| 2 | 1,074 | 0 | −419 | 0 | −419 | −419 | 0 | −419 |
| 3 | 1,046 | 600 | −2,065 | 2,300 | 235 | −2,065 | 600 | −1,465 |
| 4 | 1,043 | 0 | −808 | 500 | −308 | −2,508 | 1,100 | −1,408 |
| 5 | 1,048 | 0 | −1,356 | 1,000 | −356 | −2,456 | 1,200 | −1,256 |
| 6 | 950 | 0 | −1,306 | 0 | −1,306 | −2,206 | 0 | −2,206 |
| 7 | 0 | 0 | −1,306 | 0 | −1,306 | −2,206 | 0 | −2,206 |
| 8 | 0 | 0 | −1,306 | 800 | −506 | −2,206 | 900 | −1,306 |
| 9 | 0 | 0 | −506 | 1,100 | 594 | −1,306 | 1,200 | −106 |
| 10 | 0 | 0 | 594 | 100 | 694 | −106 | 800 | 694 |

The day-3 credit gap is (23 − 6) × $100 = $1,700. On day 4 the post condition needs $2,508 before credit, exceeding the example reserve by $108. The final check is $1,800 + $5,800 − $6,306 − $600 = $694 under both terms. That is one stream. The worst posting exposure over development is $2,526 on seed 2. The first transfer witness is seed 257.

## 5–6 · Select, then test

Compute a plan's worst pre-deposit need across days 1 and 2. Reject it if that exceeds the limit or any audit misses hour 168. For the remaining streams subtract the required final floor from the smallest settled amount. Separately add the funding limit to the lowest morning balance from day 3 onward before any deposit. The smaller of these two caps is the largest deposit. A negative cap means even zero fails.

For linked release and a $2,400 limit, the following capacities hold across the first 256 streams.

| Payment | Regular | Cart | Extended |
|---|---:|---:|---:|
| Arrival by 16:00 | $897 | $513 | $794 |
| Posting by end of day | $797 | $413 | $574 |
| Posting by 16:00 | $719 | $413 | $474 |
| Posting by 15:00 | $619 | $413 | $374 |

With the 16:00 post, the regular plan alone fits $600. With zero deposit the extended plan wins on speed. At a $1,800 limit the same posting terms select regular without the deposit and a hold with it. At $3,000 the extended plan fits both. At $2,400 the 16:00 arrival assumption instead selects the extended plan for both. Retain that plan under actual posting and the full deposit. Its later streams all exceed the reserve even though none violates the final floor or deadline.

## 7 · Oral defense

The first shortfall in seed 0 appears on day 4 under posting even though day 10 ends positive. Day 3's earlier credit depends on a modeled proxy for booking. Ask for contractual trigger timestamps and a settlement calendar before relying on any credit. Deferral preserves the faster office under the main case. The workshop's benefit, competing resources and permissible use of funds are absent. No operational authorization follows.
