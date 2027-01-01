"""Independent arithmetic controls for fictional administrative decisions."""
from math import ceil
from itertools import product
def register(add):
    def turnover(weeks,cover,budget):
        cost=3200+weeks*cover+40*45
        return cost,ceil(budget/cost),2*cost-budget
    add("HW-03",{"vacancy_weeks":[6,0,12],"weekly_premium_usd":[500,0,900],"program_usd":[16000,24000]},
        "Cost per departure USD|Break-even exits|Net for two USD",turnover,(8000,2,0),
        "Add $3,200 recruitment, weeks times incremental coverage premium, and 40 paid training hours at $45. Divide program cost by cost per exit and round up. Test whether preventing two exits covers the program.",
        "6 × 500 plus 3,200 and 1,800 gives $8,000. Two exits exactly match $16,000.",
        "Ask for overtime invoices before funding retention on savings alone. Salaried coverage may have no incremental cash value. Compare relief on night and day shifts.")
    def handoff(form,ack):
        required=[{'time','owner','task'},{'owner','task','language'},{'time','task'}]
        received=[{'time','task'},{'task','owner'},{'task'}]
        if form=='required': received=[s.copy() for s in required]
        if not ack:received[0].discard('owner')
        gaps=[len(a-b) for a,b in zip(required,received)]
        return sum(gaps),sum(x>0 for x in gaps),sum(map(len,required))-sum(gaps)
    add("HQ-04",{"form":["free","required"],"owner_confirmation":[0,1]},
        "Lost fields|Transfers incomplete|Verified fields",handoff,(3,3,5),
        "Unit A sends three lists to B. Required fields are [time,owner,task], [owner,task,language], [time,task]. Free text keeps [time,task], [owner,task], [task]. A required form keeps all. Without confirmation remove the first transfer's owner if present. Count missing fields and affected transfers.",
        "Free text drops owner, language and time respectively. Eight fields minus three leaves five.",
        "Use the required form with named read-back. Check that language assistance transfers intact. Completion alone cannot show that the content is true.")
    add("HS-02",{"evening_visits":[100,0,160],"displaced_day_pct":[20,0,60]},
        "Incremental USD|Visits to cover cost|Open (1=yes)",
        lambda n,p:(n*(50-.4*p)-4200,ceil(4200/(50-.4*p)),int(n*(50-.4*p)>4200)),(0,100,0),
        "Each visit contributes $50. Subtract $40 times the fraction displaced, then deduct $4,200 monthly. Round required visits up. Open only for a surplus.",
        "At 20% diversion a visit adds 50 − 8 = $42. One hundred exactly covers $4,200.",
        "Protect daytime access until evening demand clears break-even. Audit diversion with de-duplicated bookings and check who cannot travel at night.")
    def vendor(p,s,w):
        a=95*w+60*(1-w);b=65*w+90*(1-w)
        return max(a if p else -1,b if s else -1),int(bool(p) and (not s or a>=b)),int(not(p or s))
    add("DH-02",{"A_privacy_proof":[0,1],"B_support_proof":[1,0],"price_weight":[.75,.25,.5]},
        "Best eligible points (−1 none)|A chosen|Hold both",vendor,(71.25,0,0),
        "A has support and scores 95 price, 60 ease. B has privacy and scores 65 price, 90 ease. Both proofs mandatory. Price weight and its complement weight ease. Prefer A in a tie. Score −1 if neither passes.",
        "A lacks proof. B scores .75 × 65 + .25 × 90 = 71.25.",
        "Hold both when evidence is incomplete for both. A low price cannot replace privacy proof. Verify usability with assistive tools before relying on the ease score.")
    def claims(day,rate):
        a=10*400*rate if day>=20 else 0
        b=4*900*.75 if day>=55 else 0
        return a+b,7600-a-b,int(a>b)
    add("HF-03",{"review_day":[30,15,60],"coding_recovery":[.5,0,1]},
        "Recovered USD|Unrecovered USD|Coding ahead",claims,(2000,5600,1),
        "At day zero deny ten $400 coding claims and four $900 eligibility claims. Coding recovers the given fraction in dollars at day 20. Eligibility recovers 75% at day 55. Keep both in the original denominator. Rank by dollars recovered strictly to date.",
        "At day 30 only coding has paid, returning $2,000 of the $7,600.",
        "Investigate mature appeals before redirecting the team. Earlier payment can conceal a larger eventual recovery. Record missing reasons and language access separately.")
    def reminders(plan,n,b):
        cost=n*(.5 if plan=='text' else 2);extra=n*(.02 if plan=='text' else .05)
        return cost/extra,cost,extra,int(cost<=b)
    add("HF-04",{"channel":["text","call"],"annual_eligible":[1000,3000],"budget":[1000,4000]},
        "USD per extra visit|Annual USD|Extra visits|Affordable",reminders,(25,500,20,1),
        "Against no reminders, assume texting costs $0.50 per eligible visit and adds 2 kept visits per 100. Calling costs $2 and adds 5 per 100. Compare each with no outreach. Divide annual incremental spend by additional kept visits. Check the full budget.",
        "A thousand texts cost $500 for 20 extra visits. That is $25 each.",
        "Price the marginal gain of calling separately. Keep an accessible non-text option and measure actual reach. Budget impact alone cannot establish clinical benefit.")
    add("VC-02",{"savings_usd":[90000,0,160000],"gate_usd":[50000,100000],"fraction":[.5,.25]},
        "Network net USD|Payment USD|Required savings USD",
        lambda s,g,r:(r*s*(s>=g)-40000,r*s*(s>=g),max(g,40000/r)),(5000,45000,80000),
        "Pay the stated fraction of all savings once savings meet the gate, otherwise pay zero. Subtract $40,000 coordination cost. Break-even must meet both the gate and cost coverage.",
        "$90,000 qualifies. Half less the fixed cost leaves $5,000. The greater of $50,000 and $80,000 is required.",
        "Negotiate the gate before staffing the network. Check attribution churn and ensure access remains stable for people needing more service.")
    add("VC-03",{"missing_owner":[1,0],"missing_attachment":[1,0],"parallel":[0,1]},
        "Elapsed days|Repeated checks|Repair days",lambda o,a,p:(2+(max(2*o,4*a) if p else 2*o+4*a),o+a,max(2*o,4*a) if p else 2*o+4*a),(8,2,6),
        "Allow two days for processing. Missing owner requires a two-day recheck. Missing attachment needs four days. Concurrent repairs take the larger time, serial repairs add. Count each repair once.",
        "Serial time is two plus two plus four days. The attachment has the larger delay.",
        "Require a routing owner and a received-document flag at intake. Check for unequal burdens on people using offline forms.")
    def risk(x,t,r):
        cost=min(t,x)+r*max(0,x-t)
        return cost,x-cost,r if x>=t else 1
    add("VC-04",{"cost_usd":[120000,60000,90000],"threshold_usd":[90000,100000],"provider_excess_share":[.2,0,1]},
        "Provider USD|Insurer USD|Provider per next USD",risk,(96000,24000,.2),
        "Provider carries costs through the threshold and its fraction of excess. Give the residual to insurer. Show the provider share of one additional dollar at the observed total.",
        "Provider retains 90,000 plus .2 × 30,000. The two pieces sum to $120,000.",
        "Compare tail exposure and premiums together before negotiation. Do not use patient selection as a cost control. Check the exact split at the boundary.")
    def prevention(v,r,d):
        factor=sum((1+r)**-i for i in range(1+d,6))
        return v*100*factor-20000,ceil(20000/(100*factor))
    add("VC-05",{"avoided_per_active_year":[40,0,80],"rate":[0,.05],"inactive_years":[0,2]},
        "Five year net USD|Required yearly visits",prevention,(0,40),
        "Invest $20,000 now. In each active year through year five save $100 per visit avoided at year end. Discount by (1+rate) to the power of the calendar year. Solve for constant visits each active year, rounding up.",
        "At zero discount 40 visits times five years times $100 exactly covers cost.",
        "Do not budget projected benefits until follow-up validates the effect. Value equitable access and preventive benefits separately.")
    def allocate(b,f):
        pairs=[(a,z) for a,z in product(range(f,9),range(f,7)) if 100*a+200*z<=b]
        if not pairs:return -1,0,0,0
        a,z=max(pairs,key=lambda x:(sum(x),min(x),x[0]))
        return a+z,a,z,100*a+200*z
    add("HF-05",{"budget_usd":[800,500,1400],"minimum_each":[0,2,3]},
        "Total visits (−1 infeasible)|District A|District B|USD spent",allocate,(8,8,0,800),
        "Enumerate whole visits. A costs $100 up to eight. B costs $200 up to six. Require the stated minimum for each. Maximize total then the lesser district count then A. If impossible use −1 total and zeros elsewhere.",
        "With no floor, eight visits to A exhaust $800. Substituting B loses at least one visit.",
        "Show both volume and unmet access to the board. Ask districts to choose a minimum. An infeasible floor calls for more funding or a revised plan.")
    def phase(revenue,shock):
        bal=0;phases=[50,80,90];paid=[]
        for y in range(1,6):
            bal+=revenue-(shock if y in [2,3] else 0)
            if phases and bal>=phases[0]+20:bal-=phases.pop(0);paid.append(y)
        return len(paid),bal,paid[1] if len(paid)>1 else 0
    add("HS-01",{"annual_free_thousands":[60,40,85],"dip_thousands":[30,0,40]},
        "Phases funded|End reserve USD thousands|Phase 2 year (0 pending)",phase,(3,20,4),
        "Start at zero. Add annual free funds each year for five years, subtracting the dip in years 2 and 3. Fund at most one sequential phase (50, 80, 90 thousands) per year after receipts if 20 remains. Retry the same pending phase next year.",
        "Balances are 60, 40, 70, 50, 20 after paying in years 2, 4 and 5.",
        "Protect the reserve. Release expansion funds only after actual receipts. Track communities whose access is delayed by sequencing.")
    add("HS-04",{"partner":["East","West"],"overlap_hours":[3,0,6],"minimum_added":[4,7]},
        "Net evening hours|Meets floor|USD per net hour (−1 none)",
        lambda p,h,m:partner(p,h,m),(5,1,60),
        "East offers 8 hours for $300 and West offers 6 for $240. Remove the stated overlap with existing coverage. Test the minimum net hours. If none remain, cost per new hour is undefined, coded −1.",
        "East adds 8 minus 3 = 5 hours. $300 divided by five gives $60.",
        "Ask partners for signed service calendars and an access measure. Verify transit after closing. Net hours cannot show utilization.")
    add("RA-01",{"documentation_days":[4,12],"review_days":[6,2],"queue_days":[3,0,10]},
        "Launch day|Coordinator wait after file|Review is later",lambda d,r,q:(max(d,r,q)+2,max(0,q-max(d,r)),int(r>d)),(8,0,1),
        "Documentation and administrative review start together at day zero. A coordinator frees on the queue day. After all three are ready add two setup days. Measure waiting solely due to coordinator and whether review finishes after documentation.",
        "At days 4, 6 and 3 the last prerequisite is review at 6. Setup ends day 8.",
        "Prioritize queue relief only when staff availability sets the start. Respect all independent approvals and check whether smaller teams wait longer.")
    add("RA-03",{"paid_hours":[120,105,150],"teaching_hours":[20,30],"coverage_hours":[90,100]},
        "Research hours|Unfunded hours|Feasible",lambda p,t,c:(max(0,p-t-c),max(0,c+t-p),int(p>=t+c)),(10,0,1),
        "Protect coverage first, then teaching. Assign residual paid hours to research. Report any shortfall in mandatory work. Never count a negative research allocation.",
        "120 minus 90 minus 20 leaves ten paid research hours.",
        "Request funded relief if protected teaching cannot fit. Do not shift the gap to trainees or assume unpaid work.")
    add("RA-04",{"protocol_current":[1,0],"rights_recorded":[0,1],"review_route_set":[1,0]},
        "Missing documents|First hold (0 none)|Route to review",
        lambda a,b,c:(3-a-b-c,next((i for i,x in enumerate([a,b,c],1) if not x),0),a*b*c),(1,2,0),
        "Check a versioned protocol, rights record and review route in order, numbered one through three. Count missing records. Return the first missing index or zero. All three permit routing only.",
        "With protocol and route present the missing rights record stops the packet at check 2.",
        "Request records from the responsible office, including scope of permitted data use. Routing never grants participant or institutional approval.")
    def readiness(t,q):
        teams=[(90,70),(80,95),(95,85)]
        gaps=[max(0,t-a,q-b) for a,b in teams]
        return sum(x==0 for x in gaps),ceil(max(gaps)/5),sum((x>0)*(2**i) for i,x in enumerate(gaps))
    add("HS-03",{"training_floor":[85,80,95],"quality_floor":[80,95,70]},
        "Teams ready|Weeks to all ready|Hold codes summed",readiness,(1,2,3),
        "Departments A, B, C have training and quality percentages (90,70), (80,95), (95,85). Both floors apply. Add codes 1, 2, 4 for teams held. Improve both dimensions in parallel five points weekly at each site until ready.",
        "A needs ten quality points, B five training points. C passes. Two weeks clear the largest gap. Hold code is 1 + 2.",
        "Pilot at a passing site only. Fund remediation before ranking departments. Validate the assumed improvement speed on all shifts.")
    add("HW-04",{"night_trainers":[0,1,2],"relief_trainers":[1,0,2],"needed_per_shift":[1,2]},
        "Uncovered shifts|Remaining slots|Relief used",lambda n,r,m:train(n,r,m),(0,0,1),
        "Day, evening and night have two, one and the stated trained people. Assign each relief person once to the largest remaining gap until none remain. Break ties by earliest shift. Count uncovered shifts, missing slots and relief used.",
        "One per shift leaves night alone short one. One relief person fills it.",
        "Delay a change on uncovered shifts. Validate availability against leave and language needs before relying on the roster.")
    add("DH-03",{"reports_daily":[60,80,100],"staff":[2,1,3],"outage_days":[2,0,4]},
        "Reports after one return day|Clearance days (−1 unstable)|Daily slots",
        lambda d,s,o:(max(0,d*(o+1)-40*s),ceil(o*d/(40*s-d)) if 40*s>d else (-1 if o or d>40*s else 0),40*s),(100,6,80),
        "Each person reviews 40 reports daily. During an outage arrivals wait. After return daily arrivals continue. Compute remaining after one day and divide initial backlog by daily spare capacity, rounding days up. Use −1 for growth or unresolvable backlog.",
        "120 reports wait. Two staff clear 80 while 60 arrive, leaving 100 after day one and six days to clear.",
        "Provide a staffed fallback before launching. Distinguish report counts from urgency and test whether remote participants face longer delays.")
    add("DH-04",{"support_floor":[2,1,3],"connectivity_pct":[95,90,99]},
        "Sites in phase one|Support holds|Network holds",
        lambda s,c:sites(s,c),(1,1,1),
        "Three sites have local support counts and connectivity percentages (3,93), (1,99), (2,96). Require both floors for launch. Count holds for each reason separately, allowing overlap.",
        "Only site three meets both. Site one misses connectivity and site two misses support.",
        "Schedule support training and network checks before phase two. Preserve offline access for delayed sites. Verify both inputs again before launch.")
    add("DH-05",{"tested_features":[2,1,3],"owned_features":[1,2,3],"post_launch_check":[1,0]},
        "Traceable features|Owner gaps|Release eligible",lambda t,o,c:(min(t,o)*c,3-o,int(min(t,o)==3 and c)),(1,2,0),
        "For export, reset and keyboard navigation in that order, tests cover the first T and named owners cover the first O. Each also needs a scheduled review. Require all three features for release.",
        "Two tested features intersect one assigned owner. A scheduled check leaves one fully traceable feature.",
        "Test export row totals, reset state and keyboard-only navigation. Require named issue owners and a dated review before deployment.")
    add("RA-05",{"repeatable":[0,1],"rights_clear":[1,0],"oversight_named":[0,1],"costed":[1,0]},
        "Open gaps|Eligible for internal discussion|Rights hold",lambda a,b,c,d:(4-a-b-c-d,a*b*c*d,1-b),(2,0,0),
        "Screen repeatable evidence, confirmed rights, appointed oversight and cost estimate. Count gaps equally but permit internal discussion only with four positive records. Report missing rights separately.",
        "The rights and cost records are present. Repeatability and oversight are missing. Two gaps remain.",
        "Hold the prototype until records are independently checked. Internal discussion confers no license or permission to recruit. Include accessible alternatives in any later review.")

def partner(p,h,m):
    n=(8 if p=='East' else 6)-h
    return n,int(n>=m),(300 if p=='East' else 240)/n if n else -1
def train(n,r,m):
    gaps=[max(0,m-x) for x in (2,1,n)]
    used=min(sum(gaps),r)
    for _ in range(used):gaps[gaps.index(max(gaps))]-=1
    return sum(x>0 for x in gaps),sum(gaps),used
def sites(s,c):
    pairs=[(3,93),(1,99),(2,96)]
    return sum(x>=s and y>=c for x,y in pairs),sum(x<s for x,y in pairs),sum(y<c for x,y in pairs)
