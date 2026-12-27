# From a first question to an independent study

Start with one lab. A first attempt can be short. Work through the remaining activities over separate sessions. You can learn the reasoning on paper or in a spreadsheet before trying Python.

## First session

1. Open **index.html** in a browser. Choose **Patient flow** at the top. You have funding to investigate either an intake station or an observation bay. Write down your choice before changing the settings.
2. Set **Duration vs. baseline** to 80%. Compare the first 500 days with the second run. If the sign changes, what would you tell the director? Look at long waits as well as the mean.
3. Choose **Learning guide**. Follow one visit by hand. Use **Self-check** for feedback. Try the calculation again if the first result differs. Read the worked answer only after saving your attempt.
4. Write three sentences under **My contribution**. Name your decision, the number supporting it and one thing you could be wrong about. Choose a stage and save. Use **My notebook** to export your notes before moving files, switching browsers or clearing storage.

## Work files

**Guided work.** Choose **Full project**, unzip it, and make a working copy. Keep the original unchanged so you can check a result. Open CSV inputs in a spreadsheet or a text editor. Leave column names in row one. Import identifiers as text, especially geographic codes. Use a separate sheet for calculations and save the working file as a spreadsheet so formulas and extra sheets survive. JSON is a text file of named assumptions. Read it with a plain-text editor. The browser displays the lesson and data dictionary in each case.

**Python option.** With Python 3.9 or newer, open a terminal in the unzipped project folder containing run.py. On macOS, type `cd` followed by a space, drag the folder into Terminal and press Return. On Windows, open the folder in Explorer and use Open in Terminal. If needed use `py` in place of `python3`. The eighteen reference projects use only the standard library.

```sh
python3 --version
python3 -B -m unittest discover -v
python3 run.py --output my-results
```

First check that the tests report OK. Compare my-results to the supplied results folder. Then run `python3 starter.py` in your working copy. Unfinished steps are deliberate. Complete the first missing calculation, run again and save the error or discrepancy that helped you. Running run.py reproduces supplied work. Writing your own implementation is a separate step.

**Independent work.** On another day, download **Independent kit** for one project. To work through a set of six, choose the **Practice ZIP** beside that row of labs. Unzip the download in a fresh folder. Read START.txt and, if using the six-lab pack, copy My-attempt.md for each exercise. Open challenge.md with a text editor or select **Rebuild** in the lab. Start a blank sheet or program with the inputs only. The kit omits the solution, tests and answer key. Save your prediction and first output before returning to the studio. If you needed help, note exactly where and try that part again without it.

## A suggested sequence

| Lab | What to recreate | What to explain without notes |
| --- | --- | --- |
| [Patient flow](projects/HA-01/learn.md) | Two queues, paired days and a sensitivity analysis | Why shorter waits at intake can create a longer line at a bay |
| [Finance](projects/HF-01/learn.md) | Annual cash flows, a break-even test and spending limits | Why released hours might never appear as cash savings |
| [Workforce](projects/HW-01/learn.md) | Rate comparisons under common weights and missing responses | How changing denominators can reverse the conclusion |
| [Quality](projects/HQ-05/learn.md) | A time chart, checklist audit and decision thresholds | How an accurate calculation can still measure the wrong outcome |
| [Wearables](projects/DH-01/learn.md) | A timeline for a single reviewer under missing data | Why fewer reviews can create longer delays |
| [Access](projects/PH-01/learn.md) | Survey shares, uncertainty and a hypothetical trip model | What a geographic proxy can and cannot reveal |

## Projects 7–12

Start with Forecasting. Predict which method will do best before choosing an error measure. Then move from prediction to the consequences of a resource decision. Each new study works by itself. To see the connections, compare Motion exchange with Wearables, Community benefit with Access, and Hospital simulation with Patient flow.

| Lab | What to recreate | What to explain without notes |
| --- | --- | --- |
| [Forecasting](projects/AI-01/learn.md) | Four rolling test periods and area-level errors | Why a lower overall error can hide larger local shortfalls |
| [Staffing](projects/HW-02/learn.md) | Role-specific queues and overtime by hour | Why a scheduling change can reduce waits and still increase spending |
| [Supply chain](projects/SC-01/learn.md) | Daily inventory, order arrivals and fill rates | How correlated delays can remove the advantage of a second supplier |
| [Motion exchange](projects/HI-05/learn.md) | A FHIR observation, a round trip and a deliberately altered value | Why passing field checks cannot establish agreement with the source |
| [Community benefit](projects/CP-02/learn.md) | Household counts under overlapping service areas and alternative schedules | Why the ranking changes when the least-served county matters |
| [Hospital simulation](projects/EX-01/learn.md) | A linked event log and a payroll audit for paired days | Why a balanced ledger can coexist with an impossible work schedule |

For a final briefing, open your original capacity recommendation. Name the assumption that Hospital simulation changed, demonstrate it with one event and explain whether your recommendation survived. Keep a copy of both versions with the date, the files you used and the help you received.

## Projects 13–18

Begin with Motion features. Write your prediction for a missing block of data before checking the median and worst errors. Then try the other two measurement projects. For each one, save the number that most changed your interpretation. Use the final three projects to practice turning that evidence into an administrative decision.

| Lab | What to recreate | What to explain without notes |
| --- | --- | --- |
| [Motion features](projects/WR-01/learn.md) | Three-axis motion traces, rotation and two kinds of gaps | Why a small typical error can conceal a missing peak |
| [Message quality](projects/HI-03/learn.md) | A record of known faults, three checks and an error table | Why a stricter rule can hold a usable minute |
| [Digital access](projects/PH-02/learn.md) | A tract map, two denominators and uncertain rankings | Why two area totals cannot identify households missing both resources |
| [Operating rooms](projects/OR-01/learn.md) | Paired operating lists with beds and cancellation penalties | Why cancelled cases must remain in the denominator |
| [Reimbursement](projects/VC-01/learn.md) | An accrual and cash ledger under different payment lags | How a settlement can arrive after the service year |
| [Grant budgets](projects/RA-02/learn.md) | Grant selection, coordinator time and a fallback calendar | Why enough hours for the quarter can still mean a missed start |

**Independent briefing.** Choose one assumption a reviewer could reasonably challenge. In a fresh copy, change only that assumption and rerun the comparison. Present the first decision, a number that supports it, the revised decision and what you would need to collect before applying either to an actual organization. Keep the first attempt alongside the revision. A two-minute explanation and one traceable calculation are enough to start.

## Evidence to keep for each case

| Stage | Deliverable | Ready to move on when… |
| --- | --- | --- |
| Explore | Prediction | You can name the alternatives and the decision owner. |
| Explain | Diagram or glossary | You can define the units, denominator and source of each input. |
| Reproduce | One checked table | You have verified a row by hand and matched the baseline. |
| Rebuild with guidance | Original formulas or starter implementation | You can trace the result and identify an invalid input. |
| Rebuild independently | Dated blank-start attempt and discrepancy log | Someone else can rerun your file and reconcile it with the expected comparison. |
| Extend | New question, rationale and result | You made a prediction first and kept the result even if it contradicted you. |
| Defend | One-page memo and two-minute briefing | You can justify the decision, name the strongest objection and show what would change your mind. |

## From the project to your own writing

Read the working manuscript after your first independent attempt. Choose one results paragraph, trace every number to a calculation and outline a limitation that the paragraph might hide. Close the draft and write a new abstract for your extension, separating the original findings from yours. Ask a reviewer to identify one unsupported claim and one reproducibility gap. Record what you changed. Preserve previous versions and acknowledge any help. Submission, authorship and release require separate human review.
