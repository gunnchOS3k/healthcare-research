# HI-01 | Two reports with the same headline
1. **Explore.** Compare imported and linked counts. Predict which slots conflict.
2. **Explain.** A booked slot is eligible even with no visit. One attended slot among two eligible ones gives 1/2. An open slot adds nothing.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-slots`. Filter audit.csv to HI-01.
4. **Guided rebuild.** Draw slots.slot → booking → booked denominator. Draw slot.encounter → visits.visit → unique matches → numerator. In parallel sum imported_visit_flag for booked rows. If a match appears twice, stop and inspect the link before counting. Empty links differ from unresolved nonempty links.
5. **Independent.** Use challenge.md and the two CSVs in a blank sheet.
6. **Extend.** Split a visit across two slots and specify which unit your measure uses.
7. **Defend.** What happens to cancellations? Can an equal total conceal two mistakes? What does zero bookings mean? Explain which line of evidence you would retain.

## First practice session · read a comparison
Open Experiment. Select stream = report · trial = linked. Choose Keep for comparison. Find outcome. Write down the reading and what one row represents.
Select stream = report · trial = duplicate. Read the labels as printed, keeping any numeric codes as text. Both cases use the same attendance report. The reading represents report value or hold status.

1. Identify the change in visit identifier. Give both values and the units or categories. Which features stay fixed?
2. What happened to outcome? Read the exact second status and give a reason for the transition. A category has no arithmetic distance.
3. Count manual mapping work. Which local site loses meaning even if the destination field is present?

## If you get stuck
Use All settings to check lines 3 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect slots.csv, visits.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
