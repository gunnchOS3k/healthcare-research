"""Distinct evening area-hour coverage under single and shared disruptions."""
from itertools import combinations,product
from common import confirm, put, source

ZONES = ('River','Hill','Park')
BUDGETS = (240,300,450,510,540,750)
STRESS = ('listed','provider','closure','both')


def fixtures(end):
    prices = {r['provider']:int(r['usd']) for r in source('HS-04','partners')}
    slots = {n:set() for n in ['Current',*prices]}
    for r in source('HS-04','calendar'):
        slots[r['provider']].update((r['zone'],r['day'],h)
                                     for h in range(int(r['start']),min(end,int(r['end']))))
    target = [z for z in ZONES if count(slots['Current'],z)<=1]
    return prices,slots,target


def count(slots,zone):
    return sum(z==zone for z,d,h in slots)


def all_plans(prices):
    for n in range(len(prices)+1):
        yield from combinations(sorted(prices),n)


def effective(plan,slots,missing='',closed=False):
    offers = {s for partner in plan if partner!=missing for s in slots[partner]
              if not (closed and s[1]=='Tue' and s[2]>=19)}
    return offers-slots['Current']


def control():
    offers,area,choices = [],[],[]
    for end in (21,20):
        prices,slots,target = fixtures(end)
        plans = []
        for plan in all_plans(prices):
            raw = set().union(*(slots[k] for k in plan))
            added = effective(plan,slots)
            gross = sum(len(slots[k]) for k in plan)
            counts = [count(added,z) for z in ZONES]
            name = '+'.join(plan) or 'None'
            row = (name,sum(prices[k] for k in plan),len(added),sum(count(added,z) for z in target),*counts)
            plans.append(row)
            offers.append((end,*row,gross,len(raw)-len(added),gross-len(raw)))
            area.extend((end,name,z,count(slots['Current'],z),n,int(z in target))
                        for z,n in zip(ZONES,counts))
        for budget,goal in product((240,300,510,750),('Total','Priority')):
            idx = 2 if goal=='Total' else 3
            p = min((r for r in plans if r[1]<=budget),key=lambda r:(-r[idx],-r[2],r[1],r[0]))
            name,price,n,priority,*zones = p
            label = f'End {end} USD {budget} {goal} pick {name}'
            choices.append((label,n,priority,price,*zones,*[int(k in name.split('+')) for k in sorted(prices)]))
    return [confirm('offers',offers),confirm('map',area),confirm('HS-04',choices)]


def options(end,stress):
    prices,slots,target = fixtures(end)
    for plan in all_plans(prices):
        name = '+'.join(plan) or 'None'
        price = sum(prices[n] for n in plan)
        absent = [''] + (list(plan) if stress in ('provider','both') else [])
        closures = [0,1] if stress in ('closure','both') else [0]
        states = []
        for missing,closure in product(absent,closures):
            new = effective(plan,slots,missing,closure)
            priority = sum(count(new,z) for z in target)
            states.append((missing or 'none',closure,len(new),priority,*[count(new,z) for z in ZONES]))
        worst = min(r[3] for r in states)
        zone_worst = [min(r[4+i] for r in states) for i,z in enumerate(ZONES) if z in target]
        rank = (-worst,-states[0][3],-states[0][2],price,name)
        record = (name,price,states[0][2],states[0][3],worst,*zone_worst,
                  round(price/worst,2) if worst else None)
        yield rank,record,states


def run(out):
    grid,trace,coverage = [],[],[]
    for end in (20,21):
        prices,slots,target = fixtures(end)
        if target != ['Hill','Park']:
            raise ValueError('Unexpected priority zones')
        for zone,day,hour in product(ZONES,('Mon','Tue'),range(17,end)):
            slot = zone,day,hour
            coverage.append((end,*slot,int(zone in target),
                             *[int(slot in slots[k]) for k in ['Current',*sorted(prices)]]))
        for stress in STRESS:
            plans = list(options(end,stress))
            for rank,rec,states in plans:
                trace.extend((end,stress,rec[0],*state) for state in states)
            for budget,floor in product(BUDGETS,(0,1)):
                prefix = end,budget,stress,floor
                allowed = [(rank,r) for rank,r,_ in plans if r[1]<=budget and min(r[5:7])>=floor]
                if allowed:
                    grid.append((*prefix,1,*min(allowed)[1]))
                else:
                    grid.append((*prefix,0,*([None]*8)))
    put(out,'HS-04','end_hour budget_usd stress zone_floor feasible plan cost_usd listed_hours listed_priority '
        'guaranteed_priority min_hill min_park usd_per_guaranteed',sorted(grid))
    put(out,'states','end_hour stress plan missing closure new_hours priority_hours River Hill Park',trace)
    put(out,'slot_map','end_hour zone day hour priority current Bridge East West',coverage)
