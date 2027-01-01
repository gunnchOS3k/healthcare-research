# Forecast audit pilots

From this folder use `python3 -Bm unittest discover -v` for independent forecast checks and temporary builds or `python3 -B run.py --output /path/to/new/folder` for results. Python 3.9+. Inputs can be regenerated with generate.py and a new folder argument. See protocol.md for synthetic mechanisms and limits. Kits contain each challenge.md and raw input only.

AI-02 settings identify field availability, test epoch and bin count. Day and ID identify events. Band is available at opening. The future flag is recorded on flag_day. Event is the fictional repeat record indicator. Brier means squared probability error averaged over rows. Calibration points use zero-based bins. The plot compares observed share vertically to predicted horizontally.

AI-03 settings encode history weeks, first evaluation week and area. Days start at one. Demand is a count on open days. Origins contains actuals, predictions and strict miss flags. Shortage is in visit-equivalent units. For Wilson limits use (k + z²/2 ± z√(k(1−k/n)+z²/4))/(n+z²), z=1.96. Block limits retain within-week dependence but cannot address all serial dependence. The design extends AI-01 with different synthetic streams, unequal schedules and paired week draws. A distinct paper is not established. Neither analysis measures real treatment or fairness.
