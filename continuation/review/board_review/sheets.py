"""Offline private board rehearsals, one sheet per case."""
from html import escape

CASES = {
'SC-05': (
'How much can handling cost before the order changes?',
'Purchasing committee',
'Compare complete orders for 23 lots under $1,500. Use the lightest packaging among funded orders, breaking ties on cost then A–E lot counts. Keep the original mix only through a hypothetical 68¢ fee per light lot.',
'One order • light-lot counts in A / B / C / D / E order',
('Supply and fee', 'Light lots', 'Total', 'Pack mass'),
[('Standard only','0 / 0 / 0 / 0 / 0','$1,287','27,400 g'),
 ('Full · no fee','4 / 5 / 1 / 4 / 2','$1,489','17,570 g'),
 ('Full · 68¢','4 / 5 / 1 / 4 / 2','$1,499.88','17,570 g'),
 ('Full · 69¢','4 / 4 / 1 / 4 / 2','$1,494.35','17,820 g'),
 ('Half · no fee','2 / 2 / 1 / 2 / 1','$1,395','22,430 g')],
'Why change a whole lot for a penny?',
'The $11 margin covers 16 fees of at most 68.75¢ each. At 69¢ the old bill becomes $1,500.04. Replacing one light B with a standard lot saves $5 plus one fee and adds 250 g. Rechecking every mix shows no lighter funded alternative at that fee.',
'One more lot of each item raises even the all-standard bill to $1,574. Mark that order unfunded. Do not drop a site to claim lower waste. There is no site-level demand or priority rule. Check the delivery burden and disposal effort at each location before choosing any allocation.',
'Request a cost breakdown in a future authorized review. Verify the fee basis, equivalent protection, demand and delivered packaging by lot. Supplier waste, staff handling and actual cash remain unmeasured. A mass difference cannot establish emissions savings.',
'Present the two fee cases, the discarded incumbent and the failed surge order. Defend the constraint before the mass target.',
'orders.csv lines 2–4, 14–15 and supplies/SC-05/inputs/packages.csv. This single order excludes the separate annual lighting exercise.'),
'AI-02': (
'Is an early ranking worth 30 additional checks?',
'Administrative analytics committee',
'With only a pooled count, defer the ranking 14 days to routine release. These are simulated second administrative records within 30 days. The exercise cannot evaluate clinical readmission. Reject the future flag even though early mean squared error drops from 0.15133403 to 0.07061156 across the same 800 departures. Its value arrives on day 31.',
'Separate weekly refits • 700 later departures • error difference, drop minus mature',
('Information', 'Checks by band', 'Possible difference', 'Rank'),
[('Pooled · narrowest worst range','0 / 30','−0.001919 to +0.001260','Hold'),
 ('By band · oldest first','14 / 16','−0.001165 to −0.000056','Drop'),
 ('By band · narrowest worst range','0 / 30','−0.000719 to −0.000119','Drop'),
 ('Full release · day 345','0 / 0','−0.000366','Drop')],
'Why wait when 590 results are already linked?',
'On day 331, 560 routine links plus 30 pooled-count checks give +0.000073 among linked rows. That suggests mature wins. The full-panel range still crosses zero. Only a strictly negative range supports drop, which uses fewer released training days. Full release later confirms a negative gap in this replay.',
'If an earlier comparison is essential, first verify exact pending positive counts of 15 and 28 by band. Oldest first settles the sign here and checks both bands. Narrowing the worst range sends every check to band 1. Different count constraints can change which days are checked.',
'Price 30 successful links and count verification against the cost of waiting. Neither rate is known. Measure time per successful link, failed matches and unresolved share by band. These are feasible ranges conditional on assumed counts, without sampling uncertainty or external validation.',
'Separate the unavailable feature from the two eligible refits. Defend a hold under pooled counts and identify which band receives no extra review.',
'labs/AI-02/comparison.csv lines 2 and 6. review/label_uncertainty/results/comparison.csv lines 140, 148, 150 and 184.'),
'HE-01': (
'Can both roles practice within the teaching allowance?',
'Training committee',
'Under a 20-minute instructor cap, rehearse Assurance and Export for 18 minutes if both roles can join Export and the goal is to minimize missing tasks, then exam-only gaps, then time. Switch to Correction and Export only if desk amendment takes priority. Neither plan covers both roles fully.',
'One desk learner and one analyst • listed gaps after teaching',
('Plan', 'Instructor', 'Learner sum', 'Still missing'),
[('Assurance + shared Export','18 min','26 min','Desk amendment'),
 ('Correction + shared Export','20 min','28 min','Analyst audit'),
 ('All · shared Export','30 min','38 min','None on map'),
 ('All · separate Export','38 min','38 min','None on map')],
'The memo says 30 minutes covers everything. What if shifts cannot overlap?',
'Export takes eight minutes. Sharing saves one delivery but each learner still needs practice. Separate sessions cost 12 + 10 + 8 + 8 = 38 instructor minutes. At 30 without overlap two plans tie and one role misses Export. Alphabetical order cannot justify excluding that role.',
'Recheck shift overlap before using the 18-minute plan. If simultaneous attendance fails, show each role’s unmet task. A 20-minute ceiling alone cannot cover both export drills plus either specialist lesson. Keep the unresolved task supervised in the exercise.',
'Time instruction, release from normal duties and independent marking separately. Rates and observed competence are unavailable. Ask each role to demonstrate its own export, then check the desk amendment trail and analyst audit against fresh fictional slips.',
'Draw separate instructor and learner clocks. Defend which role receives the specialist block and give the first schedule that closes every gap.',
'labs/HE-01/comparison.csv lines 11–13, 17–19, 23–25. review/retention_training/results/training.csv lines 42, 62, 78, 120, 140.'),
'HF-05': (
'What does a minimum of one visit really buy?',
'District planning committee',
'Test one visit per district if geographic inclusion is the goal at $800 and all 16 staff hours are available. Report six slots rather than promising eight. Keep the $500 practice pair separate. Its two-visit loss is the same, but the attainable totals differ.',
'One week • no protected teaching unless shown • visits in A / B / C order',
('Budget and floor', 'Allocation', 'Spent', 'Hours used'),
[('$500 · none','5 / 0 / 0','$500','5 of 16'),
 ('$500 · one','1 / 1 / 1','$450','6 of 16'),
 ('$800 · none','8 / 0 / 0','$800','8 of 16'),
 ('$800 · one','4 / 1 / 1','$750','9 of 16'),
 ('$1,400 · two','7 / 2 / 2','$1,400','16 of 16'),
 ('$1,400 · two · 6 h teaching','Too few hours','—','Need 11 of 10')],
'Could more money protect two visits everywhere?',
'Two per district cost at least $900. They take 2 + 4 + 4 hours plus one setup hour in C. Six teaching hours leave only ten for visits. Even $2,200 fails to buy the missing hour. The infeasible marker is excluded from visit arithmetic.',
'At $800, A loses four slots while B and C each gain one. The $50 left cannot fund another visit. Test whether actual travel and setup fit in the available hours. Record cancellations and reachable households separately from offered slots.',
'Measure C setup, accessible travel support and protected teaching together. If either money or hours fall below the minimum, present a narrower guarantee explicitly. No district demand, actual cost or community preference has been verified.',
'Bridge the $500 drill to the $800 question. Show who gains a slot, why the total falls and which constraint defeats the $2,200 alternative.',
'labs/HF-05/comparison.csv lines 2–3, 14–15, 28, 36, 48. planning/HF-05/inputs/districts.csv.'),
'SC-02': (
'Can the second supplier meet both limits?',
'Inventory committee',
'Keep all-A as the only funded option among the tested splits under a $1,000 incremental ceiling. Do not promise continuity. This is a fictional generic inventory exercise. There is no drug-specific service target, substitution rule or suitability evidence.',
'Seven-day delay • 84 days • all orders charged, including pending arrivals',
('Units to B per order', 'Extra spend', 'Short days', 'Unfilled units'),
[('0 · A delayed','$0','6','49'),
 ('20 · A delayed','$1,080','3','29'),
 ('35 · A delayed','$1,440','2','14'),
 ('20 · both delayed','$1,080','6','49'),
 ('35 · both delayed','$1,440','6','49')],
'Why reject the three-day improvement?',
'Twelve orders each add $50 per B shipment and $2 per unit moved. For 20 units, 12 × ($50 + $40) = $1,080. The plan is $80 over the allowance even before any additional handling cost. Funding it would still buy no reduction under shared delay.',
'If the ceiling rose to $1,080 and B could be relied upon in this scenario, retest the smaller split. Report both the three-day change and the 20 fewer unfilled units. Joint delays erase both gains. These traces supply no disruption probabilities.',
'Check shared logistics, outstanding orders, delayed days and unmet quantities by receiving site. Site distributions, harms, actual charges and service priority are unknown. Never assign the pooled improvement evenly or infer appropriate provision.',
'Show why the second practice row fails a budget check. Repeat the comparison with both suppliers delayed before defending a contingency allowance.',
'labs/SC-02/comparison.csv lines 2–7. supplies/SC-02/inputs/orders.csv and challenge.md.')
}

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#edf1f2;color:#172c39;font:1rem/1.48 -apple-system,BlinkMacSystemFont,Arial,sans-serif}
main{max-width:50rem;margin:1.25rem auto;background:white;border-top:.4rem solid #16544e;padding:2rem}
header{font-weight:700;color:#16544e;letter-spacing:.035em;font-size:.86em}
h1{font-family:Georgia,serif;font-size:1.85em;line-height:1.13;margin:.5em 0 .6em}
h2{font-size:1.1em;line-height:1.2;margin:1em 0 .35em;color:#14534b}
p{margin:.38em 0 .7em}
table{width:100%;border-collapse:collapse;font-size:.94em;font-variant-numeric:tabular-nums}
caption{text-align:left;font-weight:650;padding-bottom:.5em}
th,td{padding:.44em .5em;border-bottom:1px solid #a1b9b6;text-align:left;overflow-wrap:anywhere}
thead th{background:#dceee9}
tbody th{font-weight:550}
footer{font-size:.82em;color:#38505a;border-top:1px solid #a1b9b6;padding-top:.6em;margin-top:1em;overflow-wrap:anywhere}
@media(max-width:40rem){main{padding:.9rem;margin:0}h1{font-size:1.5em}table{font-size:.85em}th,td{padding:.46em .16em}}
@page{margin:.55in}
@media print{body{font:10.5pt/1.25 Arial,sans-serif;background:white}main{max-width:none;margin:0;padding:.13in 0 0}h1{font-size:17pt}h2{margin:.75em 0 .2em}table{font-size:9.5pt}th,td{padding:.32em}header,footer{font-size:9pt}}
"""


def render(key):
    title, audience, decision, caption, columns, data, challenge, reply, effects, measure, exhibit, loc = CASES[key]
    heading = ''.join(f'<th scope="col">{escape(c)}</th>' for c in columns)
    rows = []
    for label, *cells in data:
        cells = ''.join(f'<td>{escape(c)}</td>' for c in cells)
        rows.append(f'<tr><th scope="row">{escape(label)}</th>{cells}</tr>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{key} · {escape(title)}</title><style>{CSS}</style></head>
<body><main><header>{key} &nbsp; / &nbsp; {escape(audience)} · Private simulation</header>
<h1>{escape(title)}</h1>
<h2>1 &nbsp; Decision for rehearsal</h2>
<p>{escape(decision)}</p>
<table><caption>{escape(caption)}</caption><thead><tr>{heading}</tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<h2>2 &nbsp; {escape(challenge)}</h2>
<p>{escape(reply)}</p>
<p>{escape(effects)}</p>
<h2>3 &nbsp; What to verify next</h2>
<p>{escape(measure)}</p>
<p><strong>Portfolio exercise.</strong> {escape(exhibit)}</p>
<footer>{escape(loc)} No actual spending, individual performance or authorization is recorded.</footer>
</main></body></html>
"""
