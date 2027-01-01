# Frozen signal replay · synthetic teaching fixtures only

27 December 2026. No images, clinical observations, human measurements, diagnoses, device validation, therapy, workstation recommendations or accessibility claims. Preserve source fixtures and labels separately from predictions. Each signal is dimensionless. Identifiers restart in each study. Fixed finite grids, no tuning or statistical population inference. Synthetic truth is an input for scoring, never a feature. Reject missing timestamps and ambiguous labels.

## WR-02

Generate four seconds of motion at 80 Hz for 3, 5, 7, 9 and 13 Hz sinusoids with 8 equally spaced phases and independent additive noise uniform ±0.10. Downsample without filtering at 8, 16 or 40 Hz to expose aliasing. Remove none, first second, middle two seconds or alternating retained samples. For the latter use nominal sample rate in the estimator to expose an unrecognized reduction in effective rate. At observed timestamps subtract retained-sample mean and take squared unnormalized complex projection across 0.25 Hz bins from 0.25 up to but excluding nominal Nyquist. Round power to eight decimal places before maximizing, choose lower frequency on ties. Success within 0.25 Hz inclusive. Count true frequencies above the effective Nyquist as alias exposure. No gain from interpreting estimates as real symptoms.

## WR-03

Script ten slots at a baseline 1 second, 0.6 seconds, 1.5 seconds or alternating 0.6/1.4 seconds, 20 samples per second. Compare no omission with dropping one randomly selected slot including possible endpoints. Thirty independent trials per condition. Use positive half-sine pulses with 0.8–1.2 amplitude plus ±0.04 noise. Extract the highest sample of each contiguous run above 0.5, first on ties. Compare three consistency scores bounded below by zero. Count score equals 1 minus absolute count error divided by ten. Pace score equals 1 minus the mean absolute departure of successive peak spacings from one second. Relative score equals 1 minus population standard deviation of spacings divided by their mean. Flag scores strictly below 0.95. Count errors refer to a known script length. Contrast 30 complete to 30 incomplete trials per pace. No claim a template can be assumed outside this experiment.

## WR-04

Script 60 intended and 60 idle windows in each of two amplitude ranges, sampled every 50 ms for two seconds. Compare a single threshold crossing, three consecutive samples over threshold, or a second rise after at least two quiet samples. Use inclusive thresholds 0.45 and 0.75, one trigger maximum per window. Latency starts at first intended movement and includes only successful commands. Report successes, unintended triggers, misses, mean latency or −1 when undefined. Model smaller intended motion separately with similar background interference. No actual input device, user or interface command is controlled.

## WR-05

Compare one-minute A and B task segments sampled at 20 Hz. A cycles every second, B every half-second. In a variable-speed condition alternate half-second and 1.5-second intervals for A and 0.4 and 0.6 for B. Compare no pause with a central 20-second B pause. Reset phase on restart. Generate positive noisy peaks at programmed centers. Count above-threshold runs at 0.5 and enforce minimum separation of 0.25, 0.55 or 1.10 seconds between accepted peak samples. Use unfiltered peak timestamps, earlier wins ties. Compare counts with programmed truth per task and detect reversal, tie or preserved order. Preserve timing and count error separately. Do not interpret a count as harm.
