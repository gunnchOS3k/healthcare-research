# HI-02 | Can a valid link identify the wrong person?
1. **Explore.** Select clean, broken subject and reassigned patient. Predict which an index of known URLs could catch.
2. **Explain.** Each visit points to a person. A false active flag is information. For v1, 10 minutes to midnight plus 10 after gives 20 uninterrupted minutes.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-exchange`. Open visits.json and recovered-visits.json in that folder. The external columns remain unrun in this mode. Follow the lab README for the full check.
4. **Guided rebuild.** Read people.csv as text. Convert true and false to Boolean values. Build an ID dictionary. For each visit, expand its subject URL, parse timestamps with offsets, subtract instants in seconds and divide by 60. Map back and compare each retained value. If false becomes true, inspect whether you treated a nonempty string as truth.
5. **Independent.** Close the output files and start the HI-02 challenge with a new directory.
6. **Extend.** Try switching both the period and duration coherently. Predict which check can notice.
7. **Defend.** Does reversed order matter? Why preserve false? Can a correct duration and valid subject still give the wrong assignment? Present one negative control to the board.
