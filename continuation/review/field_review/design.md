# When does a small check of returned data fail?

B02 / HI-02 and HI-05 • private diagnostic extension • 1 January 2027 UTC. Source-matching results, changed values and separate scenarios were visible before this design. These are teaching fixtures. The additional comparisons are known challenges, never a blinded external test. The original receiver, historical field comparisons and drafts remain unchanged.

## Selection and application

Treat visits and motion as distinct schema families. Use the earlier 102 request results for development. Do not recode a rejected response as equivalent. Within each family use every returned projection that was actually comparable. Use one fixed checklist per family, independent of trial names and field content. A checklist specifies the same row and field locations for each comparable return. Budget from zero through the number of available locations in whole steps. Assume one comparison per checked location, including type-aware and missing-value semantics. This conditional calculation assumes identity and shape were verified separately.

First choose the smallest set of locations that maximizes the number of changed projections flagged under a budget. Break ties by lexicographically sorted (source path, row, field). If fewer than the budget are informative, leave spare slots unused. Show the range on later probes across every tied smallest optimal set. Compare with checking all rows of selected field names (e.g. active on both people) selected by the same objectives. Also compare with a uniformly random subset of the budget size without replacement per comparable projection. For this design the per-record detection probability is one minus choose(L−m,k)/choose(L,k) when m of L fields differ. Record expected detections across fixed cases. It is not an estimate of field error prevalence.

Lock the chosen development set before scoring the 21 additional source and projection probes. Retain the actual status of every unpaired, ambiguous, unavailable or deficient source scenario separately. Report misses and unused comparisons. Include full-field review as a separate reference. Never interpret absence of a discrepancy in selected fields as source agreement. Do not use synthetic counts as estimates of human accuracy, real defect rates or compliance.

## Checks and limitations

Reconcile statuses and changed locations across every saved trial. Independently enumerate all subsets of altered locations, enumerate whole field-name bundles including unchanged names and check the random formula against small toy populations. Test case order, budget edges, location ties, byte reproducibility and flags. The data-driven location rule is intentionally vulnerable to repeated fixture positions. A human review would need fully independent material, access to the original data, source identity checks, calibration of review burden and a separately confirmed interpretation of each field.
