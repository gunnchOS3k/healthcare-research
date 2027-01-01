# Offline command replay

Use 40-sample windows at 50 ms intervals. Compare first sample at or above 0.45 or 0.75, three consecutive such samples, or the next rise after at least two consecutive low samples since any high. Reset per trace, trigger at most once and never control a device. Compare intended and idle windows by range prefix after scoring. For successful commands report average latency in milliseconds from sample 5. Show undefined latency as −1.
