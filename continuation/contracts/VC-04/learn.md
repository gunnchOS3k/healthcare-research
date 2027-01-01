# Who bears the next dollar?
1. Explore. Set lower to 90000, middle to 20% and tail to zero. Predict where provider exposure stops growing.
2. Explain. For 120000 the provider bears 90000 plus a fifth of 30000. The insurer receives the remaining 24000 of loss.
3. Reproduce. Run `python3 -B run.py loss-copy` from contracts. Inspect loss.svg alongside VC-04-trace.csv.
4. Guided rebuild. Make three columns for the lower band, middle width used and remaining tail. Multiply each by its own share. Subtract provider loss from total. Sort provider loss ascending and use rank 18. If both parties seem to benefit simultaneously, check loss conservation.
5. Alone. Use only terms and losses with the challenge. Chart each party and mark both breakpoints.
6. Extend. Add a hypothetical fixed charge for protection. Test which settings still reduce the provider's total burden.
7. Defend. Describe whose exposure increases when the provider is protected. What additional distribution data would change the comparison?

Check yourself. At 90000 who pays the next dollar? At 150000? What is the provider limit here?
