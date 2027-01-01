# Where did the waiting move?

1. Select two reviewers and clustered arrivals. Predict the next bottleneck after removing duplicate entry.
2. Explain day one ID 2. This request arrives at minute 19, starts at 43, finishes desk work at 48 and returns after forms at 56.
3. Read journey_log.csv. The second registration starts at 81 and ends at 86. Review begins at 94 and ends at 107. Compute each wait separately.
4. Begin with all first arrivals in a time-ordered list. Pop the earliest eligible entry. Update desk availability. Insert any required return using the calculated form completion, then sort again. Once desk service is complete for everyone, sort review arrivals and update the earliest free reviewer. If later initial arrivals always precede returns, check reinsertion.
5. Rebuild from challenge.md and raw requests alone.
6. Extend by adding remote form time before arrival. Report both recorded visit time and total burden.
7. Decide how to protect people whose wait rises. Defend a measurement plan without treating duration as satisfaction.

Check yourself. How long does ID 2 wait? Does removing reentry also remove the form? Do all matched visits improve under two reviewers with arrival spacing and no repeated desk work?

## First practice session · read a comparison
Open Experiment. Select setting = 2-0-1. Choose Keep for comparison. Find elapsed min. Write down the reading and what one row represents.
Select setting = 2-0-0. Read the labels as printed, keeping any numeric codes as text. Both cases use two reviewers and clustered arrivals, retaining the form. The reading represents mean elapsed minutes.

1. Identify the change in repeat desk service. Give both values and the units or categories. Which features stay fixed?
2. What happened to elapsed_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Charge repeated registration time to the desk that initiates it. Which journey repeats a step despite shorter waits?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect requests.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
