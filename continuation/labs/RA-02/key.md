# RA-02 · Worked checks and troubleshooting

## Check the shortfall

ABCG costs $42,000 + $35,000 + $33,000 + $20,000 = $130,000. It represents $785,000 in conditional awards. Its four work blocks sum to 54 + 52 + 56 + 26 = 188 hours. There are 252 hours in the quarter but only 168 before the last relevant deadline. Adding hours to month 3 leaves the 20-hour deficit unchanged.

BCEG requires $127,000 and covers all five priorities. The timely calendar B1 C2 E3 G1 uses 78, 56 and 50 hours. The five priority counts in row 40 are 2, 1, 2, 2 and 1. With 77 monthly hours the displayed month 1 is one hour over. The warning applies to this specific assignment. Search other assignments before claiming that every calendar fails.

## Starter functions

These fragments replace the unfinished bodies in order. Preserve indentation inside each function.

```python
return sum(int(row["internal_usd"]) for row in rows)
```

```python
return sum(any(row[name] == "1" for row in rows) for name in PRIORITIES)
```

```python
if len(rows) != len(months):
    return False
loads = [0, 0, 0]
for row, month in zip(rows, months):
    first = int(row["ready"]) + (int(row["late_by"]) if late else 0)
    if not first <= month <= int(row["latest"]):
        return False
    loads[month-1] += int(row["hours"])
return max(loads) <= cap
```

Three cards give the empty set, B, C, G, BC, BG, CG and BCG. Eight cards give 256 sets. For B and C the timely pairs (1,1) and (2,2) both require 108 hours in one month. At 84 hours either split pair works. When both documents are late only (2,2) remains.

## Full experiment

At $130,000 and 84 hours, budget and pooled screens admit 138 subsets. Calendar screening admits 136 with timely files and 111 with delayed files, including the empty choice. Under all three delays the calendar winner becomes ACDF. Enter start months 1, 0, 2, 3, 0, 1, 0, 0 in A through H proposal order. With file delays for B, C and E set to one, month totals are 84, 56, 36. The plan costs $128,000, leaving $2,000. It covers five areas and represents $755,000.

Hold the timely choice BCEG fixed. Only patterns BC and BCE fail after rescheduling. They retain CEG, representing $560,000. When just B is late, C can move to month 1. If your code reports a loss under B alone, it probably retained the old dates as well as the grant list.

## New scenario

At 107 hours the delayed calendar choice remains ACDF, with a possible 84, 92, 0 distribution. At 108 hours ABCG becomes feasible at A1 B2 C2 G1 with loads 80, 108, 0. Both B and C must start in month 2 and their combined work is 108 hours. That proves necessity. The displayed schedule proves sufficiency.

If your feasible count is short by one, check the empty set. If you obtain more than five priorities, collapse repeated coverage within each column. If a larger award wins after a priority loss, check the order of sorting. A plausible alternative could prioritize sustained coverage of a specific research area. It would need a stated rationale and a fresh comparison.

## Comparison check
1. Change prior commitment per month from 0 hours to 16 hours. Keep base proposals and indivisible work.
2. award_usd on lines 2 and 4 — 755000 − (770000) = -15000. Interpret as nominal awards in USD.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.