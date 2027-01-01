"""Deterministic, fictional digital administration lab. Unit definitions live beside each function."""
import math
from itertools import combinations


def leakage(mode, drift):
    truth = [0,0,1,0,0,1,1,1-drift]
    scores = [0.2]*4 + [0.6]*4 if mode=="timely" else [0.1+0.8*y for y in truth]
    calibration = sum(abs(sum(y-p for y,p in zip(truth,scores) if (p>=0.5)==b)) for b in (True,False))/8
    return sum((y-p)**2 for y,p in zip(truth,scores))/8, calibration, int(mode=="timely")


def area(n, missed, target):
    # Wilson score interval for a single area with z=2. Nominal comparator fixed.
    rate = missed/n
    radius = 2*math.sqrt(missed*(n-missed)/n+1)
    low,high = (missed+2-radius)/(n+4),(missed+2+radius)/(n+4)
    return 100*rate-target, 100*low, 100*high, int(100*low>target+1e-9)


def review(notes,check):
    # Errors indexed by supplied claim. Each checked item is compared with its source.
    truth = ("120","18","pilot only","no control")
    scripts = {"A":("120","81","pilot only",""), "B":("102","18","","no control"),"C":truth}
    defects = {i for i,(x,y) in enumerate(zip(scripts[notes],truth)) if x!=y}
    inspected = {"none":set(),"figures":{0,1},"full":set(range(4))}[check]
    return len(defects-inspected),len(defects&{0,1}),len(defects&{2,3}),len(inspected)


def second_review(role,route):
    remaining = {"override","scope"}  # reviewer one already catches the payroll and date errors
    items = {"none":set(),"all":{"arith","date","override","scope"},"priority":{"arith","override"}}[route]
    detects = {"same":{"arith","date"},"different":{"override","scope"}}[role]
    left = remaining-(items & detects)
    return len(left&{"arith","override"}),len(left),len(items)*3


def sampling(fs,gap,truth):
    idx = range(2*fs)
    times = [i/fs for i in idx if gap=="none" or
             (gap=="alternate" and i%2==0) or (gap=="burst" and not fs//2<=i<3*fs//2)]
    def cost(f):
        return sum((math.cos(math.tau*f*t)-math.cos(math.tau*truth*t))**2 for t in times)
    fits = [f for f in (1,3) if cost(f)<1e-8]
    return len(fits),len(times),fits[0] if len(fits)==1 else 0


def repetition(period,drop):
    trace = [i*period for i in range(5) if not(drop and i==2)]
    gaps = [b-a for a,b in zip(trace,trace[1:])]
    return max(gaps)/min(gaps),abs(sum(gaps)/len(gaps)-1000),5-len(trace)


def gestures(deadline,extra):
    # Every false attempt has its own simulated follow-up.
    genuine=[100+extra,200+extra,400+extra]
    false=[150,500]
    if not deadline: return 2,0,0
    return sum(t<=deadline for t in false), sum(t>deadline for t in genuine), sum(min(t,deadline) for t in genuine)


def counter(step,pause,gate):
    seen=[0]
    trace=[0,step,2*step,3*step+pause,4*step+pause,5*step+pause]
    for t in trace[1:]:
        if t-seen[-1]>=gate: seen.append(t)
    return 6-len(seen),len(seen),trace[-1]


def register(add):
    add("AI-02",{"score":["timely","future"],"last_label_flips":[0,1]},
        "Brier score|Mean absolute bin gap|Time eligible (1=yes)",leakage,(0.2,0.1,1),
        "Hold out eight fictional discharge outcomes 00100111. If switched, change only the last label to zero. Fix timely scores at 0.2 for the first four and 0.6 for the next four. Future scores use the eventual label itself, 0.9 for one and 0.1 for zero. Average squared errors. Split scores at 0.5 (ties high), weight each absolute difference of mean score and outcome rate by bin size over eight. Only discharge-time data qualify.",
        "The first four squared errors total 0.76 and the rest 0.84. Divide 1.60 by eight. Bin errors are 0.05 and 0.15 with equal weight.",
        "Exclude any proxy recorded later even when it wins. Compare recorded availability with the decision clock. Eight scripted cases do not estimate clinical prediction quality.")

    add("AI-03",{"area_days":[4,8,20],"days_underforecast":[2,0,4],"benchmark_pct":[25,40]},
        "Gap (percentage points)|Lower share (%)|Upper share (%)|Lower exceeds benchmark (1=yes)",area,
        (25,14.64466094,85.35533906,0),
        "A simulated area misses demand k days out of n. The other area's planning benchmark is fixed. Subtract its percentage from 100k/n. For an illustrative Wilson score interval with z=2 use 100 times (k+2 plus or minus 2 times the square root of (k(n−k)/n+1)) divided by (n+4). Flag only when the lower end strictly exceeds the benchmark.",
        "Two misses in four days give 50%. Subtract 25 points. The limits are 100 times (4 ± 2√2)/8, straddling the target.",
        "Inspect absolute misses before prioritizing support. Small areas can have uncertain percentages. This interval assumes independent days and ignores uncertainty in a second sampled area.")

    add("AI-04",{"brief":["A","B","C"],"inspection":["figures","none","full"]},
        "Residual errors|Initial numeric errors|Initial caveat omissions|Claims checked",review,(1,1,1,2),
        "Use the four source claims 120 bookings, 18 late, pilot only, no control. Brief A states 120 and 81 and omits no control. B states 102 and 18 and omits pilot only. C repeats the source. Compare each field exactly. Figures inspection corrects the first two, full corrects all, none corrects nothing. Count each mismatch once and hold any remaining error.",
        "A reverses 18 to 81 and drops the control limitation. Two numerical checks fix one defect and leave one.",
        "Require both numerical and caveat review before escalating a pilot. Price actual review minutes separately. These are hand-scripted assistant outputs, so they cannot benchmark a writing model.")

    add("AI-05",{"second_reader":["different","same"],"route":["priority","none","all"]},
        "High impact misses|All misses|Extra review minutes",second_review,(0,1,6),
        "Four flawed recommendations contain a payroll arithmetic error, date typo, missing override and scope omission. Payroll and override are high impact. First reader fixes arithmetic and date. Route none, both high-impact cards or all four unchanged cards to a second reader for three minutes each. Same expertise catches arithmetic and date, different catches override and scope. An error survives if neither catches it.",
        "After first review only override and scope remain. The different reader checks two priority cards in six minutes, fixes override and leaves scope.",
        "Use complementary expertise on costly decisions. More reviewers may repeat the same blind spots. Test whether priority can actually be assigned before seeing the fault.")

    add("HG-05",{"source":["listed","unknown"],"version":["v2","v1","blank"],"owner":["assigned","vacant"]},
        "Trace gaps|Reconstructable (1=yes)|Hold (1=yes)",
        lambda s,v,o:(int(s!="listed")+int(v!="v2")+int(o!="assigned"),int(s=="listed" and v!="blank"),
                      int((s,v,o)!=("listed","v2","assigned"))),(0,1,0),
        "Audit a scheduling suggestion with record fields input register, software tag and accountable reviewer. Count one gap per absent or unapproved value. Only listed inputs, v2 and assigned reviewer satisfy this fictional policy. Replay needs listed inputs and a known tag, including archived v1. Hold if any gap remains.",
        "The listed snapshot, v2 tag and named role leave zero gaps. Both replay requirements hold and no hold is triggered.",
        "Log original recommendation, correction, accepting role and timestamp together. A reproducible old version can still be unapproved. No personal acceptance or policy compliance is asserted.")

    add("WR-02",{"samples_per_second":[4,8,12],"loss":["none","alternate","burst"],"rhythm_hz":[1,3]},
        "Matching frequencies|Retained samples|Recovered Hz (0=tie)",sampling,(2,8,0),
        "Generate a noiseless cosine of unit amplitude for two seconds at the chosen rhythm. Sample at i/rate starting i=0 and excluding the endpoint. Alternate loss drops odd indices. Burst removes times from 0.5 inclusive through 1.5 exclusive. For each candidate 1 and 3 Hz sum squared deviations from retained samples. Count fits below 0.00000001. Return zero Hz when ambiguous.",
        "With four samples per second, both candidates repeat 1, 0, −1, 0 twice. Eight samples support two rhythms. Neither can be identified.",
        "Check both sample spacing and coverage before naming a rhythm. Missing every second observation can restore aliasing. No physiological interpretation follows.")

    add("WR-03",{"spacing_ms":[800,1000,1200],"skip_middle":[1,0]},
        "Longest to shortest gap ratio|Mean gap deviation (ms)|Skipped repetitions",repetition,(2,200/3,1),
        "Create five event times at the selected spacing beginning at zero. Optionally remove event three. Divide the largest remaining inter-event gap by the smallest. Take the absolute difference between the mean gap and 1000 ms. Count skipped events against five. Flag any ratio above one.",
        "At 800 ms spacing removing the midpoint leaves gaps 800, 1600, 800. The ratio is two. The mean is 3200/3 ms, about 67 ms above 1000.",
        "Prefer a normalized gap check when pace varies between trials. An intentional midset pause could mimic a missed event. Plan repeated recordings before any reliability claim.")

    add("WR-04",{"deadline_ms":[250,0,500],"added_effort_ms":[0,200,500]},
        "Accidental activations|Missed intended commands|Total intended wait (ms)",gestures,(1,1,550),
        "Simulate three deliberate attempts with follow-up at 100, 200, 400 ms plus extra effort each, and two accidental pairs at 150 and 500 ms with no extra effort. Zero deadline executes every first event immediately. Otherwise confirm if follow-up arrives by deadline including ties. Sum the lesser of delay and deadline for each deliberate attempt.",
        "At 250 ms the 150 ms accident passes. The third deliberate attempt times out. Total waiting is 100 + 200 + 250 ms.",
        "Offer an adjustable window and non-gesture route. A shorter delay may exclude someone who needs more time. Obtain accessibility feedback before choosing settings.")

    add("WR-05",{"spacing_ms":[300,500,700],"midpoint_pause_ms":[0,300,900],"gate_ms":[500,250,700]},
        "Missed repetitions|Detected repetitions|Sequence length (ms)",counter,(3,3,1500),
        "Start six events at 0, spacing, twice spacing and so on. Delay events four through six by the pause. Accept the first event and each event at least the gate time since the last accepted event. Subtract detections from six. End at the final scheduled event.",
        "At spacing 300 and gate 500, accept 0, 600 and 1200 ms. The final true event occurs at 1500 ms and is too close to 1200.",
        "Keep the labeled sequence alongside estimates. This rule tests undercount alone. Add spurious peaks before comparing false positives across tasks.")

    add("HW-05",{"rotation_minutes":[60,30,120,240],"handoff_minutes":[2,0,5]},
        "Longest repetitive block (min)|Handoffs|Paid transfer time (person-min)",
        lambda t,c:(t,240//t-1,2*c*(240//t-1)),(60,3,12),
        "Over 240 productive minutes, two workers cover one repetitive and one different task. Swap roles after every block except the final one. Each swap interrupts repetitive work, and both workers spend the specified extra minutes on the handoff outside productive time. Count one handoff per swap.",
        "Four hour-long blocks create three swaps. Two people times two minutes times three swaps adds twelve paid minutes.",
        "Protect rotations only if both people can perform both tasks and added coverage is affordable. Task change is not guaranteed rest. Ask about concentration and recovery.")

    add("EX-03",{"correction_seconds":[20,60,120],"errors":[3,1,6],"setup_seconds":[30,150]},
        "Net seconds saved|Break-even seconds per error|Faster (1=yes)",
        lambda c,n,s:(180-s-n*c,(180-s)/n,int(180>s+n*c)),(90,50,1),
        "Replay 12 scripted bookings. Manual entry takes 45 seconds each, hands-free takes 30 each plus one setup and one correction per error. Subtract total new time from manual. Divide pre-correction time savings by error count. Require strictly positive savings.",
        "The gross saving is 12 times 15 seconds. Subtract setup of 30 and corrections of 3 times 20. The break-even correction lasts 150/3 seconds.",
        "Record true review and retry costs before expanding. Include people who prefer another input mode. Speed alone cannot establish accuracy or acceptability.")

    governance(add)
    continuity(add)


def permissions(view,role):
    # contact is an address token and visit type is a scheduling category.
    masks = {"scheduler":{"slot","type"},"reminder":{"slot","contact"},"counts":{"slot"}}
    need = masks[role]
    see = {"wide":{"slot","type","contact","notes"},"slot only":{"slot"},"tailored":need}[view]
    return len(see-need),len(need-see),int(need<=see)


def sharing(mode,task):
    keep={"raw":{"clock","speed","identity","minute","mean","count"},
          "summary":{"minute","mean","count"},"average":{"mean"}}[mode]
    needed={"trend":{"minute","mean","count"},"peak":{"clock","speed"},"mean":{"mean"}}[task]
    return len(keep),len(keep-needed),int(needed<=keep)


def vendor(name,verify):
    promises={"A":{"deletion","review","continuity"},"B":{"deletion","review"},"C":{"deletion","review","continuity"}}
    proof={"A":{"deletion"},"B":{"deletion","review"},"C":{"deletion","review","continuity"}}
    checked=proof[name] if verify=="records" else promises[name]
    return 3-len(checked),len(promises[name]-proof[name]),int(len(checked)==3)


def choice(choice,delay,cache):
    # Scheduled secondary exports at minutes 0, 10, 20 and 30.
    stop={"decline":0,"withdraw":10,"allow":40}[choice]
    events=range(0,40,10)
    live=sum(t<stop+delay for t in events)
    batch=sum(t<stop+delay+cache for t in events)
    return live+batch-2*sum(t<stop for t in events),live,batch


def governance(add):
    add("HG-01",{"visibility":["tailored","wide","slot only"],"role":["scheduler","reminder","counts"]},
        "Excess fields|Missing fields|Task possible (1=yes)",permissions,(0,0,1),
        "Test three scheduling jobs. Scheduler needs slot and visit type. Reminder needs slot and contact token. Counting needs slot alone. Wide shows slot, type, contact and notes. Tailored shows precisely the job's requirements. Slot only shows the slot. Count visible but unnecessary fields and required but hidden fields. Require all task fields.",
        "The tailored scheduler sees two fields and needs the same two. The set differences both have size zero.",
        "Rehearse the scheduling and reminder flows before narrowing access. Record exception ownership and review how corrections are routed. These role assumptions omit emergency cases.")

    add("HG-02",{"export":["summary","raw","average"],"analysis":["trend","peak","mean"]},
        "Fields shared|Unused fields|Analysis possible (1=yes)",sharing,(3,0,1),
        "Draw device to export to analyst. Raw shares clock, speed, identity, minute, mean and count. Summary sends minute, mean and count. Average sends mean only. A trend requires minute, mean and count. Finding an instantaneous peak needs clock and speed. Reading a supplied mean needs only mean. Count shared fields outside the required set. All required fields must be present.",
        "The trend needs three fields. A summary sends those three and no others. Identity and raw samples stay at the device.",
        "Choose the least detailed adequate export and specify retention. Even summary timestamps can reveal patterns. Field counts do not measure reidentification risk or establish consent.")

    add("HG-04",{"vendor":["A","B","C"],"review":["records","promises"]},
        "Unmet checks|Unsupported promises|All checks pass (1=yes)",vendor,(2,2,0),
        "Require deletion evidence, access review and continuity rehearsal. A promises all three but documents only deletion. B promises and documents deletion and access review only. C promises and documents all three. Score gaps against the chosen review method. Also count promises without documentation. Only a zero gap passes that review.",
        "A supplies one of three records. Two checks are unsupported although all three services are promised.",
        "Ask the vendor owner to close specific evidence gaps before acceptance. A scripted record cannot establish service quality, authenticity, actual deletion or legal compliance.")

    add("HP-02",{"wording":["counts movements","guarantees accuracy","detects illness","detects and prevents illness"],
                 "audience":["personal log","staff decisions"]},
        "Questions to refer|Purpose question (1=yes)|Evidence question (1=yes)|Audience question (1=yes)",
        lambda w,a:(int("illness" in w)+int(w!="counts movements")+int(a=="staff decisions"),
                    int("illness" in w),int(w!="counts movements"),int(a=="staff decisions")),(0,0,0,0),
        "Compare four fictional ring phrases using a discussion checklist. Ask about changed purpose when illness appears, ask for evidence whenever wording goes beyond counts movements, and ask about responsibility for staff decisions when that audience is selected. Count each category once. Zero means no added questions under this narrow checklist.",
        "Counts movements in a personal log adds no purpose change, no guarantee or illness wording and no staff audience. All three triggers remain clear.",
        "Retain the precise phrase and intended audience for a qualified reviewer. Ask what evidence supports each added promise. No classification, approval or advertising decision is made.")

    add("HP-03",{"notice":["standard","add reasons","add routes","both"],"case_load":[1,3]},
        "Cases missing safeguards|Reasons missing|Routes missing|Cases audited",
        lambda v,n:(n*{"standard":3,"add reasons":2,"add routes":2,"both":0}[v],
                    0 if v in ("add reasons","both") else 2*n,0 if v in ("add routes","both") else 2*n,4*n),
        (3,2,2,4),
        "Repeat a four-case scheduling script case_load times. A has both reason and route to human reconsideration. B has only reason. C has only route. D has neither. Add the specified safeguard to every case. Count each affected case once, then count missing reasons and missing routes separately. Require both on every notice.",
        "B, C and D fail. C and D lack reasons while B and D lack routes. Adding both counts would count D twice.",
        "Test whether real users can understand a notice and reach a human before relying on form completion. Route unclear cases for review and measure response time, including accessibility needs.")

    add("HP-05",{"choice":["withdraw","decline","allow"],"update_minutes":[0,10,20],"cache_minutes":[10,0,20]},
        "Unwanted sends|Live sends|Batch sends",choice,(1,1,2),
        "In a fictional replay both channels initially queue exports for minutes 0, 10, 20 and 30. Decline blocks secondary use from minute zero, withdrawal from minute ten and allow permits all. Live channel applies the stop after update delay. Batch adds cache delay on top. Block at the exact effective minute on each channel. Count actual sends at or after the original stop across both channels.",
        "Withdrawal at ten leaves minute zero eligible. Live sends once. Batch still sends at ten and stops at twenty. That second batch send is unwanted.",
        "Hold exports while choice status is uncertain. Trace acknowledgements and pending copies on both paths. This script does not determine lawful use or obligations for earlier releases.")


def coverage(loss,shape,minimum):
    def complete(missing):
        return sum(4-sum(start<=i<start+4 for i in missing)>=minimum for start in (0,4,8))
    consecutive=complete(range(loss))
    dispersed=complete(range(0,2*loss,2))
    null=sum(complete(sub) for sub in combinations(range(12),loss))/math.comb(12,loss)
    return (consecutive if shape=="burst" else dispersed),null,consecutive-null


def backlog(duration,phase,staff):
    queued=duration*(2 if phase=="change" else 1)
    spare=staff-10
    return queued,math.ceil(queued/spare) if spare>0 else -1,max(0,queued-6*spare)


def reconciliation(fields,kind):
    # Each competing pair differs along exactly one axis. A replay must recognize a repeated key.
    keys={"minimal":{"site","slot","revision"},"omit site":{"slot","revision"},
          "omit slot":{"site","revision"},"omit revision":{"site","slot"}}
    rows=[("A","09",1),("B","09",1),("A","10",1),("A","09",2)]
    if kind=="duplicate": rows.append(rows[0])
    reduced={tuple(val for key,val in zip(("site","slot","revision"),row) if key in keys[fields]) for row in rows}
    return len(set(rows))-len(reduced),len(reduced),len(rows)-len(set(rows))


def satellite(hours,capacity,price):
    # Batches arrive at the start of each outage hour. Baseline reconnects on the dot.
    gross=max(hours-1,0)*min(10,capacity)
    cost=hours*price+15
    return 6*gross-cost,gross,cost,int(6*gross>cost)


def storage(mode,capacity,rate):
    # FIFO four complete records. One batch sync follows a four-minute offline interval.
    record=600 if mode=="raw" else 60
    n=min(4,capacity//record)
    return record*4,n,math.ceil(n*record/rate),4-n


def downtime(policy,unit):
    # Per unit, immutable offline events with simple base revision.
    online={"East":{"A":2,"B":1,"C":1},"West":{"A":1,"B":1,"C":1}}[unit]
    changes=[("A",1),("B",1),("B",1),("C",1)]
    seen=set()
    held=stale=duplicates=0
    for slot,base in changes:
        key=(slot,base)
        if key in seen:
            duplicates+=1
            continue
        seen.add(key)
        if base!=online[slot]:
            if policy=="review": held+=1
            else: stale+=1
    return stale,held,len(seen)-held,duplicates


def continuity(add):
    add("HC-01",{"lost":[3,2,6],"pattern":["burst","scattered"],"minimum_packets":[4,3,2]},
        "Usable reports|Random mean reports|Burst minus random mean",coverage,(2,168/220,2-168/220),
        "Split packets 0 through 11 into three consecutive groups of four. Drop k starting at zero in a burst or drop the first k even indices for scattered loss. Count groups meeting the minimum retained count. Also average usable groups over all equally weighted subsets of k lost packets and subtract that mean from the burst result.",
        "Losing the first three damages one report and preserves two. Each report is intact in 56 of 220 random three-loss sets because all losses must fall in eight other positions. Three times that share gives the random mean.",
        "Record timing alongside average loss. A burst can spare entire groups even as it destroys one period. Vary alignment before extrapolating to a different reporting cadence.")

    add("HC-02",{"outage_minutes":[30,10,60],"timing":["change","midday"],"capacity_per_ten_min":[20,10,15]},
        "Bookings pending at restart|Ten-minute blocks to clear (−1=never)|Still pending at one hour",
        backlog,(60,6,0),
        "Start empty. During an outage two corrections per minute queue at shift change versus one at midday. After restart ten new corrections arrive each ten-minute block before service. Subtract those from capacity to find spare throughput. Round blocks needed to clear the backlog up. Return −1 for no spare throughput. Floor remaining work after six blocks at zero.",
        "Thirty minutes at two bookings per minute creates sixty pending. Clearing ten net per block takes six blocks. None remain after one hour.",
        "Budget relief where queues persist after handoff. A nominal capacity equal to new arrivals cannot reduce accumulated work. Test whether staff can sustain that capacity.")

    add("HC-03",{"message":["minimal","omit site","omit slot","omit revision"],"delivery":["duplicate","once"]},
        "Distinct changes collapsed|Retained keys|True repeated deliveries",reconciliation,(0,4,1),
        "Encode (site, slot, revision) for A-09-1, B-09-1, A-10-1 and A-09-2. Duplicate mode adds another A-09-1. Minimal sends all three fields. Each omission drops one field everywhere. Count distinct original triples minus distinct transmitted keys. Count excess deliveries above distinct original triples separately. Assume one booking per site-slot and deterministic revisions.",
        "Four changes have four keys. Five deliveries contain exactly one repeat. Dropping that true repeat preserves all four changes.",
        "Retain all three tested fields in this fixture. A replayed key is safe to ignore only when the corresponding action is identical. Real payload conflicts and identity checks need separate controls.")

    add("HC-04",{"outage_hours":[3,1,6],"backup_messages_per_hour":[8,0,10],"hourly_usd":[20,40,5]},
        "Incremental net USD|Additional on-time messages|Backup cost USD|Worthwhile (1=yes)",
        satellite,(21,16,75,1),
        "Ten messages arrive at the start of each full outage hour with a one-hour deadline. Primary service clears every remaining message instantly on restoration, so only the last batch meets deadline without backup. Backup serves up to capacity in each current batch, never earlier expired messages. Value each additional timely message at six dollars. Deduct 15 dollars setup and hourly cost for every outage hour. Require positive net.",
        "Two early batches gain eight messages each. Sixteen times six dollars is 96. Subtract 15 plus three times 20 for a net 21 dollars.",
        "Test the assumed deadline value, recovery capacity and whether the backup can actually reach the remote site. Do not count the final batch as an incremental gain.")

    add("HC-05",{"payload":["summary","raw"],"buffer_bytes":[1200,240,2400],"bytes_per_second":[120,60,600]},
        "Bytes needed for all reports|Reports retained|Seconds to drain (rounded up)|Reports lost",storage,(240,4,2,0),
        "Collect four one-minute reports offline. Each raw report needs 600 bytes and each on-device summary 60. Retain complete reports in order up to buffer capacity and discard overflow. Either format suffices for this summary task. Divide retained bytes by bandwidth and round up for drain seconds after reconnection. Ignore new arrivals and headers.",
        "Four times 60 bytes fits within 1200. All four survive. Sending 240 bytes at 120 bytes per second takes two seconds.",
        "Compare retained counts before comparing delays. A nearly empty buffer after losses can appear fast. Preserve raw traces separately if later verification requires them.")

    add("HG-03",{"rule":["review","overwrite"],"unit":["East","West"]},
        "Stale writes applied|Held for decision|Distinct updates applied|Repeated copies ignored",
        downtime,(0,1,2,1),
        "Paper changes A, B, B and C each start from revision one. Both B copies describe one identical change. East restores A at revision two and all other slots at one. West restores every slot at one. Ignore exact repeated changes. Under review hold mismatched revisions. Under overwrite apply even stale changes. Count each distinct change once.",
        "East detects A as stale, holds one, applies B and C once each and ignores the second B. No stale update is applied.",
        "Assign held changes to a named fictional recovery role, confirm the final state and close the log. Silence after overwriting a newer appointment is not evidence of reconciliation.")
