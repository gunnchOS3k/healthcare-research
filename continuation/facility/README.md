# Two fictional facility decisions

Check protocol.md against freeze.sha256. From this directory run `python3 -B run.py --output /tmp/facility_review` and `python3 -B -m unittest discover -v`. Use Python 3.11+ without optimization. Tests check both plans against an independent all-pairs solution, interruption boundaries, missing paths, inspection counts, calendar regeneration and byte equality. See proof.sha256 for saved artifacts. These are separate synthetic exercises. No patient routes or equipment logs were used.

FS-01 has ten links between fictional nodes A through H. In edges.csv each row represents one bidirectional link, type controls availability and North and East give length in metres. In trips.csv from and to identify endpoints and journeys counts a day's one-way trips. The composite setting identifies plan, number of closures and multiplier for A to F. See routes.csv for path choices and layout.svg for network topology drawn without scale.

FS-05 includes annual_draw as calendar ID, week as the ordinal within that year, threshold as a uniform integer draw and repair_h as potential outage hours. Recreate weeks.csv with `python3 -B generate.py` to standard output. Settings give interval, slope and lost-hour price. annual.csv contains budgets per calendar and first_calendar.csv contains the weekly audit for draw 1. Preferred identifies the minimum simulated average including downtime. Bounds cover Monte Carlo variation of the paired contrast conditional on the assumptions. All monetary amounts are fictional USD.

Each ID has a lesson, standalone challenge and inputs, separate answer key and interpretation. Record extensions apart from frozen results. Require an independent reconstruction and oral review before claiming proficiency.
