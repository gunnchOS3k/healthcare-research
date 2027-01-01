# Sensor handoff • fictional logger
**Decision.** Retain packet counts, timestamps and provenance. Avoid replacing absence with zero. The larger record adds checking time and overhead, with no measured savings. Across each writer two plausible changes passed local checks. The baseline and extensions share underlying data.

**Board brief.** Distinguish measured zero from loss, then investigate why some devices lose packets more often. An exclusion rule could underrepresent unreliable connections. Stop if an independent clock or original record is unavailable. Measure recovered intervals and false holds on a separately prepared challenge. Can both senders be wrong together?

**Portfolio evidence.** Use recovered-A.json and recovered-B.json to show minute 7 and the plausible speed edit in trials.csv. No real device was used.
