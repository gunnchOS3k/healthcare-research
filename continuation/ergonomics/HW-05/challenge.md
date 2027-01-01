# Reconstruct a synthetic task rotation

Use work.csv. In each 15-minute block receive tasks for two separate queues. One worker schedules and one reviews. Process one task per minute per queue. Breaks interrupt both and do not count as productive blocks. Carry both queues forward independently.

Start with worker one scheduling. Keep assignments fixed or exchange after every two, four or eight productive blocks. Count exchanges at the beginning of the next productive block even after a break. Each costs each worker zero, two or five minutes. Report longest continuous scheduling assignment excluding interruptions but including idle time in that window. Also count handoffs, actual scheduling minutes, interruption labor and final backlogs.
