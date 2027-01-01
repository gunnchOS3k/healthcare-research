# Worked key · Eight days

The planning balances before ordering are 80, 60, 80, 60, 80, 60, 80, 60. The order cutoff excludes day 8. Both options commit 40 units each on days 2, 4 and 6, costing $1,200.

| Day | A receipts | A lost | A close | Split receipts | Split lost | Split close |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 80 | 0 | 0 | 80 |
| 2 | 0 | 0 | 60 | 0 | 0 | 60 |
| 3 | 0 | 0 | 40 | 0 | 0 | 40 |
| 4 | 0 | 0 | 20 | 20 | 0 | 40 |
| 5 | 0 | 0 | 0 | 0 | 0 | 20 |
| 6 | 0 | 20 | 0 | 20 | 0 | 20 |
| 7 | 0 | 20 | 0 | 0 | 0 | 0 |
| 8 | 40 | 0 | 20 | 40 | 0 | 20 |

The split arm receives 20 units from the first A allocation and 20 from the last B allocation on day 8. A alone serves 120 units and retains 20 on hand plus 80 outstanding. Split serves 160 with 20 on hand plus 40 outstanding. Each accounts for 220 units. Holding costs are 220 × $0.04 = $8.80 and 280 × $0.04 = $11.20. Equal purchases leave different carrying costs.

If B is delayed throughout, both ledgers match the A-only column. With the $11 B premium a split order costs 20 × 10 + 20 × 11 = $420. At most 28 such orders fit. A 29th requires $12,180.

## Counterexample for stage 6

In the separate 60-day case with c = h = 0 and zero-based replication 17, A alone loses 4, 16 and 18 units on days 6, 33 and 34. B alone loses 3, 21 and 23 on days 8, 25 and 26. Split loses 4, 3, 1 and 10 on days 25, 26, 27 and 54. The split counts are 18 units on four days against 38 or 47 units on three days. Splitting reduces volume lost yet produces an additional affected day.

A trigger using actual inventory can slow future orders after unmet demand. The request-based trigger avoids that feedback by retaining unmet requests in the planning calculation. It can leave surplus inventory. Measure purchase commitments, fees, transit timing, holding expense and path-level failures separately. A pooled ratio gives higher-volume runs more weight and can conceal shortfalls on individual paths.
