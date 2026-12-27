# CP-02 · Independent brief

A community committee wants to know which investment adds the most households without a vehicle within modeled reach per dollar committed. It also wants the maximum additional counts for this subgroup and all households, and the highest minimum final county coverage. Build your own spreadsheet or program from an empty file using only tracts.csv and partners.csv. Do not open the example implementation, outputs or answer key during the attempt.

## Input contract

Tracts contains public 2020–2024 ACS B08201 estimates and Census internal points. GEO_ID characters 10–14 counting from one identify Lake 18089, Porter 18127 and LaPorte 18091. E001 is total households and E002 is households without a vehicle. M001 and M002 are count margins. Preserve IDs as text, reject duplicates and subgroup counts outside zero through total, and skip zero-total origins. All sites, prices and hours are hypothetical. Existing sites are available at zero incremental cost. Only sites with a 1 in the selected window can contribute.

## Specification

1. For each populated tract and site calculate 10 minutes plus travel time at 24 km/h over 1.25 times the straight distance. For straight distance use the square root of squared longitude difference times 83 squared plus squared latitude difference times 111 squared, in km. Use unrounded values.
2. Work separately for day and evening, at inclusive 20, 30 and 45 minute limits. Form the union of existing catchments. Enumerate subsets of open options, including the empty subset. Join sorted IDs with + and label no investment none.
3. Remove baseline origins from each candidate. Calculate unique additional counts for both populations. Repeated subgroup count equals the sum of individual incremental contributions minus the combined unique increment. Report subgroup baseline, final count, cost and additional subgroup count per $10,000 of cost. Blank efficiency for no spend and rank that value at zero.
4. For each county calculate 100 times final covered subgroup divided by the county's entire subgroup. Take the lowest of the three percentages. For each budget of $60,000, $90,000 and $120,000 keep costs at or below the cap. Maximize each of the four objectives separately. Break ties by higher subgroup gain, lower cost and alphabetical plan label.
5. Deliver a tract-by-site travel table, one comparison per window, limit and plan before budget filtering, and one winner per window, limit, budget and objective. Show one duplicate calculation and a check for a closed site. Explain what a geographic proxy cannot establish.

## New price negotiation

On a copy, reduce B to $35,000. For daytime, 30 minutes and $90,000, identify the four winners, calculate the subgroup gain and overlap for the newly feasible A+B and explain the effect on the choice. Repeat the A+B overlap calculation at 45 minutes. Explain why a longer allowable trip can reduce additional reach. Preserve the original scenario alongside the changed one.
