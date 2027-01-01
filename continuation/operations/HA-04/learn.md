# Follow the last unfinished task

1. Explore results.csv by reducing transport only. Predict what happens in a room where forms take longer.
2. Explain why the later task controls departure. For I01, 455 + max(20,35) gives minute 490.
3. Reproduce I01 with transport halved. Round 17.5 to 18 before comparing with forms. Read the before and after times in timeline.csv.
4. Import discharges.csv. Give each task its own residual column. Multiply by one minus its reduction fraction. Round up and take the maximum. Sum original minus revised delays. Divide once by 60.
5. Rebuild all scenarios with challenge.md and raw data only.
6. Extend by imposing sequential tasks and assessing the direction of bias.
7. Design and defend an audit that distinguishes an early clearance from a late vehicle without collecting identities.

Checks. How many minutes does halving transport recover for I01? What does eliminating paperwork alone save on I04? Can the two separate full savings be added? If sums disagree inspect rounding and parallel clocks.
