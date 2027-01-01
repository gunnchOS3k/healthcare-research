# A05 prospective computational check · 27 December 2026

The HF-01 grid and earlier first-year crossover audit were available before this exploratory extension. Freeze this plan and the two input hashes before execution. Nothing in this analysis estimates a local parameter, assumes a probability model or creates new observations. No journal text.

## Decision

Commit to one five-year option before purchase rollout and conversion of freed hours to paid overtime reductions become known. Use only the local HF-01 extension's terms, fixed subscription adoption, 24 recorded purchase paths, four authorization pairs and observed grid endpoints for conversion. Keep capital at inception, annual end payments, full fees despite delay, first-year training, cap on paid hours each year, manual worth zero and no residual value. Exclude contracts outside either capital or gross first-year operating authorization. Treat each pair of authorizations separately. Do not allocate a probability to a path or price budgets as cash expenditure.

Let r vary continuously from the grid minimum 0 to its maximum 0.75. It represents a hypothetical supported lower bound on each contract's conversion, conditional on the hours that implementation actually releases. Explore two structural sets.

1. Shared. One conversion fraction between r and 0.75 applies to both offers. This could describe a common payroll rule.
2. Separate. Each contract can independently take any value in that interval. This relaxes the equality assumption if the timing or roles of saved hours differ. Independent variation here means every pair is allowed. It implies no statistical independence.

For each admissible decision take the largest discounted net value forgone relative to the best feasible decision in the same state. Then select the smallest such worst loss. Ties prefer manual, subscription, purchase in that order. Retain zero and adverse scenarios. Regret has USD units, distinct from the decision's own NPV. Compare unrounded fractions before rounding reported values. Compare prior table values and permissions at all 384 recorded grid points within half a cent and prior rounded winners exactly.

## Planned outputs and checks

Enumerate the endpoints and overtime saturation points of the piecewise-linear contract values. In the separate set, each distinct competitor reaches its most adverse contrast at upper conversion for that competitor and lower conversion for the chosen option. Against the same contract the loss is zero. In the shared set score the same lower bound, internal cap points and upper bound for both. Express worst losses as the upper envelopes of these affine pieces. Within each segment include all crossings among feasible regret lines. Record exact fractional endpoints, decimal approximations, tie choices at boundaries, open-interval choices and the endpoint worst losses. Keep intermediate slope changes even if the preferred action does not change.

At the four recorded conversion values used as lower bounds show action-specific adverse states and the additional worst loss if a shared-set choice is evaluated under separate conversions. Verify through a second implementation summing annual flows and enumerating state vertices at segment boundaries and midpoints. Test impossible bounds and empty authorizations, payroll saturation, exact ties, nested uncertainty sets, original output agreement and new byte regeneration. If these checks fail document and correct implementation errors before interpreting. Real application needs benefit transfer evidence, dated budget terms and explicit agreement on loss criterion. No actual recommendation.
