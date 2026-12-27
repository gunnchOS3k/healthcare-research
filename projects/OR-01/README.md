# OR-01 · A room, a waiting list and a recovery bottleneck

When a procedure ends and the recovery bed is still occupied, the operating room cannot accept its next booking. This fictional exercise traces that delay across a list and asks how much planned space between procedures changes cancellations and overtime.

**Start here.** Open the [seven-step guide](learn.md) with [cases.csv](cases.csv). Work on paper or in a spreadsheet before completing the [Python scaffold](starter.py). Save your attempt before comparing the [answer key](answers.md). Use [the independent brief](challenge.md) and a fresh copy of the input to attempt the project again later.

## Run the complete example

In a terminal inside this folder, use standard Python 3.9 or newer. No installation or internet connection is required beyond Python.

```
python3 -B -m unittest discover -v
python3 -B run.py --output replay
```

The tests compare fresh results with the checked-in tables. The second command writes a separate set in replay. Running without the output option replaces the reference results. See [run.py](run.py) and [test_schedule.py](test_schedule.py).

## Data and outputs

- [Input](cases.csv) contains 200 synthetic days and 1,023 scheduled cases. Day and position identify a booking. The final two columns are procedure and recovery durations in whole minutes. [generate.py](generate.py) prints a new copy of these exact lists with seed 271828. Use `python3 -B generate.py > my_cases.csv` to keep the original intact.
- [Trace](results/trace.csv) records the first day in every scenario. Event times are minutes after opening. The candidate time is evaluated even for cancelled cases. Blank event fields mean the step never occurred.
- [Daily ledger](results/daily.csv) holds one row per pairing, bed count, buffer and day. Late and cutoff are mutually exclusive cancellation reasons. Overtime, blocking and start delay are total minutes.
- [Policy table](results/frontier.csv) summarizes 36 scenarios. The three score columns weight cancellations by 15, 60 or 120 minutes. Delta and interval columns compare score60 with zero buffer within the same pairing and bed count. Efficient equals 1 for an undominated overtime and cancellation pair. Delay per done uses completed bookings. Blocking and overtime per case use all bookings.

Read the [decision memo](memo.md) and [G05 draft](G05.md) after forming your interpretation. This AI-assisted training example awaits human review. All thresholds and preferences are invented. It offers no guidance on clinical scheduling, transfer or cancellation.
