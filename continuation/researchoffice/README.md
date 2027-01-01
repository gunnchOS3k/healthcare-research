# Research office exercises

Use `python3 -Bm unittest discover -v` for temporary rebuild and ledger tests or `python3 -B run.py --output /path/to/new/folder` for an export. Python 3.9+ standard library. [Design](protocol.md) defines synthetic assumptions. Each challenge.md and inputs CSV form the independent exercise. Answers and memos stay separate. No exercise provides compliance or ethics decisions.

## Data dictionary

- RA-01 settings give coordinator count, ordering, closure flag and accelerated prerequisite. Dates are inclusive office days. Startup fields are paperwork dates, worksheet day, required setup days and deadline. In launch.csv common is elapsed overlap from day one, doc_extra and funds_extra are exclusive prerequisite delays, queue runs until assignment and interruption counts closure during work. Productive hours exclude idle time. Gained compares on-time setups to the unchanged prerequisites.
- RA-03 settings give teaching hours, relief hours and disruption flag. Quarter inputs list paid and required coverage hours and requested blocks per week. Calendar.csv separates unmet coverage and teaching, potential research hours, assigned research hours, fragments and idle blocks. Oldest weeks counts the arrival week inclusively. Feasible means no mandatory gaps. Research demand still may exceed capacity.
- RA-04 settings give snapshot day and rights delay. Packet versions become active at opening. Each document date marks presence only. The routing sequence is current protocol copy → use-scope record → routing note → human review. Gap flags mean missing. First hold is the first unmet index 1–3, or zero. Stale error means a mixed-version lookup would incorrectly route.

The startup replay verifies version-one agreement with the separate document audit. It does not update after later revisions. G13 integration requires a shared revision-aware grant calendar and reconciliation with RA-02 before combining funding and setup decisions. The separate time roster does not cover A03 district access, skills or coverage substitution.
