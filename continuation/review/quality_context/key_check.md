# Supplement before the first successful scorecard run

The initial implementation mistakenly required a six-digit facility key. Its input guard stopped before any comparison outputs were generated. Inspection found two six-character keys containing a letter. This is consistent with the October CMS dictionary page 77, where Facility ID is a character field. Store the original six characters without converting to numbers. Do not infer ownership, population, or institution type from a letter.

Additional post hoc check, set before rerunning. For each of the same 16 settings, show losses if a mistaken digits-only import silently dropped the two affected facilities. Preserve 114 as the correct coverage base. Compare retained counts, rates using true and shrunken denominators, medians and number of facilities in each screen. Keep this import error separate from the missingness and display-precision analyses. Do not produce an ordering of institutions.
