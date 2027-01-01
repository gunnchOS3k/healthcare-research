"""Schedule review work independently of documentary coverage."""
from itertools import product,combinations
from common import source,put,confirm

ROLES = ('Data','Design','Desk')
DAYS = (7,14,21,28)
DEFECTS = ('test_missing','test_short','owner_missing','date_gap')


def matrix(owners,verification,limit):
    inventory = source('DH-05/features.csv')
    index = {r['id']:r for r in inventory}
    if len(index)!=len(inventory):
        raise ValueError('duplicate inventory')
    for patch in source('DH-05/changes.csv'):
        if {'ownership':owners,'verification':verification}[patch['batch']]:
            index[patch['id']].update({k:v for k,v in patch.items() if v and k not in ('id','batch')})
    scripts = set()
    for row in inventory:
        n = int(row['required'] or 0)
        done = int(row['passed'] or 0)
        if not 0<=done<=n or row['script'] in scripts:
            raise ValueError('script or count')
        if row['script']:
            scripts.add(row['script'])
        known = bool(row['acceptance'] and row['script'] and n)
        flags = (not known,known and done<n,not row['owner'],not 1<=int(row['check_day'] or 0)<=limit)
        yield row,tuple(int(v) for v in flags)


def control():
    summary,trace = [],[]
    for a,b,t in product((0,1),(0,1),(30,14)):
        name = f'owners {a} verification {b} day {t}'
        rows = list(matrix(a,b,t))
        trace.extend((name,*r.values(),*flags,int(not any(flags))) for r,flags in rows)
        summary.append((name,sum(not any(f) for r,f in rows),
                        *(sum(flags[i] for r,flags in rows) for i in range(4))))
    return [confirm('DH-05',summary),confirm('DH-05-trace',trace)]


def need(jobs,routing):
    # When work is divisible into indivisible unit checks with common release at day one,
    # cumulative demand before every deadline suffices.
    required = 0
    for owner in (ROLES if routing=='owner' else ('all',)):
        group = [r for r in jobs if owner=='all' or r['owner']==owner]
        for due in {int(r['check_day']) for r in group}:
            slots = sum(d<=due for d in DAYS)*(3 if owner=='all' else 1)
            if slots==0:
                raise ValueError('No checkpoint before due date')
            cases = sum(int(r['required']) for r in group if int(r['check_day'])<=due)
            required = max(required,(cases+slots-1)//slots)
    return required


def pick(eligible,c,routing):
    for n in reversed(range(len(eligible)+1)):
        matches = [s for s in combinations(eligible,n) if need(s,routing)<=c]
        if matches:
            return min(matches,key=lambda s:(-sum(int(r['required']) for r in s),
                                               sorted(r['id'] for r in s)))


def allocate(selected,c,routing):
    available = {(d,role):c for d in DAYS for role in ROLES}
    for row in sorted(selected,key=lambda r:(int(r['check_day']),r['id'])):
        left = int(row['required'])
        for (d,role),capacity in available.items():
            if d>int(row['check_day']) or (routing=='owner' and role!=row['owner']):
                continue
            count = min(capacity,left)
            if count:
                available[d,role] -= count
                left -= count
                yield row['id'],row['owner'],int(row['check_day']),d,role,count
        if left:
            raise ValueError('Infeasible job set')


def run(out):
    plans,trace,slots = [],[],[]
    for key in product((0,1),(0,1),(14,30),(4,6,8,12),('owner','pool')):
        a,b,t,c,routing = key
        rows = list(matrix(a,b,t))
        eligible = [r for r,f in rows if not any(f)]
        chosen = pick(eligible,c,routing)
        scheduled = list(allocate(chosen,c,routing))
        slots.extend((*key,*s) for s in scheduled)
        ids = '+'.join(r['id'] for r in chosen) or 'none'
        n = sum(int(r['required']) for r in chosen)
        plans.append((*key,len(eligible),len(chosen),len(eligible)-len(chosen),6-len(chosen),
                      n,need(eligible,routing),ids,sum(s[-1] for s in scheduled if s[1]!=s[4])))
        for r,f in rows:
            defects = '+'.join(k for k,x in zip(DEFECTS,f) if x)
            days = [s[3] for s in scheduled if s[0]==r['id']]
            status = defects or ('scheduled' if days else 'capacity')
            trace.append((*key,*r.values(),int(not any(f)),int(bool(days)),max(days,default=''),status))
    prefix = 'owners verification limit capacity routing '
    put(out,'DH-05',prefix+'traceable scheduled capacity_misses total_open cases min_capacity selected delegated',plans)
    put(out,'matrix',prefix+'id stakeholder request acceptance script required passed owner check_day '
        'traceable scheduled last_day status',trace)
    put(out,'assignments',prefix+'id owner due day executor cases',slots)
