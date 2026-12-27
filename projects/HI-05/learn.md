# HI-05 · From one row to a defensible exchange

**Your task.** Build a message, receive it without peeking at the original values, then audit what survived. The first two activities work on paper or in a spreadsheet. Later steps build a small program. Keep your predictions and code in a personal folder.

## 1 · Experience the failure

Inspect the [raw trace](windows.csv) before reading the message. Compare minutes 1, 4, 7 and 10. A packet is a transmission. A window is an expected minute of collection.

1. Predict which minutes have numerical results. How could a program accidentally discard a valid zero?
2. Select minute 7 in the lab. Then select 1. Record the different result fields.
3. Change the exchange path from AB to BA. A path names the writer first and reader second. Inspect minute 6. Explain how two timestamps with different calendar dates can represent the same instant.
4. Select a plausible speed edit, then a wrong unit. Predict which problem needs the original data to detect.

## 2 · Build a source ledger

Import [windows.csv](windows.csv) into a blank worksheet with the four original columns A through D. Do not fill empty cells. Use row 1 for headers and rows 2–13 for data. Fill down the following helper columns.

| Column | Purpose | Row 2 formula |
| --- | --- | --- |
| E | Coverage | `=C2/B2` |
| F | Distinguish three states | `=IF(ISBLANK(D2),"missing",IF(D2=0,"zero","positive"))` |
| G | Start seconds from session origin | `=60*(A2-1)` |
| H | Last included second | `=G2+59` |
| I | Input consistency | `=IF(C2=0,ISBLANK(D2),AND(ISNUMBER(D2),D2>=0))` |

Check whether your importer created actual blank cells. For the reference, use `=COUNT(D2:D13)`, `=SUM(C2:C13)` and `=AVERAGE(D2:D13)`. Compare the last formula to `=SUM(D2:D13)/12`. Explain the different denominators. Keep this sheet as your audit ledger.

**Vocabulary.** A resource is one record. An Observation holds a result. A Device identifies the synthetic source. Provenance lists who generated which records and when. A Bundle carries them together. A CodeableConcept combines a code and the system that defines it. A Reference identifies another resource by its address. These example addresses are labels and require no connection.

## 3 · Reproduce the provided exchange

Download the full project and extract it. In a terminal in HI-05, use the commands below. On Windows substitute `py -3` for `python3`. Use Python 3.9 or later. An individual run needs [run.py](run.py), [windows.csv](windows.csv) and [session.json](session.json) in the same directory. The tests additionally need the reference results and [test file](test_exchange.py).

```sh
python3 --version
python3 -B -m unittest discover -v
python3 run.py --output my-run
```

Open [writer A](results/bundle-A.json) in a text editor. Search for `lab-12-001` and `lab-12-007`. Compare the fields. Find both IDs in the Provenance target list. In [writer B](results/bundle-B.json), find those IDs again. Verify the order of the two packet components. Compare your ledger to one path in [the clean results](results/roundtrip.csv) before reading the [altered cases](results/mutations.csv).

## 4 · Build your own exchange with support

Create a new folder with [starter.py](starter.py), [session.json](session.json) and [windows.csv](windows.csv). Open the script in a text editor. Run `python3 starter.py` before editing. Each unfinished check will identify where to work. Replace one `raise NotImplementedError` at a time. Use the [field agreement](challenge.md) for exact identifiers.

### A. Construct the first record

1. In number, read the string in `row["mean_abs_gyro_dps"]`. Return None only when the string equals `""`. Otherwise convert it with float. Reject negative or nonfinite speeds, speeds without packets and missing speeds with packets. Packet counts arrive from the CSV as text, so use int before comparing.
2. In period, parse `session["start_utc"]` with `datetime.fromisoformat(text.replace("Z","+00:00"))`. Add `timedelta(minutes=slot-1)`. Add 59 seconds for the last included second. Output each time using `dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")`. Check minute 6 before continuing.
3. In choice, branch on `number(row) is None`. Make a dictionary containing either the coded absence reason or the quantity, using the shape in writer A. Keep a numerical 0.0 as a real value. Reject both fields on the same result.
4. Make a concept helper with a dictionary shaped like `{"coding":[{"system":uri,"code":label}]}`. Use the agreed local measurement code and the two packet codes. A component has its own code concept and valueInteger. Packet counts belong to the same minute as the speed.

### B. Send and receive

5. In send, begin with a Device and a list of observation addresses. For every sanitized row, format its suffix with `str(slot).zfill(3)`. Add the ID, status, concept, device reference, period and two components to the Observation. Merge the dictionary returned by choice. Store each resource with its fullUrl in an entry. Add one Provenance record listing every observation address. Return `json.dumps(bundle,allow_nan=False)` so a real serialization step separates writer and reader.
6. In receive, parse the JSON. Count the original entries before indexing by fullUrl. Reject duplicates, absent resources or disagreement between the expected URL and actual type and ID. Check the provenance target set and its length, its agent and recording instant, and each device link.
7. For each expected ID, compare the period to the scheduled instants after converting to UTC. Index packet components by their concept codes. Check that both counts are integers with 0 ≤ received ≤ expected and that expected agrees with the schedule. Never accept a boolean as a packet count.
8. Confirm the allowed result field, unit, absence rule and measure code. Append one tuple per minute in slot order. Return the list. Only after it returns should your separate audit compare the values with the original CSV.
9. Write a second sender that builds a reversed inventory and formats instants with `dt.astimezone(timezone(timedelta(hours=-6))).isoformat()`. Do not change a UTC time by attaching a different label. Write a second reader that calculates slot from the normalized start minus session origin. Reject remainders when dividing elapsed seconds by 60, then add 1 to obtain the slot. Check the ID last. Avoid calling the first reader from the second.
10. Use nested loops over both writers and both readers. In each pathway save the clean result, then make a separate `deepcopy` of its original Bundle for each change listed in the assignment. A validation exception counts as reject. An accepted row differing from your audit ledger counts as mismatch. Compare your outcome table with the original, one trial at a time.

## 5 · Reconstruct without the reference

Close the examples, workbook and practice code. Download the independent kit. Complete the [assignment](challenge.md) in an empty folder with the supplied inputs. Include the alternate session. A second reader should be able to reproduce your result from the files you submit.

## 6 · Extend one assumption

Propose one new case that both readers might mishandle, such as a partial window with an implausibly high but finite value. State what the receiver could know from the message alone, what requires independent information, and what happens to analysis eligibility. Run the case on a copy. Save both the prediction and any surprising result.

## 7 · Defend the decision

Give a two-minute briefing with one missing window, one equivalent representation and one plausible edit. Name a limitation of the shared implementation. Submit your source, both output ledgers, the new fixture, a one-page decision memo and a brief attribution record. Then use the [answer key](answers.md) to identify any unresolved discrepancies.
