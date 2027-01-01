"""HF-04 exact optimization over month-by-channel actions."""
import itertools
from common import months,read,check,save

KEY = 'scale response budget funding phone_months '
CALL = {'high':50,'low':10,'null':0}


def inputs():
    raw = months('HF-04/inputs/bookings.csv')
    if any(any(a<b for a,b in ((r[1],r[2]),(r[3],r[4]),(r[5],r[6]))) for r in raw):
        raise ValueError('Misses outside booked population')
    return raw


def ratio(usd,gain):
    return -1 if gain<=0 else round(usd/gain,6)


def choice(row,scale,case,code):
    # Flags 1 text, 2 calls. Returns half dollars and hundredths of a visit.
    _,b,bm,p,pm,_,_ = row
    phone = code%2
    group = code//2
    flags = int(group==1) + 2*int(group==2 or phone)
    units = scale*([0,1,4][group]*b+4*phone*p)
    gains = scale*bm*[0,20 if case!='null' else 0,CALL[case]][group]
    return flags,units,gains,scale*phone*pm*CALL[case]


def setup(flags,seen):
    return 240*int(bool(flags&1) and not seen&1)+480*int(bool(flags&2) and not seen&2)


def controls(data):
    saved = {(r['scale'],r['response'],r['month']):r for r in read('results/outreach.csv')}
    results = []
    for scale,case in itertools.product((1,2),CALL):
        metrics = []
        for x in data:
            m,b,bm,p,pm,z,zm = x
            line = [scale*(b+p+z-bm-pm-zm),scale*zm]
            for code in (2,5):
                flags,units,g1,g2 = choice(x,scale,case,code)
                line.extend([(units+(setup(flags,0) if m==1 else 0))/2,g1+g2])
            old = saved.pop((str(scale),case,str(m)))
            check(list(old.values())[3:],line)
            metrics.append(line)
        baseline,lost,tc,t,cc,c = map(sum,zip(*metrics))
        for budget in (2000,6000):
            results.append((f'{scale}-{case}-{budget}',baseline,lost,tc,t/100,cc,c/100,
                            ratio(tc,t/100),ratio(cc,c/100),ratio(cc-tc,(c-t)/100),
                            int(tc<=budget),int(cc<=budget)))
    prior = read('results/HF-04.csv')
    if saved or len(prior)!=12:
        raise ArithmeticError('HF-04 controls')
    for expected,row in zip(prior,results):
        check(list(expected.values()),row)
    return results


def authorized(budget,month,funding):
    if funding not in ('annual','quarterly') or budget<=0 or budget%4:
        raise ValueError('Invalid release terms')
    return 2*budget if funding=='annual' else budget*((month-1)//3+1)//2


def frontier(data,scale,case,budget,funding):
    # Ignore paths dominated in cumulative cost and gain within identical future states.
    previous = {(0,0):{0:(0,'')}}
    for row in data:
        limit = authorized(budget,row[0],funding)
        actions = [choice(row,scale,case,k) for k in range(6)]
        next_month = {}
        for (flags,count),labels in previous.items():
            for code,(used,fee,g1,g2) in enumerate(actions):
                target = next_month.setdefault((flags|used,count+code%2),{})
                cost = fee+setup(used,flags)
                for spent,(gain,path) in labels.items():
                    price = spent+cost
                    if price>limit:
                        continue
                    score = gain+g1+g2
                    proposed = path+str(code)
                    if (price not in target or score>target[price][0] or
                            (score==target[price][0] and proposed<target[price][1])):
                        target[price] = score,proposed
        previous = {}
        for state,labels in next_month.items():
            keep = {}
            best = -1
            for cost in sorted(labels):
                if labels[cost][0]>best:
                    keep[cost] = labels[cost]
                    best = labels[cost][0]
            if keep:
                previous[state] = keep
    return sorted((-gain,spent,path,count) for (flags,count),labels in previous.items()
                  for spent,(gain,path) in labels.items())


def ledger(data,scale,case,budget,funding,codes):
    spent = activated = 0
    rows = []
    for x,code in zip(data,map(int,codes)):
        flags,cost,a,b = choice(x,scale,case,code)
        start = setup(flags,activated)
        spent += start+cost
        activated |= flags
        limit = authorized(budget,x[0],funding)
        rows.append((x[0],code,start/2,cost/2,spent/2,limit/2,a/100,b/100))
    return rows


def run(out,data):
    results,detail = [],[]
    for key in itertools.product((1,2),CALL,(2000,6000),('annual','quarterly')):
        scale,case,budget,funding = key
        plans = frontier(data,*key)
        text = ledger(data,*key,'2'*12)
        tc,t = text[-1][4],sum(round(x[6]*100) for x in text)/100
        for floor in (0,6,12):
            rowkey = (*key,floor)
            feasible_text = int(floor==0 and all(x[4]<=x[5] for x in text))
            best = next((x for x in plans if x[3]>=floor),None)
            if best is None:
                results.append((*rowkey,0,feasible_text,*(['']*11)))
                continue
            score,spent,path,count = best
            monthly = ledger(data,*key,path)
            total = spent/2
            gain = -score/100
            a,b = [sum(round(x[k]*100) for x in monthly)/100 for k in (6,7)]
            if (abs(a+b-gain)>1e-7 or total!=monthly[-1][4] or
                    any(x[4]>x[5] for x in monthly)):
                raise ArithmeticError('Plan budget')
            delta = round(gain-t,2)
            results.append((*rowkey,1,feasible_text,path,count,total,a,b,gain,ratio(total,gain),
                            total-tc,delta,ratio(total-tc,delta),budget-total))
            detail.extend((*rowkey,*x) for x in monthly)
    save(out,'HF-04.csv',KEY+'feasible text_feasible plan covered_months cost_usd both_gain phone_gain '
         'gain usd_per_extra incremental_usd incremental_gain incremental_ratio unspent_usd',results)
    save(out,'monthly.csv',KEY+'month code setup_usd attempts_usd cumulative_usd authorized_usd '
         'both_gain phone_gain',detail)
