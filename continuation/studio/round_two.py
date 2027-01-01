"""Decision prompts paired with the full local result tables. Keep exact precision in files."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def extend(add):
    def lab(code,host,papers,source_dir,file,title,q,controls,a,b,metric,diff,objection,key,n,**kwargs):
        source=source_dir if source_dir.startswith('center/') else 'review/'+source_dir
        case=add(code,host,papers,source,file,title,q,controls.split('|'),a,b,metric,diff,objection,key,n,**kwargs)
        base=ROOT/source
        guide=next(p for name in ['learn.md','lesson.md'] if (p:=base/name).is_file())
        answers=next(p for name in ['answers.md','key.md'] if (p:=base/name).is_file())
        case.update(steps=guide.read_text(),guide=guide.name,answers=answers.name)
        case['key']+='\n\n'+answers.read_text()
        if code=='County':
            case['lesson']=(base/'county-design.md').read_text()
            case['board']=(base/'county.md').read_text()
            case['steps']+='\n\nNow compare a minimum of 0, 1, 2 or 3 per county. Give each county its best required tracts, then fill any remaining places across all three counties. Check your answer against all 66 possible splits. Which differences can change sign under uncertainty?'
        if code=='Stress':
            case['lesson']=(base/'stress-design.md').read_text()
            case['board']=(base/'sensitivity.md').read_text()
            case['steps']+='\n\n'+case['board'].split('### Rebuild and defend')[1].split('**Self-check.**')[0]
        return case
    lab('ReviewLimit','PH-02','D01','access/contact_limits','landmarks',
        'What does one review opportunity buy?',
        'At 100 arbitrary reviews per tract in the northwest, change the list from total joint gaps to share. Explain the unused opportunities.',
        'Region|Reviews per tract|Ranking','NW 100 count','NW 100 share','expected_units','69.89196183',
        'Would a list made for a team that already knew who qualified perform the same way?',
        'The change is 247.56 less 177.67, or about 69.89 expected units. One tract uses only 40 slots. A preselected list built for targeted reviews scores 194.56 here. These are model expectations on aggregate survey estimates. No participation was measured.',100,
        basis='ACS 2020–24 under hypothetical review limits',show='expected_units shortfall unused changed pooled_units pooled_unused')
    ward='Early count|Roster|Metres|Reserve|Task cut %|Cleaning minutes'
    def chain(code,host,papers,title,q,a,b,metric,diff,objection,key,extra):
        lab(code,host,papers,'ward_chain','comparison',title,q,ward,a,b,metric,diff,objection,key,544,
            show='wait_min early_wait_min late_wait_min board night_min '+extra)
    chain('Reserve','HA-03','A02|G05|G18','What does reserving two rooms cost?',
        'Hold cleaning and task times fixed. Reserve two rooms instead of zero. Reconcile the total with the two arrival groups.',
        '9 standard 300 0 0 45','9 standard 300 2 0 45','wait_min','2565',
        'Does protecting space always reduce waits for later arrivals?',
        'Early waits rise by 1,695 and late waits by 870 minutes here. One case crosses the overnight boundary. A reservation can leave space idle while people wait. Test an alternative arrival pattern before generalizing.',
        'turnover_usd vacant_no_queue_min vacant_with_queue_min')
    chain('Overlap','HA-04','G02','Which discharge minutes matter?',
        'Halve the target tasks at a 45-minute clean. Trace the reduction in task time to earlier departures and shorter waits.',
        '9 standard 300 2 0 45','9 standard 300 2 50 45','departure_advance_min','230',
        'Can I report the entire 335 minutes as earlier room availability?',
        'The change removes 105 minutes of overlap, leaving 230 earlier departure minutes. Cleaning queues absorb some of that lead. Net earlier readiness is 136 and wait reduction is 182. Distinct clocks have different denominators.',
        'task_cuts_min overlap_removed_min departure_advance_min cleaning_queue_saved_min ready_net_min wait_saved_min')
    chain('Reuse','FS-02','G02','How much earlier release becomes occupied time?',
        'Starting with tasks already halved, change the initial clean from 45 to 30 minutes. Compare the incremental change with both changes taken together.',
        '9 standard 300 2 50 45','9 standard 300 2 50 30','wait_min','-922',
        'Why does adding the separate reductions miss the total?',
        'Cleaning alone saves 835 wait minutes and tasks alone 182. Together they save 1,104, an extra 87. Of 894 gross earlier ready minutes, 320 are occupied, 260 are in successor turnover, 32 are vacant without a queue and 282 vacant during one.',
        'wait_saved_min ready_earlier_min ready_later_min successor_occupied_min successor_turnover_min vacant_no_queue_min vacant_with_queue_min')
    lab('Offset','HA-03','G02|G13','center/desk_window','decisions',
        'Can a shorter wait still miss a research commitment?',
        'Move the first desk duty 15 minutes later within the same relief window. Track audits by 48 hours and total waiting.',
        'Early count|Relief hour|Duty minutes|Outage minutes|Offset minutes','16 19 30 0 60','16 19 30 0 75','audits48','-1',
        'If 75 minutes saves waiting, why look at 90?',
        'At 75 the desk completes 12 audits and waits total 10,995 minutes. At 90 there are 13 and 10,965. Neither comparison proves a general benefit from delay. With an unplaced case at 48 hours the wait is a lower bound.',96)
    lab('Expiry','HF-02','A05|F02','scheduling','comparisons','When can unused hours be carried forward?',
        'Keep uptake at 80% and launch delay at 12 months. Compare the lowest value under annual and monthly expiry for the same conversion.',
        'Uptake|Delay months|Downtime|Paid hours per year|Conversion|Expiry','0.80 12 0.00 1000 0.55 annual','0.80 12 0.00 1000 0.55 month','lowest_usd','-17236.44',
        'Do 405 positive quarterly calendars imply a probability of profit?',
        'Value falls from $10,191.34 to −$7,045.10. The quarterly range spans both signs. The 495 calendars exhaust a constructed seasonal pattern and carry no estimated probabilities. Verify cancellable overtime by period.',432)
    lab('Edition','HI-02','B02|G18','revisions','cases','Can an obsolete dashboard still balance?',
        'Replay edition one after later updates. Replace arrival order with the highest observed edition and check both total and account-level errors.',
        'Edition 1 delay|Edition 2 delay|Edition 3 delay|Replay edition|Receiver','0 0 0 1 arrival','0 0 0 1 highest','stale','-8',
        'Can the highest observed edition tell us a new edition has yet to arrive?',
        'Eight stale views vanish on this path even though the total stays correct. A newer edition may still be in transit. A timely authoritative notice is a separate assumption. The mock receiver cannot establish interoperability.',768)
    lab('Weights','CP-01','D02|G09','community_weights','comparison','Who leaves a weighted shortlist?',
        'Compare ten point-estimate selections under equal and regional weights. Count changes in membership separately from the number of households represented.',
        'View|Places|Weighting','Point 10 equal','Point 10 regional','households','364',
        'Does covering more households mean more people requested help?',
        'One replacement changes 4,474 to 4,838 households. Neither selection includes Porter. A minimum of one per county would change each list. Weights encode priorities and cannot establish resident preferences.',54,
        basis='Public survey aggregates and hypothetical weighting',show='device_pct broadband_pct vehicle_pct retained replaced households lake laporte porter cutoff_extra_ties county_rule_replacements county_rule_loss_pp')
    lab('Deferral','HW-03','A04|G14','continuity_checks','HW-03','Does the apparent saving survive hiring?',
        'For posts A and B compare avoidance and a 52-week deferral. Reconcile the final values when both scenarios look identical at week 52.',
        'Posts|Action|Vacancy weeks|Relief hours|Price USD','AB avoid 6 40 16000','AB defer_52 6 40 16000','net_final_usd','-20900',
        'Why can a positive number at week 52 be temporary?',
        'Both show $5,600 at week 52. Later charges leave a $15,300 deficit under deferral. The time horizon hides the eventual vacancy. Verify the counterfactual duration separately.',600)
    lab('Chain','HQ-04','G08','continuity_checks','HQ-04','Did the next task finish on time?',
        'With two reviewers and five-minute reviews, change dispatch from arrival to deadline order. Track complete timely chains and the separate follow-up.',
        'Reviewers|Dispatch|Review minutes|Resolution|Follow-up minutes','2 fifo 5 fresh_5 10','2 deadline 5 fresh_5 10','timely_chains','1',
        'Can the desk claim another timely completion?',
        'Timely confirmations rise from six to seven but timely finishes stay at five. Late finishes increase by one. Check the second clock and resource constraint before calling a handoff successful.',48)
    lab('Evening','HS-02','A03','service_commitment','HS-02','When is an evening visit additional?',
        'Keep the receipt at $80 and the fixed cost at $4,200. Raise the weekly switch limit from one to two with one refill. Compare the worst margins.',
        'Receipt USD|Fixed USD|Refill cap|Switch cap','80 4200 1 1','80 4200 1 2','worst_margin_usd','1360',
        'Can all evening attendance be credited as new visits?',
        'The worst margin grows from $1,310 to $2,670. In the second ordinary calendar, 104 moved and 52 refills leave 52 lost daytime places. Subtract that loss before counting added visits. No demand forecast is established.',100)
    lab('Fallback','DH-02','A05|G12','service_commitment','DH-02','Who pays for fallback work?',
        'Hold five years and 400 tasks fixed. Increase fallback cost from $25 to $100 with capacity for 300. Track which offer qualifies and wins.',
        'Age days|Years|Maintenance|Annual tasks|Fallback cap|Fallback USD','90 5 1.0 400 300 25','90 5 1.0 400 300 100','failures_year','-80',
        'Did a higher fallback price make a vendor more reliable?',
        'At about $32.32 the relative costs cross. A and B qualify under these assumptions. Selecting B instead of A changes annual fallback work from 120 to 40. The price changes the selection, without changing either underlying failure rate.',216)
    lab('Freshness','PH-03','D03|G16','directory_referral','directory','When does a directory check expire?',
        'Move the review date from day 30 to 31 under strict coding. Keep five field checks. Compare the best number of complete pages.',
        'As of|Mask dates|Coding|Checks','2027-01-26 0 strict 5','2027-01-27 0 strict 5','best_complete','-1',
        'Did a real program stop offering a service overnight?',
        'The hypothetical carry-forward rule expires. Eleven field checks become fifteen across the five pages. With five checks the best count falls from two to one. Missing documentation cannot establish absent services.',128,
        basis='Historical public page codes with a fictional expiry rule')
    lab('Backup','CP-04','G16','directory_referral','comparison','Is a named owner enough?',
        'Refresh D and compare five backup tokens with ten at the 480-minute cutoff. Count cases with an owner and the upper limit on possible finishes.',
        'Review|E owner|Backup tokens|Order|Cutoff minutes','D 0 5 ascending 480','D 0 10 ascending 480','owner_cases','1',
        'Can we report that another person received help?',
        'Named acceptance rises from six to seven. Q3 and Q4 share a desk. The completion ceiling stays four and actual service is unknown. Do not combine these fictional requests with the public directory.',160)
    lab('Burst','HA-02','A02','arrival_service','HA-02','Do equal paid hours give equal throughput?',
        'Start relief in hour three before the hour-four surge. Increase task duration from 60 to 75 minutes. Compare the closing backlog.',
        'Burst hour|Promotion minutes|Relief task minutes|Start hour','4 never 60 3','4 never 75 3','unfinished_at_close','12',
        'Can we assume extra labor lasts until all cases are done?',
        'The backlog moves from 65 to 77 at equal paid relief time. Total simulated waits rise by 5,775 minutes. Report overtime and both priority groups before comparing schedules.',297)
    lab('Recovery','HA-05','G03','arrival_service','HA-05','Who can still lead with incomplete records?',
        'Use equal simple and complex weights. Increase the known combined timely count across A and B from 29 to 30. Does the largest possible A minus B difference cross zero?',
        'Reporting scope|Simple percent|Recovered timely','AB 50 29','AB 50 30','max_gap_pp','-0.156250',
        'What if the reported total also includes C?',
        'At 30 for A and B even the upper bound is negative. B leads at these weights. C could absorb part of a three-unit total and leave the comparison unresolved. No individual outcomes were imputed.',360)
    lab('Release','OR-02','A01','resource_planning','OR-02','Where did the turnaround time start?',
        'Without additional staff, space releases by six minutes. Compare the average daily 95th percentile from request and from release.',
        'Spacing minutes|Extra stage|Start minute (−1 none)','0 none -1','6 none -1','request_p95_min','6.56666667',
        'Why does starting at release suggest faster service?',
        'Holding time is left out. Release-based values fall from 83.15 to 42.47 while request-based values rise to 89.72. On 2,758 of 4,800 matched requests elapsed time increases. A daily percentile average is distinct from a pooled percentile.',40)
    lab('Notice','OR-03','G06','resource_planning','OR-03','How long does an immediate reply wait?',
        'With 48 hours required and a 48-hour reminder, switch from immediate handling to weekday processing. Keep a zero reply delay.',
        'Risk percent|Notice hours|Reply hours|Calendar|Reminder hours','20 48 0 instant 48','20 48 0 weekday 48','empty_per_day','2.80',
        'Would sending an earlier reminder necessarily recover every vacancy?',
        'With no slack, processing makes 261 replies too late and empties rise from 4.75 to 7.55 per day. At 72 hours the weekday case averages about 5.72. Some people remain unreachable and the refill capacity is limited.',432)
    lab('Journey','PE-02','G06','event_order','pe','Can a shorter queue mean a later exit?',
        'Use two reviewers, no duplicate work and ascending ties. Compare spacing off and on using a common start of day.',
        'Reviewers|Spaced|Duplicate|Tie order','2 0 0 ascending','2 1 0 ascending','mean_exit','14.0275',
        'Could the same visit spend less time waiting and still finish later?',
        'Mean queue time falls by 12.9725 minutes while mean exit shifts 14.0275 minutes later. There are 1,642 such visits out of 3,600. Arrival moved too. The relevant clock depends on the experience being evaluated.',32)
    lab('Attribution','HI-04','F02|G06|G19','event_order','hi','Can a confirmation be assigned to a visit?',
        'Hold all orders open under the confirmed rule. Mask one visit link and check the number of attribution holds.',
        'Order evidence|Masked visit|Rule','all 0 confirmed','all 1 confirmed','attribution_holds','2',
        'Does agreement with a scripted confirmation establish accuracy?',
        'Two holds follow the missing link. The lower match bound falls from four to two. Copying a scripted reference creates circular agreement. Independent timestamps and verified links would be needed to evaluate the workflow.',40)
    lab('Stress','PH-02','D01','access/contact_limits','risk','How stable is a ten-tract shortlist?',
        'Keep the Marion share list and the 100-review cap. Let total households vary alongside the constrained components. Compare the maximum missed expected units.',
        'Region|Uncertainty|Rule','Marion fixed share','Marion vary share','worst_regret','18.20883555',
        'Does a larger worst loss establish that the original choice is wrong?',
        'A wider feasible set admits more potential rivals. The fixed count list can beat share by up to 11.98 expected units in Marion under this stress. No frequency is attached. Read the sensitivity note for the distinction between a rival and the best hindsight selection.',24,
        basis='Public household estimates under deterministic stress',show='worst_regret point_loss swaps_vs_share',folder='stress')
    lab('Omissions','HQ-01','Standalone portfolio','quality_denominators','HQ-01','How fragile is a facility median?',
        'Set the minimum denominator at 300. Exclude partial periods. Compare no additional omissions with ten. Check the range of medians among retained facilities.',
        'Denominator floor|Allow partial|Omit','300 0 0','300 0 10','width_pp','0.90',
        'Does this range quantify uncertainty in the underlying performance estimates?',
        'Thirty-seven facilities qualify. Dropping ten leaves 27 and allows medians from 20.60% to 21.50%. This is sensitivity to omission. It says nothing about sampling precision or the rank of a facility.',64,
        basis='Cached public facility aggregates and hypothetical omissions')
    lab('Readback','HQ-02','Standalone portfolio','quality_denominators','HQ-02','What happens when a confirmation fails?',
        'Lose the first confirmation on the second desk. Keep coverage and start time fixed. Which count reveals the retry cost?',
        'A return|Cover|Desk opens|Confirm minutes|Lose first','90 1 230 0 0','90 1 230 0 1','on_time','-1',
        'If every case is assigned by the end, did escalation work on time?',
        'On-time acknowledgments fall from ten to nine while late cases rise from zero to one. Unassigned stays zero. Check the ownership and retry history against the original deadlines.',72)
    lab('Packets','HQ-03','G08','quality_denominators','HQ-03','Which missingness problem is being solved?',
        'Spend up to 24 points. Shift from narrowing the rate difference to protecting the least complete channel.',
        'Workload budget|Priority','24 gap','24 channel','width_pp','5',
        'Is the narrower interval automatically the more representative review?',
        'Gap width increases from 17 to 22 percentage points, while the largest missing fraction across channels falls from 30% to 13.33%. Both intervals contain zero. The observed cases cannot settle the ordering.',94)
    lab('Survey','PE-01','G06','voice_response','survey','Where are 100 extra survey checks most informative?',
        'Pool both waves with equal weighting. Change from the largest missing cell to the allocation that removes the most width.',
        'Wave|Weighting|Policy|Checks','Both Equal most_missing 100','Both Equal max_width 100','remaining_width_pp','-10.615079',
        'Did either site gain approval because of this calculation?',
        'Remaining width falls from about 74.63 to 64.01 percentage points. The exercise assumes responses can be resolved without predicting their answers. No satisfaction improvement follows.',72)
    lab('Complaints','PE-04','Standalone portfolio','voice_response','recovery','Can a second response undo a missed deadline?',
        'Use the central route with a 60-minute extra window. Change follow-up order from first in to feasible due time.',
        'Route|A start|Transfer|Extra window|Queue','central 120 0 60 fifo','central 120 0 60 feasible_due','followup_on_time','1',
        'Should the original late count be corrected after the extra response?',
        'The first late count stays at ten. Timely follow-ups rise from seven to eight, below the constructed ceiling of nine. Actual resolution is unknown. Extending the window alone in the primary comparison did not help.',84)
    lab('Agenda','HS-05','A07|G10|G18','voice_response','board','What does one week of reporting delay cost?',
        'At one board slot per week with the oldest item first, delay notice by a week. Hold the rate view and trigger fixed.',
        'View|Trigger|Slots|Report lag|Priority','rate either 1 0 oldest','rate either 1 1 oldest','detected','-1',
        'Why compare the detection ceiling before adding board time?',
        'Detection falls from three to two. Even hindsight falls from five episodes to three because some notices arrive too late. A schedule change cannot recover an expired opportunity.',72)
    lab('Filing','HF-03','G04','payment_windows','HF-03','Is the fastest cash the most cash?',
        'Keep three slots, a 30-day filing limit and seven days to payment. Move from highest value first to protecting expiring claims.',
        'Slots|Priority|Filing days|Payment lag','3 value 30 7','3 guard 30 7','final_cash','15930',
        'Would a review at age 60 make the same recommendation?',
        'At age 60 value priority leads by $4,029. The guard policy leaves one expired claim instead of 62. Later cash reverses the comparison. Expired face value and foregone recovery differ.',36)
    lab('Quarter','HF-04','G09','payment_windows','HF-04','Does the annual budget arrive in time?',
        'Change the funding release rule for a $2,000 high-response program. Keep the minimum number of phone-only coverage months at zero.',
        'Scale|Response|Budget|Funding|Phone months','1 high 2000 annual 0','1 high 2000 quarterly 0','gain','-2.0',
        'Can the same policy guarantee phone access every month?',
        'Expected additional kept visits fall from 64.1 to 62.1. With a 12-month phone requirement the annual plan remains feasible and the staged plan fails. Empty values indicate an unavailable plan. No individual visit is predicted.',72)
    lab('Revision','VC-02','G04','payment_windows','VC-02','Can one dollar undo a provisional award?',
        'At a whole-savings gate of $90,000, raise reported cost by one dollar after initial payment. Assume no fee or withholding.',
        'Gate|Structure|Withhold %|Fee|Cost revision USD','90000 whole 0 0 0','90000 whole 0 0 1','margin_usd','-45000',
        'Why does the award change by far more than the revision?',
        'At $89,999 of final savings the whole-dollar award misses the gate. The $45,000 provisional amount must be returned. Final margin is −$40,000. Cash already received cannot be treated as an unconditional award.',288)
    lab('Fields','VC-03','G04','contract_cases','VC-03','Which missing field delays the rest of the queue?',
        'With three daily checks on weekdays and one-day intervals, ensure the contact field is present before queue entry. Track elapsed case-days.',
        'Mode|Interval days|Slots per day|Open days|Prevent','serial 1 3 5 none','serial 1 3 5 contact','elapsed_case_days','-26',
        'Are all 26 saved days paid hours of work?',
        'Elapsed case-days fall from 79 to 53. Check-delay days drop by 20 and the number of checks by six. Weekend waiting and shared congestion count as elapsed time. Authorization outcomes remain unknown.',144)
    lab('Corridor','VC-04','G04','contract_cases','VC-04','Does an average credit protect the tail?',
        'Use the $75,000 limit and both 20% shares. Add a $5,000 credit. Compare the number of scenarios that leave the provider worse off than the uncapped contract.',
        'Lower USD|Middle %|Tail %|Insurer limit|Credit USD','90000 20 20 75000 0','90000 20 20 75000 5000','provider_worse','-1',
        'If the credit exceeds the average transfer, why is there still risk?',
        'The mean transfer is $2,700. A $5,000 credit still leaves one of the 20 losses worse. Matching the worst transfer requires $53,000 in this grid. Equal scenario weights do not establish real probabilities.',240)
    lab('Cutoff','VC-05','Standalone portfolio','contract_cases','VC-05','Which receipts arrive too late?',
        'Use the full profile, 5% discount and $2,000 annual cost. Add one year to the receipt delay and compare the annual volume required by year five.',
        'Profile|Discount %|Conversion %|Annual cost USD|Lag years','full 5 100 2000 0','full 5 100 2000 1','annual_needed','19',
        'Does failing the five-year test mean the full project can never pay back?',
        'The requirement rises from 68 to 87, beyond the modeled cap of 80. Including outstanding receipts reduces the delayed requirement to 71. A cutoff and an all-receipts evaluation answer different questions.',216)
    lab('County','PH-02','D01','access/contact_limits','floors','What changes if each county gets one place?',
        'Keep the ten places and 100 draws per tract. Move from no county minimum to one in each. Compare the point cost and possible changes under uncertainty.',
        'Minimum per county','0','1','expected','-7.36978727',
        'Can the new list be better when the first list was called optimal?',
        'Moving one place from Lake to Porter reduces the point objective by 7.37. The two fixed lists can reverse under changed estimates. At a common set of values the unconstrained optimum always does at least as well. Residents have not chosen this quota.',4,
        basis='Public aggregates under a hypothetical geographic rule',show='lake laporte porter expected point_cost swaps low_change high_change',folder='county')

    from studio.round_three import extend_round
    extend_round(lab)
