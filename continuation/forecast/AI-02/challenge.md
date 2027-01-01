# Clock audit

In events.csv the artificial outcome is a repeat administrative record within 30 days. Fit on days 1–120. Estimate each band probability as (events + 1)/(records + 2). Deliberately repeat grouping jointly by band and future_flag. Test fixed estimates on days 151–230 and 231–300 separately. Identify which predictors actually exist on departure day.

Report average squared probability error, mean prediction minus event share, and record-weighted absolute differences between predicted and observed rates within five or ten equal-width bins. Include lower boundaries. Plot observed against predicted for occupied bins. Explain why a good score can fail the timing audit.
