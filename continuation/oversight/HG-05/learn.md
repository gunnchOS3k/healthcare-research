# Can the decision be traced?
1. Explore. Compare all stages with source checks alone.
2. Explain. D05 records the right snapshot but V1 where M03 expects V2. Source alone cannot detect that version gap.
3. Reproduce. Run `python3 -B run.py history-copy` from oversight and inspect HG-05-trace.csv.
4. Guided rebuild. Join by period. Preserve blank fields. Check snapshot, then build, role and disposition. Require all checks up to the chosen stage. Test failures separately to avoid counting a single record twice.
5. Alone. Use the blank register to reconstruct both availability settings.
6. Extend. Separate the original reviewer from a second signoff. Mark absent assignments explicitly.
7. Defend. Show one complete trace whose decision content still needs review.

Check yourself. What is missing for D06? Is D07 resolved? Which fully traceable decision loses its status when M04 is offline?
