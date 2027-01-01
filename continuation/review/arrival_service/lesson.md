# Practice · Decide what the totals hide

Use separate sheets for the two exercises. Keep your original arithmetic before opening the [answer key](answers.md).

## 1. A desk has 15 minutes left

Read [the first day's counts](../../accessflow/HA-02/inputs/days.csv). Add two priority tasks at hour 4. Each base job lasts 60 minutes. The extra desk works from minute 180 through minute 420, with a 75-minute cycle. Arrivals enter before assignment, the base desk takes the first available task, then relief, and priority precedes routine. Do not move an older routine task ahead in this example.

1. Draw both desks. Start the two priority tasks arriving at opening and the one arriving at minute 60. At minute 180, who is still waiting? Which request does relief take first?
2. Fill all service starts at the relief desk up to its final permitted completion. Could it accept a fourth task? Count jobs unfinished at minute 480, treating a task finishing exactly then as complete. Check case 4-never-75-3, day 1 in [the event table](results/events.csv).
3. In [the decision table](results/HA-02.csv), change only relief task length from 60 to 75. Compute additional wait per request across the 12 days. Explain the difference between unused paid minutes and a usable service slot.
4. Return to 60 minutes. Compare promotion thresholds never and 120. Give a 45-second explanation to a fictional director about which group gains and which loses. Would total wait alone reveal the difference?

## 2. An audit returns a count without assignment details

Pool [the four weeks](../../accessflow/HA-05/inputs/units.csv) separately for each unit and task type. Keep unknown records in the denominators. At equal weights compute each unit’s standardized percentage as 50 times its simple timely proportion plus 50 times its complex timely proportion.

1. Suppose all unresolved outcomes are late. Compute A minus B. How many unknowns are available in each of the four A and B groups?
2. One recovered timely outcome contributes +50 divided by its class size for A, and the same expression with negative sign for B. Sort these four contributions from largest to smallest. Suppose exactly 29 unknowns in A and B combined are timely. Allocate them to give A every possible advantage. Does A lead?
3. Require a thirtieth timely outcome, still among A and B only. Where can it go with the least damage to A? Compute the new difference without rounding before classification.
4. Now the report covers A, B and C together. Keep the total at 30. Construct a feasible assignment giving A the lead. Can you also support B? Look up both witnesses in [the allocation table](results/allocations.csv).
5. Explain why bounds on opposite sides of zero do not by themselves prove a tie is possible. State exactly which scope and denominator you would request before interpreting a pooled report.
