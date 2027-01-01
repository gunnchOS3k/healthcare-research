# Feedback and check figures

| Edition | All minutes | Minutes for sim-a | Total flag | Account flag |
|---|---:|---:|---:|---:|
| 1 | 51 | 21 | 0 | 0 |
| 2 | 56 | 21 | 1 | 0 |
| 3 | 51 | 51 | 0 | 1 |

**Repeat of edition 1.** With no original delays the last-arrival display is correct through tick 11. It regresses at tick 12. All eight remaining displays have the correct total and the wrong account flag. Remember to count tick 19. The largest-edition rule ignores the older snapshot. [Trace the example](results/readings.csv).

**Missing updates.** If edition 2 never arrives but 1 and 3 are on time, the punctual-notice rule holds ticks 4 through 7. Edition 3 restores the full list because it is self-contained. If no edition arrives the result is 20 holds. If only edition 3 is absent and the others arrive on time, the delayed notice allows three stale ticks and nine holds. A notice does not create a replacement snapshot.

**Scoring.** Award a practice point for each of the two reconstructed flag sequences, the correct eight-tick count, separate accounting of holds and the full-replacement assumption. Ask for a second explanation if a stale result is reported as a malformed message or if a blank view is scored as agreement. Human reconstruction remains unassessed.
