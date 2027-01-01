# HC-04 · Rural backup cost and delay worksheet

Illustrative contracts only. The primary route delivers pending messages as soon as the modeled outage ends. A message is timely when delivered within one hour, including equality. The final batch therefore meets the deadline even without backup.

The six-hour surge profile brings 2, 4, 19, 10, 7 and 18 messages, totaling 60. Primary service alone delivers 18 on time, with a mean wait of 170 ÷ 60 = 2.833 hours. The fictional satellite costs $15 + 6 × $20 = $135. The separate relay costs 6 × $5 = $30. Priority dispatch serves current priority messages first, current ordinary messages second, then older messages.

| Backup and unavailable hour | Timely total | Extra priority | Extra ordinary | Mean hours | Cost per extra priority | Net at $9 and $3 |
|---|---:|---:|---:|---:|---:|---:|
| Satellite, none | 47 | 17 | 12 | 1.600 | $7.94 | $54 |
| Satellite, first | 45 | 16 | 11 | 1.633 | $8.44 | $42 |
| Satellite, peak | 39 | 10 | 11 | 2.000 | $13.50 | −$12 |
| Relay, peak | 32 | 10 | 4 | 2.200 | $3.00 | $72 |

**Rebuild the peak case.** Hour three has 19 new messages including seven priority positions. Backup is unavailable that hour. Across the first five hours satellite delivery makes 2 + 4 + 0 + 8 + 7 = 21 extra messages timely. Ten are priority. The final 18 do not count as incremental gains. The illustrated balance is 10 × $9 + 11 × $3 − $135 = −$12. The priority value that exactly covers this contract, crediting ordinary gains, is ($135 − 11 × $3) ÷ 10 = $10.20. Positive net requires a value strictly above the threshold.

**Challenge for a mock board.** The lower-capacity relay protects the same ten extra priority messages in the peak-loss case. It delivers fewer ordinary messages on time and has a longer mean wait. The two alternatives differ in both price and capacity. Treat the comparison as a bundle. No evidence here establishes reliability, benefit per message, affordability or actual provider performance.

[Hourly record](results/hourly.csv) · [All prices and delays](results/HC-04.csv)
