"""Fixed, nonclinical administrative demonstrations. See equity.md for source boundaries."""
import math


def allocate(hours,weight):
    z=weight/100
    return hours*(.5-.3*z),hours*.3,hours*(.2+.3*z),hours*.3*z


def booking(mode,fix):
    issues={'Keyboard':{2,4},'Reader':{1,3},'Zoom':{2,3}}[mode]
    repairs={'None':set(),'Early':{1,2},'Late':{3,4},'All':{1,2,3,4}}[fix]
    failures=issues-repairs
    return len(failures),min(failures,default=0),int(not failures)


def language(path,repair):
    gaps={'English':set(),'Spanish':{2,4},'Arabic':{1,2,3,5}}[path]
    open_steps=gaps-{'None':set(),'Scheduling':{2,3},'All':{1,2,3,4,5}}[repair]
    return len(open_steps),min(open_steps,default=6)-1,int(not open_steps)


def rebook(label,date,confirm):
    defects=[label=='Generic',date=='Pointer',confirm=='Trap']
    return next((i for i,bad in enumerate(defects) if bad),3),sum(defects),int(not any(defects))


def charter(owner,delay,target):
    # No acceptance until named liaison. Escalation is a review flag.
    named=owner!='Vacant'
    assigned=named and delay<=target
    return int(not assigned),int(named),int(named and delay+2<=target)


def phone(kbps,build,deadline):
    sizes={'Standard':(75,375,1000),'Compact':(25,100,225)}[build]
    times=[x*8/kbps+2 for x in sizes]
    return sum(t>deadline for t in times),max(times),sum(times)


def mobile(site,delay):
    a,b,c={'Central':(50,35,10),'West':(15,60,35),'North':(40,20,25)}[site]
    b+=delay
    return max(a,b),int(a<=40)+int(b<=40),(a+b+2*c)/4


def census(surge,plan,closed):
    beds=min(16-closed,{'Base':12,'Relief':15}[plan])
    accepted=min(beds-8,surge)
    return surge-accepted,16-beds,accepted,beds-8-accepted


def transition(receiver,home):
    named=int(receiver=='Confirmed')+int(home=='Confirmed')
    lost=int(receiver=='Declined')+int(home=='Declined')
    return 2-named,2-named-lost,lost


def roster(plan,absent,pm):
    early,late={'Day':(3,1),'Split':(2,2)}[plan]
    early-=int(absent in ('Early','Both'))
    late-=int(absent in ('Late','Both'))
    a,b=max(0,5-2*early),max(0,pm-2*late)
    return a+b,a,b


def family(start,delay,minutes):
    # Minutes after 08:00. The first and third rely on transit.
    windows=[(20+delay,120),(60,210),(100+delay,240),(0,90)]
    ok=[int(a<=start and start+minutes<=b) for a,b in windows]
    return sum(ok),ok[0]+ok[2],sum(int(a<=start) for a,b in windows)-sum(ok)


def checklist(evidence,privacy,monitor):
    present={'Demo':0,'Bench':1,'Comparative':2}[evidence]
    gaps=2-present+int(privacy=='Open')+int(monitor=='Open')
    return gaps,int(present<2),int(gaps==0)


def roles(scope,funder,owner):
    expected={'US Part B':('Medicare','Practice'),'FI county':('State','County')}[scope]
    a,b=int(funder!=expected[0]),int(owner!=expected[1])
    return a+b,a,b


def pay(cost,share,cap):
    over=max(0,cost-100)
    payer=min(cap,over*share/100)
    return over-payer,payer,100+payer-cost


def exchange(year,frame,event):
    mismatch=(year!=2024,frame!='Office',event!='Send external')
    return sum(mismatch),int(year==2024),int(not any(mismatch))


def distance(km,trips):
    week=km*trips*2
    nsw=int(km>=100 or (trips>=2 and week>=200))
    wa=int(km>100)
    return nsw-wa,nsw,wa,week


def policy(text,review,channel):
    # Review tasks are teaching assumptions. A zero count grants no permission.
    promotion=text=='Promotion'
    us=int(promotion or review not in ('Both','US'))
    uk=int(promotion or review not in ('Both','UK'))
    return us+uk+int(channel=='Unchecked'),us,uk


def price(n,denied,fee):
    paid=n*(100-denied)//100
    cost=2400+12*n
    return paid*fee-cost,paid,math.ceil(cost*100/paid)/100 if paid else 0,int(paid==0)


def retention(role,months,exit_type,unseen):
    flags=[role!='RN',months!=12,exit_type!='Position']
    return sum(flags),int(not any(flags)),100-8-unseen,100-8


def lessons(role,repair):
    assessed={'Desk':{'book','amend','export'},'Analyst':{'export','filter','audit'}}[role]
    lesson={'book','filter','export'}
    drill={'book','filter'}
    extra={'None':set(),'Export':{'export'},'Corrections':{'amend','audit'},'Both':{'export','amend','audit'}}[repair]
    return len(assessed-((lesson|extra)&(drill|extra))),len(assessed-(lesson|extra)),len(assessed-(drill|extra))


def board(error,view):
    # Visits A,B,C,D with a corrected source truth of three attended visits.
    rows=[('A',1),('B',1),('C',1),('D',0)]
    if error=='Duplicate':
        rows.append(('B',1))
    if error=='Wrong status':
        rows[3]=('D',1)
    if error=='Missing row':
        rows.pop(2)
    count=sum(x for _,x in rows) if view=='Rows' else len({key for key,x in rows if x})
    return count-3,count,len(rows)


def support(course,desk):
    cases={'login':5,'booking':4,'export':3,'permissions':2}
    covered={'login','booking'}|{'Intro':set(),'Reports':{'export'},'Rights':{'permissions'}}[course]
    extra=sum(n for k,n in cases.items() if k not in covered)
    return max(extra-desk,0),extra,14-extra


def rubric(weight,cutoff):
    # Each row records support, tradeoff and rhetoric.
    marks=[2*a+2*b+weight*c for a,b,c in ((1,1,0),(1,0,1),(0,0,1))]
    return marks[0]-marks[2],sum(x>=cutoff for x in marks),int(marks[2]>=cutoff),int(marks[0]<cutoff)


def register(add):
    add('PH-04',{'hours':[40,0,80],'need_weight_pct':[50,0,100]},
        'West hours|Center hours|East hours|East gain hours',allocate,(14,12,14,6),
        'On a west to east corridor, population shares are 50%, 30%, 20% and need shares are 20%, 30%, 50%. Blend shares using the selected weight for need and its complement for population. Multiply each share by the hours budget. Measure East gain against population alone. Keep fractional hours.',
        'At half weight West receives (50 + 20)/2 = 35% of 40 or 14 hours. Center receives 12. East gets 14 instead of 8, gaining 6.',
        'Show West who would lose hours and why. Check whether low recorded need reflects access barriers before changing the outreach route.')
    add('PH-05',{'mode':['Keyboard','Reader','Zoom'],'repair':['Early','Late','None','All']},
        'Barriers|First block step or 0|Finished flag',booking,(1,4,0),
        'Audit 1 identify field, 2 open calendar, 3 read selection, 4 submit. Keyboard fails steps 2 and 4, screen reader fails 1 and 3, large text fails 2 and 3. Early repairs steps 1 and 2. Late repairs 3 and 4. Count all remaining failures even if the first stops the visit. Zero first block means completion.',
        'Keyboard has two failures. Repairing the calendar leaves submit at step 4 blocked. One barrier remains and the sequence cannot finish.',
        'Prototype a focusable submit button and test every path from the start. These fictional barriers do not establish compliance or substitute for testing with disabled users.')
    add('PE-03',{'path':['Spanish','Arabic','English'],'repair':['Scheduling','None','All']},
        'Untranslated steps|Unaided prefix steps|All covered flag',language,(1,3,0),
        'Five steps are find, select, review, consent and confirm. Fictional Spanish content is missing steps 2 and 4. Arabic lacks 1, 2, 3 and 5. English has all steps. Scheduling repair supplies 2 and 3. Count gaps and consecutive steps possible before first switch or help.',
        'Supplying step 2 removes one Spanish gap. Consent at step 4 still interrupts progress, leaving three unaided steps.',
        'Review consent with qualified language experts before extending labels to more screens. Coverage alone cannot demonstrate comprehension or valid consent.')
    add('PE-05',{'action':['Descriptive','Generic'],'calendar':['Pointer','Keyboard'],'return_focus':['Clear','Trap']},
        'Completed steps|Defects|Can reschedule flag',rebook,(1,1,0),
        'Try 1 choose Change visit, 2 choose a new date, 3 return to confirm. Generic action text fails step 1, a pointer-only calendar fails 2 and a focus trap fails 3. Stop completed-step count before the first failure. Count defects independently across all screens.',
        'The descriptive action passes. The pointer-only date control stops progress at step 2. Return focus is clear in isolation, leaving one defect.',
        'Prototype a named Change visit control, reachable date choices and predictable focus on confirm. Manually test keyboard operation and cancellation before any usability claim.')
    add('CP-03',{'liaison':['Named','Vacant'],'reply_days':[3,1,6],'target_days':[3,5]},
        'Escalate flag|Owner recorded flag|Family updated by target flag',charter,(0,1,0),
        'Proposal for a mock school request on day zero. The school logs and owns it until a named agency liaison accepts on reply day. A vacancy means no acceptance. Escalate at target if still unanswered after that day. School follow-up occurs two days after acceptance. Deadlines include equality.',
        'A named liaison accepts on day 3, meeting the day 3 target. The school would report back on day 5, missing the separate family update goal.',
        'Track acceptance and family follow-up separately. A stalled request stays with the school in this exercise. Seek review of authority, consent, data minimization and escalation before using real records.')
    add('HE-05',{'kbps':[100,25,800],'build':['Standard','Compact'],'task_limit_s':[35,10,90]},
        'Tasks over limit|Longest seconds|Total seconds',phone,(1,82,122),
        'Phone exercise with independent tasks. Find a clinic, open a schedule and download instructions, respectively 75, 375, 1000 decimal kB or 25, 100, 225 in Compact. For each, multiply kB by eight, divide by kilobits per second and add two seconds. Equal time passes.',
        'At 100 kbps transfers take 6, 30 and 80 seconds. Add two seconds per task for 8, 32 and 82. Only the last exceeds 35. Total time is 122.',
        'Practice with compact pages first. Offer a printed schedule or staffed callback for stalled downloads. Test actual page requests, retries, text scaling and data costs with permission.')
    add('SP-01',{'session':['Central','West','North'],'north_delay_min':[10,0,30]},
        'Worst priority minutes|Priority zones within 40 min|Mean minutes',mobile,(50,0,28.75),
        'West and North have no alternate session. Center has an alternative and twice the households. In that zone order, one-way minutes to Central are 50, 35, 10. To West use 15, 60, 35 and to North use 40, 20, 25. Add delay only to the North origin. Report the worse of the first two trips, count those at most 40 and compute a household-weighted mean across all three.',
        'Priority trips are 50 and 45, both beyond 40. The worse is 50. Including Center gives (50 + 45 + 2 times 10)/4 = 28.75.',
        'Choose a test location by the worst priority journey, then inspect the mean. Ask how accessible transport and return trips change that decision before scheduling outreach.')
    add('SP-02',{'new_requests':[7,3,11],'plan':['Base','Relief'],'closed_beds':[0,3,6]},
        'Unmet requests|Unavailable beds|Accepted requests|Spare beds',census,(3,4,4,0),
        'In one fictional pediatric census interval, 16 physical beds include eight occupied throughout. Subtract closures. Cap open beds at 12 staffed for Base or 15 for Relief. Allocate remaining slots to new requests in order. Unavailable beds equal 16 minus usable staffed beds, including physical closures once.',
        'Base leaves four unavailable and four open beyond the eight occupied. Of seven requests four fit and three remain unmet, with no spare beds.',
        'Check closures before arranging relief coverage. A snapshot cannot estimate lengths of stay, safe staffing, transfers or outcomes.')
    add('SP-03',{'facility':['Pending','Confirmed','Declined'],'home_team':['Confirmed','Pending','Declined']},
        'Tasks without acceptance|Pending tasks|Declined tasks',transition,(1,1,0),
        'A fictional transition lists two downstream tasks. Facility staff acknowledge a transport plan and the home team acknowledges a follow-up call. Only Confirmed establishes ownership. Separate pending items from explicit refusals. A sending coordinator tracks exceptions.',
        'The transport plan is pending while the call has an owner. One task needs attention, one is pending and none were declined.',
        'Require named acknowledgment before marking handoff complete. Escalate refusals separately. Never assume the family has taken responsibility for an open item.')
    add('SP-04',{'roster':['Day','Split'],'absence':['Early','Late','Both','None'],'late_tasks':[3,1,5]},
        'Uncovered tasks|Early missed|Late missed',roster,(2,1,1),
        'Day assigns three early workers and one late. Split assigns two to each. Remove one worker in each absent period. A worker covers two administrative support tasks per shift. Five early and the stated late tasks cannot move across shifts. Sum uncovered tasks.',
        'One early absence leaves two early workers and one late. Capacity is four and two, leaving one of five and one of three uncovered.',
        'Compare gaps by shift before moving a worker. Vary absence patterns and validate task duration. The fixture excludes clinical work and skill restrictions.')
    add('SP-05',{'start_min':[60,30,100,170],'bus_delay_min':[20,0,45],'duration_min':[45,30,90]},
        'Families able to attend|Transit families able|End conflicts among arrivals',family,(2,1,1),
        'Minutes after 08:00. Four earliest arrival and latest finish pairs are (20,120), (60,210), (100,240), (0,90). Add bus delay only to earliest arrivals for families 1 and 3. Count attendance if both bounds hold inclusively. Among those able to arrive at start, count late finishes.',
        'Earliest arrivals are 40, 60, 120 and 0. At minute 60 families 1, 2 and 4 can arrive. A finish at 105 rules out family 4. Two remain, one on transit.',
        'Offer complementary windows and track unique families across them. Do not infer attendance from availability. Check return travel and caregiving before scheduling.')
    add('EX-04',{'evidence':['Bench','Demo','Comparative'],'privacy':['Closed','Open'],'monitoring':['Open','Closed']},
        'Open checks|Comparative evidence missing flag|May request review flag',checklist,(2,1,0),
        'Four fictional prerequisites are repeatable technical results, an independent comparative study, privacy assessment and monitoring plan. Demo supplies neither evidence item. Bench supplies only the first. Comparative supplies both. A closed administrative check supplies its item. All four are required to request review.',
        'Bench supplies one evidence item and privacy adds another. Independent comparison and monitoring remain open. Two gaps prevent a request.',
        'Request the comparator, harms evidence and stop rules. Even a complete checklist grants no clinical, regulatory or institutional approval.')
    add('GH-01',{'scope':['FI county','US Part B'],'financing':['State','Medicare'],'organizer':['Practice','County']},
        'Routing mismatches|Financing mismatch|Organizer mismatch',roles,(1,0,1),
        'Audit a primary-care briefing using two simplified routes. For Finnish public care outside Helsinki expect mainly State financing and County organization. For a US Original Medicare Part B physician visit expect Medicare as principal payer after deductible and an independent Practice as scheduling organizer in this example. Count fields differing from the expected pair.',
        'State financing matches the Finnish county route. Assigning overall organization to a practice instead of the county creates one mismatch.',
        'Keep the funding and organization columns separate. Compare the county council role with CMS program oversight only within their respective remits. Verify local accountability and exceptions in equity.md before briefing.')
    add('GH-02',{'visit_cost':[140,80,220],'overrun_share_pct':[50,0,100],'payer_cap':[30,0,150]},
        'Provider loss units|Payer extra units|Provider margin units',pay,(20,20,-20),
        'A payer sends 100 units for one identical visit. Under fixed payment the overrun share is zero. With reconciliation pay the smaller of the cap and the selected share of cost above 100. Never recoup a favorable balance. Provider loss is the unreimbursed overrun, floored at zero. Margin equals payment minus cost.',
        'Cost exceeds the base by 40. Half is 20, within the cap of 30. The practice receives 120 and loses 20.',
        'Stress the cap before sharing losses. The contract examples isolate payment risk and do not describe observed national tariffs. Ask which costs would actually be audited.')
    add('GH-03',{'year':[2024,2021],'frame':['Broader','Office'],'event':['Primary setting','Send external','Receive']},
        'Unaligned fields|Year matches flag|Passes initial screen flag',exchange,(2,1,0),
        'Compare a candidate exchange measure with a 2024 office-based physician share sending outside the organization. Award a mismatch for year other than 2024, a frame other than Office, and an event other than Send external. Primary setting is a different boundary. Require all three matches for an initial screen. Only metadata are scored.',
        'Year matches. A broader physician frame and an exchange outside a primary setting leave two unaligned fields. No comparison clears this screen.',
        'The US and Canadian 2024 releases share a year but the observed definitions are insufficient for ranking. The aligned options are hypothetical. Inspect eligible respondents, wording and weights in equity.md before comparison.')
    add('GH-04',{'one_way_km':[100,40,70,101],'weekly_returns':[1,2,3]},
        'NSW minus WA flags|NSW distance flag|WA distance flag|Weekly km',distance,(1,1,0,200),
        'For equal return legs from the same origin, apply selected rural travel screens only. NSW passes at least 100 km one way or multiple trips totaling at least 200 km within one week. Under the general WA example require over 100 km one way to the nearest appropriate specialist. Count each return journey twice for weekly distance.',
        'One 100 km outbound trip makes 200 km with the return. NSW meets the one-way threshold. WA excludes exact equality. Difference equals one.',
        'Explain why a second short trip can change the weekly result. Review residence, distance methods, exception categories and referral conditions in equity.md. Never use this illustration to determine eligibility.')
    add('HP-01',{'message':['Reminder','Promotion'],'reviewed':['US','UK','Both','Neither'],'channel':['Unchecked','Checked']},
        'Unresolved review tasks|US task open|UK task open',policy,(2,0,1),
        'A joint briefing requires checks of US treatment-reminder scope and UK service-message classification plus one shared channel review. Count a jurisdiction as addressed only if its ordinary-reminder guidance has been reviewed and the example is reminder-only. Adding a promotion reopens both scope tasks. An unchecked channel adds one.',
        'US guidance is reviewed for an ordinary reminder. The UK and channel tasks remain, so two tasks are open.',
        'Separate message purpose from recipient privacy. Study the two distinct official questions in equity.md. Request qualified review of all applicable rules even when this educational task count reaches zero.')
    add('HP-04',{'monthly_visits':[100,0,200],'denied_pct':[20,0,100],'fee_usd':[45,30,60]},
        'Monthly margin USD|Paid visits|Minimum fee USD or 0|Unreachable flag',price,(0,80,45,0),
        'Assume 2400 USD fixed cost monthly plus 12 USD per delivered remote visit. Payment equals the selected fee times visits remaining after denials, rounded down to whole paid visits. Round required payment per paid visit up to cents. Use zero and flag unreachable if none are paid. Exclude patient copayments and collection delay.',
        'Eighty of 100 visits pay. Cost is 2400 + 1200 = 3600. Dividing by 80 gives 45 USD and the chosen fee exactly covers cost.',
        'Confirm coverage and denial rules separately before budgeting. A flat payment at assumed break-even leaves no reserve for extra support or late collection.')
    add('GH-05',{'role':['RN','Mixed'],'months':[12,6,18],'exit_event':['Registration','Position'],'missing_status':[5,0,20]},
        'Misaligned definitions|Initial match flag|Lower retention pct|Upper retention pct',retention,(1,0,87,92),
        'Compare candidate metadata against RN, 12 months and Position exit. Count mismatches. Separately bound retention in a hypothetical standardized cohort of 100 with eight confirmed exits and the stated number unknown. All remaining are retained. Test all unknowns leaving versus staying.',
        'Registration differs from a position exit even when occupation and time align. With eight known exits, 92 may remain. Five unknown statuses lower confirmed retention to 87.',
        'Withhold a cross-country comparison. The US and Canadian sources in equity.md measure different exits and cohorts. The bounds describe a classroom cohort only.')
    add('HE-01',{'role':['Desk','Analyst'],'repair':['Export','Corrections','None','Both']},
        'Incomplete tasks|Missing lessons|Missing drills',lessons,(1,1,1),
        'Desk assessments cover booking, amendment and export. Analyst tests cover export, filtering and audit. Initial lessons teach booking, filtering and export. Initial drills cover only booking and filtering. Export adds lesson and drill for export. Corrections adds both for amendment and audit. Count tasks lacking either requirement once.',
        'For Desk, booking is practiced and export now has a drill. Amendment still lacks both a lesson and drill. One task remains incomplete.',
        'Ask a trainee to fix a mock booking and show its audit trail. Assess both the amendment and the ability to explain the change. Training coverage cannot establish competence.')
    add('HE-02',{'source':['Duplicate','Wrong status','Missing row','Correct'],'dashboard':['Rows','Distinct']},
        'Count error visits|Reported visits|Input rows',board,(1,4,5),
        'Draw four cards A, B, C attended and D canceled. Duplicate adds another attended B. Wrong status marks D attended. Missing row deletes C. Count attended cards by rows or distinct IDs. Compare the dashboard count to the original attendance total and include cancellations in input rows.',
        'A, B, C and repeated B give four attended rows among five. The source had three unique attendees, so error is plus one.',
        'Group the cards by ID and read the statuses aloud. Deduplication handles a repeated B but misses wrong attendance flags. Reconcile against the source log first.')
    add('HE-03',{'course':['Intro','Reports','Rights'],'desk_slots':[2,0,5]},
        'Uncovered tickets|Routed to help desk|Covered in course',support,(3,5,9),
        'A mock day contains five login, four booking, three export and two permission tickets. Intro practices login and booking. Reports also covers export. Rights instead adds permission escalation. Count tickets in covered topics as handled by the course for planning. Route the rest to a desk with one ticket per slot. No carry-in.',
        'Intro covers nine requests. Five go to the desk and two fit, leaving three unhandled.',
        'Practice an export and a permission escalation in a sandbox. Check actual completion and authorized support boundaries before forecasting lower demand.')
    add('HE-04',{'style_weight':[2,0,4],'pass_score':[4,2,5]},
        'Supported minus slogan points|Passes|Slogan passes flag|Supported response fails flag',rubric,(2,2,0,0),
        'Score three replies about adding an evening desk. A cites observed demand and lost daytime hours. B cites demand and a polished pitch. C offers a pitch only. Give two points each for evidence and trade-off plus the selected style weight for a pitch. Pass at or above threshold. Keep ties.',
        'A earns four. B earns two plus two, and C earns two. Two pass at four. The advantage of A over C is two.',
        'Require evidence and an explicit trade-off before rewarding style. Ask independent raters to score new replies. Three scripted answers cannot establish reliability or fairness.')
