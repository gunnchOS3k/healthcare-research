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

## Check your work after making a prediction

- **Visit 20.** Intake wait 10.3510 minutes, bay wait 3.2053, total about 13.5563. Exclude service and the visit's own cleanup. The bay stays unavailable for another ten minutes.
- **Usual demand.** Bay minus intake averages −11.8075 minutes. The bay loses on 42 days, including day 1. Negative differences favor the bay. A visit-weighted mean answers a different question.
- **Tiny fixture.** Intake ends at minutes 12, 6 and 12 for visits 1, 2 and 3. Bay order is 2, 1, 3. Bay starts are 6, 56, 96 in that order. Total waiting by visit number is 44, 0 and 88 minutes. The average is 44 minutes.
- **Independent check.** Day 1 has 28 visits. Mean queue times are 3.7060 current, 2.8191 extra intake, 2.9464 extra bay and 1.0154 both.
- **75% sensitivity.** Intake performs better by 2.56 minutes per visit at usual demand and 2.70 under surge. The smaller difference warrants testing nearby durations.
- **Oral defense.** A precise simulated difference can still rest on poor assumptions. Explain how the ranking changes with the service mix, then name the assumption your own experiment tested.
