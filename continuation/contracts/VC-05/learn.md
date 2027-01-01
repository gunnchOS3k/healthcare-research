# How much change would cover the initial cost?
1. Explore. Compare three active years at the start and end of the horizon. Keep discount at 5% and conversion at 100%.
2. Explain. At zero discount and full conversion, one avoided visit every year contributes USD 500 over five years. Divide 20000 by 500.
3. Reproduce. From contracts run `python3 -B run.py threshold-copy`. Compare threshold.svg with the adjacent visit counts in VC-05-trace.csv.
4. Guided rebuild. For each active year t discount the converted unit value by dividing by (1 + rate) raised to t. Sum, divide initial spending by that sum, then round up. Preserve inactive years in the calendar. Stop if the sum is zero.
5. Alone. Use only the independent kit. Rebuild all 36 combinations and classify thresholds beyond capacity separately from undefined values.
6. Extend. Include annual outreach costs in a separate version. Show what becomes infeasible.
7. Defend. Explain why a break-even condition cannot establish actual avoided visits or justify restricting access.

Check yourself. What happens at 46 full-profile annual visits and 5% discount with full conversion? Can 80 cover the delayed profile? What happens with zero conversion?
