# PH-02 · Independent atlas assignment

A community health team can visit ten census tracts to investigate digital barriers. Identify areas that might be overlooked if the team uses only broadband subscription or only device availability. Start with an empty spreadsheet or program and tracts.csv. Work from this brief alone. Save an original decision memo, analysis and verification notes before opening the reference materials.

## Data contract

Each row is one Northwest Indiana tract from the 2020–2024 five-year American Community Survey tables B28001 and B28002. Census internal points are in degrees. Match and count tracts using the full text GEO_ID. Characters 10–14, counting from one, give Lake 18089, Porter 18127 or LaPorte 18091. A tract number can recur in different counties. E denotes an estimated count and M its 90% margin in households.

- B28001_E001 and B28002_E001 are total households. Check that these and their corresponding M001 fields agree. A zero denominator remains in the audit and is excluded from percentages and ranks.
- B28001_E011 counts households with no computer. Smartphones count as devices. B28002_E004 counts households subscribing to broadband of any type, including cellular plans. The broadband gap is the total minus E004. Check that it equals the sum of B28002_E003, E012 and E013, meaning dial-up alone, access without a subscription and no internet access.
- Reject duplicate geographic IDs, impossible counts and missing or negative fields. Count margins can exceed their estimates. Retain all valid positive denominators regardless of size.

## Rebuild the analysis

1. Calculate tract percentages without a broadband subscription and without a computing device. Calculate regional benchmarks as 100 times each summed gap count divided by total households. Obtain county summaries the same way. Keep full precision until display.
2. For subset count X with margin MX and total N with margin MN, let t = ((X / N) × MN)². Approximate the margin in percentage points as 100 × √(MX² − t) / N. If MX² is below t, switch subtraction to addition and flag the fallback. Use the reported subscriber count and margin for the broadband calculation. Its complementary percentage has the same margin. Use the direct no-device count and margin for the device calculation. No subset used here equals its positive denominator.
3. Construct three views. Use the original percentages for point, subtract each local percentage margin for lower and add it for upper. Restrict percentages to 0 through 100. Keep regional point benchmarks fixed in every view.
4. For each view score an area by the smaller of the broadband gap divided by its regional benchmark and the device gap divided by its regional benchmark. Count tracts with a score strictly above one and all households living in those areas. Compute these summaries regionally and in each county.
5. Within each view rank all populated tracts by each component gap and by the joint score. Sort descending and break exact ties by ascending full ID. For lists of 5, 10 and 20 record the leading ID, total households represented and counts by county. Compare shared IDs against the same rule's point list, the joint point list and the joint list in the same view. Use equal list sizes for each comparison.
6. For marginal gap counts B and D and total N, derive possible same-household overlap limits using max(0, B + D − N) and min(B, D). Sum tract limits by county and region. Explain the assumptions and why they cannot identify an actual overlap estimate.

## Deliverables

Create a coverage audit, tract atlas with estimates, margins, endpoints, overlap limits and ranks, a county and regional summary, and a table comparing all shortlist combinations. Plot the internal points on an XY chart, with longitude increasing to the right and latitude increasing upward. For approximate local kilometers use 83 times the longitude difference from −87.54 and 111 times the latitude difference from 41.24. Highlight the joint point top ten and explain any overlapping markers.

In a short memo name two places that move into the joint top ten from outside both individual lists. Identify one tract whose rank is sensitive to its small denominator. Explain how you would check actual service barriers without assuming that everyone in a tract shares the same experience.

## Transfer test with a new definition

A second team asks about reliance on only a phone or only a cellular connection. For this separate scenario count households with a smartphone as their sole device (B28001_E006) together with households reporting no device. Count cellular-only subscriptions (B28002_E006) together with households lacking a broadband subscription. The two additions are disjoint from their respective original gaps. Do not add the resulting device and connection totals together.

Recompute both regional references and the joint point ranking under these expanded definitions. Report regional counts and percentages, tracts above both new benchmarks, the new leading tract, the ten selected tracts in order and how many also appeared on the original joint top ten. Use point estimates only for this transfer test. Explain why the new categories should not be described as complete lack of connectivity or equipment.
