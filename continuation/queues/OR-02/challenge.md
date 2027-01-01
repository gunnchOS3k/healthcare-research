# Reconstruct a simulated turnaround queue

Use requests.csv. Each day is independent. Batched arrivals occur ten at a time starting at minute zero, every 60 minutes. The spaced alternative starts request 1 at zero and spaces successive IDs six minutes apart. Add the given jitter to each. Complete reception, processing and review in order, using each row’s elapsed minutes. Use one, two and one servers respectively. Compare against one added server at just one of these stages. Order each queue by readiness then smaller ID. Start at the later of eligibility and earliest release. Drain each day.

For every setting report the daily mean and nearest-rank 95th percentile of total elapsed minutes. Separately decompose the four slowest jobs per day into stage waits and service, with smaller IDs winning ties. Average days equally. Contrast daily percentiles against unchanged batches using paired daily differences and normal 95% simulation limits. Explain which stage to investigate first.
