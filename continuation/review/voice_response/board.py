"""HS-05. A capacity-limited review agenda, with context labels reserved for scoring."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from common import OPS,check,read


def data():
    def indexed(name):
        rows = read(OPS/'HS-05'/'inputs'/(name+'.csv'))
        result = {r['series']:r for r in rows}
        check(len(rows)==len(result)==8,'Series keys')
        return result
    y,n,labels = indexed('backlogs'),indexed('volumes'),indexed('context')
    check(y.keys()==n.keys()==labels.keys(),'Series mismatch')
    points = {k:[(int(y[k][w]) if y[k][w] else None,int(n[k][w])) for w in
                 ['w'+str(i) for i in range(1,9)]] for k in y}
    windows = {k:(int(r['first_week']),int(r['last_week'])) for k,r in labels.items()}
    check(all(pair==(0,0) or 1<=pair[0]<=pair[1]<=8 for pair in windows.values()),'Scripted window')
    return points,windows


def alerts(points,view,rule,length=3):
    result = []
    for k,series in points.items():
        streak = 0
        for week,(n,vol) in enumerate(series,1):
            invalid = n is None or vol<=0
            value = None if invalid else F(100*n,vol) if view=='rate' else n
            streak = streak+1 if not invalid and value>=12 else 0
            spike, trend = (not invalid and value>=16),streak>=length
            flag = {'spike':spike,'persistent':trend,'either':spike or trend}[rule]
            result.append((k,week,n,vol,invalid,value,streak,flag))
    return result


def prior(points,context):
    earlier = read(OPS/'results'/'HS-05.csv')
    trace = read(OPS/'results'/'HS-05-trace.csv')
    records = {(r['setting'],r['series'],int(r['week'])):r for r in trace}
    check(len(earlier)==14 and len(trace)==len(records)==896,'Board rows')
    for row in earlier:
        view,rule,*suffix = row['setting'].split()
        length = int(suffix[0]) if suffix else 3
        seen,ctrl = {},set()
        reviews = outside = errors = 0
        for k,week,backlog,volume,invalid,value,streak,flag in alerts(points,view,rule,length):
            a,b = context[k]
            within = a<=week<=b
            fields = [backlog if backlog is not None else '',volume,int(invalid),value if value is not None else '',
                      streak,int(flag),int(within)]
            check(list(map(str,fields))==list(records[row['setting'],k,week].values())[3:],'Original alert mismatch')
            errors+=invalid
            if flag:
                reviews+=1
                if within:
                    seen.setdefault(k,week-a)
                else:
                    outside+=1
                if a==0:
                    ctrl.add(k)
        check([len(seen),5-len(seen),reviews,outside,len(ctrl),sum(seen.values()),errors]==
              list(map(int,list(row.values())[1:])),'Prior board summary')


def operational(notices,slots,lag,policy):
    """Aggregate repeated notices. This function has no episode labels."""
    release = defaultdict(list)
    for k,w,_,_,bad,score,_,flag in notices:
        if flag:
            release[w+lag].append((k,w,score))
    seen = Counter()
    pending = defaultdict(list)
    history = []
    for week in range(1,9):
        for key,w,v in release[week]:
            pending[key].append((w,v))
        def priority(k):
            signals = pending[k]
            return (seen[k] if policy=='fewest' else 0,signals[0][0],-max(v for w,v in signals),k)
        queue = sorted(pending,key=priority)
        for i,key in enumerate(queue):
            history.append((week,key,tuple(pending[key]),seen[key],i+1,i<slots))
        for k in queue[:slots]:
            seen[k]+=1
            del pending[k]
    return history,len(pending),sum(len(release[t]) for t in release if t>8)


def hindsight(notices,context,slots,lag):
    """Independent episode-to-week assignments, with voluntary idle slots permitted."""
    allowed = {}
    for k,w,_,_,_,_,_,flag in notices:
        start,end = context[k]
        if flag and start<=w<=end and w+lag<=end:
            allowed.setdefault(k,set()).update((u,t) for u in range(w+lag,end+1) for t in range(slots))
    occupied = {}
    def place(k,checked):
        for slot in sorted(allowed[k]):
            if slot in checked:
                continue
            checked.add(slot)
            if slot not in occupied or place(occupied[slot],checked):
                occupied[slot]=k
                return True
        return False
    return sum(place(k,set()) for k in sorted(allowed))


def assess(events,context):
    hits = {}
    reviews = outside = repeats = 0
    for week,k,signals,n_previous,_,used in events:
        if not used:
            continue
        reviews+=1
        repeats+=int(n_previous>0)
        first,last = context[k]
        if first<=week<=last and any(first<=w<=last for w,v in signals):
            hits.setdefault(k,week-first)
        else:
            outside+=1
    return hits,reviews,outside,repeats


def study():
    points,windows = data()
    prior(points,windows)
    out,log = [],[]
    all_episodes = {k for k,w in windows.items() if w!=(0,0)}
    for view,rule,slots,lag,priority in product(('count','rate'),('spike','persistent','either'),
                                               (1,2,8),(0,1),('oldest','fewest')):
        fields = dict(view=view,trigger=rule,slots=slots,report_lag=lag,priority=priority)
        recorded = alerts(points,view,rule)
        history,pending,transit = operational(recorded,slots,lag,priority)
        hits,reviewed,outside,repeat = assess(history,windows)
        bound = hindsight(recorded,windows,slots,lag)
        check(len(hits)<=bound<=5,'Board upper bound')
        out.append(dict(**fields,detected=len(hits),missed=5-len(hits),ceiling=bound,
                        policy_gap=bound-len(hits),reviews=reviewed,repeat_reviews=repeat,
                        outside=outside,first_lag_sum_weeks=sum(hits.values()),pending_series=pending,
                        transit_notices=transit,exceptions=sum(bad for _,_,_,_,bad,*_ in recorded),
                        missed_ids=' '.join(sorted(all_episodes-hits.keys()))))
        for week,key,signals,earlier,rank,reviewed in history:
            a,b=windows[key]
            log.append(dict(**fields,week=week,series=key,trigger_weeks=' '.join(str(w) for w,v in signals),
                            peak=str(max(v for w,v in signals)),prior_reviews=earlier,position=rank,
                            decision='review' if reviewed else 'carry',retrospective_hit=int(reviewed and
                            a<=week<=b and any(a<=w<=b for w,v in signals))))
    return out,log
