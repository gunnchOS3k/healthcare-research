"""Input-only prompts per decision. No stored result, classification or answer field."""
cards={}
def card(code,unit,begin,check,extend):
    assert code not in cards
    cards[code]=(unit,begin,check,extend)
card('Inspections','Completed forms sampled without replacement',
     'Use weeks 1–4 in weeks.csv to compute baseline time per form. Build the sampling frame from completed entries in audit.csv alone. Derive the largest acceptable number of invalid completions from the 95% completeness rule.',
     'For N filled forms, K errors and n checks, write the probability of no alarm as choose(N−K,n) divided by choose(N,n). Why must it fall as n rises? When there are fewer valid forms than draws, treat the numerator as zero.',
     'Move two invalid forms into the least inspected week. Compare the detection probability with a population-wide sample. What would it cost to check the alarm?')
card('Coverage','A post-week with an exit, vacancy, relief hours or hire',
     'Start with openings.csv and the post timeline. For each week list already open positions and the hires due that week. Draw the two timelines for posts E and H, first with the vacancies then without. Reallocate relief to the remaining vacancies before adding any program price.',
     'Does every open job consume 40 hours and stop needing coverage in its hire week? If you change only the price, check that the staffing calendars match exactly.',
     'Choose another voluntary pair. Identify a week when relief would otherwise have gone to a different vacancy. Keep the cohort survey outside this cost calculation.')
card('Contracts','A five-year path under one pair of spending authorizations',
     'Begin with one row per year. Keep manual value at zero. Calculate paid hours from task count, minutes, adoption, availability and conversion. Cap hours before multiplying by the wage. Discount end-of-year cash by the corresponding annual power. Test capital and first-year gross operating limits independently.',
     'At a fixed conversion bound, compute maximum regret over the eligible competitors in each state. Does the common conversion set fit inside the separate one? Check the point at which overtime stops changing.',
     'Choose a new lower bound just above a change of winner. State which uncertainty about conversion matters and whether either offer could actually be purchased.')
card('Opening','A simulated day, with matching transfers across the two resource options',
     'Hand-sort the first three rows of visits.csv into an intake queue. Track the earliest free desk. Process transfers by intake finish, with the next free bay unavailable until reset ends. This small practice file illustrates sorting only. Generate all analysis days from the seeds in the rules.',
     'When six bays are initially occupied, how many remain free in each option? Check simultaneous releases before assigning new transfers. Equal weight per day is different from equal weight per visit.',
     'Test a later opening release and compare both the average wait and the over-hour share. Give a reason why precision over synthetic days is insufficient for local staffing.')
card('Relief','A schedule with a 48-hour comparison point, one terminal, eight rooms and a relief shift',
     'Draw one row per quarter-hour and one column per occupied room. Record departure, start of cleaning, readiness, posting and audit separately. Give a completed post priority over admission on the same tick. Draw blocks for the reserved research duty and the outage before filling idle slots.',
     'Check that a room with a completed clean but no completed post remains unavailable. Account separately for paid idle, breaks, reserved work, teaching, posting and auditing.',
     'Shift the research duty within the same paid time. Which competing work changes first and what remains unfinished when the observation ends?')
card('Source','A received record compared with its reference key and field type',
     'Q094 and Q070 in observations.json are the two worked requests, in that order. For each one start with people.csv and visits.csv. Create Patient/<id> and Encounter/<id> rows. Convert dates with their offsets to integer UTC seconds. Check all keys before comparing values. Never join on row position.',
     'If a projection is unavailable, record a hold. Does a Boolean count as a number? Do explicit nulls match omitted fields? Check packet counts as integers and a reported speed as a decimal.',
     'Use two distinct window indices with similar observations. Exchange one field, then test whether a set of totals could discover the change without the keys.')
card('Payroll','A paid overtime block on an eligible role, shift and day',
     'Build separate arrays for paid overtime and released time. Enter an annual total first, then the daily role allocation. Match the clocks before rounding to cancellable blocks. Do not round each tiny task in isolation.',
     'Check that canceled hours cannot exceed either paid hours or genuinely compatible released hours. With fees and training held fixed, which part of the cash flow can change?',
     'Change the length of a cancellation block. Explain why equal total hours need not imply equal cash savings and name the contract condition you would check.')
card('Interruptions','One review queue and the competing assignments over an hour plus drain',
     'Create the 60 expected endpoints, including missing minutes. Mark a hold using the completeness threshold. Group consecutive endpoints, release at the last one and keep each held minute’s own deadline. Then add the competing jobs as a separate queue.',
     'For a pause, account for productive work already done, the outstanding part and any restart charge exactly once. Check a completion exactly on its deadline and include work after the hour.',
     'Choose another restart cost, inspect the phase with the tightest deadlines and identify whether the first violation concerns time, missed deadlines or both.')
card('Rosters','A department, role and half-hour in one seven-day block',
     'Use arrivals.csv as demand counts. Draw the base RN and PCT positions, add a chosen relief pattern, then subtract a paid break only if its role can be covered. Keep distinct waiting lists and carry unfinished work between hours.',
     'For each role reconcile arrivals plus opening backlog to completions plus closing backlog. Can two breaks use the same space? Can a quarter-hour task finish without crossing the last allowed boundary?',
     'Move late demand to a different group at fixed total load. Explain when a total-minimizing roster would require a distributional review.')
card('Suppliers','One complete 60-day synthetic inventory path',
     'Use inputs.json to set the starting stock and demand range. Follow the extension order calendar for both arms. At the start of each day receive due orders, serve today’s demand, record lost units and count a shortage day once even if many units are missing.',
     'Can delivered units plus opening stock be reconciled with fulfilled demand and closing stock? Keep unreceived commitments out of on-hand inventory. Consume random draws even if a branch does not use them.',
     'Hold demand fixed and alter only persistence. Explain the difference between losing more units in one day and running short on more days.')
card('Overflow','Two consecutive days with a linked list of deferred cases',
     'Use blocks.csv to pair days 1 and 2, 3 and 4, and so on. Trace planned start, actual start, recovery entry, recovery end, room release and cleaning. Rebook the first day’s deferrals at the front before the second date begins. Keep each original case ID.',
     'Reconcile deferred events against unique unresolved bookings. Could one booking be deferred twice? Test a transfer exactly on the allowed endpoint and another crossing it.',
     'Restrict the overflow interval without altering the case list. Compare unresolved bookings and resource time and identify the first booking whose transfer changes.')
card('Exits','One possible cross-table of affirmative responses and voluntary exits',
     'In each cohort record staff, exits, respondents and reported exhaustion. Allocate only the missing responses. For any full affirmative total A, let E be the exits, N the staff and x the affirmative exits. Start with max(0,A+E−N) ≤ x ≤ min(A,E). Check the original margins before pooling.',
     'Compare x/A with (E−x)/(N−A). Does the sign match xN−AE? Verify that the subgroup counts fit their separate unit limits before accepting a pooled witness.',
     'Replace a single exact exit count with an interval. How much wider must it become to change the conclusion? No disclosure about any real person follows.')
card('Reserves','A staffing plan for one demand level and reset duration',
     'Use the first day in arrivals.csv. Give each worker and bay an ID. Allocate by earliest availability and then ID. Compute each desk’s last use, the reset worker’s last reset and each bay’s last reset. Use unrounded minutes before converting the daily reserve to whole dollars.',
     'Confirm that a day ending on time adds no overtime and that an idle resource adds no overtime. Which day sets the selection threshold and is it in the first 20?',
     'Allow one breach in the selection sample. Freeze the plan, then compare the number of breaches in later days. Keep an infeasible plan distinct from a plan with no breach.')
card('Motion','An observed scalar trace and a predeclared set of missing samples',
     'For one pulse trace compute speed from the three angular components. Choose one missing run. At a missing point bound speed from above by each retained value plus its distance penalty, and from below by each retained value less the penalty, limited below by zero.',
     'Do the bounds contain every retained observation? Evaluate hidden truth only after constructing the bounds. Check whether the chosen slope cap could exclude the hidden trajectory.',
     'Try a different gap start and record the first change of classification. State what independent mechanical evidence would be needed to support a physical limit.')
card('Messages','One instrument-minute with two missing sequence slots',
     'Split the clean stream into groups of ten consecutive slots within each device. Keep the same two missing positions in both histories. For each of the eight visible slots in turn, construct a changed source while leaving the observed stream identical.',
     'Does verifying a slot count differ from verifying its value? Check the final visible position and the case of no independent checks. Keep the number of positions separate from the number of device-minutes.',
     'Move the checked positions to the end of each minute. Can a discrepancy still hide at the beginning? Explain what counts as a truly independent source.')
card('Grants','A portfolio of whole proposals with a feasible start month for each',
     'Read limits.json and proposals.csv. For a small subset list the months each item can start. Discard assignments that exceed a monthly ceiling. Apply review-seat, timing, budget and scope conditions before comparing potential award totals.',
     'Can every chosen start name an available eligible reviewer? A recusal removes a pairing even if the reviewer is present. Check an empty admissible month and an exact budget tie.',
     'Take away one reviewer in a different month. Describe separately how the selection and the ability to start change. An internal plan cannot certify an actual award.')
card('Reserve','A four-arm schedule holding two rooms for late arrivals',
     'Replay nine early requests without faster tasks or cleaning. First pool all rooms. Then protect the last two ready vacancies for late requests. Track every wait in both the early and late groups.',
     'Do the group waits add to the total? Can one ready vacancy stay unused while an early visitor waits? Check an arrival precisely at the late boundary.',
     'Repeat at a different early load. Explain the distribution of the extra wait without treating a late visit as more valuable by default.')
card('Overlap','A discharge with parallel tasks, measured before and after halving their durations',
     'For each opening room add any travel to the specified task before rounding. Trace both tasks from clearance. Mark the later finish as physical departure and keep room cleaning separate.',
     'Which task controls departure in each room? Compare the sum of task reductions with the change in the maximum. Do not use the departure gain as a placement gain.',
     'Compare shorter cleaning before and after the task change. How much does the order of these two calculations matter for the reported benefit?')
card('Reuse','An initial room released to a specified waiting request',
     'Start with both initial tasks already halved. Hold the reserve rule and roster fixed. Shorten only the initial clean. Draw one room line and one crew line to locate contention.',
     'Can a clean finish early when there is no one eligible to occupy the room? Check what the next new visit does to the crew. Reconcile all waiting minutes with the individual records.',
     'Try a longer route. Explain why separate changes computed from the same baseline could double count a gain.')
card('Offset','A continuous duty inside the same paid relief window on both days',
     'Use the two-day office clock. Mark day one and day two as separate sets of quarter-hour cells. Start the desk duty 60 minutes into the selected relief shift, then repeat at 75 minutes. Preserve the duration and all meal and outage rules.',
     'Check that every audit uses two consecutive available cells and every post takes one. Does total paid time reconcile even when an idle interval is too short for an audit?',
     'Allow a different offset each day. Identify whether a gain survives a requirement to book one recurring duty window.')
card('Edition','One display tick relative to the source edition then in force',
     'Draw a horizontal strip for each source publication and arrival. Begin with zero delay. Place the repeat after the last new edition. At each tick retain the last arrival in one column and the highest edition in another.',
     'Does an edition repeat change the total without changing account assignment, or vice versa? Distinguish a missing view from a displayed old one and allow same-tick updates before reading.',
     'Omit the newest edition entirely. Compare the highest edition received with an independent timely notice. What does the notice prevent and what can it never restore?')
questions={
'Source':'Compare the observed fields of Q094 and Q070 to their proper keys in the source data. Which views can be classified?',
'Exits':'Compare the two partial disclosures in the settings below. Does either force a direction?',
'Reserves':'Compare eligibility in the two specified plans. Also try a one-dollar decrease at the first setting. Keep an unavailable option distinct from an observed shortfall.',
'Overlap':'Halve the target task times at a fixed clean duration. Compare time spent on tasks, departure times and waiting.',
'Coverage':'Use the two prices below with vacancies E and H removed. Test financial recovery at 52 weeks and through final hire.'
}
defenses={
'Contracts':'Can extra spending authority change exposure to regret? Explain the mechanism.',
'Opening':'Can the two opening schedules support different decisions even if the signs agree?',
'Interruptions':'Which deadlines apply to work outside the review queue?',
'Payroll':'Can totals alone determine which offer is feasible?',
'Motion':'How would you test whether a tighter bound is defensible?',
'Overlap':'Can the sum of task reductions be reported as earlier room availability?',
'Reuse':'Do the separate reductions add to the joint effect? Explain your answer.',
'Offset':'What evidence would distinguish offsets of 75 and 90 minutes?',
'Grants':'When can a staffing contingency affect which applications may start?',
'Coverage':'How would you evaluate a claim that any two avoided openings pay for the program?'
}
