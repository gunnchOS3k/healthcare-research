# HA-01 · Follow one visit, then defend a choice

**A 20-minute start, with no programming required.** Use the first three activities in a spreadsheet or on paper. Later activities are independent extensions. Keep your working notes private. Date your predictions before opening the answer key.

## 1 · Make a decision

You can investigate one new staffed resource. Choose a third intake station or a seventh observation bay. Write the measure you care about and one assumption that could make your decision wrong. Compare your thinking with the [director's memo](memo.md).

## 2 · Trace a visit

In [day_one.csv](results/day_one.csv) filter to usual demand, current capacity, visit 20. Subtract arrival from intake start, then intake end from bay start. Add the two. Which parts of the visit should be excluded from waiting? What happens to the occupied bay after departure?

## 3 · Reproduce a result

In [daily.csv](results/daily.csv), select usual demand. Make one row per day with separate columns for the `total_min` of the bay and intake options. Match on day before subtracting. Average the 500 differences. Count how often the difference is positive. Identify one day when the overall winning option lost. Compare with [paired.csv](results/paired.csv). If working in Python, run the [reference commands](README.md) after doing your own calculation.

## 4 · Build the queue by hand

Try two intake stations and one bay. The tiny fixture uses deliberately simple service times. All three resources start free at minute zero. Allow ten minutes for turnover.

| Visit | Arrival | Intake duration | Observation duration |
|---|---:|---:|---:|
| 1 | 0 | 12 | 30 |
| 2 | 1 | 5 | 40 |
| 3 | 2 | 6 | 35 |

1. For each arrival, choose the station that becomes free first. Start at the later of arrival and station availability. Add intake duration and update the station's availability.
2. Sort the resulting rows by intake finish, then by visit number. Work through the bay in that order.
3. For each transfer, start at the later of intake finish and bay availability. Add observation duration to obtain departure, then ten minutes to obtain the next available time.
4. Sum the two queue waits, excluding service and turnover, for each visit. Calculate the average.

### A spreadsheet you can inspect

Create columns A to K for visit, arrival, intake duration, observation duration, desk 1 free, desk 2 free, intake start, intake end, bay start, departure and total wait. Enter the three rows above in A2:D4. E2 and F2 start at 0.

1. Type `=MAX(B2,MIN(E2:F2))` in G2 and `=G2+C2` in H2. E3 is `=IF(E2<=F2,H2,E2)` and F3 is `=IF(F2<E2,H2,F2)`. Copy down, leaving the original zeros. Resolve a tie in favor of desk 1.
2. Copy A2:H4 as **values** into a new sheet with the same headings. Sort all rows by H and then A ascending. Never sort a column in isolation.
3. Type `=H2` in I2, `=I2+D2` in J2 and `=G2-B2+I2-H2` in K2. I3 is `=MAX(H3,J2+10)`. Copy the remaining formulas down. Compare `=AVERAGE(K2:K4)` with the answer key.

### Build a full simulation in Python

Python 3.9 or newer is enough. No packages are needed. Put [starter.py](starter.py) and [visits.csv](results/visits.csv) in a new folder. From that folder run `python3 starter.py` after each milestone. The first unfinished function deliberately stops. Use `py` if your Windows installation provides that launcher.

1. In `allocate`, create a list of zeros per station. For each visit ordered by arrival and ID, find the earliest availability with `min`, get its index with `list.index`, compute start and finish and overwrite only that entry. Store finish, ID, the intake wait and the observation duration together.
2. Sort the stored tuples. Repeat with a fresh list of bay times, now using intake finish as arrival and release at departure plus ten. Return a dictionary keyed by ID with the sum of both waits. Check the two assertions at the bottom of the starter. Add a hand case with no wait.
3. In `generate`, loop over blocks (0,120,4), (120,360,6), (360,480,4) given as start, end and hourly rate. Reset time to each start. Repeatedly add `-math.log1p(-rng.random())*60/(rate*multiplier)`. Break on reaching the end. Otherwise draw `12+12*rng.random()` and `30+60*rng.random()` in that order. Number visits from one. Check seed 271828 against [the raw input](results/visits.csv), allowing 0.000001 minute for rounding. Keep full precision for the full run.
4. For zero-based day d, use `seed + 2*d`. For a surge, append a second stream generated with the next seed and multiplier 0.25. Renumber before sorting. Multiply observation durations only by the chosen scale. Reuse the entire day for configurations (2,6), (3,6), (2,7) and (3,7).
5. Average each policy's waits within day, recording zero on an empty day. Save one row per policy per day. On each day subtract the intake alternative from the bay alternative. Average those differences and divide their sample standard deviation by the square root of days. Add and subtract 1.96 times that standard error to quantify simulation noise.
6. Repeat for 500 days under each demand level. For durations from 50 through 100 percent in steps of five, pool counts of waits strictly above 60 minutes and divide by visits per policy. Recheck 75, 80 and 85 percent with 1,000 days starting at 90000. Compare the signs and long waits against [the grid](results/frontier.csv) and [the second stream](results/recheck.csv). Record one discrepancy or near tie.

## 5 · Rebuild independently

Close the reference code. In a blank spreadsheet or script, take only the current-policy rows for usual demand in the day-one trace. Recover service durations from intake end minus start and departure minus bay start. Use those durations and arrivals as fixed inputs. Implement all four policies independently. Replace the single bay in the hand exercise with one available-time value per bay. Check that every visit finishes exactly once and no resource serves two visits at once.

Compare average queue time with day 1 in the daily file. A tolerance of 0.001 minute accommodates rounding. If a downstream result looks wrong, inspect transfer order and turnover. If all rows show zero wait, check whether you reset resources between visits.

## 6 · Challenge the answer

Test a different case mix. Before computing, predict whether the winner changes when observation time is 75% of the base duration. Retain turnover. Use the same arrivals and compare both demand levels. If extending the reference in Python, run this from the project directory.

```sh
python3 - <<'PY'
import run
for row in run.experiment(stay_scale=0.75)["paired"]:
    if row["comparator"] == "intake":
        print(row)
PY
```

A change in modeled visit requirements represents a different population. No part of this exercise tests changing care.

## 7 · Design and defend an original analysis

Write your own question before changing the model. For example, choose a distribution of staff breaks or an explicit penalty for late closure. State which parameters you chose, which remained fixed and what outcome would reverse your decision. Save your own analysis, two tests, a one-page recommendation and a short reflection separating your work from the reference.

Give a two-minute briefing. What is the decision? Why is the faster desk potentially misleading? What is left out of the cost comparison? Why might a narrow interval still mislead a director? Which new evidence would be most valuable?


Use the [blank-build assignment](challenge.md) when ready. Check your work against the [worked answers](answers.md) only after saving your attempt.
