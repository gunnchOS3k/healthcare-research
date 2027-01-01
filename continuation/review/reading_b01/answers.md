# B01 • Worked checks

## Four reader cards

Threshold 200 degrees per second, length 10, 50 positions per packet. For each packet start with longest, leading and trailing confirmed run lengths, then read the corresponding possible lengths. Packet starts are implicit on the cards.

| Card | Decision | Hand calculation |
| --- | --- | --- |
| A | Open | At the middle boundary the confirmed lengths give 0 + 5. The possible lengths give 8 + 8. No ten-sample run is proved and one remains possible. |
| B | Yes | Seven confirmed at the end of packet two plus eight at the start of packet three give 15. |
| C | No | Packet three has its eight at the far end. No packet reaches 10 and neither do any possible joins. |
| D | Yes | Five ending packet two and five starting packet three reach 10 exactly. |

The source checks in [cases](results/cases.csv) are pulse with scattered seed 6103, intact pulse and pulse with scattered seed 6102 for A, B and D. C is the intact pulse with the third packet reversed, sequence z0010 in [witnesses](results/witness.csv). The challenge at stage 5 instead reverses the second packet. The seven samples then move to its beginning. The eight are still at the start of the third packet, so the separated intact example again gives No.

## Seven stages

1. The exact test uses the sum of the three squared angular rates. Equality with the threshold squared is a measured failure. Missing data are a third symbol. Conversion to continuous time is unsupported.
2. Intact pulse indices 93 through 107 pass, giving 15 positions. There are six valid ten-position windows beginning at 93 through 98. The unaltered intact cycle and mixed traces never pass 200.
3. On intact pulse the four local maxima are 0, 7, 8 and 0. The local rule says No, while adding adjacent possible maxima conservatively says Open. This extra caution prevents an incorrect No while discarding a decisive answer.
4. Each maximal count uses four bits, saturated at 15. Compare the strongest local run and the three sums of neighboring end and start lengths. For the intact pulse the strongest confirmed join reaches 15. For card A possible lengths add to 16. This is sufficient for comparison with 10 even though longer runs may saturate.
5. Reversing each observed stretch preserves the exact missing map and the set of squared differences between adjacent values within that stretch. The higher-level label can still change at a packet boundary. An identical first report cannot direct a reader to two distinct correct answers.
6. The unchanged first ten mask seeds yield 9 Yes, 20 No and 31 Open. The next ten give 8 Yes, 20 No and 32 Open. The three intact records sit outside both sets. At the primary cut there are 19 starting records with indistinguishable per-packet maximum pairs and differing answers among the tested reversals.
7. Request ordered input for a different threshold or exact timing if the report does not support it. Reopening the observed samples cannot fill genuinely missing positions. Ten consecutive samples are only nine spacings apart, or 180 ms. No behavior between samples was measured. For any future human study distinguish incorrect definitive answers, appropriate uncertainty and unnecessary holds on unseen tasks with reference answers assigned independently before reading.
