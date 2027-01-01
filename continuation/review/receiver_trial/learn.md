# Independent practice · Which observation belongs to which minute?

Use the [input-only package](results/inputs.zip) and [local rules](design.md). Start without the answers or completed receiver. This exercise requires no service or real data. Assign one person to hold the reference folder, or leave it closed until you have saved your own decoded output. A learner's actual reconstruction and oral review remain outstanding.

## 1 · Explain what could go wrong

Draw three boxes labeled message, recovered rows and source. Write one question for each arrow. In everyday language explain why two copies of the same list can agree even when an appointment was assigned to the wrong person. Predict whether matching all reported speeds proves the right minute received each speed.

## 2 · Inventory the records

Open only the three wire files and the session pin. Identify the device, observation IDs, provenance targets, patients and encounters. Read the local quantity units and packet codes. Note which fields permit an explicit unknown. Look for two ordering differences between the motion files. Make a blank table with one minute identifier, two quantities for packets and a speed field. Make another with encounter identifier, patient, start, end and minutes.

## 3 · Trace one example by hand

Follow minute 2 in both motion messages. Resolve the device reference, locate the matching provenance target, check the expected observation window and find each component by its code. Then compare minutes 7 and 10. Convert both endpoints for visit v1 to UTC. Show why comparing the original clock strings directly could be misleading. Preserve a false active flag explicitly.

## 4 · Implement a reader before opening the source

1. Read a JSON collection. Reject repeated object names before simplifying the object. Require the declared types, including Boolean and integer distinctions.
2. Index resources by absolute URL and verify resource type and identifier. Resolve links against that index. Validate the exact channel fields, codes, units, windows, activity and duration rules.
3. Record held requests separately. For accepted messages produce typed rows keyed by minute or resource type and identifier. Never fill an absent field with a guess. Preserve zero and explicit unknown separately.
4. Save the results. Then open reference and check your source inventory, quantities and UTC endpoints. Match all keys and fields. Write down every changed coordinate, including the old and new values.

## 5 · Try to fool a weak comparison

Work on fresh copies. Exchange only the speeds for minutes 2 and 11, then 2 and 3. For a third copy exchange the entire quantity and packet components for minutes 2 and 3. Leave identity, period and provenance at the original slots. For visits, compare exchanging v1 and v2 subjects with exchanging their subjects, periods and lengths together. Compare counts, unordered values by column, unordered complete rows and finally rows joined by ID. Keep duplicate multiplicity in both unordered checks. Explain which checks accepted each change.

## 6 · Rebuild the full grid

Implement the 265 additional cases specified in the design. Do not change the reader after seeing results without keeping the failed version and recording why. Include neutral changes, identical-value exchanges, wrong types and broken references. Save one row per intervention with outcome, changed fields, row count and shortcut decisions. Verify all motion pairs are present once per writer. Derive a separate counting formula using the number of minutes that share a packet count. Use the full private folder only after your independent attempt if you want to replay the 102 historical examples. Their generator and answers are intentionally excluded from the practice kit.

## 7 · Defend the interpretation

In two minutes answer three questions. Why can both readers agree while the source differs? What does the complete-row shortcut lose? Which result would still be true if the two motion streams were actually duplicate copies? Then identify an assumption requiring a new source, a distinct implementation team and an independent reviewer.

Retain your original reader, output table, discrepancy log and brief explanation. Compare with the [worked key](answers.md) after recording your own answer. One correct output is insufficient evidence of independent mastery.
