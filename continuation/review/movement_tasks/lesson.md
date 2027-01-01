# Movement scripts · Independent reconstruction

Start in the extracted Practice.zip folder with a blank local worksheet or script. Each project directory contains one signals.csv with `trace`, `sample` and `value`. Trace IDs are opaque and restart in each project. The sample index starts at zero. Values are dimensionless. Check for duplicate or missing indices. Do not infer labels from ID, file order or length. Never connect a sensor, camera, device or external service.

For each project, save a prediction table keyed by project, trace and controls before consulting the separate scoring key. Only afterward join on project and trace, verify sample counts and use the group and truth fields. Keep your initial predictions and corrections separately. These exercises simulate algorithms, without testing actual people or devices.

## 79 · WR-02 · What does one tick change?

1. **Predict.** Read WR-02/signals.csv. Each trace lasts four seconds at 80 readings per second. Sketch why several distinct rhythms could score equally when only every tenth sample survives.
2. **Translate.** Use nominal rates 8, 16 and 40. For positions j from zero to four times the rate minus one, the regular index is j × 80 / rate. Stagger adds one to the index at odd j. Sparse adds one only where j leaves remainder two on division by four. Write the first six source indices for each rule at rate eight.
3. **Trace.** Compare keeping all selected values, dropping the central two nominal seconds and retaining only even j. Never renumber after deletion. Divide the chosen indices by 80 for actual timestamps. For the nominal-clock challenge instead assign each identical reading its regular time j / rate.
4. **Rebuild with guidance.** Center retained values using their own mean. For each quarter-Hz bin from 0.25 to 19.75, multiply by cosine of 2π times frequency times timestamp and sum. Do the same with sine. Add the two squared sums. Round power to eight decimals and retain every maximum. Check equal phases or opposite sine signs before interpreting tiny numerical differences.
5. **Rebuild independently.** Save candidate sets for all combinations before scoring. Join truth in Hz afterward. For one maximum require absolute error at most 0.25 Hz. Keep ties separate and record whether any tied candidate qualifies. Separately score forcing the smallest tied frequency. Plot candidate frequency against known frequency.
6. **Test.** Compare stagger sampling with a central gap against alternating loss at eight nominal readings per second. Diagnose any difference using retained index positions. Does the sparse pattern justify trusting every unique maximum?
7. **Defend.** Demonstrate one alias algebraically and identify which timing assumption changes it. State why knowing the scripted generator cannot establish what a real signal means.

## 80 · WR-03 · Repeatability protocol

1. **Predict.** Read WR-03/signals.csv at 20 samples per second. The artificial template contains ten slots. Some scripts omit a pulse. Predict how a count might change when a lost reading falls inside a pulse rather than between pulses.
2. **Translate.** For each trace multiply all values by a gain of 1, 0.8 or 0.65. Mark zero, one or two consecutive samples as missing per ten positions. View A starts each missing block at offset zero, B at offset five. Preserve every remaining sample and its index.
3. **Trace.** High means strictly greater than 0.5 after scaling. In split mode missing samples break a high run. In bridge mode join two observed highs across only one or two consecutive missing positions. A measured low always breaks the run. No endpoint extrapolation. Draw one example of each case.
4. **Rebuild with guidance.** Record the two high-run counts. Ten means complete, nine means omission. Other counts are unresolved. Preserve both raw counts even when both are unresolved. Save a count agreement flag and the absolute difference between views.
5. **Rebuild independently.** Compare all gains, widths and rules before joining truth. Group by speed after scoring. Tally both correct, exactly one correct, same wrong count and different wrong counts. For each view count unresolved scripts, complete scripts called omissions and omitted scripts called complete. Preserve the two true-count denominators.
6. **Test.** Compare two missing samples per ten under full and reduced gain. Try a pair of equal but incorrect counts. How does this affect agreement and correctness? Check that moving the mask has no effect at width zero.
7. **Defend.** Explain how changing speed can change the number of observed samples per pulse. Identify what new evidence would be necessary to study repeated acquisitions. Distinguish synthetic count recovery from any therapeutic interpretation.

## 81 · WR-04 · One attempt, two confirmation paths

1. **Predict.** Read WR-04/signals.csv. Each 40-sample window lasts two seconds with 50 ms steps. Predict how a requirement for another rise could affect both intended and idle windows. Use no truth labels during processing.
2. **Translate.** Open one attempt at the first reading at or above 0.45 or 0.75. Deadlines are 350, 500 or 700 ms after the opening, inclusive and capped at sample 39. No restart. Without a high reading record no attempt. Without confirmation by deadline record expiry.
3. **Trace.** Repeat requires another high following at least two consecutive low readings. Hold3 or hold5 requires three or five uninterrupted highs beginning with the opening sample. Either3 and either5 accept the earlier of repeat or the specified hold. A broken initial hold cannot restart.
4. **Rebuild with guidance.** Save first high, deadline, accepted sample or −1, and path for each trace. Count high samples and distinct high runs through the accepted sample or deadline. Use no samples after confirmation. On an invented example with a first high at sample five and another at 15 after quiet, compare a 350 and a 500 ms deadline.
5. **Rebuild independently.** Save all rules and settings before joining the intent field and amplitude range. For each range build the two-by-two table of intent versus activation. Average latency as accepted sample minus five times 50 ms, using intended successes only. Record −1 for an empty average. Sum high readings and rises over all intended windows, including misses.
6. **Test.** Try exactly-threshold highs, a single quiet reading, a broken hold, a late restart and a window with no high. Sketch a cancelable button-only alternative. Keep this alternative separate from the scripted comparison.
7. **Defend.** Compare a second-rise requirement with accepting either a second rise or a three-sample hold. Which outcomes might improve or worsen? Explain why high-reading counts cannot measure effort or user experience.
