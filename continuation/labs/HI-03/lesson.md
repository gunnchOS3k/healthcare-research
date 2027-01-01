## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/tech/README.md for assumptions and units. The original rebuild assignment below remains separate.

# HI-03 · Reconstruct a receiver in seven steps

Allow three practice sessions. You will first check ten readings in a spreadsheet, then automate the replays, then defend a release decision. Keep a brief record of predictions, changes and errors.

## 1. Identify what is being counted

Copy [clean.csv](../../../projects/HI-03/clean.csv), [faults.csv](../../../projects/HI-03/faults.csv) and [starter.py](../../../projects/HI-03/starter.py) into a new practice folder. Rename your starter copy practice.py. Open a blank workbook and import the two comma-separated files as sheets Clean and Faults. Keep headers in row 1 and preserve the original order. Clean has five columns A through E. Faults has six, A through F.

Count the numeric entries in Clean column B with `=COUNT(B2:B481)`. Confirm 480. A device repeats sequence numbers used by other devices. A reading's key therefore needs both A and B. An empty minute still needs an audit row. The Faults sheet identifies every expected minute even if nothing arrives.

In Clean type `=INT(B2/10)+1` in F2 for minute and `=MOD(B2,10)` in G2 for local slot. Fill to row 481. Slot zero begins each minute. Find B's first radian result, then a measured zero. Neither is automatically a defect.

## 2. Replay A's first minute

Work only in Clean rows 2 through 11 for this hand example. Faults row 2 says to add 6 milliseconds per sequence step, drop the first slot, repeat slot 7 exactly and change slot 8's unit to km/h. Calculate these helper columns in row 2. Fill down through row 11. The dollar signs stop the fault references moving.

```
H2  =3000+6000*B2
I2  =C2+B2*Faults!$C$2
J2  =ABS(I2-H2)
K2  =IF(G2<Faults!$D$2,0,IF(G2=7,2,1))
L2  =IF(G2=8,"km/h",E2)
```

H is the scheduled clock. I is the reported clock after drift. J is the magnitude of the timing difference. K counts transmitted copies. L is the received unit label. The first slot has a calculated time but zero transmissions, so skip its fields when checking the receiver. Sum K. Count positive K cells with `=COUNTIF(K2:K11,">0")`. Explain why the results differ.

## 3. Compare receiver rules

For this minute only the repeat is identical and the unit edit produces a visibly invalid label. Use these two tests in Clean and fill through row 11. The double minus turns a true answer into one.

```
M2  =--AND(K2=1,J2<=50,L2="deg/s")
N2  =--AND(K2>0,J2<=250,OR(L2="deg/s",L2="rad/s"))
```

Add each column separately. The strict rule counts six and reconciliation counts eight. Find the 56 ms residual and the repeated identity accounting for the difference. The row rule credits the sum of K. At a minimum of eight, write one pass or hold decision per rule. Separately record any alarms. An extra copy can deserve an alarm while one reading remains valid.

For the actual truth, start with ten distinct slots. Mark each lost slot and each wrong label. Add timing violations beyond 250 ms and conflicting repeat identities. Count each affected slot once. In this example the answer is eight. For B's seventh minute an interchange produces an allowed unit. The formula in N alone cannot detect this. It would also need a new condition for conflicting repeats.

## 4. Translate the replay to Python

Open practice.py in a text editor. Open Terminal, type `cd ` with a trailing space, drag the practice folder into the window and press Return. After every edit run the following.

```sh
python3 -B practice.py
```

Replace each unfinished line beginning with raise. Four spaces put a line inside a function. Start with scheduled, returning the H formula in Python. In edit, create an empty list. A packet contains four values. Use this pattern inside the function.

```python
for s,t,v,u in packets:
    slot = s % 10
    if "gap" in active and slot < int(plan["gap"]):
        continue
    if "clock" in active:
        t += int(plan["drift_step_ms"]) * s
```

Still inside the loop, if unit is active and the slot is 8, handle unknown by setting u to km/h. For flip, switch deg/s and rad/s without changing v. Append the resulting tuple. If copy is active at slot 7, append it again for same, append it with v increased by one for conflict, and add nothing for none. Return the list after the loop. Never modify the clean input.

## 5. Keep the receiver independent

In inspect, start an empty set of alarms. For rows return a length alarm if the list size differs from ten and always credit its length. Otherwise group packets by sequence.

```python
groups = {}
for packet in rows:
    groups.setdefault(packet[0], []).append(packet)
```

Fewer than ten groups triggers gap. For each group of multiple packets add copy to the alarms. Strict excludes any repeated group. Reconciliation excludes a repeated group only if `len(set(group)) > 1`. Check every received tuple for clock and unit errors using the corresponding thresholds from step 3. Add clock or unit to the alarm set for a failure and exclude that group. Credit one for each surviving group. Return alarms and count.

In truth use the original packets and plan directly. Do not call inspect. Collect a set of invalid sequence numbers and a set of fault names. Missing slots add gap and go straight to the next iteration. Evaluate the edited residual, repeated identity and edited label on surviving slots. Any repeat adds copy but only a conflicting repeat invalidates the slot. Any actual unit change invalidates the slot. Return the fault set and ten minus the size of the invalid set.

## 6. Replay all scenarios

Read both files with the starter's read function. Group clean tuples by device and minute. Convert sequence and time with int, and value with float. Loop over plans and retrieve the matching original packets using the device and integer minute. For the outer scenario loop use this pattern.

```python
from itertools import product
names = ("clock","gap","copy","unit")
for switches in product((0,1), repeat=4):
    active = {name for name,on in zip(names,switches) if on}
    label = "+".join(n for n in names if n in active) or "clean"
```

Inside each scenario, run edit and truth from the clean tuples. Apply the three receiver rules to the delivered list. Store one dictionary per scenario, rule and minute. Join sorted alarm names with spaces. Write 2,304 rows with csv.DictWriter, using writeheader before writerows. To check independence, change only the ordering of the delivered rows. None of the three counts should change.

## 7. Score and explain

Group by scenario and rule. Mark a true positive when both the truth and alarm sets are nonempty. A false positive means alarm without a defect. A false negative means a defect without an alarm. Neither gives a true negative. Repeat separately for membership of clock, gap, copy and unit for the two sequence rules. Divide true positives by all actual positives for sensitivity and false positives by all actual negatives for the false alarm rate. Multiply by 100 and leave a blank when the denominator is zero.

For thresholds eight, nine and ten separately compare whether valid and credited reach the threshold. Count both true releases, both holds and the two directions of disagreement. Save your detection and decision tables. Compare the all-fault case with unit alone. Identify how the same unit defect could go undetected in a minute that raised an alarm.

In the original project directory run the reference into a separate folder.

```sh
python3 -B run.py --output check
python3 -B -m unittest discover -v
```

Compare the [minute rows](../../../projects/HI-03/results/audit.csv) before comparing [decisions](../../../projects/HI-03/results/quality.csv). Explain any disagreement using one original slot. Close the implementation and try the [independent task](../../../projects/HI-03/challenge.md). Consult the [key](../../../projects/HI-03/answers.md) after recording your answer.

## First practice session · read a comparison
Open Experiment. Select setting = rows mis_scaled. Choose Keep for comparison. Find missed. Write down the reading and what one row represents.
Select setting = strict mis_scaled. Read the labels as printed, keeping any numeric codes as text. Both cases use 48 incorrectly scaled device-minutes. The reading represents faulty minutes missed.

1. Identify the change in receiver check. Give both values and the units or categories. Which features stay fixed?
2. What happened to missed? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. At the same review budget, how many valid windows are withheld? Include users whose devices have frequent gaps.

## If you get stuck
Use All settings to check lines 5 and 13, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect clean.csv, faults.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
