# Decision day · Who gets the analyst?

**48 minutes · Administrative fellowship, executive briefing and private portfolio practice**

[Open the learner-only packet](results/Decision-day.zip). Extract the ten files privately and open START.md. Use a blank worksheet and a calculator. An observer can withhold the numbered cards and second sample. In solo practice keep those files closed until instructed. The schedule relies on self-discipline, with no tracking or enforced lock. Keep dated attempts outside the research tree.

The exercise gives two fictional proposals a single analyst and conflicting filing windows. A proposed intake change has a temporary cash limit and a service promise. A different workforce proposal must cover its first-year price under the actual vacancy arrangement. The common decision is which paperwork can be completed in time. **The two accounts never finance each other.**

The seven stages lead to a recommendation, a revised executive note, a manual calculation, a check on new simulated streams and an interview defense. [Blank board](case/Board.md) · [Private rehearsal log](case/Log.md). The participant must produce their own work. No competency, attendance, score or independent achievement has been recorded.

## Instructor materials · Open after the attempt

[Answer key](key.md) · [Scoring and original artifacts](rubric.md) · [Four worked votes](results/rounds.csv) · [480-case sensitivity table](results/grid.csv) · [Design](design.md)

The opening schedule completes the relief roster and reserve paperwork. A larger advance permits the faster-cart assumption and a simultaneous workforce proposal. Revised cart timing blocks that combination. Extending the hiring filing cutoff from minute 15 to 20 restores both proposals with desk relief. The final change adds no labor hours. Under the specified grid, 119 settings qualify both proposals, 313 qualify one and 48 qualify neither. Those are scenario counts with repeated inputs and no probability weights.

Use the first four columns of the grid for opening line, cart time, P deadline and workforce price. The schedule gives start minutes for ten-minute tasks. The proposal net remains conditional when funding is held. The approved column counts qualified proposals inside the exercise only. Check columns apply frozen intake choices to the next sample. An empty check marks an intake hold. The reported cost for intake is mean expense per stream.

## Provenance and limits

The [intake design](../../center/intake/design.md) and [reserve comparison](../../center/intake/reserve.md) supply 256 initial and 256 additional streams per condition, with linked office release required here. The exercise adds a 45-minute mean limit. Consequently its answer can differ from the original cost and reserve comparison. The [workforce exercise](../../review/retention_overlap/README.md) supplies the separate B-to-A vacancy calendar through week 52 and a distinctly unlinked 90-day aggregate example. No actual worker, application, site, budget or clinical claim is represented.

The deadlines, paperwork, qualification priorities and reserve increment were invented after the historical results were known. The second sample is hidden from the learner until the last stage of analysis. It was already visible to the designer. Neither the exact computations nor the scoring guide establishes predictive validity, consistent scoring by people or real-world feasibility. No material was sent or approved for distribution.

## Reproduce in the private tree

Use standard Python 3.9+ from this folder. Use a fresh destination each time.

```
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py fresh-output
```

The [independent checks](test_decision.py) enumerate all four labels on each of six blocks, reconstruct every grid decision from the earlier private summary rows, test threshold and deadline boundaries, challenge the post-selection check with deliberately adverse data, and compare rebuilt files byte for byte. [Generator](run.py) · [Check log](checks.txt) · [Frozen inputs](inputs.sha256) · [Output hashes](proof.sha256).
