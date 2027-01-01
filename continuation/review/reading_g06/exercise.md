# Can this log support the dashboard flag?

Work this example on paper before reading the study. The rule flags total queue time **strictly longer** than one hour.

1. A single visit has one desk task lasting six minutes and one review lasting twelve minutes. No extra form, breaks during a task or second desk stop. Draw the service and wait intervals separately.
2. The stored arrival, desk start, desk end, review start and exit are 180, 240, 255, 255 and 270. They are elapsed minutes from a common origin. Each is the beginning of a 15-minute block, and the true times are whole minutes. List the earliest and latest possible minute for each.
3. First treat all five marks as exact. Subtract 18 minutes of work from elapsed time. What would the dashboard report? Now explain why an exact six-minute task cannot actually start at 240 and end at 255.
4. Find the allowed start times for the desk and for the review that respect both the start and end blocks. Build one timeline with the shortest possible wait and one with the longest. Respect task order.
5. Decide whether all such timelines cross one hour and whether none do. Find one realisation with exactly 60 minutes of waiting. Decide how to handle the flag in an audit.
6. Independently repeat for two actual desk starts at minutes 45 and 59 in the same visit. What happens if software keeps only one row per visit, activity and 15-minute block? Propose a key that preserves both tasks.
7. Defend the answer aloud. How could interval uncertainty decrease without adding any visits? Why would counting more visits fail to repair an incorrect key? How could preparation effort change a judgment about total burden?

Keep the first attempt and the reason for any revisions. Do not include any real record.
