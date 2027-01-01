# When an apparent success does not last

Private classroom simulations, 1 January 2027. The [local design](design.md) and [inputs](freeze.sha256) were fixed before running these comparisons. The workforce calendar and administrative handoff fixtures are independent. They share no records, time scale or outcome.

## HW-03 · What if a vacancy simply moves into next year?

**In 57 of 480 deferral settings the program covered its cost by week 52. None still covered the cost at the final hire.** A total of 133 crossed into nonnegative cash at least once and later fell below zero. These are exhaustive scenario counts, without probabilities. The remaining 120 settings remove the two openings permanently. The earlier calendar and [timing analysis](../../review/workforce/README.md) assumed permanent avoidance.

Take the A and B openings with six weeks to hire, 40 internal relief hours weekly, 40 hours of onboarding backfill and a $16,000 program charge before week one. Both rows look identical at year-end.

| Treatment of A and B | Week 52 net | Final hire | Settled net | Agency hours through final hire |
|---|---:|---:|---:|---:|
| Avoided | +$5,600 | 57 | +$5,600 | 0 |
| Postponed 52 weeks | +$5,600 | 62 | −$15,300 | 280 |

For postponed openings, recruitment, training and total coverage hours eventually equal the original totals. Final savings can only come from shifting agency work to internal relief. Here agency hours fall from 320 to 280. At $30 versus $12.50 incremental premium per hour, the 40-hour difference saves $700 before the program charge.

[Comparison](results/HW-03.csv) starts with eligible pair, action, vacancy weeks, weekly relief hours and program price in fictional USD. Each action moves both openings equally or removes both. Cost columns exclude program price. Net columns subtract it once. First week marks first nonnegative net. Stable week requires all subsequent balances through final hire to remain nonnegative. A value of −1 means never. Reversal records any return below zero. Lost coverage compares week 52 directly with settlement. [Weekly paths](results/HW-trace.csv) retain the six-week, 40-hour, $16,000 setting across all pairs and actions.

These are timing counterfactuals. They estimate no effect on actual departures, employee wellbeing or future openings. No discounting, later cohorts, program renewal costs or evidence of cancellable premiums. A real assessment would need authorized aggregate timelines, actual agency agreements, replacement costs and a credible retention comparison.

## HQ-04 · Confirmation does not finish a follow-up

Keep eight independent fictional administrative chains with two recorded transfer legs each. Each review must finish before or at the true local cutoff. An invalid acknowledgment cannot count as timely evidence. The hold policy leaves disputed fields unresolved. Each fresh policy assumes a new correct confirmation after five or fifteen additional minutes of work per disputed leg. This is an optimistic fictional event. All original fields and timestamps remain unchanged. A leg already late stays late.

At two reviewers, five minutes per review and five minutes per fresh confirmation, the nine disputed legs require 45 additional minutes. Active review totals 125 minutes. Changing dispatch order raises timely chain confirmations without increasing simulated timely finishes.

| Dispatch | Follow-up minutes | Timely chains | Finishes on time | Finishes late | Never entered follow-up |
|---|---:|---:|---:|---:|---:|
| Arrival order | 10 | 6 | 5 | 1 | 2 |
| Earliest deadline | 10 | 7 | 5 | 2 | 1 |
| Arrival order | 20 | 6 | 1 | 5 | 2 |
| Earliest deadline | 20 | 7 | 1 | 6 | 1 |

Only a chain with both legs timely enters a simulated queue for its registered C role. Each role works separately in release order. Under deadline dispatch, T7's chain confirms at minute 85. Ten more minutes finish at 95, five minutes past its deadline. Its earlier premature acknowledgment stays visible. The new T7 confirmation was assumed, never observed.

[Comparison](results/HQ-04.csv) starts with reviewer count, dispatch, base review minutes per leg, resolution assumption and follow-up minutes per eligible chain. No timely final leg is distinct from failure of either leg. New confirmations include late work. [Leg histories](results/HQ-legs.csv) preserve receipt, original acknowledgment (−1 if absent), review eligibility, issues, timing and any fresh confirmation. [Follow-up histories](results/HQ-followup.csv) leave clocks blank if the chain never qualified.

The simulation assumes a correct register, successful fresh confirmation whenever modeled, uninterrupted reviewers and separate always-available roles. It supplies no evidence of real ownership, safety or task completion. Actual review and resolution times, reliable source evidence, permission and direct evidence of completion would all be needed.

## Reproduce

See [independent exercises](learn.md) and the [answer key](answers.md). The [workforce calculation](staffing.py) matches 64 cost settings and 30 earlier pair summaries. The [handoff calculation](handoff.py) matches five earlier summaries and all 80 leg checks. [Eleven tests](checks.txt) include independent weekly expansion, minute-by-minute reviewer and role queues, boundaries, overlap checks and byte regeneration. An initial test's hardcoded week-eight expectation was corrected using the explicit weekly charges shown in the key. The simulation outputs were unchanged. Human review is outstanding.

Run from this folder with Python 3.14.7, standard library only. The last command is optional and writes to a new directory.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B run.py fresh
```
