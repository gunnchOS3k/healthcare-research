# Where did the waiting move?

1. Select two reviewers and clustered arrivals. Predict the next bottleneck after removing duplicate entry.
2. Explain day one ID 2. This request arrives at minute 19, starts at 43, finishes desk work at 48 and returns after forms at 56.
3. Read journey_log.csv. The second registration starts at 81 and ends at 86. Review begins at 94 and ends at 107. Compute each wait separately.
4. Begin with all first arrivals in a time-ordered list. Pop the earliest eligible entry. Update desk availability. Insert any required return using the calculated form completion, then sort again. Once desk service is complete for everyone, sort review arrivals and update the earliest free reviewer. If later initial arrivals always precede returns, check reinsertion.
5. Rebuild from challenge.md and raw requests alone.
6. Extend by adding remote form time before arrival. Report both recorded visit time and total burden.
7. Decide how to protect people whose wait rises. Defend a measurement plan without treating duration as satisfaction.

Check yourself. How long does ID 2 wait? Does removing reentry also remove the form? Do all matched visits improve under two reviewers with arrival spacing and no repeated desk work?
