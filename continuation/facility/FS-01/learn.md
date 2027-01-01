# Which layout shortens travel?

1. Sketch A through D above E through H. Mark exclusions before searching for routes.
2. Distance counts each trip. For North with both crossings open, trace A–B–F and compare it with A–E–F.
3. Multiply the shorter distance by 120. Reconcile that slice against routes.csv.
4. Create one row per origin and destination. Expand the nearest reachable node first, record the cheapest path, then sum volume times length. If a shortcut looks suspicious, check the stair exclusion.
5. Set aside all solutions and rebuild with challenge.md and inputs.
6. Raise A to F demand one trip at a time. Identify when the preferred plan changes.
7. Present to facilities leadership. Explain who could face longer trips despite an aggregate gain.

Checks. Which route wins the hand example? How many initial trips? Does doubling A to F change the winner with no closures?
