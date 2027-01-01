# HI-05 | A minute with no signal
1. **Explore.** Compare writer A with B, then contrast zero to absent with an edited speed.
2. **Explain.** Session start plus six minutes gives minute seven at 00:01 UTC. It spans seconds 00 through 59. Zero arrivals leave no average to report.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-motion`. Compare recovered-A.json and recovered-B.json, then read trials.csv. Use the lab README for the independent libraries.
4. **Guided rebuild.** Number rows from one. Calculate start plus 60 times (index minus one) seconds. Key by observation ID. Check the device and target list. Translate a blank speed to missing, then require the components to agree. If midnight breaks the ordering, normalize offsets before sorting.
5. **Independent.** Use the HI-05 challenge and only its inputs to construct another collection.
6. **Extend.** Shift every clock together. Test the value of an external reference time.
7. **Defend.** How many received packets distinguish minutes 1 and 7? Which field can be legitimately zero? Why can a plausible change evade a parser? Defend one additional control.
