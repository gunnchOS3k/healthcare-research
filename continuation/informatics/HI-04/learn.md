# HI-04 | The cost of a safer prompt
1. **Explore.** Compare dual, prefill and confirm for visits v2 and v4. Write the error that each route could make.
2. **Explain.** In v1 the person ID, language and route are entered twice. Three plus three gives six fields. One verbal check consumes effort separately.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-forms`. Open audit.csv and filter HI-04.
4. **Guided rebuild.** Draw intake → desk transcription → final language. Then draw intake → copied fields → language confirmation → correction if needed. For each visit count nonempty typed cells, checks and mismatches in separate columns. A missing language needs a correction. A missing ID stops the record. If totals disagree, check whether you counted a check as typing.
5. **Independent.** Start from a blank worksheet and the forms challenge.
6. **Extend.** Set confirmation time to three times entry time and test whether the work ranking changes.
7. **Defend.** Where does transcription introduce error? Which prefill misses a value? What additional time would erase the savings? Explain how to test this with consenting users.
