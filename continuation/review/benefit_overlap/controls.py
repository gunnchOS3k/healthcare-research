"""Reconcile the retained public aggregate inputs and prior fictional plan calculations."""
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]/'projects'/'CP-02'
HIST = HERE.parents[1]/'extensions'/'people'/'results'
COUNTIES = ('18089','18127','18091')
BUDGETS = (60000,90000,120000)
FRAMES = tuple(product(('day','evening'),(20,30,45)))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(p):
    with p.open(newline='') as stream:
        return list(csv.DictReader(stream))


def index(p, field):
    rows = read(p)
    table = {r[field]:r for r in rows}
    check(len(rows)==len(table), 'Duplicate ' + field)
    return table


def subsets(keys):
    keys = tuple(sorted(keys))
    return [subset for n in range(len(keys)+1) for subset in combinations(keys,n)]


def name(keys):
    return '+'.join(keys) or 'none'


def histories():
    for row in (HERE/'design.sha256').read_text().splitlines():
        h,p = row.split()
        check(sha256((HERE/p).read_bytes()).hexdigest()==h,'Changed input ' + p)
    src = PROJECT/'tracts.csv'
    check(src.read_bytes()==(PROJECT.parent/'PH-01'/'tracts.csv').read_bytes()==
          (HERE.parents[1]/'community'/'vehicles.csv').read_bytes(), 'Vehicle inputs mismatch')
    origins = index(src,'GEO_ID')
    sites = index(PROJECT/'partners.csv','id')
    check(len(origins)==206 and set(sites)==set('ABCDE')|{'H1','H2','H3'},'Geography or candidate drift')
    n, x = {}, {}
    for k,r in origins.items():
        a,b = int(r['B08201_E001']), int(r['B08201_E002'])
        check(0<=b<=a and k[9:14] in COUNTIES,'Invalid household input')
        if a:
            n[k],x[k] = a,b
    check(len(x)==201 and sum(n.values())==307402 and sum(x.values())==18435,'Household totals')
    ids = {c:{k for k in n if k[9:14]==c} for c in COUNTIES}
    county_totals = {c:sum(x[k] for k in ids[c]) for c in COUNTIES}
    check(list(county_totals.values())==[14036,2320,2079],'County totals')
    raw_minutes = index(PROJECT/'results'/'minutes.csv','tract')
    check(raw_minutes.keys()==n.keys(),'Origin mismatch')
    minutes = {}
    for k in n:
        r = origins[k]
        for s,site in sites.items():
            east = 83*(float(r['lon'])-float(site['lon']))
            north = 111*(float(r['lat'])-float(site['lat']))
            t = 10+3.125*hypot(east,north)
            check(abs(t-float(raw_minutes[k][s]))<5.01e-9,'Stored minutes mismatch')
            minutes[k,s] = t

    def weight(keys):
        return sum(x[k] for k in keys)

    plans = {}
    opened = {}
    for win,cut in FRAMES:
        groups = {s:{k for k in n if minutes[k,s]<=cut} for s,r in sites.items() if r[win]=='1'}
        base = set().union(*(group for s,group in groups.items() if sites[s]['role']=='existing'))
        extra = {s:keys-base for s,keys in groups.items() if sites[s]['role']=='option'}
        plans[win,cut] = frame = {}
        for ids_plan in subsets(extra):
            cost = sum(int(sites[s]['cost_usd']) for s in ids_plan)
            distinct = set().union(*(extra[s] for s in ids_plan))
            added = weight(distinct)
            shares = [Fraction(100*weight((base|distinct)&ids[c]),county_totals[c]) for c in COUNTIES]
            frame[ids_plan] = dict(cost_usd=cost,base_no_vehicle=weight(base),added_no_vehicle=added,
                added_households=sum(n[k] for k in distinct),final_no_vehicle=weight(base)+added,
                duplicate_no_vehicle=sum(weight(extra[s]) for s in ids_plan)-added,
                per_10k=Fraction(10000*added,cost) if cost else 0,
                lake_pct=shares[0],porter_pct=shares[1],laporte_pct=shares[2],floor_pct=min(shares))
        opened[win,cut] = extra
    prior = read(PROJECT/'results'/'plans.csv')
    for row in prior:
        frame = plans[row['window'],int(row['cutoff_min'])]
        ids_plan = () if row['plan']=='none' else tuple(row['plan'].split('+'))
        for key,v in frame[ids_plan].items():
            check(abs(float(row[key] or 0)-float(v))<=5.01e-9,'Prior plan mismatch ' + key)
    winners = read(PROJECT/'results'/'decisions.csv')
    for row in winners:
        frame = plans[row['window'],int(row['cutoff_min'])]
        affordable = [p for p,r in frame.items() if r['cost_usd']<=int(row['budget_usd'])]
        def sortkey(p):
            r = frame[p]
            return -r[row['objective']],-r['added_no_vehicle'],r['cost_usd'],name(p)
        check(row['plan']==name(min(affordable,key=sortkey)),'Prior decision differs')
    offers = index(HIST/'offers.csv','setting')
    choices = index(HIST/'CP-02.csv','setting')
    for (win,cut),frame in plans.items():
        selection = []
        for p,entry in frame.items():
            if entry['cost_usd']>90000:
                continue
            retention = min((frame[tuple(q for q in p if q!=s)]['added_no_vehicle'] for s in p),default=0)
            vals = entry['added_no_vehicle'],retention,entry['cost_usd'],entry['duplicate_no_vehicle']
            k = f'{win} {cut} {name(p)}'
            check(vals==tuple(map(int,list(offers[k].values())[1:])),'Outage controls differ')
            selection.append((name(p),vals))
        for i,mode in enumerate(('nominal','outage')):
            label, vals = min(selection,key=lambda a:(-a[1][i],-a[1][0],a[1][2],a[0]))
            check(vals==tuple(map(int,list(choices[f'{win} {cut} {mode} {label}'].values())[1:])),
                  'Prior outage selection differs')
    check((len(prior),len(winners),len(offers),len(choices))==(144,72,78,12),'Incomplete controls')
    return plans,opened,x


if __name__=='__main__':
    histories()
    print('Matched 201 by 8 travel times, 144 plans, 72 decisions, 78 outage values and 12 outage decisions')
