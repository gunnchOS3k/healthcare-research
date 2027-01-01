# Replay an administrative journey

Use requests.csv. Appointments start at minute 15 in hourly clusters of ten or at six-minute intervals by ID. Add each deviation. Everyone enters one desk for the listed duration. Repeat=1 adds an eight-minute form after initial service, then a return to the same queue for reentry minutes. The alternative skips just that second desk service and queue, preserving the form. After all steps enter one review queue for the row's review duration, with two or three servers. Every queue sorts by actual readiness and smaller ID. Run to completion.

Compare daily mean elapsed and queue minutes excluding forms and service. Find nearest-rank P95 waits within each original repeat group per day. Against clustered arrivals with reentry and the same review capacity, count longer individual waits and form simulation limits for daily paired differences. Propose a reason that average improvement may mask a burden.
