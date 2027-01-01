"""Transparent deterministic service and resource scenarios. Python 3.9+."""
from itertools import product


def coverage(start, surge):
    high, normal = [], []
    by_class = [[], []]
    urgent = [2, 1, 0, 0, 1+surge, 1, 1, 0]
    hour = 0
    while hour < 8 or high or normal:
        if hour < 8:
            high.extend([hour]*urgent[hour])
            normal.append(hour)
        for _ in range(1+int(start <= hour < start+4)):
            if high:
                by_class[0].append(hour-high.pop(0))
            elif normal:
                by_class[1].append(hour-normal.pop(0))
        hour += 1
    a, b = by_class
    return sum(a+b), max(a), max(b), sum(a)/len(a), sum(b)/len(b)


def compare_mix(basis, easy):
    p, q = (90, 20) if basis == 'Actual' else (easy, easy)
    a, b = (90*p+40*(100-p))/100, (100*q+50*(100-q))/100
    return a-b, a, b


def turnaround(change, batch):
    accession = [5]*9 + [5+batch*(1-(change == 'Reception'))]
    review = [4]*8 + [4 if change == 'Review' else 30, 4]
    total = [x+6+y for x, y in zip(accession, review)]
    worst = total.index(max(total))
    return max(total), sum(total)/10, sum(t > 30 for t in total), accession[worst], review[worst]


def reminders(hours, required, backup):
    seen = sum(hours <= window for window in (96, 72, 48, 48, 24, 24))
    reclaimed = min(backup, seen) if hours >= required else 0
    return 6-reclaimed, seen, reclaimed, 6-seen


def journey(repeat, review):
    desk = room = queue1 = queue2 = 0
    for t in (0, 4, 8):
        queue1 += max(0, desk-t)
        desk = max(t, desk) + 8*(1+repeat)
        queue2 += max(0, room-desk)
        room = max(room, desk)+review
    return queue1+queue2, queue1, queue2, room, 24*repeat


def quality(n, window):
    sites = [(1000, 70, 30), (500, 40, 30), (8, None, 30), (200, 8, 90), (80, 6, 30)]
    rates = [100*k/m for m, k, w in sites if w == window and k is not None and m >= n]
    return len(rates), len(sites)-len(rates), int(len(rates)>1), max(rates, default=0)-min(rates, default=0)


def escalate(return_hour, cover):
    times = []
    for opened in (0, 1, 4, 8):
        primary = max(return_hour, opened)
        times.append(min(primary-opened, cover) if cover >= 0 else primary-opened)
    return sum(t > 3 for t in times), max(times), sum(times)


def readmit(missing_a, missing_b):
    a = 8 + .2*missing_a
    b = 12 + .1*missing_b
    return a-b, a, b, 10-1200/90


def survey(weight, absent):
    # Two returned samples each, then add nonrespondents only under sensitivity.
    units = [(90, 81, 10), (10, 4, 90), (50, 35, 50), (50, 35, 50)]
    def combined(rows):
        adjusted = [(n, k) if absent == -1 else (n+m, k+m*absent/100) for n, k, m in rows]
        if weight == 'Unit':
            return sum(100*k/n for n, k in adjusted)/2
        return 100*sum(k for n, k in adjusted)/sum(n for n, k in adjusted)
    a, b = combined(units[:2]), combined(units[2:])
    return a-b, a, b


def complaints(mode, absence):
    end = [absence, 0] if mode != 'Central' else [0, 0]
    delay = []
    for t, unit in ((0, 0), (0, 0), (1, 0), (1, 1), (2, 1), (3, 1)):
        if mode == 'Central' or (mode == 'Rescue' and max(t, end[unit])+2 > t+3):
            unit = end.index(min(end))
        end[unit] = max(t, end[unit])+2
        delay.append(end[unit]-t)
    return sum(t > 3 for t in delay), max(delay), sum(max(t-3, 0) for t in delay)


def dashboard(rule, pattern):
    values = {'Spike': [9, 17, 10, 10, 10], 'Persistent': [10, 12, 12, 13, 14],
              'Quiet': [9, 10, 12, 11, 10]}[pattern]
    warnings = [i+1 for i, v in enumerate(values)
                if (rule != 'Trend' and v >= 16) or
                (rule != 'Spike' and i >= 2 and min(values[i-2:i+1]) >= 12)]
    return min(warnings, default=0), len(warnings), max(values)


def register(add):
    add('HA-02', {'extra_start_hour': [0, 2, 4], 'extra_priority_hour4': [0, 2, 6]},
        'Total wait h|Priority max h|Routine max h|Priority mean h|Routine mean h',
        coverage, (14, 0, 3, 0, 1.75),
        'Hours 0–7 get 2,1,0,0,1,1,1,0 priority visits plus one routine arrival each hour. Add the priority surge in hour 4. '
        'After arrivals serve one per hour and one extra during four consecutive hours starting at the chosen hour. '
        'Always take priority first, then oldest in class. Drain after hour 7. Count time until service starts.',
        'Both priority arrivals start at zero. Routine start hours are 1,2,2,3,7,8,9,10. Subtract 0 through 7 to get 14 hours, maximum 3 and mean 14/8.',
        'Move the relief window only after comparing both class maxima. A lower aggregate can lengthen the routine tail. '
        'Equal hours assume interchangeable staff and ignore differing service times. Who waits if the second surge is larger?')

    add('HA-05', {'basis': ['Actual', 'Common'], 'common_simple_pct': [50, 10, 90]},
        'A minus B pp|A timely %|B timely %', compare_mix, (25, 85, 60),
        'A has 90% simple visits and B has 20%. Timely rates on simple and complex visits are 90% and 40% for A, '
        '100% and 50% for B. Weight the two rates using each actual mix or the same selected simple share for both. A positive gap favors A.',
        'A has 0.9 × 90 + 0.1 × 40 = 85%. B has 0.2 × 100 + 0.8 × 50 = 60%. Subtract to obtain 25 points.',
        'Present actual workload and standardized service together. B leads within both strata. '
        'Check whether complexity coding differs before linking a scorecard to rewards. Which populations are absent from these two categories?')

    add('OR-02', {'fix': ['None', 'Reception', 'Review'], 'batch_extra_min': [45, 0, 26]},
        'P95 min|Mean min|Over 30 count|P95 reception min|P95 review min',
        turnaround, (60, 22.1, 2, 50, 4),
        'For ten laboratory jobs, sequential minutes are 5 at reception, 6 for processing, 4 in review. '
        'Job 9 instead takes 30 in review. Job 10 adds the batch delay at reception. Fix one stage by restoring its usual time. '
        'Use nearest-rank P95, position 10. Report its first job in original order on ties and count totals strictly above 30.',
        'Eight jobs take 15, job 9 takes 41 and job 10 takes 60. The mean is 221/10. At the tail, reception consumes 50 of 60 minutes.',
        'Test the bottleneck on the slowest jobs after each change. A single atypical batch can dominate this tiny P95. '
        'Would a larger window identify a different stage? No specimen or real laboratory data are modeled.')

    add('OR-03', {'reminder_h': [72, 48, 24], 'replacement_notice_h': [48, 24, 96], 'standby_count': [6, 1, 0]},
        'Empty slots|Reached count|Refilled slots|Missed contact count', reminders, (4, 2, 2, 4),
        'Six people cannot attend. One message arrives at the reminder lead time. Each can respond immediately only within '
        'a last-minute window of 96,72,48,48,24,24 hours respectively. A response at least the required notice before service '
        'permits one standby booking while supplies last. All other original slots go empty.',
        'At 72 hours two windows are open. Both meet 48 hours of notice and have replacements. Four of six slots go empty.',
        'Check replacement capacity before advancing reminders. Protect an alternative contact channel. '
        'These deterministic response windows omit language, consent, work constraints and new appointment needs.')

    add('PE-02', {'duplicate': [1, 0], 'review_min': [20, 8, 40]},
        'Queue min total|Desk wait min|Room wait min|Final exit min|Duplicate work min',
        journey, (48, 36, 12, 76, 24),
        'Visits arrive at minutes 0,4,8. A single clerk takes eight minutes per registration and immediately repeats it once '
        'if duplicate is one. All proceed to one review room for the chosen duration. Serve in order. '
        'For each stage start at the later of availability or arrival to that stage. Exclude work from waiting.',
        'Desk finishes are 16,32,48 after waits of 0,12,24. Room starts are 16,36,56 after waits of 0,4,8. '
        'Queue time is 36 + 12. Last departure is 76. Extra work totals 24.',
        'Inspect room wait alongside time to departure. Removing a form can move a line downstream. '
        'Confirm what information is genuinely duplicated before removing any required verification.')

    add('HQ-01', {'minimum_n': [50, 100, 600], 'window_days': [30, 90]},
        'Eligible sites|Excluded sites|Comparable pair exists|Spread pp', quality, (3, 2, 1, 1),
        'Synthetic rehearsal only. Event counts over eligible visits are A 70/1000, B 40/500, C suppressed/8, '
        'D 8/200 and E 6/80. D alone uses a 90-day cohort, others 30 days. Exclude suppressed, wrong-window or '
        'below-minimum groups. Compare rates in percent. Spread is highest minus lowest. With fewer than two sites, use zero as an unavailable marker and omit ranking.',
        'A, B and E have 7%, 8% and 7.5%. C is suppressed and D has a different window. Three eligible sites span one percentage point.',
        'Withhold an actual hospital ranking. Obtain a permitted dated public file and verify exclusions, risk adjustment, '
        'uncertainty and small-number rules before using any score. Which patients are systematically excluded?')

    add('HQ-02', {'return_hour': [6, 0, 12], 'backup_lag_h': [-1, 1, 4]},
        'Late reports|Longest lag h|Sum lag h', escalate, (2, 6, 13),
        'Reports open at hours 0,1,4,8. The primary reviewer acknowledges all outstanding reports on return and later ones '
        'immediately. Backup lag of −1 disables backup. Otherwise an alternate accepts at the selected delay from opening. '
        'The first acknowledgment assigns ownership, primary on ties. More than three hours counts as late.',
        'Return at 6 creates waits 6,5,2,0. The sum is 13 and two exceed three hours.',
        'A backup only helps if someone can acknowledge within the local target. Test duplicate routing and document a named owner. '
        'Acknowledgment does not measure resolution. These times are fictional, with no safety guidance implied.')

    add('HQ-03', {'missing_A_pct': [0, 25, 100], 'missing_B_pct': [0, 25, 100]},
        'A minus B pp|A scenario %|B scenario %|Observed gap pp',
        readmit, (-4, 8, 12, -10/3),
        'Each program has 100 eligible discharges. By day 30 A confirms 8 readmissions among 80 observed and B confirms '
        '12 among 90 observed. Apply the selected percentages only to missing cases. Add hypothetical counts to confirmed counts '
        'and divide by the full cohort. The separate observed gap uses only observed denominators. Use A minus B.',
        'Assuming no events among missing cases gives 8% versus 12%. The observed gap alone equals 100 × (8/80 − 12/90), about −3.33 points.',
        'Discuss reversals before ranking follow-up programs. Missingness could track barriers to returning. '
        'These endpoint counts cannot identify a causal program effect. Which records would resolve the widest uncertainty?')

    add('PE-01', {'weight': ['Unit', 'Response'], 'missing_favorable_pct': [-1, 0, 50, 100]},
        'A minus B pp|A favorable %|B favorable %', survey, (-5, 65, 70),
        'Two units per site each invite 100 people. Favorable answers over responses are 81/90 and 4/10 at A, '
        '35/50 and 35/50 at B. At −1 use returns alone. Otherwise assign the selected favorable percentage to all missing '
        'responses within each unit. Average the two unit percentages equally or pool their numerators and denominators.',
        'A averages 90% and 40%, giving 65%. B averages two 70% units. The equal-unit gap is −5 points.',
        'Display both weights and response fractions. Sparse units can reverse the ordering. Why might the missing response pattern differ by unit? '
        'These shared missing-outcome assumptions do not span all possible gaps.')

    add('PE-04', {'route': ['Department', 'Central', 'Rescue'], 'A_delay_h': [0, 3, 12]},
        'Late complaints|Longest response h|Excess hours total', complaints, (3, 5, 4),
        'Complaints arrive in order 0A,0A,1A,1B,2B,3B, with hours before letters. Each needs two uninterrupted hours. '
        'Department has one agent per unit with A unavailable initially for the delay. Central has two always available agents. '
        'Rescue uses department rules but redirects when planned completion exceeds three hours from arrival. '
        'Central or redirected requests choose the earliest available agent, first on ties. Sum only excess beyond three hours.',
        'A responds in 2,4,5 hours and B in 2,3,4. Three exceed the target. Excess is 1 + 2 + 1 = 4 hours.',
        'Route predicted delays before the deadline and monitor both queues. A diverted case may displace another and require specialist review. '
        'Which complaints still need a designated owner?')

    add('HS-05', {'review_rule': ['Spike', 'Trend', 'Either'], 'series': ['Spike', 'Persistent', 'Quiet']},
        'First review week or 0|Trigger weeks|Maximum backlog', dashboard, (2, 1, 17),
        'Weekly backlog counts are 9,17,10,10,10 for Spike, 10,12,12,13,14 for Persistent and 9,10,12,11,10 for Quiet. '
        'Flag each week reaching 16 or each ending three consecutive weeks at least 12 according to the rule. '
        'Either takes their union. Number from week one. Zero means no trigger.',
        'Week two reaches 17. None of the other four weeks reaches 16. The peak and only review both occur in week two.',
        'Give the board a rule for follow-up after repeated triggers. Reconstruct false alarms on prior records before adopting thresholds. '
        'Raw counts can obscure changing workload or unequal access.')

    add('SC-02', {'primary_day': [6, 2, 9], 'backup_units': [0, 20, 40], 'backup_day': [3, 6]},
        'Shortage days|Units short|Backup USD|End stock units', supply, (2, 20, 0, 30),
        'Start with 30 units. On days 1–8 receive 60 on the primary day and the selected backup on its day before demand '
        'of 10 each day. A primary delivery after day 8 does not arrive in this horizon. Fill available demand without backorders. '
        'Each day with any uncovered demand counts once. A positive backup order costs $50 plus $6 per unit.',
        'The first 30 cover days 1–3. Days 4 and 5 each lack 10. Primary delivery on day 6 covers the final three days and leaves 30.',
        'Compare incremental backup spend per shortage day prevented. Late deliveries may leave surplus with no earlier protection. '
        'This abstract stock exercise excludes shelf life, substitution, clinical demand and dispensing decisions.')

    add('SC-03', {'years': [3, 1, 5], 'lost_hour_usd': [40, 0, 100]},
        'Replace minus keep USD|Keep USD|Replace USD|Hours saved',
        lambda n, h: (3000-n*(800+10*h), n*(900+12*h), 3000+n*(100+2*h), 10*n),
        (-600, 4140, 3540, 30),
        'Keep one cart at $900 repairs and 12 hours out annually, or pay $3,000 now and incur $100 repairs and 2 hours out annually. '
        'Value each hour at the selected amount. Sum over whole years without discount or salvage. A negative cost gap favors replacement.',
        'Keep costs 3 × (900 + 12 × 40) = $4,140. Replace costs 3,000 + 3 × 180 = $3,540. '
        'Thirty hours saved yield a $600 advantage after repairs and purchase.',
        'Verify service contracts and capital authority separately. Valuing lost time as avoidable spending can overstate cash savings. '
        'What happens if a spare cart absorbs the downtime?')

    add('SC-04', {'delivery_weight': [30, 60, 0], 'B_delivery_score': [98, 85, 65]},
        'A minus B points|A score|B score|A wins flag', bids, (2.1, 87.5, 85.4, 1),
        'Bid A scores 95 on cost and 70 on delivery, B scores 80 on cost and the chosen delivery points. All scores are out of 100, higher better. '
        'Weight cost by 70 and delivery by the selected weight. Divide each weighted sum by the sum of weights. Flag A only for a strict win.',
        'A earns (70 × 95 + 30 × 70)/100 = 87.5. B earns (70 × 80 + 30 × 98)/100 = 85.4. A leads by 2.1 points.',
        'Confirm weight choices before opening bids. Doubling the delivery weight also changes the denominator. '
        'How would audited late deliveries alter the award? No bidder or executed contract is represented.')

    add('SC-05', {'budget_usd': [560, 480, 700], 'low_waste_cap': [40, 0, 100]},
        'Packaging g|Low waste units|Spend USD|Unmet essentials|Feasible flag', waste, (3100, 30, 560, 0, 1),
        'Need 100 single-use supplies. Standard packaging costs $5 per supply and weighs 40 g. Alternative costs $7 and weighs 10 g. '
        'Maximize fulfilled units first, then minimize total packaging given budget and alternative cap. Whole units only. '
        'Require all 100 for feasibility. In a shortfall show the best partial order separately.',
        'Buying standard costs $500. The remaining $60 converts 30 units at $2 extra each, within the cap. '
        'Seventy standard plus 30 lighter packages weigh 2,800 + 300 grams.',
        'Reject an incomplete order even when it weighs less. Confirm packaging requirements and actual disposal pathways. '
        'Do not translate grams directly to carbon savings. Which units would have to wait?')

    add('FS-01', {'layout': ['East', 'West'], 'bridge': ['Open', 'Closed'], 'daily_lab_trips': [10, 2, 30]},
        'Walking m per day|Lab route m|Records route m', walking, (660, 30, 90),
        'Count one-way trips from reception to the lab and four to records. East accessible bridge paths are 30 and 90 metres '
        'respectively with accessible corridor alternatives 100 and 110. West bridge paths are 60 and 45 with corridors 70 and 80. '
        'Use shortest open accessible paths. Stairs of 20 metres are never eligible.',
        'Open East gives 10 × 30 + 4 × 90 = 660 m. A shorter stair path fails the access requirement.',
        'Check both bridge states before choosing a layout. Measure access and congestion with permission. '
        'Would moving the desk shift a longer trip to people who use the corridor?')

    add('FS-05', {'interval_weeks': [4, 2, 1, 8], 'lost_hour_usd': [50, 0, 150]},
        'Economic cost USD|Downtime h|Visits|Service spend USD', maintenance, (1100, 16, 2, 300),
        'Over eight weeks, inspect at the beginning of week 1 and each selected interval afterward. Each visit costs $150 and '
        'adds two planned outage hours. Unplanned hours each week equal completed weeks since the last inspection. '
        'Value all lost hours at the selected rate and add visit spending.',
        'Weeks 1 and 5 bring inspections. Unplanned hours equal twice (0 + 1 + 2 + 3) = 12. Add four planned hours, then $300 + 16 × $50 = $1,100.',
        'Challenge the assumed deterioration curve before changing a service plan. Real inspection obligations take precedence. '
        'What is the result if lost time cannot be converted into avoidable cost?')

    add('EX-02', {'backup_kw': [4, 0, 7, 2], 'duration_h': [6, 2, 12], 'objective': ['Count', 'Priority']},
        'Service hours|Priority points|Power kW|Selected mask', outage, (12, 18, 3, 3),
        'A simulated outage affects three administrative jobs, printing, booking and local file access. Each must operate for the full '
        'duration or stay off. Power draws are 1,2,4 kW, priority points per hour 1,2,5 and identifiers 1,2,4. '
        'Choose a subset within capacity maximizing service-hours or priority points. Break ties by lower power then smaller ID sum. Return that sum as the mask.',
        'At 4 kW printing and booking together serve two jobs for six hours, or 12 service-hours. Their priority is 6 × (1 + 2) = 18. Mask 3 uses 3 kW.',
        'Count and priority can favor different work. Secure access to offline alternatives for people without remote options. '
        'This ignores startup and cooling loads and cannot size backup systems or guide safety-critical operations.')

    add('EX-05', {'rule': ['Equal', 'Largest gap'], 'available': [90, 40, 180], 'surge_A': [0, 40]},
        'Largest shortfall|A unmet|B unmet|Units used', sites, (25, 25, 5, 90),
        'A needs 70 plus its surge and B needs 50 units at the same time. Issue one unit at a time until stock or need runs out. '
        'Equal favors the site with fewer delivered units. Largest gap favors greater remaining need. Never exceed a site need. Break ties toward A.',
        'Equal splitting sends 45 to each. Remaining needs are 70 − 45 and 50 − 45. The larger shortfall is 25.',
        'Review both site gaps alongside the worst gap. Equal units can leave the busiest site exposed, while a gap rule can initially bypass a smaller site. '
        'Which demand signals would you trust during a disruption?')

    add('FS-03', {'cutoff_hour': [10, 9, 11], 'prep_min': [90, 60, 150]},
        'Late trays|Wasted trays|Prepared trays|Minutes past noon', meals, (5, 6, 85, 0),
        'At 09, 10 and 11 the order lists contain 72,80,85 requests. Of those, 60,74,79 respectively will still be needed at noon. '
        'Begin preparing all listed trays at cutoff. If they finish after 12:00, all retained trays are late. Any final needs absent from '
        'that list are filled late, bringing actual demand to 79. Count all prepared trays including late extras and discard canceled trays.',
        'At 10 preparation finishes at 11:30. Six of 80 are discarded. Another five are needed, yielding 85 prepared and five late.',
        'Examine cancellations and late needs together. A later cutoff can reduce waste while pushing delivery beyond noon. '
        'The exercise does not change dietary requirements or guarantee kitchen capacity.')

    add('FS-04', {'capital_usd': [5000, 1000, 8000], 'lobby_hours_year': [4000, 1000, 8000]},
        'Annual kWh saved|Capital used USD|Selected mask|Unspent USD', lights,
        (12000, 5000, 3, 0),
        'Retrofits have IDs 1 lobby, 2 records and 4 garage. Respective costs are $3,000, $2,000 and $4,000. '
        'The lobby saves 2 kW times chosen annual hours. Records saves 4,000 and garage 10,000 kWh annually. Maximize annual kWh '
        'under the capital limit using whole projects. On ties take lower cost then smaller sum of IDs. Report that sum as the mask.',
        'The lobby saves 8,000 kWh. Adding records gives 12,000 kWh for $5,000, exceeding the garage alone. IDs 1 and 2 produce mask 3.',
        'Measure operating hours and confirm acceptable lighting before procurement. The largest energy reduction may have a different payback. '
        'Would shorter lobby hours make the garage preferable?')

    add('CP-05', {'rule': ['Equal', 'Minimax'], 'budget_usd': [300, 60, 750], 'east_need': [50, 20, 80]},
        'Largest unmet count|East gap|West gap|South gap|Spend USD', community, (30, 30, 15, 0, 300),
        'East, West and South need the selected quantity, 35 and 20 kits respectively. Each kit costs $5 delivered. Allocate in single units '
        'to the least supplied area for Equal, or to the largest remaining gap for Minimax. Skip fully served areas. '
        'Break ties East then West then South. Stop at budget exhaustion or full coverage.',
        'At $300 the budget buys 60 kits. Equal delivers 20 per area, leaving gaps of 30,15,0. East has the largest gap.',
        'Inspect every neighborhood. Protecting the largest gap can leave another neighborhood without early deliveries. '
        'Test delivery cost and minimum guarantees before committing a budget. No geocoded residents are represented.')

    add('OR-04', {'station': ['North', 'Central'], 'second_call_min': [0, 10, 40], 'unit_count': [1, 2]},
        'Worst response min|North response min|South response min|Mean min', calls, (34, 4, 34, 19),
        'Calls arrive from North at minute 0 then South at the chosen minute. Vehicles start idle at one station. '
        'One-way travel times to North and South are 4 and 16 from North or 9 and 9 from Central. Each job takes outward travel, '
        '10 minutes on site and equal return travel. Take the first available vehicle in request order. Measure time from call until arrival.',
        'The North vehicle arrives in four minutes and returns at minute 18. A simultaneous South call takes 18 + 16 = 34 minutes. Mean response is 19.',
        'Examine which area experiences the longer delay before changing location. A second unit may matter more than mileage. '
        'Two fictional calls cannot establish dispatch performance, coverage standards or emergency readiness.')

    add('OR-05', {'requests': [4, 1, 7], 'transfer_h': [1, 4, 10], 'destination_free_h': [0, 5]},
        'Hours saved|Single site wait h|Shared wait h|Transfers|Longest shared wait h',
        transfers, (6, 12, 6, 2, 3),
        'All requests arrive together at A. Sites A and B each have one slot, occupied for two hours per case once assigned. '
        'A starts empty, B is initially blocked until the selected hour. Compare A alone with greedy assignment to the earliest feasible '
        'service start. At B start no earlier than transfer completion or slot availability. Ties stay at A. Count transport within elapsed waiting, '
        'assume simultaneous trips are possible and sum time to service across requests.',
        'A alone starts at hours 0,2,4,6. With sharing, successive starts are 0A,1B,2A,3B. Total waiting falls from 12 to 6 and two transfer.',
        'Check transfer burden before counting apparent savings. Long transit can erase a queue advantage. '
        'Real decisions would need clinical eligibility, consent, transport and receiving-site verification.')


def supply(day, amount, backup):
    stock, missed, shortage = 30, 0, 0
    for t in range(1, 9):
        stock += 60*(t == day) + amount*(t == backup)
        missed += int(stock < 10)
        shortage += max(0, 10-stock)
        stock = max(0, stock-10)
    return missed, shortage, 50*bool(amount)+6*amount, stock


def bids(weight, score):
    a, b = (70*95+weight*70)/(70+weight), (70*80+weight*score)/(70+weight)
    return a-b, a, b, int(a > b)


def waste(budget, cap):
    number = min(100, budget//5)
    light = min(number, cap, (budget-5*number)//2)
    return 40*number-30*light, light, 5*number+2*light, 100-number, int(number == 100)


def walking(layout, status, volume):
    routes = ((30, 90), (100, 110)) if layout == 'East' else ((60, 45), (70, 80))
    lab, records = routes[int(status == 'Closed')]
    return lab*volume+records*4, lab, records


def maintenance(interval, cost):
    visits = len(range(0, 8, interval))
    downtime = 2*visits + sum(i % interval for i in range(8))
    return 150*visits+cost*downtime, downtime, visits, 150*visits


def choices(costs, values, cap):
    for include in product([0, 1], repeat=3):
        expense = sum(c*i for c, i in zip(costs, include))
        if expense <= cap:
            gain = sum(x*i for x, i in zip(values, include))
            yield gain, expense, sum(i*2**j for j, i in enumerate(include)), sum(include)


def outage(kw, hours, objective):
    gain, used, mask, count = max(choices((1, 2, 4), (1, 2, 5), kw),
                                  key=lambda row: (row[3 if objective == 'Count' else 0], -row[1], -row[2]))
    return count*hours, gain*hours, used, mask


def allocation(need, total, equal):
    remaining = list(need)
    for _ in range(min(sum(need), total)):
        target = max((i for i, n in enumerate(remaining) if n),
                     key=lambda i: remaining[i]-need[i] if equal else remaining[i])
        remaining[target] -= 1
    return remaining


def sites(rule, count, surge):
    need = [70+surge, 50]
    gaps = allocation(need, count, rule == 'Equal')
    return max(gaps), *gaps, sum(need)-sum(gaps)


def meals(hour, prep):
    ordered, retained = [(72, 60), (80, 74), (85, 79)][hour-9]
    delay = max(0, (hour-12)*60+prep)
    return 79 if delay else 79-retained, ordered-retained, ordered+79-retained, delay


def lights(budget, hours):
    gained, price, mask, _ = max(choices((3000, 2000, 4000), (2*hours, 4000, 10000), budget),
                                  key=lambda row: (row[0], -row[1], -row[2]))
    return gained, price, mask, budget-price


def community(rule, budget, east):
    demand = [east, 35, 20]
    gaps = allocation(demand, budget//5, rule == 'Equal')
    return max(gaps), *gaps, 5*(sum(demand)-sum(gaps))


def calls(station, lag, vehicles):
    a, b = (4, 16) if station == 'North' else (9, 9)
    south = b+max(0, 2*a+10-lag)*(vehicles == 1)
    return max(a, south), a, south, (a+south)/2


def transfers(n, travel, initial):
    a, b, total, moved = 0, max(travel, initial), 0, 0
    for _ in range(n):
        start = min(a, b)
        total += start
        if a <= b:
            a += 2
        else:
            moved += 1
            b += 2
    baseline = n*(n-1)
    return baseline-total, baseline, total, moved, start
