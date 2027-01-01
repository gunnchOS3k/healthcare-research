# Can we certify the checklist from ten inspections?

**Recommendation for the exercise.** Keep the discharge change under review. Even with perfect inspection and no setup, the available hour cannot meet the proposed detection target at any tested review speed. A short check can flag a concern. Reporting a clean sample as proof would give the board unsupported assurance.

## Trace the decision

1. In [the original weekly file](../../../projects/HQ-05/weeks.csv), the starting workload is 1,560 minutes for 120 eligible forms. Allowing one additional minute per form raises the ceiling to 14 per form. The [follow-up](../../../projects/HQ-05/audit.csv) uses 1,620 of 1,680 minutes. Only 60 remain for extra work under this interpretation of the cap.
2. Of the 120 eligible forms, 116 are filled. At least 114 must be valid. Two incorrect entries are tolerable. Three leave 113 valid and break the rule. The complete synthetic follow-up already discloses three. Conceal them for this exercise. Ask what a smaller independent sample could reveal.
3. At six minutes each, inspect ten distinct forms chosen uniformly from the 116. Given exactly three incorrect entries, there are 253,460 equally likely sets of three error positions in a random ordering. Of these, 192,920 place all three outside the first ten. The chance of seeing at least one is 23.89%. Only 120 positions out of 253,460 sets place all three in the sample, about 0.047%. The first event triggers review. The second establishes failure.
4. A sample can also trigger review when the list passes. At ten inspections and only two invalid forms, that chance is 16.57%. Those two real errors do not by themselves prove failure. The calculation gives the chance of an alarm under a specified error count. It cannot give the chance the list fails after an alarm.

## What would it cost?

| Check under exactly three invalid entries | Smallest inspections at 95% detection | Minutes at six each, no setup |
|---|---:|---:|
| Simple random sample, find at least one | 73 | 438 |
| Weekly cycling, find at least one under every allocation | 76 | 456 |
| Simple random sample, find all three | 115 | 690 |

The 95% detection target is a teaching choice distinct from the completeness threshold. Even at two minutes per inspection, 30 reviews give only 59.62% detection of one or more. With 15 minutes of setup and twelve per review, three reviews fit. Weekly cycling skips the final week. If all three errors fall there, detection is impossible. Weights across the 20 possible weekly allocations are unknown. The range is a sensitivity analysis.

## Rebuild from scratch

Read the [design](design.md) before inspecting the answers. For each sample size n from zero through 116, count ways to choose x of three incorrect forms and n − x of 113 correct ones. Divide the product by the number of size n subsets of 116 and add over the error counts of interest. For weekly samples, multiply the probabilities of missing every error within each week and take the complement. Check both endpoints by hand. Repeat with the errors in different weeks. Then reproduce [all 117 sizes](results/curve.csv), [2,340 allocations](results/weekly.csv), [six time budgets](results/budgets.csv) and [threshold crossings](results/thresholds.csv).

From the continuation folder, verify inputs with `shasum -a 256 -c review/checklist/frozen.sha256`. From review/checklist use `python3 -B run.py replay` with a fresh destination, then `diff -r results replay` and `python3 -B -m unittest -v`. Tests also place errors in a fixed sample and enumerate small lists independently.

**Oral defense.** The director asks whether finding zero mistakes after ten reviews merits approval. Explain the 76.11% miss probability if exactly three are wrong. Describe a review plan if the target is binding. Request more checking time or a different prespecified assurance standard and explicit escalation criteria. Identify reviewer disagreement, incomplete sampling lists and correction time as unmeasured. No real discharge process, reviewer accuracy, outcome or improvement has been evaluated. This technical exercise addresses QI01 only. It cannot establish the broader G20 claim.
