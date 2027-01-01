# DH-03 · A recovery calculator for a fictional reporting backlog

![Visible and actual pending counts at close](results/recovery.svg)

**A clearing list can be misleading.** The fixed example uses two regular staff, six minutes per report, a two-day outage and one relief person on days three through nine. Both calendars provide 1,410 relief minutes after competing work. In the unmatched feed, 21 of the first day's 85 reports and 20 of the second day's 80 reports never reach the visible list. The remaining list first clears on day six. At day 21 the screen is empty again, with 41 of 1,380 still unreviewed.

Reconciliation restores the 41 records before reviews on day five. Three people have 180 minutes each after competing work, allowing 90 slots. Matching uses 41 and leaves 49 for reviews. True pending work goes from 115 the previous evening to 115 + 65 − 49 = 131. It first clears on day seven, the fifth connected day. Nine later closes carry work again. All 1,380 are reviewed by the end. These are synthetic administrative counts without a real response standard.

## Operate the calculator

Use the [96-row calculator table](results/DH-03.csv) or run [the local calculator](staffing.py) here. Supply four choices in order. Set minutes to 5 or 6, outage to 2 or 4, feed to intact, unmatched or reconciled, and relief shifts to 0 through 7.

```sh
python3 -B staffing.py 6 2 reconciled 7
```

The calculator tests every placement of that many relief shifts in the first seven connected days. It first minimizes actual pending reports at day 21, then total open report-days and then prefers earlier calendar dates. Daily capacities round each person's available minutes down to whole reports. The [minimum table](results/minimum.csv) identifies the smallest tested shift count with an empty actual queue on day 21. A blank count means no schedule succeeded. With a two-day outage at six minutes, intact needs four shifts and reconciled needs five. No number of the tested shifts recovers missing items that never enter the queue.

**Review before interpretation.** Compare expected generation, acknowledgments, late arrivals, clerical time and completed counts separately. A discrepancy calls for investigation even if the dashboard clears. A week of advance staffing knowledge, perfect retrievability on the third connected day and the assigned matching cost are modeling choices. Local retention and administrative service times, transfer timestamps and competing work require evidence. The calculator offers no staffing or clinical recommendation.
