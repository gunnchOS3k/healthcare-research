# PH-03 • Could someone understand the first step?

1. **Explore.** Compare strict and generous readings. Predict which omission will persist.
2. **Explain.** A page giving general opening hours earns a question mark for intake. Specific registration hours earn 1. No timing information earns 0. A general-hours-only page contributes one missing under strict scoring and none under generous scoring.
3. **Reproduce.** Run `python3 -B run.py --output check` from community and read check/PH-03.csv.
4. **Guided rebuild.** Start a table with one row per directory.csv page. Code intake, language or interpretation and service group. Use 1 for explicit text, ? for indirect hints, 0 if absent in the reviewed text. Count missing in each column. A complete row needs all three. Check the denominator after removing one page. A changed site warrants a dated new observation.
5. **Alone.** Recode the pages before consulting codes.csv. Document unavailable sites separately.
6. **Extend.** Separate service overviews from registration pages. Describe the tradeoff between comparability and sample size.
7. **Defend.** Explain why one page cannot establish service availability.

Check yourself. Is an office schedule an intake schedule? Is absence of a language statement proof of no support? Does omission change the denominator?
