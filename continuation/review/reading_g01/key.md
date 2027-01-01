# Instructor key • one unit, two deadlines

The morning desk knows available stock and morning requests. It cannot use an observed afternoon count in advance. Days 59 and 60 each have three afternoon requests, leaving 10 then 12 in the morning.

| Rule | Day | Start | Missed AM | Missed PM | End |
|---|---:|---:|---:|---:|---:|
| Carry | 59 | 4 | 10 | 0 | 1 |
| Carry | 60 | 1 | 12 | 2 | 0 |
| Return daily | 59 | 4 | 9 | 0 | 0 |
| Return daily | 60 | 0 | 12 | 3 | 0 |

Both serve four and miss 24 over two days. Returning one unit helps one morning request and leaves one more afternoon request unserved the next day. Four morning requests wait on day 59 under the return rule. One succeeds after waiting and the other three ultimately fail. These two days correspond to season 22 of the main exercise. The full 60-day season adds two previous afternoon misses. Distinguish the two-day total from the 26 missed over the whole season.

For the extension, all starting stocks from zero through three give identical misses. With four through 12 the carry rule saves a single afternoon unit on the second day and costs one morning unit on the first. Verify once with pencil before programming. With 12 units, for instance, eight go out immediately and three later. The last unit goes to tomorrow’s afternoon under carry or to a waiting morning request under return. In both cases all 12 are used.

The two-day case is a counterexample to identical overall totals implying equal service. Add missed counts and request counts by desk, separate target attainment, deferred volume, late failure, holding, stock left at close and purchase commitments. A service owner with authority over the promised deadline must decide whether waiting is acceptable. In a real system this requires stakeholder input and evidence. If replenishment depends on actual closing stock, holding one more unit can move an order and thereby change tomorrow's receipts. This exercise keeps orders fixed to isolate allocation.

A satisfactory defense reconstructs the time order, checks all 13 opening stocks, links the two windows by conservation, reports who waited and explains the purchasing assumption. Human assessment remains open.
