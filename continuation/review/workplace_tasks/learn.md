# Independent reconstruction · Workplace tasks

Extract the [four input tables](results/inputs.zip) privately. Keep WR-05/scoring closed until predictions are saved. Refer to the [design](design.md) for exact settings. Save your initial prediction, reconstruction, corrections and any help. Open the [worked key](answers.md) only after completing the oral challenge.

## WR-05

1. **Predict.** Draw a pulse split across two files. Predict what happens if the second file forgets the final above-threshold sample in the first.
2. **Build.** Group signals.csv by trace and sort by sample. Check for 1,200 consecutive samples starting at zero. Ignore the meaning of each name. Identify contiguous runs strictly above 0.5.
3. **Detect.** Select the highest sample in each run, earliest on ties. Retain a peak only if separated from the last accepted peak by at least five samples. Repeat at 11 and 22 samples.
4. **Restart.** First process the whole trace. Then cut into 20-sample files. Compare offset zero with an initial ten-sample file followed by full files and any remaining tail. Clear both run and spacing state between files.
5. **Score.** Freeze predictions, open scoring/labels.csv and reconstruct each programmed event interval from the design. Record zero-hit intervals, extra hits and detections during the quiet period. Rebuild the fixed pace, 20-second pause comparison.
6. **Challenge.** Try the same pace and pause with 11-sample separation and a five-sample initial file. For B compare the total count with the number of distinct events hit.
7. **Defend.** Explain how a correct total could conceal errors. Name an independent event annotation that would be needed outside this scripted example.

## HW-05

1. **Predict.** In work.csv mark break blocks. Determine how many productive blocks each worker must handle to split scheduling evenly.
2. **Build.** Start with worker one. Select six exchange positions among the last 27 productive blocks. Switch workers at the start of each selected block. Discard schedules without equal assignment counts.
3. **Replay.** Add both queues' arrivals before work, including during breaks. At an exchange subtract two minutes per worker. Complete at most one case per available minute in each queue.
4. **Measure.** Record assigned streaks between breaks or exchanges. Record active scheduling streaks separately, stopping when idle. Count both queues still pending at close.
5. **Select.** Rank schedules by pending total then longest assignment and reverse these priorities in a second comparison. Apply the workload and chronological tie rules in the design.
6. **Transfer.** Use one exchange with zero lost time. Multiply worker one's completed scheduling minutes by the fixed A minute counts and worker two's by the paused B counts. Compare labeled totals with the full-trace 11-sample rule.
7. **Defend.** Explain why equal planned blocks may hide unequal completed work. State explicitly why the cross-study multiplication is a hypothetical transfer test.

## EX-03

1. **Predict.** In entries.csv identify the second mismatch at full uptake after removing outages. Predict which control can recover an interrupted checkpoint.
2. **Build.** Charge manual time outside uptake and at an outage. Otherwise charge capture and verification for every attempted entry. Flag every second actual mismatch for interruption.
3. **Reconstruct.** Stop at half of a 60-second repair. Compare resumption with text, restart with voice, manual fallback and an unavailable control. Keep uncommitted drafts separate.
4. **Aggregate.** For each complete route subtract full elapsed time and one four-hour training charge from the manual annual total. Repeat with zero repair duration to isolate fixed costs.
5. **Calculate.** Divide the zero-repair time margin by correction equivalents for the time threshold. Separately derive the threshold covering a $300 fee at $36 per hour and half conversion.
6. **Challenge.** Restrict access to voice only for checkpoint recovery. Count incomplete entries and decide whether annual benefits remain comparable.
7. **Defend.** Demonstrate a failed recovery and a completed path. Explain why the demonstration cannot establish usability or real savings.
