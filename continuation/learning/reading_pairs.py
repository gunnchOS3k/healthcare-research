"""Guided two-row contrasts. These are labels and units only. Never package in blind kits.

Each line gives project, two complete source keys, the varying factor, its two
decoded values, shared context and the reading unit. A tilde separates distinct
columns. Keep composite setting keys verbatim. In particular a dash can be a
separator, punctuation or a minus sign. Match keys, not line positions.
"""
from typing import NamedTuple


class Pair(NamedTuple):
    first: tuple
    second: tuple
    factor: str
    before: str
    after: str
    fixed: str
    unit: str


def lookup(pair, names, rows):
    """Return the unique source indices for the ordered comparison."""
    n = len(names)
    if (len(pair.first) != n or len(pair.second) != n or
            sum(a != b for a, b in zip(pair.first, pair.second)) != 1):
        raise ValueError(f'Expected one changed source key for {pair.factor}')
    found = []
    for key in (pair.first, pair.second):
        hits = [i for i, row in enumerate(rows) if tuple(row[:n]) == key]
        if len(hits) != 1:
            raise ValueError(f'Expected one source match for {key}, found {len(hits)}')
        found.append(hits[0])
    return tuple(found)


# 1–18. The 14 bundled reference labels come from extensions/{ops,people,tech}.
# 19–120. Check the project inputs and corresponding module run.py before edits.
_SPEC = """
HA-01|1~uniform~1|1~uniform~0.800000|observation duration multiplier|1×|0.8×|arrival rate 1× and uniform durations|minutes of mean wait, bay minus desk
HF-01|0.2~0.65~0~0~0~90000~35000|0.2~0.65~0~0~0.35~90000~35000|share of released time converted to savings|0%|35%|purchase uptake 20% then 65%, zero delay and downtime, $90,000 upfront and $35,000 annual authority|discounted purchase value in USD
HW-01|low odds x1 high x1 shift 0 pp|low odds x1 high x1 shift -5 pp|high-overtime reporting adjustment|0 percentage points|−5 percentage points|nonresponse odds multipliers of 1 for both groups|percentage points, high minus low
HQ-05|Detect all, 2 min per alert|Miss every 2, 2 min per alert|error detection|detect all|miss every second error|2 minutes per alert|verified percent, change in percentage points
DH-01|batch1 task0s drift+0|batch1 task240s drift+0|competing task each six minutes|0 seconds|240 seconds|one-minute batches and synchronized clocks|held minutes reviewed over 180 seconds late
PH-01|Tue walk 5 delay 0 visit 120|Wed walk 5 delay 0 visit 120|listed closing time|Tuesday 14:00|Wednesday 17:00|5 minutes walking each way, no delay and a 120-minute visit|compatible departures, route feasibility unverified
AI-01|original 1-112 all lag7|original 1-112 all mean7|forecast rule|same weekday one week ago|mean of the previous seven days|all areas and original evaluation days 1–112|shortfall as percent of arrivals, change in percentage points
HW-02|early-0-fixed-0|early-0-fixed-2|overtime cap per role|0 hours|2 hours|early roster, no break and fixed 15-minute tasks|deferred task-hours through each cap
SC-01|20-10-0|40-10-0|order lot size|20 units|40 units|supplier B at $10 per unit and 0% sharing probability|average shortage days, split minus single
HI-05|A~clean|A~drop missing minute|record for an absent minute|retained|removed|writer A and historical receiver|exchange status
CP-02|day 20 nominal A+C|day 30 nominal A+C|travel limit|20 minutes|30 minutes|daytime, nominal selection and partners A+C|additional no-vehicle households retained under the worst outage
EX-01|1-base-10|1-base-15|reset time|10 minutes|15 minutes|demand 1× and base plan|mean wait difference in minutes, linked minus parallel
WR-01|1Hz 0 intact|1Hz 0 phase|sample retention|intact|phase-dependent loss|1 Hz signal and 0° mounting|vector RMS in degrees per second
HI-03|rows mis_scaled|strict mis_scaled|receiver check|row count|strict validation|48 incorrectly scaled device-minutes|faulty minutes missed
PH-02|10 sites, device central, broadband central, floor 1|10 sites, device central, broadband central, floor 500|minimum tract size|1 household|500 households|10 sites with central device and broadband estimates|tracts retained from the reference ten
OR-01|1-0-0|1-0-5|schedule buffer|0 minutes|5 minutes|one recovery bed and no carryover|unresolved original bookings
VC-01|visits +0 pay 100% lag 4 downside 50% outside 100%|visits +0 pay 100% lag 4 downside 50% outside 200%|outside spending multiplier|100%|200%|no extra visits, 100% collection, four-month settlement lag and 50% downside|lowest linked balance in USD
RA-02|base-0-0|base-16-0|prior commitment per month|0 hours|16 hours|base proposals and indivisible work|nominal awards in USD
HA-03|11~standard~300|12~standard~300|early requests|11 requests|12 requests|standard roster, 300 metres and pooling|overnight boarders
HA-04|0~0|0~50|transport duration removed|0%|50%|unchanged paperwork duration|minutes saved after overlapping waits
FS-02|standard~300~45|standard~300~30|cleaning time per room|45 minutes|30 minutes|standard roster and 300-metre route|mean minutes from departure to readiness
HF-02|0.25~0~0~0~250|0.25~0~0~0.25~250|share of time converted to savings|0%|25%|25% uptake, no delay or downtime and 250 annual overtime hours|net present value in USD
HI-02|visits~clean|visits~drop active|active field|present|removed|fictional visit exchange|exchange status
CP-01|Point · Equal rates|Point · Affected counts|indicator basis|equal rates|affected household counts|point estimates and ten selections|tracts retained from the original ten
HW-03|6-40-40-year-voluntary-16000|6-40-40-full-voluntary-16000|accounting horizon|through week 52|through the last hire|six-week lag, 40 relief hours weekly, 40 training hours, voluntary exits and a $16,000 program|replacement cost in USD
HQ-04|free +0 min|required +0 min|handoff rule|free entry|required fields|no added minutes|invalid handoffs cleared
HS-02|open-0-80-4200|protect-0-80-4200|switch requests|allow|exclude to protect daytime slots|no refill, $80 per attendance and $4,200 monthly fixed cost|evening attendances per year
DH-02|90d 2y maint 1x price 0%|60d 2y maint 1x price 0%|evidence age limit|90 days|60 days|two years, maintenance 1× and zero price weight|qualified bids
PH-03|Strict all pages|Generous all pages|unclear wording|count as missing|count as present|all five dated pages|pages missing hours
CP-04|Fallback, 30 days, 480 minutes|Fallback, 30 days, 120 minutes|deadline|480 minutes|120 minutes|fallback and a 30-day listing age limit|referrals with an owner by deadline
HA-02|Extra 0, start 0|Extra 0, start 1|relief start|hour 0|hour 1|no extra arrivals and the same paid relief|priority 95th-percentile wait in hours
HA-05|All, Known, Raw|All, Known, 10% simple|task mix|observed mix|10% simple tasks|all weeks and known outcomes|percentage points, unit A minus B
OR-02|batch-none|batch-reception|extra staffing|none|reception|batched arrivals|95th-percentile duration in minutes
OR-03|20-48-0|20-48-48|reminder lead|no reminder|48 hours|absence draw threshold 20 and 48 hours of standby notice|mean empty slots per day
PE-02|2-0-1|2-0-0|repeat desk service|retain|skip|two reviewers and clustered arrivals, retaining the form|mean elapsed minutes
HI-04|v2~dual|v2~prefill|entry method|dual entry|prefill|the same form v2|form status
HQ-01|Strict|Partial|partial reporting|exclude|allow|the same public measure snapshot|included records
HQ-02|A returns 0, lead only|A returns 240, lead only|A return time|minute 0|minute 240|lead only|unassigned tickets
HQ-03|Initial Both A 0% B 0%|Initial Both A 0% B 25%|assumed return rate for unknowns in B|0%|25%|initial follow-up, both channels and A unknowns at 0%|return gap in percentage points, A minus B
PE-01|Wave 1 Equal Returns|Wave 1 Pooled Returns|weighting|equal unit weights|pool returned forms|first wave, returns only|favorable response gap in percentage points, A minus B
PE-04|unit A starts 0 transfer 0|central A starts 0 transfer 0|complaint routing|unit|central|A starts at minute 0 and transfer takes zero minutes|late cases
HS-05|count persistent 3 weeks|count persistent 4 weeks|persistence requirement|3 weeks|4 weeks|count-based board signal|missed event intervals
HF-03|3-old-7|3-old-30|delay after successful decision|7 days|30 days|three daily filings and oldest denial first|USD paid by claim age 60 days
HF-04|1-high-2000|1-null-2000|response scenario|high with 20% text recovery|null with 0% text recovery|baseline booking volume and $2,000 cap|expected additional attendances from texting
VC-02|0-50000-0.5-0-0-40000-3|0-50000-0.5-0-0-60000-3|annual program cost|$40,000|$60,000|$0 extra spend per member-month, $50,000 gate, 50% share, 0% downside, $0 monthly member fee and three-month settlement lag|net annual USD
VC-03|serial every 1d prevent none|serial every 1d prevent owner|intake prevention|none|ensure owner is recorded|serial repairs checked daily|total elapsed case-days
VC-04|lower 60000 middle 0% tail 0%|lower 60000 middle 0% tail 20%|provider share of tail|0%|20%|$60,000 lower limit and 0% middle share|90th-percentile provider loss in USD
VC-05|full rate 0% cash 100%|full rate 0% cash 50%|cash conversion|100%|50%|full activity and 0% discount rate|net USD at the visit limit
HF-05|USD 500 teach 0 floor 0|USD 500 teach 0 floor 1|minimum per district|0 visits|1 visit|$500 budget and no reserved teaching hours|total visits
HS-01|Free 60 dip 30 rule Legacy|Free 60 dip 30 rule Run|phase funding rule|ignore annual costs|include annual costs|$60,000 annually with $30,000 dips in years 2 and 3|closing cash in thousands of USD
HS-04|End 21 USD 240 Total pick Bridge|End 20 USD 240 Total pick Bridge|closing time|21:00|20:00|$240 cap, total-hours objective and Bridge plan|priority hours
RA-01|1-target-0-base|1-target-0-docs|paperwork readiness|original dates|up to three office days earlier|one coordinator, target priority and no outage|projects on time
RA-03|8-0-0|8-0-1|absence pattern|none|8 hours in weeks 4, 8 and 12|8 teaching hours and zero relief hours per week|uncovered service hours
RA-04|5-0|5-5|rights record delay|0 days|5 days|office day 5 and latest active versions|missing items
HS-03|Train 85 quality 80 weight 50 missing fail|Train 85 quality 80 weight 50 missing pass|missing training outcomes|treat as failures|treat as passes|85% training and 80% quality floors, equal weights|teams meeting both minimums
HW-04|Need 1 relief 0 absent None night relief 1|Need 1 relief 0 absent A night night relief 1|A night absence|none|one trainer|one trainer required per shift, no relief added and night eligibility on|unfilled trainer slots
DH-03|1 staff 5min 0d offline|1 staff 5min 2d offline|initial outage|0 days|2 days|one staff member and five minutes per report|reports pending at day 21
DH-04|Support 2 link 95 loss 0 fix None|Support 2 link 95 loss 0 fix Support|support at B|baseline|one additional person|two-person minimum, 95% connection floor and zero checks lost|teams held for support
DH-05|owners 0 verification 0 day 30|owners 0 verification 0 day 14|last allowed check|day 30|day 14|both ownership and verification updates off|traceable features
RA-05|updates 0 day 15 valid 30d|updates 0 day 45 valid 30d|review date|day 15|day 45|no updates and 30 days of validity|open gates
HI-01|report~linked|report~duplicate|visit identifier|unique links|duplicate visit|the same attendance report|report value or hold status
AI-02|timely-early-5|future-early-5|predictors|available bands only|include a future flag|800 records on days 151–230 and five calibration bins|mean squared probability error
AI-03|1-5-Atlas|4-5-Atlas|history length|1 prior weekday|4 matching weekdays|Atlas, weeks 5–16 and 84 open days|fraction of open days underforecast
AI-04|all numbers|all plus scope|review coverage|numbers only|numbers plus scope|all 12 briefs including the same eight faulty ones|faulty briefs missed
AI-05|high peer up to 12|high specialist up to 12|second reader|peer|specialist|high-priority queue capped at 12 and seven second reads|high-priority faults missed
HG-05|complete stage 1|complete stage 2|cumulative checks|source only|source and build|complete history|passes with unresolved gaps
PH-04|Hours 40 need 0% unresolved 0%|Hours 40 need 25% unresolved 0%|need weight|0%|25%|40 hours and zero unresolved cases counted|hours assigned to West
PH-05|keyboard repair None|keyboard+zoom repair None|access route|keyboard alone|keyboard plus zoom|the same unrepaired script|scripted barriers
PE-03|spanish Original Unaided|spanish Original One assist|available help|none|one assisted step|the original Spanish script|assisted steps
PE-05|Generic Pointer Trap interrupt 0 restore 0|Generic Pointer Clear interrupt 0 restore 0|keyboard trap|present|cleared|generic label, pointer control, no interruption or restoration|static defects
CP-03|Target 3 review 2 slots 1|Target 3 review 2 slots 2|backup capacity|1 slot|2 slots|day 3 target and day 2 review|missed acceptances
HE-05|100 kbps Standard limit 35 retry None|100 kbps Standard limit 35 retry Schedule|retry pattern|none|schedule transfer retries once|100 kbps, standard pages and a 35-second limit|blocked tasks
SP-01|Central-0-30|Central-20-30|added travel from y=0|0 minutes|20 minutes|Central session and a 30-minute screen|longest priority journey in minutes
SP-02|12-0|12-6|physical spaces closed on days 51–60|0 spaces|6 spaces|12 staffed spaces and 16 physical spaces before closure|blocked bed-days
SP-03|backup 30 extra 0|backup 30 extra 30|extra response delay|0 minutes|30 minutes|backup requested by minute 30|tasks lacking ownership at deadline
SP-04|3-listed-0|3-listed-15|added work per task|0 minutes|15 minutes|three early staff, one late staff and listed absences|days with a gap
SP-05|early + middle 45min bus +0|early + middle 45min bus +45|bus arrival delay|0 minutes|45 minutes|early and middle starts with 45-minute service|unplaced families
EX-04|v2 stage 1 naive|v2 stage 1 versioned|version checks|ignore versions|enforce matching|version 2 evidence through stage 1|incompatible passes
WR-02|8-none|8-alternate|sample removal|none|drop alternate samples|nominal 8 Hz sampling and original timestamps|traces above half the effective sampling rate
WR-03|usual-count|usual-pace|scoring rule|peak count|interval pace|usual speed and the same 60 trials|correct percent, change in percentage points
WR-04|full-0.45-once|full-0.45-hold|trigger rule|first high sample|three consecutive high samples|full range, threshold 0.45 and 50 ms between samples|unintended triggers
WR-05|fixed-0-0.25|fixed-0-0.55|minimum peak separation|0.25 seconds|0.55 seconds|fixed speed, no B pause and 20 Hz sampling|sum of absolute event-count errors
HW-05|0-2|2-2|rotation period|fixed assignment|every two productive blocks|15-minute blocks and two minutes lost per person per change|longest continuous assignment in minutes
EX-03|100-20-0-0.5|100-60-0-0.5|repair delay per mismatch|20 seconds|60 seconds|uptake threshold 100, no fee and 50% conversion|annual minutes saved
HG-01|existing omit none|existing omit language|field removal|none|remove language|existing field allocation|excess field exposures
HG-02|raw for mean|summary for mean|export|raw|summary|the same mean recovery task|fields shared
HG-04|all 15d promise|all 15d file|review requirement|promise only|promise plus any file|all topics and 15-day validity standard|unsupported vendor passes
HP-02|count lost none|full lost none|attachment checklist|count only|full checklist|all nine phrases and no lost evidence|incomplete phrases
HP-03|recover 0 add-phone 0 down none|recover 0 add-phone 0 down web|channel outage|none|web|no recovery change or added phone option|deficient cases
HP-05|1 checks lag 0|2 checks lag 0|choice checks|queue only|queue and send|zero information lag|sends without current permission
HC-01|Burst lost 0 start 0 need 4|Burst lost 1 start 0 need 4|burst size|0 packets lost|1 packet lost|start index zero and four packets required|usable reports
HC-02|midday outage 10 rate 15 penalty 0|midday outage 10 rate 20 penalty 0|recovery capacity|15 per block|20 per block|midday, ten-minute outage, ten-minute blocks and no first-block penalty|blocks until the queue clears
HC-03|Omit none repeat 0 conflict 0 reverse 0|Omit none repeat 0 conflict 1 reverse 0|revision conflict|absent|present|no omission or repeat and original order|reconciled events
HC-04|flat hours 3 rate 8 lag 0 fee 5 value 3|flat hours 3 rate 8 lag 0 fee 20 value 3|hourly fee|$5|$20|flat three-hour outage, eight messages per hour, no startup lag and $3 per extra message|net USD
HC-05|raw aggregate buffer 240 rate 60|raw aggregate buffer 1200 rate 60|buffer capacity|240 bytes|1,200 bytes|raw reports, aggregate use and 60 bytes per second|lost reports
HG-03|East tickets 4 reverse 0 missingB 0|East tickets 4 reverse 0 missingB 1|slot B on restored list|present|absent|East, first four tickets in original order|held slots
GH-01|5 base|5 include capital|route scope|capital excluded|capital included|case 5 with the original proposed roles|unresolved indicator, 1 means unresolved
GH-02|case share 50 cap 0|case share 50 cap 30|transfer ceiling|0 units|30 units|case-level settlement at a 50% share|provider net cost in illustrative units
GH-03|test-b year-only|test-b all-fields|alignment test|year only|all fields|the same artificial test-b and reference|false alignment indicator, 1 means false alignment
GH-04|v2 offset 0|v2 offset -1|one-way distance offset|0 km|−1 km|itinerary v2, two returns and unchanged distance screens|screen difference, NSW minus WA
HP-01|r3 UK one|r3 UK full|review scope|single review|full checklist|message r3 in the same illustrative UK context|missed hold indicator, 1 means missed
HP-04|denial 20 fee 45 lag 0|denial 20 fee 45 lag 1|receipt delay|0 months|1 month|20% denials and $45 per paid visit|month-six closing balance in USD
SC-02|7-0-0|7-0-20|units assigned to B|0 units|20 units|70-unit order, seven-day A disruption and no shared delay|days of shortage
SC-03|5-60-26000-0|5-60-26000-1|replacement date|keep all carts|start of year 1|5% discount, $60 per lost hour and $26,000 cap|discounted five-year cost in USD
SC-04|12-0-85-1|12-0-95-1|minimum delivery score|85 points|95 points|12 months, unknown deliveries included and equal price and delivery weights|eligible suppliers
SC-05|1500-0-0|1500-1-0|lighter packaging supply|full limit|half limit rounded down|$1,500 ceiling and no extra demand|packaging waste in grams
FS-01|North-0-1|North-0-2|A to F trips|original count|double count|North network, no closures and stairs excluded|daily walking distance in metres
FS-05|4-2-75|1-2-75|inspection interval|4 weeks|1 week|failure threshold slope 2 per week and $75 per lost hour|mean annual cost in USD
EX-02|regular 12kWh hours|regular 12kWh points|allocation objective|service hours|points|regular profile and 12 kWh|service hours
EX-05|equal 0 usual|equal 0 delay|delivery pattern|usual|delayed|equal allocation rule and zero starting inventory|largest site gap in kits
FS-03|1 per min at 30|1 per min at 60|batch time|minute 30 (09:30)|minute 60 (10:00)|09:00 start and one tray per minute|discarded trays
FS-04|3500 garage/1 entry/1|6500 garage/1 entry/1|capital ceiling|$3,500|$6,500|full garage and entry hours|annual energy saved in kWh
CP-05|East x1 cap 45 gap|East x1 cap 45 ratio|allocation objective|smallest maximum count gap|smallest maximum proportional gap|ordinary East fee and 45 budget units|largest unmet kit count
OR-04|Hub+Hub x1 order 1|Hub+Hub x1 order -1|simultaneous call order|ascending ID|descending ID|two Hub vehicles and travel multiplier 1×|highest zone mean in minutes
OR-05|block 0 trip 1 local|block 0 trip 1 simultaneous|routing|local only|permit concurrent trips|B available at hour zero and one hour each way|total waiting hours saved
GH-05|x vs y|x vs z|comparison cohort|y (job exit)|z (registration exit)|reference x, 12 months, RN role and the same eligibility rule|eligibility and ordering status
HE-01|desk baseline|desk Export|practice plan|baseline|add the 8-minute Export block|desk role and the same required skills|incomplete tasks
HE-02|Visits repeat 0 wrong 0 missing 0 conflict 0|People repeat 0 wrong 0 missing 0 conflict 0|counting unit|distinct visit IDs|distinct people|original cards with no repeat, wrong, missing or conflicting edit|signed error in visits
HE-03|Intro day 0 night 0 stress 0 priority 0|Intro day 0 night 0 stress 1 priority 0|rehearsal failures|none|one per shift|Intro course, zero support slots on both shifts and first-in order|uncovered requests
HE-04|linked 0 style 0 threshold 4 gate 0|linked 0 style 2 threshold 4 gate 0|slogan bonus|0 points|2 points|first prompt alone, four-point threshold and no mandatory gate|score margin in points, A minus C
"""


def load_pairs():
    pairs = {}
    for line in _SPEC.strip().splitlines():
        k, left, right, factor, before, after, fixed, unit = line.split('|')
        if k in pairs or before == after:
            raise ValueError(k)
        pairs[k] = Pair(tuple(left.split('~')), tuple(right.split('~')),
                        factor, before, after, fixed, unit)
    if len(pairs) != 120:
        raise ValueError('Expected 120 distinct reading pairs')
    return pairs


PAIRS = load_pairs()


# Feedback is for the instructor key, never part of the independent packet.
NOTES = {
    'HA-01': 'The second uncertainty interval spans zero. Its point estimate alone cannot settle the staffing decision.',
    'HF-01': 'Both options pass the two gross spending tests here. Compare the net values with zero before choosing.',
    'HW-02': 'Also compare unfinished work. A longer observation horizon can add task-hours as tasks wait.',
    'HI-03': 'Both trials present the same deliberately introduced faults. Inspect converted clean minutes separately for false alarms.',
    'PH-03': 'The denominator remains five. It is the interpretation of unclear wording that changes.',
    'CP-04': 'Three referrals still have no owner at either deadline. The shorter clock reclassifies four timely responses as late.',
    'AI-02': 'The second field becomes available after prediction. A lower error on these same records cannot justify using it.',
    'AI-03': 'The denominator is 84 in both cases. A site comparison would also change the number of open days.',
    'AI-04': 'All eight faulty briefs remain in scope. Four decision errors are present both times. Count what the reviewer missed.',
    'AI-05': 'The two readers receive the same number of second reads. Their abilities are scripted assumptions.',
    'HG-01': 'Read the blocked-role count too. Dropping a field can remove the ability to complete a task.',
    'GH-01': 'A zero mismatch count in an unresolved record cannot establish a valid match.',
    'GH-03': 'The action differs even though the year agrees. This is an artificial test case.',
    'GH-05': 'The cohorts have different sizes. The first pair has overlapping ranges under matching definitions. The second changes the event definition. Withhold the comparison and do not subtract retention estimates.',
    'HP-01': 'The underlying need for a hold stays fixed. The fuller checklist makes it visible.',
    'HP-04': 'Compare final balances after outstanding receipts. The cash at month six and the final balance answer different questions.',
    'PE-03': 'The extra help gets through step 2 but leaves step 4 blocked. Script completion cannot certify comprehension.',
    'HE-02': 'A negative one is a genuine undercount here. A returning visitor can have two appointments.',
}
