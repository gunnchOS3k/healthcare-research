# Reopen the unit • learner copy

Use only this folder. All people, schedules and monetary amounts are synthetic. Begin with design.md. The full historic comparison requires the research archive and is outside this practice packet. You can reconstruct every new arm from the three supplied tables. Write your own program or spreadsheet in a separate file. No internet access or packages are required.

## 1 • Identify the decision

Sketch one visit on paper. Draw a line from cleaned to posted to audited. Mark exactly when another person could enter the room under each clock rule. State which wait starts at arrival and ends at placement. Write down your prediction before opening any completed analysis. Separate the staffing question from any clinical safety decision.

## 2 • Read a census

Open opening.csv and cash.csv. Filter early to 16. Here early is a history identifier equal to the number of E visits. I means initially present, E and L are two old arrival groups, N is new. Days start at minute 0, 1440 and 2880. Each row has one visit. A blank event has yet to occur. For already placed visits the next milestones are recorded and stay, forms and transport are zero placeholders. Keep the milestones. For others, calculate clear as placement plus stay, then depart as clear plus the longer parallel task. Start and clean mark turnover start and end. Post and audit are finish times. Label every room at minute 2880. Name the next post and the next waiting visit. Work out their first possible times by hand for both rules.

## 3 • Build a small replay

Run python3 -B start.py to check input integrity if using Python. Import load from start in a separate file. Use load(16,10,0) for the first trial. In arrivals.csv take the first ten IDs of each day within seed 0, then sort by arrival and visit ID. The last two digits identify the daily index. Begin with the linked rule and cart. Advance five minutes at a time, starting at midnight on day three. At a tick finish work, assign ready rooms on a quarter hour, start available cleaning, then start eligible office work. Never start a job that crosses its shift or lunch. Advance through the next shift even if someone waits overnight. Record the first blocked placement. Test two equal timestamps and a clean requested at minute 875 of a day.

## 4 • Balance the books

Give every extra day one row. Reconcile office pay, terminal, paid breaks, posts, audits and idle time. Count the two cleaning shifts once per needed day and separate the premium from supplies. Keep paying the office for audit-only days. Start the ledger with the original two rows. Subtract each day's spending before depositing any receipts. Repeat with receipts 30 days later and run until paid. Show the lowest balance and final balance. Locate the first and last day on which a cleaning crew is needed.

## 5 • Reconstruct independently

Close your first attempt. In a fresh directory rebuild the schedule from the inputs using a different representation, for instance ordered event lists. Use a fresh copy of each census on every run. Try both histories, every daily load, both rules, three plans and all 256 streams. Export total new wait, count strictly above 60 minutes, old waiting, deadlines and cost per arm. Test identical visit sets, no overlaps, charge reconciliation, unchanged inputs and one audit per visit. Save a run command and input checksums with your submission.

## 6 • Estimate the difference

Within each stream divide the cart minus relief wait totals by the number of new visits. Calculate the linked difference minus the separate one in that same stream. Compute the mean, sample standard deviation divided by 16 and the two precision bounds for each series. Tabulate pairs with opposite signs, then count those also beyond one cycle on both sides. Compare both upgrades with baseline. Calculate the daily cart premium that balances average spending. Record a case where wait and cost criteria could disagree or explain why none exists.

## 7 • Defend the decision

Give a two-minute briefing. Draw the first delayed room, show one daily invoice and explain one sensitivity. Answer three challenges. Why does fast cleaning sometimes leave a room unavailable? Why is a stream the unit for uncertainty? What observation could disqualify the supposed upgrade? Hand in a one-page recommendation including an explicit reason to withhold a purchase. State who must confirm the release rule and how you would validate a prediction prospectively. No real names or records.
