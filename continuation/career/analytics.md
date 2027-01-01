# Analytics | Which error should a staffing planner pay to avoid?

**Planning decision.** Choose a forecasting metric before selecting a model. Decide whether staffing should track absolute error or prioritize underpredicted volume.

**Evidence.** In the [AI-01 extension](../extensions/tech/results/AI-01.csv), filter to high_pulse 1–56 all. Across 224 fictional area-days, weekday4 has the smaller mean absolute error, 3.455 arrivals versus 3.528 for neighbors3. Predicted shortfalls total 461.5 and 434 against 7,600 arrivals. Fractional forecasts produce fractional deficits. Neighbors3 underpredicts on 69 days, weekday4 on 71. The denominator counts area-days.

**Calculate the trade-off.** Weekday4 has 774 units of absolute error versus about 790.33. Neighbor selection accepts about 16.33 more units of absolute error to reduce summed shortfall by 27.5. If a planning loss adds an extra penalty for each underpredicted arrival on top of absolute error, these alternatives tie when the extra penalty is about 0.594 units. This is a new decision illustration with hypothetical weights. It does not establish the optimum over all models.

## Three board panels
1. **Choice.** Set the relative penalty with the service director. Include a simple same-weekday benchmark and explain the dates behind each forecast.
2. **Sensitivity.** Under low_step, lag7 leads the four options on mean absolute error. A generator built around repeated weekdays can favor that method.
3. **Next measurement.** Compare service-specific shortfall and errors over time in a separate authorized period. Protect smaller services from disappearing inside aggregate totals.

**Challenge.** Does a smaller error establish individual fairness? The units here are service areas and dates. Discuss which information would be needed to examine access for people.

[Practice guide](rehearsal.md) · [Routes](README.md)
