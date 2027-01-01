# HI-01 | Two reports with the same headline
1. **Explore.** Compare imported and linked counts. Predict which slots conflict.
2. **Explain.** A booked slot is eligible even with no visit. One attended slot among two eligible ones gives 1/2. An open slot adds nothing.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-slots`. Filter audit.csv to HI-01.
4. **Guided rebuild.** Draw slots.slot → booking → booked denominator. Draw slot.encounter → visits.visit → unique matches → numerator. In parallel sum imported_visit_flag for booked rows. If a match appears twice, stop and inspect the link before counting. Empty links differ from unresolved nonempty links.
5. **Independent.** Use challenge.md and the two CSVs in a blank sheet.
6. **Extend.** Split a visit across two slots and specify which unit your measure uses.
7. **Defend.** What happens to cancellations? Can an equal total conceal two mistakes? What does zero bookings mean? Explain which line of evidence you would retain.
