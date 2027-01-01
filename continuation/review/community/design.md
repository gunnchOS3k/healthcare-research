# D02 and G09 methods audit • local design 1

27 December 2026. After inspecting original methods and selected prior results, before executing this extension. Reconstruct arithmetic independently from local extracts. No network lookup, actual routes or institutional action. Freeze original and extension inputs. Halt on failed reconciliation or digest mismatch. This is a post-baseline stress analysis, with no prespecified empirical hypothesis, sampling of settings or testing for significance.

## Population and common geometry

Require exact identity of both vehicle datasets. Compare all keys, coordinates, household counts and count margins with PH-02. Require county reconciliation and keep all 206 rows for cross-checks. Include only the 201 rows with positive households in models. Compute each fictional hub from its county household-weighted coordinates rounded to 0.01 degrees and require agreement with the existing daytime CP-02 hubs. Use 83 and 111 km per longitude and latitude degree. Reconstruct baseline D02 scenario counts, G09 plan-level reach, costs, duplication and decisions before sensitivity work.

## D02

At 30 minutes, vary the route multiplier jointly across tracts over 1, 1.25 and 1.5. Model car at 45 km/h with zero wait and shuttle at 24 with 10 or 20 minutes of waiting. For each mode, and separately for the loss from longer waiting, measure coverage and its sensitivity. Vary nearest grid distance independently per tract over plus or minus 1 km clipped at zero before multiplication. Use one shared distance per tract for both waits, giving a single interval of effective distance for the loss. Identify possible and guaranteed membership and counts. This proxy addresses location error without modeling physical points or alternative nearest hubs. Keep hub construction fixed.

For no-vehicle estimates allow one published count margin of movement at each populated tract, clipped to 0 and its fixed household estimate. Preserve county no-vehicle totals exactly. Compute extrema over this set for the point-distance membership, then extrema crossing these weights with possible and guaranteed membership. For household coverage only, recompute fixed-mask ratios from the 80 paired B28001 line 1 columns, conditioning on fixed study tracts, original hub placement and no route error. Report 1.645 times the square root of the sum of squared deviations from the point ratio divided by 20. No margin available from that file for no-vehicle coverage. Distinguish the conditional survey calculation from the stress set.

## G09

Cross daytime and evening, cutoffs 20, 30 and 45, the same route multipliers and 10 or 20 minute wait shared by all sites. Recompute union coverage after subtracting current open locations. Compare all open combinations costing at most USD 90,000, including the empty choice. For reach and reach per USD 10,000 compare no-vehicle weights and a secondary score that also credits one quarter of households with vehicles. The latter is a preference experiment, not a mode probability. Zero cost for empty earns zero score. Compare point scores, then higher no-vehicle reach, lower cost and lexical label.

For each choice compute maximum potential shortfall versus every eligible challenger. Within each pair optimize the challenger score minus choice score over one common county-constrained weight vector as above. Include self so shortfall is nonnegative. Minimize this worst shortfall, breaking ties by the point rule. Use exact integer scaling before comparing shortfalls. Report each setting and one additional stress test per window, threshold, weight and objective in which the choice must be fixed before wait and multiplier are revealed. Compare with the point winner under 1.25 and 10. No location shifts modeled here. Treat route settings as possibilities without probabilities.

## Limitations and tests

No joint probability interpretation for movement inside the weight box. County totals, all-household estimates and tract composition are frozen for that analysis. Check the optimization against brute force on small integer populations, handling of shared geography, common wait thresholds, clipping, duplicate coverage, conditional margins and exact regeneration. Report limitations and candidacy overlap even if decisions look stable.
