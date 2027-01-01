# A finite battery
1. Explore. Which service fits every hour alone? Compare hourly kW with available kWh.
2. Explain. Printing plus booking takes three kWh over one hour and earns four points across two service-hours.
3. Reproduce. From energy run `python3 -B run.py outage-copy`. Match EX-02.csv.
4. Guided rebuild. List every subset including empty. Start with zero spent. Extend feasible schedules hour by hour, keeping the best score and tie sequence at each cumulative energy. Compare final schedules. If totals differ, check the hourly ceiling separately.
5. Alone. Use only inputs and challenge. Shade a six-hour grid.
6. Extend. Require help in the first hour and compare lost points.
7. Defend. Justify who sets priorities and what evidence of unmet need would overturn them.

Check yourself. What limits the hot 40 kWh case? What changes at 20 kWh? Does maximizing points guarantee continuous help?
