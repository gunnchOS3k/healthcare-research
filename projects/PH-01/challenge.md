# PH-01 · Independent rebuild

**Brief.** The committee asks whether the number of households without a vehicle and the prevalence of that condition point to the same county. It also wants to understand how sensitive a shuttle comparison is to waiting time. You have no travel diary or route schedule.

Use only [area counts](households.csv), [household-size counts](sizes.csv), [tract points and counts](tracts.csv), a blank workbook or empty script, and the [Census methods reference](https://www2.census.gov/programs-surveys/acs/tech_docs/statistical_testing/2024_Instructions_for_Stat_Testing_ACS.pdf). Keep the reference project, starter file, earlier workbook and answers closed. Record your prediction, software and time spent before the first calculation.

**Input key.** These are public 2020–2024 ACS B08201 aggregate estimates. E001 counts all households, E002 counts households with no vehicle available, and M001 and M002 are the corresponding 90% margins in households. The size file uses those same quantities for one-, two-, three- and four-or-more-person households. Each tract has a Census internal point in decimal degrees. Its 11-digit code after US begins with the five-digit state and county code. The three Indiana counties are Lake (18089), Porter (18127) and LaPorte (18091). Keep Chicago city outside all Indiana pools. For an offline check of the approximate 90% percentage margin, let p be the unrounded proportion. Multiply the square root of M002 squared minus (p times M001) squared by 100 and divide by E001. Use addition under the root if the subtraction would give a negative value. This applies to the nonzero denominators and shares below 100% in the area input.

## Required outputs

1. A reconciliation log proving that every area and size cell is represented once, Indiana tract counts sum to each county's published estimates, and zero-household origins are handled explicitly.
2. A table of four no-vehicle shares with approximate 90% margins, the Indiana pooled percentage, and a second column using the three-county household-size distribution. Separate Chicago from the regional pool.
3. A table of modeled coverage for all households and no-vehicle households at four cutoffs. Include the number of qualifying inhabited tracts and both numerators. Draw a figure showing how the no-vehicle comparison changes with the time cutoff.
4. A one-page decision memo naming an action to take, one to defer, evidence for each, a limitation that could reverse the recommendation and a feasible data request. No claims about real missed care or actual transit performance.
5. A source file or workbook that another person can recalculate. Include a positive and a negative input test, a discrepancy log and a statement of which parts you authored.

## Fixed model specification

Use one fictional hub per county, anchored to the household-weighted mean of tract latitudes and longitudes and rounded to two decimal degrees. Scale coordinate differences by 83 km per degree of longitude and 111 km per degree of latitude. Measure straight-line grid distance to the closest hub across all counties. Assume a route length multiplier of 1.25.

Compare a 45 km/h car trip with zero wait and two 24 km/h shuttles with 10- or 20-minute waits. Model all eligible origins under every mode. The threshold includes trips that take exactly 15, 30, 45 or 60 minutes, as applicable. At the 30-minute cutoff also test route multipliers of 1.00 and 1.50.

**Unseen extension.** Predict the direction of change for a 15-minute shuttle wait at the 30-minute cutoff, using the original route multiplier. Check by calculation. Explain why the result need not equal the midpoint of the 10- and 20-minute estimates. Then design a different sensitivity test, justify the settings before you run it and retain the result even if your prediction fails.

## Readiness check

Ask another person to reproduce one area percentage and one threshold comparison from your working files. Save their feedback. A defensible submission reconciles the counts, matches reference percentages within 0.01 percentage point, labels the hypothetical data, explains both denominators, and articulates one independent analytic decision. If any item fails, isolate the error and retry. Use the studio's worked key only after saving your attempt.
