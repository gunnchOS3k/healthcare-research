"""Generate reference teaching copies only. Keep private annotations outside this folder."""
import csv
from pathlib import Path
D=Path(__file__).resolve().parent
review={
 'GH-01':'Before routing a complaint, verify which office can change an appointment. Count referrals returned by the wrong office and time lost by people who must call again. Leave the private route open until authority is documented.',
 'GH-02':'Price both the pooled and per-case settlement. Check who bears the added cost of an expensive claim, who reviews exceptions and whether those incentives restrict access. Inspect the largest loss before accepting the cap.',
 'GH-03':'Check the survey question, responding population and missing percentages against the source. Count rows that cannot be aligned before spending time on a comparison. Report whose experience would be absent from the denominator.',
 'GH-04':'Verify distance and repeat journeys before estimating reimbursement. Price the cost of a second visit and inspect requests just below each limit. Ask how repeated short trips affect people without reliable transport.',
 'GH-05':'Record the number of unresolved outcomes in each eligible cohort before budgeting for follow-up. Report how the bounds change if staff outside regular schedules are harder to reach. Never rank a cohort whose event definition differs.',
 'HP-01':'Record the time to check a promotion independently of the channel decision. Test the same notice with a different accessible channel and verify what review is still missing. Count unresolved cases before using any estimate of staff time.',
 'HP-04':'Check the collection date against the cash ledger, especially after a zero-visit month. Compare the cost of financing the shortfall with the pressure a higher fee could put on access. A delayed receipt and an unpaid balance need separate estimates.'
}
def lesson(k,task,rule,exercise,worked,prompt,response,memo):
    d=D/k
    inputs=next((d/'inputs').glob('*.csv')).name
    (d/'challenge.md').write_text(f"""# {k} • Independent comparison
{task}

Use {inputs}. {rule}

{exercise} Make a decision table. Identify a failed comparison, list missing evidence and defend an alternative. Use only the assumptions here and do not claim real eligibility or operational approval.""")
    (d/'learn.md').write_text(f"""# {k} • {task}

1. Explore. {exercise} Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open {inputs} as a comma-separated sheet with the first row as headers. Keep identifiers as text. {rule}
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open {k}.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. {worked} If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. {prompt} Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?
""")
    (d/'answers.md').write_text(f"""# Instructor review
1. {worked}
2. {response}
3. {memo}

Award one point for each supported check and two for a correctly reconstructed alternative, with no credit for an unsupported real-world conclusion. Ask which single definition would change the recommendation.""")
    (d/'memo.md').write_text(f"""# Decision record • {task}
{memo}

## Original comparison
{worked}

## Changed assumption
{prompt}

{response}

## What to measure
{review[k]}

This is an administrative teaching exercise. Any actual decision needs verified local evidence and authority.""")
lesson('GH-01','Who owns the scheduling decision?',
'For US-B, the narrow exercise expects Medicare as principal financing source, a practice as organizer and clinic scheduling. FI-county expects state, county and clinic. In a second scope include FI-capital with state, city and clinic. Keep all other scopes unresolved. Count role mismatches only when a route is known. Check both scopes for every row.',
'Compare the current label in case 5 with the expanded scope.',
'Case 4 mismatches all three roles. In case 5 the base route is unresolved. Including the capital makes county versus city a one-field discrepancy.',
'Replace county with city for case 5. Should that resolve the other routes?',
'It clears only that mismatch after the scope change. Private provision still needs separate review.',
'Use separate columns for funding and operational control. Check local complaint authority and fee assumptions. Never treat an unresolved row as a successful match.')
lesson('GH-02','Which party bears excess cost?',
'For each claim subtract allowance from actual cost. Apply the chosen loss share (0, 50 or 100%) to positive excess and cap the transfer at 0, 30 or 150 units. Apply once to each case or once to the net portfolio. Report provider net cost after transfer, payer extra payment and provider margin. Allow profitable individual cases.',
'Compare a 50% share and a cap of 30 on both aggregation levels.',
'Excess costs are 40, −20, 120, 0 and −35. At 50% with a 30 cap, case transfers total 20 + 30 = 50. A single portfolio cap permits 30 on net excess of 105.',
'Remove the binding cap by setting it to 150. Do losses still differ?',
'Case transfers become 80 and pooled transfers 52.5 because gains offset losses only when pooled.',
'Request explicit rules for pooling and caps. Test unusually expensive cases without excluding people. These invented contracts cannot describe country-level payment rules.')
lesson('GH-03','Are exchange indicators comparable?',
'Use the US-reference as a metadata target. Compare every other row on year, action, population frame and boundary. Require a nonmissing percentage in both the year-only and all-fields policies. Count each mismatch and flag false alignment when the weaker check passes despite differences. Rows marked test are artificial.',
'Compare test-b and test-d with the reference.',
'Test-b has the same year but a different action. The weaker check would compare it. Test-d aligns on all four fields and has a value.',
'Erase the value on test-d. Does full field agreement suffice?',
'Without a value, test-d fails the comparison just as test-e does. Missing is different from zero.',
'Do not rank the two countries. Verify definition, sampling frame, weights and uncertainty. The Canadian extraction has no matched sending percentage.')
lesson('GH-04','Which travel definitions diverge?',
'Calculate same-week kilometres as twice one-way distance times return journeys. Test one-way distance offsets of 0, −1 and +1 km. Screen NSW when one way is at least 100 km or multiple journeys sum to at least 200 km in a week. Screen WA when one way is strictly above 100 km. Assume identical origins and closest eligible destination only for this comparison. Report both flags and NSW minus WA.',
'Inspect 100 km and two 50 km returns.',
'Exactly 100 km clears the inclusive test but fails the strict one. Two 50 km returns total 200 km and clear only the weekly rule.',
'Reduce each 50 km leg by a kilometre.',
'Four legs now total 196 km. Both flags are zero.',
'Request verified routes, eligibility categories and a current local ruling. A distance flag alone cannot determine support. Examine the burden on people making repeated short journeys.')
lesson('HP-01','Which reviews remain open?',
'Each flag is a completed fictional review. For US context check treatment review, for UK context service classification. The full office checklist also requires channel review plus promotion review for an offer. Count absent records per message under one versus full checks, reporting a missed hold if the single review misses any remaining requirement.',
'Compare r4 with r6 in both settings.',
'Both r4 primary flags are present. The offer lacks promotion review. Full screening finds one gap in each setting. In r6 none of these recorded checks is missing.',
'Change channel_checked from 1 to 0 for r6. Leave promotion_reviewed at 1.',
'The full checklist in each setting now has one gap, the channel review. The promotion review still passes.',
'Route unresolved notices to qualified reviewers. Record the final text, purpose, preferences and accessibility. The administrative tests cannot confer legal clearance to send.')
lesson('HP-04','What fee would cover the whole schedule?',
'For six months, spend $2,400 a month plus $12 per visit. Floor monthly paid visits after denying 0, 20, 35 or 100%. Cross fees of $30, $45 and $60 with same-month or one-month receipt. Start at zero. Report the minimum level fee to cover cumulative costs rounded up to cents, month-six cash, final receivable, lowest closing balance including opening, and final cash after receipts. Use undefined when no claims pay.',
'Compare $45 at 20% denial with and without a month of delay.',
'Five hundred visits cost $14,400 plus $6,000. Four hundred pay. The level fee required is $51. At $45 the final deficit is $2,400.',
'Delay collections by one month at $45 and a 20% denial rate. How much of month six is still due at close?',
'130 visits times .8 gives 104 payments and $4,680 due. Closing cash is −$7,080. The final deficit is unchanged.',
'Budget for months with zero activity. Validate actual collection history and access support costs before relying on an illustrative fee.')
lesson('GH-05','Does an exit mean the same thing?',
'Compare each simulated cohort to x. Require identical occupation, months and event. Retention ranges from (start − exits − unknown) / start through (start − exits) / start. Withhold comparisons with any definition mismatch. Otherwise report lower or higher only for separated intervals. Mark overlap unresolved.',
'Compare x with y and z separately.',
'X spans 87–92%. Y spans 104/120 to 108/120, overlapping x. Z tracks registration rather than job exit and stays on hold.',
'Inspect x versus s, then assume all unknown outcomes in s were retained.',
'Even the upper value for s is 60/80 or 75%, below x. The two example frames align.',
'Require a shared follow-up clock and occupation. Do not interpret licensure moves as workforce losses or treat the artificial comparison as a national finding.')
