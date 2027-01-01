# Can the counter reverse the order?

1. Compare fixed speed with a 20-second B pause.
2. At 20 Hz, 0.55 seconds means eleven sample intervals.
3. Follow the first accepted timestamps in peaks.csv.
4. Keep the last accepted timestamp fixed after rejecting a peak. Reset for each trace. Count errors separately before adding absolute values.
5. Rebuild from the raw kit.
6. Vary the minimum by one sample and inspect the effect.
7. Defend why the rank can change with measurement settings alone.

Checks. Does a rejected peak reset the timer? How many B events remain after a pause? Can a longer separation reverse the rank?
