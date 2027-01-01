# F04 • Six hours at the office

[Try the offline worksheet](index.html) · [Review all 768 comparisons](choices.csv) · [Design](design.md) · [Source notes](sources.md) · [Publication holds](routes.md)

**A larger energy allowance cannot run a task that exceeds the hourly power limit.** Two specification tables agree at the first two temperatures but diverge by 200 W at the last. That difference alone changes the number of feasible choices in the main example. These are fictional office tasks. No site, emergency system, patient service or equipment purchase is being evaluated.

## First attempt

Open the worksheet. Select Standard and 25°C. Use the starting plan with no grant. It consumes 16 kWh across nine service-hours. Switch to 65°C and leave the schedule alone. Find the two hours over the limit. Keep each service available at least once and booking and help at least twice each. Compare all three assumed grants. Explain which grant helps and why.

## Rebuild without the worksheet

1. Open the [four task rows](../../energy/EX-02/inputs/services.csv) and [six office limits](../../energy/EX-02/inputs/capacity.csv). Use the heat column. Compare each entry to the [selected rating](ratings.csv) in watts and retain the lower value after converting kW to W. For the ceiling grant add 500 W to the rating first. The office column never changes.
2. Draw six rectangles and write the allowed watts inside each. Fill tasks into them in whole hours. Add 1 for print, 2 for booking, 4 for archive and 8 for help to record the combination in each rectangle. A 9 means print and help. Leave an empty rectangle as zero.
3. Under the archive grant replace 4,000 W with 3,000 W for that task. Under the energy grant leave every wattage alone and increase 16 to 20 kWh. Choose one grant only. Count service-hours and total the delivered Wh. Check the floors and the 16,000 or 20,000 Wh limit.
4. Compare the plan with the exercise below. Then try changing the rating sheet without touching the tasks. Save the six hourly choices and defend how you treated a failed plan.

## Key • 16 kWh, extended minimums, full effects and the heat path

| Constant rating | No grant | Energy | Lower archive demand | Higher ceiling |
|---|---:|---:|---:|---:|
| 25°C, either | 9 | 10 | 10 | 9 |
| 40°C, either | Unmet | Unmet | 10 | 9 |
| 65°C, standard | Unmet | Unmet | 10 | Unmet |
| 65°C, smart | Unmet | Unmet | Unmet | Unmet |

Cells count the maximum service-hours among schedules that meet every minimum. The two grants tied at ten hours at 25°C yield different point totals, 28 for energy and 22 for the archive change. Points are fictional. At 65°C the original plan exceeds the Standard limit in hours 4 and 6. The archive grant fixes hour 4. Move booking from hour 6 to hour 1 and add printing in hour 6. The result uses 3, 3, 1, 3, 3 and 3 kWh in sequence. The codes are **3, 3, 1, 4, 9, 9**. At 2,800 W even the reduced 3,000 W archive cannot run anywhere. The ceiling grant alone cannot accommodate a 4,000 W archive at that rating.

## When does a fixed plan fail?

Of 192 comparisons under the 25°C rating, 172 meet the minimum. Twenty lack a nominal plan and remain separate. With the varying rating, 157 of those 172 plans overload at least one hour when held fixed. All 157 can meet the minimum after rescheduling. At 40°C, 144 fail the fixed check and 36 of those can recover. At 65°C all 172 fail that check and 12 recover. These are settings sharing the same input rows. The unchanged option is deliberately repeated under both effect assumptions. Do not interpret fractions as probabilities.

The worksheet uses only the 32 main settings. Start with [all rows](choices.csv) for 12 or 20 kWh, half effects, basic floors and the regular office profile. In that table top_hours marks every grant or control tied for the best count. A zero in feasible leaves performance blank. Nominal breaches count hours over the limit with the same grant's fixed 25°C plan. For a blank nominal field, no such plan exists.

Run `python3 -B power.py` and `python3 -B -m unittest discover -v`. One calculation retains earliest schedules for service counts. The [second](test_power.py) represents counts as digits and checks which combinations can be reached independently. It compares all optima, feasibility and submitted schedules, then checks the [12 zero-charge controls](../continuity_costs/results/EX-02.csv). For the optional local browser test use Chrome and Playwright with `node browser.cjs`.

**Oral defense.** Why might an achievable plan still fail during an outage? Rescheduling here uses perfect knowledge, divisible time into one-hour blocks, no startup costs and no competing loads. The two sheets are illustrative and neither validates the assigned temperature paths, service values or equal prices. Require measured indoor conditions, task records, engineering and human review, governance and permission before any real-world interpretation.
