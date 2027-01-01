# Reliability of administrative records

Run from this folder with Python 3.9 or newer. Use `python3 -B run.py --output replay && python3 -B -m unittest discover -v` to regenerate alongside the reference tables and independently compare bytes. Protocol and raw input digests are in freeze.txt. The design freeze documents local ordering only.

- HC-01. Each report lists four zero-based positions. Use the scenario counts and curves.csv to interpret [the complete-report plot](results/curves.svg). Alignment and uniform subsets are distinct weighting choices. The word usable denotes a count threshold only.
- HC-02. Correction demand per minute applies during downtime. New work and lost capacity are counts per ten minutes after restart. A penalty flag of one enables that shift's listed loss. Blocks to zero uses −1 for no clearance. Peak counts use restart and block ends only. See timeline.csv for individual snapshots.
- HC-03. A key identifies one administrative event by site, slot and revision. R requests a reservation and C requests cancellation. Every copy consumes bytes. Duplicates are excess copies measured before field omission. Collisions count distinct keys lost by projection. Unsafe means crediting an event with conflicting actions. No appointment state is changed. The input truth used to score holds would be unavailable from an incomplete message alone.

These invented examples omit time stamps, correlated traffic, booking capacity constraints and privacy requirements. No conclusion about an actual system or clinical usability follows. Independent review would require locally authorized event definitions, staffing data and delivery logs.
