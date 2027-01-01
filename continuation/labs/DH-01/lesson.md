## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/tech/README.md for assumptions and units. The original rebuild assignment below remains separate.

# DH-01 · Recreate a telemetry review workflow

**Your role.** Build a work plan for a research coordinator. Use fictional packet counts and a timer model. No wearable, clinical background or specialized software is required. Start with a spreadsheet or paper. Use a personal copy for code changes. Save each prediction before checking the [worked answers](../../../projects/DH-01/answers.md).

## 1 · Experience the problem

Open the [12-minute trace](../../../projects/DH-01/windows.csv). A one-minute window contains up to 60 packets. Each packet is a small transmission. The web of decisions begins with a simple question. How can you tell whether a blank measurement represents quiet motion or a missing record?

1. Compare minutes 1 and 7. Identify which has a measured zero and which has no reading.
2. Predict whether grouping four minutes into one review can affect how many packets actually arrive.
3. Sketch two clocks on paper. Label when the last packet could arrive and when the reviewer finishes. The difference is the lag.

## 2 · Build an exception rule in a spreadsheet

Import windows.csv into a blank worksheet. Leave A through D in file order. The first data row is 2, and the last is 13. Put 95% in L2 and batch width 4 in L3. Enter the formulas below in row 2 and fill down to row 13. Dollar signs keep the settings fixed when filling.

| Column | Meaning | Row 2 formula |
| --- | --- | --- |
| E | Fraction received | `=C2/B2` |
| F | Hold flag, 1 means investigate | `=IF(E2<$L$2,1,0)` |
| G | Batch close in minutes | `=MIN(12,ROUNDUP(A2/$L$3,0)*$L$3)` |
| H | Scheduling lag in seconds | `=60*(G2-A2)` |
| I | Held lag only | `=IF(F2=1,H2,"")` |

1. Count exceptions with `=SUM(F2:F13)`. Which count exactly meets the 95% threshold?
2. Use `=AVERAGE(H2:H13)` for all-window delay and `=MAX(I2:I13)` for worst held delay. If the hold count is zero, label the latter unavailable. Zero would imply a held item was processed instantly.
3. Compare widths 1 and 4 at 95% then 90%. Record accepted count, reviews, mean and worst delay. For this first exercise there is no processing time. Verify against [the original scheduling-only results](../../../projects/DH-01/results.csv), whose delay columns are in **minutes**. Change your seconds to minutes before comparing.
4. Explain how a looser threshold can change apparent performance without replacing a packet.

## 3 · Reproduce the existing study

If using the repository, open a terminal inside DH-01. Check the version, run the tests and write a separate copy of the results. On Windows, replace `python3` with `py -3`. Python 3.9 or later is sufficient.

```sh
python3 --version
python3 -B -m unittest discover -v
python3 run.py --output my-run
```

If working from the offline file alone, download [run.py](../../../projects/DH-01/run.py) and [windows.csv](../../../projects/DH-01/windows.csv) into the same folder for the final command. The [full tests](../../../projects/DH-01/test_review.py) additionally require the original tables from the repository. Check that my-run contains example.csv, summary.csv, sessions.csv and burst.csv. Match the row counts to the [data dictionary](../../../projects/DH-01/README.md). Record the command and first mismatch, if any.

## 4 · Reconstruct the review queue

### A. Build a clock by hand

Put aside the short trace. On a new sheet make minutes 1 to 60 in column A. Imagine the first six windows disappeared and all others received 60 packets. Fill column B with 0 for minutes 1 through 6 and 60 elsewhere. Keep the missing windows in the schedule. Put 1 in column C when a count is below 57 and 0 otherwise.

On a second sheet make one row per batch. For a first run group minutes 1–2, 3–4, 5–6 and so on. The first batch has two exceptions. Use width 2, setup 45 seconds, inspection 5 seconds per minute and 25 extra seconds per exception. Write each elapsed time in seconds from the beginning.

| Field | Calculation |
| --- | --- |
| Ready | Last included minute times 60 |
| Start | Larger of ready and the previous finish. Use zero for the first previous finish. |
| Work | 45 plus 5 times number of slots plus 25 times exceptions in this batch |
| Finish | Start plus work |
| Delay per slot | Finish minus that slot's end minute times 60 |

Add work once per batch. Return the finish time to every minute it covers and calculate each lag separately. Repeat at widths 1 and 4. Trace at least eight minutes before opening [the event ledger](../../../projects/DH-01/results/burst.csv). At width 1, minute 2 must wait for the reviewer. Explain why.

### B. Generate the full study

Download [starter.py](../../../projects/DH-01/starter.py) and [windows.csv](../../../projects/DH-01/windows.csv) in the same folder. Save them with their original names. Run `python3 starter.py`. Each incomplete step reports that it needs your code. Replace one `raise NotImplementedError` at a time. Re-run between changes. The spreadsheet steps above also work as manual checks on your script.

1. In ordered, generate minute keys 1 through duration. Read each count with `received.get(t, 0)`. Preserve a separate list of missing keys in your own audit log. In flags, compare 100 times the received count to 60 times the percentage measured in whole points. Use a strict less-than test.
2. In lags, start with a free clock of zero. Loop through batch starts with `range(0, len(held), width)`. Slice at most width flags. The ready clock is 60 times the start index plus 60 times the actual slice length. Apply the clock rules above. For each included minute append its lag, then carry the finish into the next batch. A final partial batch must not wait for an imaginary minute.
3. In losses, generate minute keys 1–60. Use the pattern table below. Drop whole missing keys. Assign 55 packets to partial keys and 60 to others. Rotate retained keys with `1 + (t - 1 + shift) % 60`. Align to the expected schedule after rotating. Apply the same rotation to all policies.

| Name | Absent keys | Partial keys |
| --- | --- | --- |
| clean | None | None |
| scattered | 1, 11, 21, 31, 41, 51 | None |
| burst | 1 through 6 | None |
| partial | None | 1, 11, 21, 31, 41, 51 |
| mixed | 1 through 6 | 31 through 36 |

4. Write a driver outside the three calculations. Loop over the five patterns, thresholds of 90 and 95, widths of 1, 2 and 4, setup values of 0, 15 and 45 seconds, and shifts 0 through 59. Reset reviewer availability at the start of every replay. There are no random draws. Use 5 and 25 seconds for inspection and exceptions throughout.
5. Save a session ledger keyed by those five inputs. Count batches by rounding 60 divided by width upward. Total work is setups times batch count plus 300 inspection seconds and 25 seconds per held minute. Compute mean lag across all 60 slots, maximum lag among held slots, count of held lags strictly over 180 seconds and final overrun. Verify the independently derived work against your batch ledger.
6. Group by everything except shift. Average mean lag over shifts, take the largest worst held lag, and divide pooled late counts by pooled held counts. Multiply by 100 for a percentage. Leave held statistics blank if there are no holds. Compare against [90 summaries](../../../projects/DH-01/results/summary.csv) and [5,400 sessions](../../../projects/DH-01/results/sessions.csv).
7. Plot active seconds horizontally and worst held lag vertically for the three widths under a burst and 45-second setup. Draw a line at 180 seconds. Label the least active option that meets the limit. Replot at zero setup. Save a sentence explaining why the ranking changed.

## 5 · Rebuild independently

Close the completed files. Attempt the [independent seven-minute assignment](../../../projects/DH-01/challenge.md) in a blank workbook or script. The duration and one review width break the convenient divisibility of the reference design. Document whether your implementation preserved the final minutes.

## 6 · Stress the assumptions

Choose a question the existing scenarios leave open, such as an interruption at minute 4. Specify the pause duration, whether a current review pauses, and how a backlog is cleared. Keep the same loss trace before and after. Report one case where the change matters and one where it makes little difference. Verify a timing calculation by hand.

## 7 · Explain and defend

Give a two-minute briefing. Define the denominator, separate waiting from active labor, and name the decision rule. Explain why decreasing completeness requirements could make the workflow look cheaper. Present your own extension with one limitation and one next test. Retain your prediction, spreadsheet or script, tests, graph and memo. Score the evidence using the [worked key](../../../projects/DH-01/answers.md).

## First practice session · read a comparison
Open Experiment. Select setting = batch1 task0s drift+0. Choose Keep for comparison. Find late actual. Write down the reading and what one row represents.
Select setting = batch1 task240s drift+0. Read the labels as printed, keeping any numeric codes as text. Both cases use one-minute batches and synchronized clocks. The reading represents held minutes reviewed over 180 seconds late.

1. Identify the change in competing task each six minutes. Give both values and the units or categories. Which features stay fixed?
2. What happened to late_actual? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Budget reviewer minutes per hour. Does batching leave the longest-held records waiting past the stated limit?

## If you get stuck
Use All settings to check lines 2 and 8, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect windows.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
