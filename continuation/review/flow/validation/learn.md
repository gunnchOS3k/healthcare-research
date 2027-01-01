# Reconstruct the opening problem

This private learning extension can be done with paper and a calculator. Use the [answer key](answers.md) after the exercise. The analytical release calculation was developed after the simulation to explain its mechanics.

## 1 · State the decision

A fictional unit runs two intake desks and six bays. It can add one desk or one bay through final cleanup at equal cost. Write the contrast as bay minus desk for average waiting minutes. Predict its sign when a group arrives together and bays are free. Predict it again if all six existing bays are occupied.

## 2 · Draw a day

Start with six numbered visitors arriving at minute 0. Each needs 15 minutes at intake and 40 minutes in a bay. Reset takes 10 more minutes. Completed intake frees the desk even while the visitor waits for a bay. Assign queues by arrival at the relevant station, breaking ties by ID. Make a blank table with one row per visitor and columns for ID, intake start, intake finish, bay entry, exit, reset and wait.

## 3 · Calculate two extremes

Fill four copies of the table. Compare three desks and six bays against two desks and seven bays. First make all bays free. Next hold the first six bays until minute 60 while the seventh, if purchased, opens immediately. Wait equals time before intake plus time from intake finish to bay entry. Explain why each wait here equals bay entry minus 15. Compute each arm mean and the contrast.

## 4 · Derive a boundary

Hold the six existing bays until an unknown release minute r between 10 and 60 inclusive. No newly assigned bay can finish resetting earlier than minute 65. Group the intake completions by minute. For each group, calculate the earliest possible bay start using the later of its finish and the release. The first visitor in the extra-bay arm has immediate access after intake. Find r where the arms tie and where their contrast touches ±3. Check your formula at minutes 10, 30, 45 and 60.

## 5 · Rebuild one matched comparison

Open [daily contrasts](results/daily.csv) in a spreadsheet. Filter rate 1.25, shape mixture, scale 0.8 and rush 0. Split occupied 0 and 6 into two tables. Require 900 distinct day IDs in each. Match on day and verify identical visit counts. Subtract empty-opening diff_min from six-occupied diff_min on every day. Average the differences. Divide their sample standard deviation by 30 and multiply by 3.446365 for the interval half-width. Check the first day and compare your result to [changes](results/changes.csv).

## 6 · Reconstruct independently

Without opening the solution code, create separate arrival and transfer lines plus a time-ordered list of future events. Preload arrivals and any opening bay releases. Remove the earliest event, update available staff or bays and assign as many newly eligible requests as possible. Schedule each future intake finish and bay reset as soon as its service starts. Record departures before reset. Require unique IDs, chronological clocks and full capacity after drain. Compare your implementation to stages 3–4 before adding randomness from the [design](design.md). For one replication day, replay the same requests in both arms and retain the paired difference. Increase to 900 days only after deterministic checks pass.

## 7 · Defend the interpretation

Explain aloud why a nonzero average can remain inside the teaching band. Why could a rush have a different effect from six occupied bays? How would a later gap in arrivals affect interpretation? What observation would refute the synchronized-release assumption? Why can a precise result remain unsuitable for a staffing recommendation? Keep a record of mismatches and explain any corrected logic.
