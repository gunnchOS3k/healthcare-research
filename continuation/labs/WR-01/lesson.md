## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/tech/README.md for assumptions and units. The original rebuild assignment below remains separate.

# WR-01 · Build the motion analysis in seven steps

Plan three sessions. First compute features by hand, then reproduce one recording in a workbook, then use Python to compare every mask. Save your predictions and keep your working files separate.

## 1. Read a three-axis recording

Copy [traces.csv](../../../projects/WR-01/traces.csv), [rotations.csv](../../../projects/WR-01/rotations.csv), [masks.csv](../../../projects/WR-01/masks.csv) and [starter.py](../../../projects/WR-01/starter.py) into a practice folder. Rename the starter copy practice.py. Import the three CSVs into a workbook as Traces, Rotations and Masks. Use comma separators and keep headers on row 1. Preserve the order. Import the missing column in Masks as text so its space-separated IDs stay together.

A vector has three components. In Traces, A gives the motion, B is the sample index and C is time in milliseconds. D through F are acceleration without gravity, in meters per second squared. G through I are angular velocity, in degrees per second. Never add acceleration to angular velocity. Rows 2–201 are the cycle, 202–401 the pulse and 402–601 the mixed trace. Check that each trace begins at index zero and ends at 199. The last timestamp is 3,980 ms because sampling begins at time zero.

Choose one prediction to write down. Which matters more for a single brief pulse, losing forty consecutive samples or losing forty dispersed samples? Which might matter more for a repeated cycle?

In the studio, select pulse, gyro, quarter and burst. The chart displays the mask with the smallest retained peak. Check its sample numbers in masks.csv. Switch to intact, then change only the axes. Explain why the peak in the chart stays the same while the x component can change.

## 2. Rotate a vector by hand

Begin with (3, 4, 0). Square each component, add and take the square root. Its length is five. A quarter turn changes the vector to (−4, 3, 0) because the three rows of the matrix request negative y, x and z in that order. Check its length. Explain why the x magnitude changed even though the length stayed the same.

For an arbitrary row (a, b, c) and vector (x, y, z), a dot product equals a times x plus b times y plus c times z. The three row dot products give the three rotated components. On Rotations, columns C through K store the nine coefficients, three at a time. Column B is the first affected index. In remount the matrix begins at index 100.

## 3. Calculate an intact cycle in a spreadsheet

In Traces, type these expressions in row 2. Fill J through P down to row 201. These calculations use the gyroscope only. J through L apply the quarter turn. M and N hold squared lengths. O is the rotated squared x component. P is the rotated length.

```
J2  =-H2
K2  =G2
L2  =I2
M2  =SUMSQ(G2:I2)
N2  =SUMSQ(J2:L2)
O2  =J2^2
P2  =SQRT(N2)
```

Leave Q2 empty. Type the next formula into Q3 and fill through Q201. It computes the squared change from the previous vector. A squared difference compares corresponding components.

```
=(J3-J2)^2+(K3-K2)^2+(L3-L2)^2
```

Put the following formulas in separate empty cells. RMS means root mean square. Average the squares first, then take the square root. A simple average of signed x values can cancel movements in opposite directions.

```
=SQRT(AVERAGE(O2:O201))
=SQRT(AVERAGE(N2:N201))
=MAX(P2:P201)
=SQRT(AVERAGE(Q3:Q201))
=SQRT(SUMSQ(G2:G201)/COUNT(G2:G201))
```

The first four results are turned x RMS, vector RMS, peak and step RMS. The last is original x RMS. Compare the first and last using 100 times their absolute difference divided by the last. Expect 25%. Compare M and N for several rows.

## 4. Remove a gap without making a false jump

Duplicate Traces as Burst. Use the contiguous mask with seed 6113. On a fresh part of Burst enter the following for pulse rows 202–401. These formulas use the original angular velocity axes. R marks retained samples, S holds retained squared length and T holds retained length. Leave U202 blank and begin U at row 203.

```
R202  =--OR(B202<82,B202>121)
S202  =IF(R202=1,SUMSQ(G202:I202),"")
T202  =IF(R202=1,SQRT(S202),"")
U203  =IF(AND(R203=1,R202=1,B203=B202+1),(G203-G202)^2+(H203-H202)^2+(I203-I202)^2,"")
```

Fill each formula through row 401. Count numbers with COUNT, which skips the empty text results. There should be 160 retained lengths and 158 valid steps. Compute vector RMS with `=SQRT(AVERAGE(S202:S401))`, peak with `=MAX(T202:T401)` and step RMS with `=SQRT(AVERAGE(U203:U401))`. In a copy, set R to one everywhere and compare the peaks. The gap hides the largest pulse. Never replace missing readings with zero or join the two sides as adjacent samples.

## 5. Program the features

In a text editor open practice.py. In Terminal type `cd ` with a trailing space, drag the practice folder into the window and press Return. Run this command after replacing each unfinished line beginning with raise.

```sh
python3 -B practice.py
```

Inside turn, create a tuple of three dot products. Multiply corresponding entries using zip. For describe, keep a dictionary from original index to vector when the index is absent from the missing set. Reject a completely empty trace. Build three lists for squared x, squared vector length and squared changes. Only append a change when the previous original index survives.

```python
for i,v in kept.items():
    x2.append(v[0]**2)
    lengths2.append(sum(a*a for a in v))
    if i-1 in kept:
        previous = kept[i-1]
        steps2.append(sum((a-b)**2 for a,b in zip(v,previous)))
```

Take the square root of each list mean with math.sqrt, and the square root of the largest squared length for peak. Use None for step RMS when there are no consecutive pairs. Return retained count, change count and a dictionary with keys x_rms, vector_rms, peak and step_rms.

For change, return None for an undefined value or zero reference. Otherwise calculate 100 times the absolute difference divided by the absolute reference. In summarize, sort defined errors. Use statistics.median, then element `math.ceil(.90*len(errors))-1` from the sorted list, then max. This converts a one-based rank to a zero-based index.

## 6. Expand to every condition

Use read from the starter. Build a dictionary for each motion and channel. For each row convert the sample to int and the three selected values to float. For a frame, turn the nine numeric entries into three tuples. Keep all samples before start unchanged and use turn on later samples. Split each mask with `set(map(int,row["missing"].split()))`. Empty text yields an empty set.

1. For every motion and channel save the four features for the native full series before entering the frame loop.
2. For each frame and mask, call describe on the transformed series and the missing set. Keep all four values together with the motion, channel, frame, loss, seed and counts.
3. Compare each feature with its own saved native intact value, even after rotating or removing samples. Save one comparison row per feature.
4. Group by motion, channel, frame, loss and feature, leaving out seed. Summarize each group. Save three CSVs using csv.DictWriter, writeheader and writerows.

Check 984 feature rows and 3,936 comparisons. Rank pulse gyro features by median error, then by maximum error, under a quarter turn and a burst. Explain any change in ordering. Inspect seed 6113 by hand before opening [the notebook](../../../projects/WR-01/features.ipynb).

## 7. Verify and defend

Return to the original WR-01 folder. Run the reference separately.

```sh
python3 -B run.py --output check
python3 -B -m unittest discover -v
```

Compare your [features](../../../projects/WR-01/results/features.csv) before comparing [summary measures](../../../projects/WR-01/results/stability.csv). Test that all fixed rotations preserve length under the same mask. Try remount with an intact pulse. Explain why differently oriented vectors across the frame boundary can inflate the step measure.

Write a short [limits card](../../../projects/WR-01/limits.md) in your own words. Record when an estimate would be undefined, what a peak can conceal and what would require a separate physical experiment. Finish the [independent brief](../../../projects/WR-01/challenge.md) without the notebook or practice script. Save your results before checking [answers](../../../projects/WR-01/answers.md).

## First practice session · read a comparison
Open Experiment. Select setting = 1Hz 0 intact. Choose Keep for comparison. Find vector rms dps. Write down the reading and what one row represents.
Select setting = 1Hz 0 phase. Read the labels as printed, keeping any numeric codes as text. Both cases use 1 Hz signal and 0° mounting. The reading represents vector RMS in degrees per second.

1. Identify the change in sample retention. Give both values and the units or categories. Which features stay fixed?
2. What happened to vector_rms_dps? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Compare storage per trace at the same duration. Which movement loses detail when a long gap covers its peak?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect masks.csv, rotations.csv, traces.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
