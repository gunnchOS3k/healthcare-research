# Find the hidden frequency

Use four-second signals sampled at 80 Hz. Ignore IDs and truth when estimating. Keep every tenth, fifth or second reading from index zero. Test no removal, dropping [0,1) seconds, dropping [1,3) and keeping only even indices after downsampling. Preserve original timestamps. Center the remaining values. For each frequency from 0.25 Hz to strictly below half nominal rate by 0.25, sum centered values times cosine and sine of 2πft separately. Sum squared components. Round power to eight decimals. Choose the smaller frequency on ties.

Compare to labels.csv only after estimation. Count recoveries within 0.25 Hz and mean absolute error. Report how many labels exceed half the effective sampling frequency. Explain a failure.
