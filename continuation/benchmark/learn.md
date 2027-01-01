# Which hospitals can share a denominator?
1. Explore. Select Strict, then N300. Before switching, predict how many small hospitals the higher volume threshold might exclude. Check the count as well as the median.
2. Explain. One observation is one facility score in a defined window. A hospital with 400 discharges gets the same weight as one with 40. Neither score is a raw patient record.
3. Reproduce. From continuation/benchmark run `python3 -B run.py --output /tmp/hospital-check` in a new directory. Compare HQ-01.csv and exclusions.csv against the snapshot.
4. Rebuild with guidance. Import input.csv as text, keep facility IDs intact and check uniqueness of the ID plus measure. Filter the heart failure measure before checking periods and footnotes. Count each exclusion once. For Strict, 114 − 17 − 7 − 6 leaves 84. Convert only eligible scores to numbers. Sort and average positions 42 and 43. If your results differ, look for partial years attached to apparently valid scores.
5. Rebuild alone. Use the assignment ZIP in a blank folder and produce a separate exclusion ledger and review memo. Do not infer unreported numbers.
6. Extend. Test another minimum volume. Compare the count of represented facilities. Consider which rural communities may disappear from the comparison. Keep assumptions separate from observed effects.
7. Originate and defend. Define a second eligibility rule and ask how enforcing it might alter what a hospital board can infer. Explain why a median alone cannot justify a rank.

## Self-check
How many Strict records are eligible? How does the partial-period sensitivity change the median? Which information needed for a comparison of uncertainty is missing?
