# HQ-03 • Compare incomplete follow-up

1. Explore. Set Initial Both with no assumed events in either unknown group. Change A alone to 50%. Predict whether the sign will change after reconciliation.
2. Explain. For A by phone, remove three repeats and two short windows from 65 screened to leave 60 eligible. Five events plus 47 clear statuses leave eight unresolved.
3. Reproduce. From outcomes run `python3 -B run.py --output check`. Find that row in check/attrition.csv. Verify the two recovered events and three recovered clear statuses leave three unresolved.
4. Guided rebuild. In a spreadsheet sum events and unknowns separately over channels for each program. Divide observed events by eligible minus unknown. For a scenario add the chosen share times unknown to events and divide by all eligible. Subtract B from A in points. Compare both extreme directions.
5. Independent. Use only the raw exercise. Save your result before opening the key. Keep the eligibility denominator fixed through reconciliation.
6. Extend. Test one additional verified record in each program. Describe whether resolving a single record could change the remaining tie.
7. Defend. Design a reconciliation audit for one channel. Explain how you would detect duplicates without using live records.

## Self-check
1. What is the initial observed A minus B gap?
2. What happens with 50% events among A unknowns and zero among B unknowns?
3. Can A still have a lower full-cohort rate after reconciliation?
