# EX-03 · When does correction consume the time advantage?

Use the [offline walkthrough](results/workflow.html). At full intended uptake, 214 of 2,400 fictional entries fall back at outage. Of the 2,186 entries using the simulated interface, 421 need correction. Interrupting every second correction affects 210. Verification is always charged. The annual comparison subtracts four hours for training once.

## A single interrupted booking

With a 60-second correction, month one entry two takes 28 seconds to capture, 19 to verify and 30 to reach the interruption. The original manual path was 83 seconds.

| Route after interruption | Extra seconds | Total | Result |
|---|---:|---:|---|
| Resume with text | 8 + 30 + 19 | 134 | Completed |
| Discard and repeat with voice | 28 + 19 + 60 | 184 | Completed |
| Discard and re-enter manually | 83 | 160 | Completed |
| Required control unavailable | 0 modeled before hold | 77 to interruption | Uncommitted |

The hold at 77 seconds cannot be counted as a faster completed entry. Repeated verification, text-only resumption and the eight navigation seconds are explicit simulation assumptions.

## Annual envelope

For each complete route let M be total seconds saved before charging repair duration, after all fixed work and training. Let K be the number of whole correction equivalents, counting a partial-and-repeated correction as 1.5 and a partial correction followed by manual re-entry as 0.5. Net seconds equal M minus K times repair seconds. The zero-time threshold is M divided by K. A $300 fee requires another 60,000 positive seconds at $36 per hour and half paid conversion. The fee threshold is therefore (M − 60,000) divided by K when nonnegative. Negative time incurs the full assumed hourly cost.

| Full uptake, every second mismatch interrupted | M | K | Time threshold | Fee threshold | Net at 60 seconds |
|---|---:|---:|---:|---:|---:|
| Checkpoint with text | 63,692 | 421 | 151.29 s | 8.77 s | −$107.84 |
| Restart with voice | 58,028 | 526 | 110.32 s | Unattainable | −$167.66 |
| Restart with text only | 50,133 | 316 | 158.65 s | Unattainable | −$144.14 |

In the [budget ledger](results/EX-03.csv), blank thresholds on incomplete routes mean comparison withheld. For a completed route, a blank fee threshold means even zero repair time cannot cover the fee. A simulated positive time balance supplies no evidence that labor can be removed from an actual budget.
