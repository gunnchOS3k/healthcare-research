# Two short reconstructions

## PE-02 • The common day origin

Use the [first-day record](../../queues/results/journey_log.csv). Select ID 4, two reviewers and no duplicate desk work. The clustered row is 2-0-0 and the spaced row 2-1-0. A repeat still needs eight minutes for forms. The identical second_start and second_end values mark eligibility for the reviewer.

1. Clustered arrival is minute 8. Desk work begins at 23, ends at 26 and forms end at 34. Review begins at 40. Add the desk wait and the reviewer wait. Verify the difference between exit at 50 and arrival.
2. For the spaced version, follow 26, 30, 33, 41, 41, 41 and 51 across the same time columns. Calculate wait and elapsed time again. Compute changes in arrival time, waiting, active tasks and exit.
3. Expand to [all days](results/pe.csv). Hold reviewers 2, duplicate 0 and ascending ties fixed. Change only spaced. Why does the direction of the mean queue change differ from the direction of the mean exit change?
4. Explain the order of a first entry and a return both ready at minute 16. Does the desk priority rule ever permit a minute-17 arrival to go ahead of either?

## HI-04 • Check the reference without inventing dates

Open [the form scripts](../../informatics/HI-04/inputs/forms.csv) independently. No queue ID applies here. Use I for intake, D for desk and C for the reference confirmation.

1. In v2, intake and confirmation agree but the desk differs. Compare delivery CID with IDC under the last-message rule. In v4, try CDI. What changes if blank payloads are ignored?
2. Find delivery choices allowing the smallest and largest number of matches across all four scripts. Compare your answer with [hi.csv](results/hi.csv) at all, 0, last.
3. Mask only the visit label of the confirmation. Assume the intake ID remains available. Identify which visits can no longer be linked uniquely, even when their language fields agree.
4. Defend why taking the reference field as both answer and scoring target does not establish that a real correction is valid.

Use the [key](key.md) after recording your own calculations.
