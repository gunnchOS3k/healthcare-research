# Who should reread the brief?
1. Explore. Compare a peer and specialist using the same high-priority queue.
2. Explain. D06 has 16 late out of 80. Exact equality to 20% requires review. The first reader passes the faulty recommendation. Both alternatives flag it when asked.
3. Reproduce. Run `python3 -B run.py panel-copy` from oversight. Compare D06 under high and all.
4. Guided rebuild. Freeze error labels from the register. Filter eligible IDs before counting budgeted reads. Merge first and second holds with OR. A missed error has neither hold. A correct row held twice is still one false hold.
5. Alone. Reconstruct the nine scenarios from the three CSVs. Verify which high-priority items fit within twelve minutes.
6. Extend. Change queue order without using hidden error labels. Compare the risk of displacement.
7. Defend. Propose how to measure real reviewer agreement without sharing answers in advance.

Check yourself. Which high-priority cases fit three reads? Who escapes the full specialist path? What is the extra time?

## First practice session · read a comparison
Open Experiment. Select setting = high peer up to 12. Choose Keep for comparison. Find high missed. Write down the reading and what one row represents.
Select setting = high specialist up to 12. Read the labels as printed, keeping any numeric codes as text. Both cases use high-priority queue capped at 12 and seven second reads. The reading represents high-priority faults missed.

1. Identify the change in second reader. Give both values and the units or categories. Which features stay fixed?
2. What happened to high_missed? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Pay for the review time. Who bears the missed high-impact case if the review queue is capped?

## If you get stuck
Use All settings to check lines 4 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect briefs.csv, cards.csv, register.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
