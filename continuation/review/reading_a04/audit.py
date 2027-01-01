"""Fictional A04 counts only. No participant-level tables, file changes or network access."""
import csv
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib
from itertools import product
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIG = HERE.parents[2] / 'projects/HW-01'
ORDER = ('NL','NH','SL','SH')
SIGN = (-1,1,-1,1)


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def load(path):
    with (HERE / path).open(newline='') as inp:
        return list(csv.DictReader(inp))


def fmt(a):
    if isinstance(a,F):
        return f'{float(a):.6f}'
    return a


def output(folder, name, rows):
    with (folder / (name + '.csv')).open('x',newline='') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows({k:fmt(v) for k,v in row.items()} for row in rows)


@dataclass(frozen=True)
class Cell:
    n: int
    v: int
    r: int
    y: int

    @property
    def m(self):
        return self.n - self.r


def inputs():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, path = line.split('  ',1)
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==digest, path)
    raw = load(ORIG/'cohorts.csv')
    rows = {(r['unit'],r['weekly_overtime']):Cell(*(int(r[k]) for k in
            ['staff','voluntary_exits_90d','respondents','reported_exhaustion'])) for r in raw}
    check(len(rows)==len(raw)==4,'cell keys')
    return [rows[key] for key in product(('North','South'),('0-4','5+'))]


def totals(cells):
    return Cell(*(sum(getattr(c,x) for c in cells) for x in ('n','v','r','y')))


def std(fracs):
    return 50*sum(a*s for a,s in zip(fracs,SIGN))


def gap(pairs):
    # Pairs in NL, NH, SL, SH order. Input fractions, output percentage points.
    return (std([p[0 if s>0 else 1] for p,s in zip(pairs,SIGN)]),
            std([p[1 if s>0 else 0] for p,s in zip(pairs,SIGN)]))


def prior(cells):
    log = []
    def verify(name, table, expected, keys):
        seen = set()
        for r in table:
            key = tuple(r[k] for k in keys)
            check(key not in seen,'duplicate '+name)
            seen.add(key)
            for k, val in expected[key].items():
                if isinstance(val, str):
                    check(val == r[k], name+str(key)+k)
                else:
                    check(abs(F(r[k])-val) <= F(1,2000000), name+str(key)+k)
        check(seen==expected.keys(), name)
        log.append(dict(source=name, rows=len(seen), values=sum(len(d) for d in expected.values())))
    def orig(file, table, *keys):
        verify(file, load(ORIG/'results'/(file+'.csv')), table, keys)
    pooled = [totals(cells[i::2]) for i in (0,1)]
    summaries = {}
    for i,c in enumerate(cells+pooled):
        summaries[('North','South','Pooled')[i//2],('0-4','5+')[i%2]] = dict(
            staff=c.n,exits=c.v,exit_pct=F(100*c.v,c.n),respondents=c.r,yes=c.y,missing=c.m,
            response_pct=F(100*c.r,c.n),respondent_yes_pct=F(100*c.y,c.r),
            low_pct=F(100*c.y,c.n),high_pct=F(100*(c.y+c.m),c.n))
    orig('cohorts_summary',summaries,'unit','weekly_overtime')
    def mix(t,b):
        a, z = cells[b::2]
        return t*F(a.v,a.n) + (100-t)*F(z.v,z.n)
    weights = range(0,101,10)
    common = {(str(t),):dict(low_exit_pct=mix(t,0),high_exit_pct=mix(t,1),
                difference_pp=mix(t,1)-mix(t,0)) for t in weights}
    orig('common_mix',common,'north_pct')
    shifts = {}
    for d,a,b in product((-1,0,1),weights,weights):
        lo, hi = mix(a,0), mix(b,0)+d
        shifts[str(d),str(a),str(b)] = dict(low_exit_pct=lo,high_exit_pct=hi,
            difference_pp=hi-lo, reversal=str((hi-lo)*d<0))
    orig('exit_grid',shifts,'within_pp','north_low_pct','north_high_pct')
    responses = {}
    low,high = pooled
    for x in range(low.m+1):
        base = F(low.y+x,low.n)
        differences = [F(high.y+j,high.n)-base for j in range(high.m+1)]
        responses[str(x),] = dict(low_yes_pct=100*base,
            high_tie_yes=str(differences.index(0)) if 0 in differences else '',
            negative=sum(v<0 for v in differences),zero=differences.count(0),
            positive=sum(v>0 for v in differences))
    orig('response_grid',responses,'low_missing_yes')
    scenarios = {}
    for lo,hi,d in product(('1','0.5','2'),('1','0.5','2'),(0,-5,5)):
        by = [0,0]
        for i,c in enumerate(cells):
            b = i%2
            p = F(c.y,c.r)+b*F(d,100)
            odds = p*F((lo,hi)[b])/(1-p)
            by[b] += F(50,c.n)*(c.r*p+c.m*odds/(1+odds))
        scenarios[f'low odds x{lo} high x{hi} shift {d} pp',] = dict(
            low_pct=by[0],high_pct=by[1],exhaustion_gap_pp=by[1]-by[0],
            exit_gap_pp=mix(50,1)-mix(50,0),low_exit_pct=mix(50,0),high_exit_pct=mix(50,1))
    verify('labs/HW-01', load('../../labs/HW-01/comparison.csv'),scenarios,['setting'])
    bounds = {}
    for name,c in zip(['North 0-4','North 5+','South 0-4','South 5+','all staff'],
                      cells+[totals(cells)]):
        check(c.v <= min(c.y,c.r-c.y), 'extremes infeasible')
        bounds[name,] = dict(lower_pp=F(-100*c.v,c.r-c.y),upper_pp=F(100*c.v,c.y),
                             low_affirmative=c.y+c.m,low_joint=0,high_affirmative=c.y,high_joint=c.v)
    bounds['equal stratum weights',] = {k:sum(b[k] for b in list(bounds.values())[:4])/4
                                      for k in ('lower_pp','upper_pp')}
    verify('workforce', load('../workforce/results/bounds.csv'),bounds,['stratum'])
    pooled_gap = 100*(F(high.v,high.n)-F(low.v,low.n))
    verify('retention_overlap, no transfers',
           [r for r in load('../retention_overlap/results/A04.csv') if r['per_unit']=='0'],
           {(str(t),):dict(employer_std_pp=mix(t,1)-mix(t,0),employer_pool_pp=pooled_gap,
                           job_min_pp=mix(t,1)-mix(t,0),job_max_pp=mix(t,1)-mix(t,0))
            for t in (25,50,75)},['north_pct'])
    verify('reading_g14, 50:50', [r for r in load('../reading_g14/results/exposure.csv')
           if r['population']=='50:50'],{('50:50',):dict(low_risk_pct=mix(50,0),
           high_risk_pct=mix(50,1),risk_gap_pp=mix(50,1)-mix(50,0))},['population'])
    return log


def external():
    groups = {}
    for r in load('public.csv'):
        g = groups.setdefault((r['source'],r['group'],r['period']),{})
        check(r['measure'] not in g, 'aggregate')
        g[r['measure']] = F(r['value'])
    result = []
    for (src,name,period), r in groups.items():
        if src=='Rhodes':
            value = F(100*r['responded'],r['invited'])
            check(r['responded']+r['nonresponse']==r['invited'], 'sample')
            check(round(value,1 if name=='physicians' else 0)==r['reported_response'],'rounding')
            metric = 'responded_pct'
        else:
            check(r['quits']+r['layoffs_discharges']+r['other']==r['separations'], 'account')
            value = r['separations']-r['quits']
            metric = 'nonquit_thousands'
        result.append(dict(source=src,group=name,period=period,measure=metric,value=value))
    name = 'health_care_and_social_assistance'
    for field in ('quits','layoffs_discharges','other','separations'):
        delta = groups['BLS',name,'2025-11p'][field]-groups['BLS',name,'2025-10'][field]
        result.append(dict(source='BLS',group=name,period='Nov_prelim_minus_Oct_2025',
                           measure=field+'_thousands',value=delta))
    return result


def rr_allowed(c, total, missing):
    return (total-missing)*c.m <= missing*c.r <= 3*(total-missing)*c.m


def target_count(c, total, target):
    ideal = F(total*target*c.m,c.r+target*c.m)
    x = math.floor(ideal+F(1,2))
    check(0 <= x <= c.m and 0 <= total-x <= c.r,'target outside margins')
    return x


def support(c, total, x, restricted):
    check(0 <= x <= c.m and 0 <= total-x <= c.r and total >= c.v,'bad margins')
    return [v for v in range(max(0,x-(total-c.v)),min(c.v,x)+1)
            if not restricted or rr_allowed(c,c.v,v)]


def item(c, total, missing):
    # Extrapolate conditional means, leaving empty groups unsupported.
    e = total-missing
    s = c.r-e
    def endpoint(h, upper):
        extra = sum(F(a*b,n) if n else b*upper for a,b,n in
                    [(h,missing,e), (c.y-h,c.m-missing,s)])
        return (c.y+extra)/c.n
    low, high = max(0,c.y-s), min(c.y,e)
    return min(endpoint(h,0) for h in (low,high)), max(endpoint(h,1) for h in (low,high))


def classify(a,b):
    if a>0:
        return 'positive'
    if b<0:
        return 'negative'
    if a==b==0:
        return 'tie'
    return 'unresolved'


def voluntary(cells, totals_, absent, restricted):
    options = [support(c,t,x,restricted) for c,t,x in zip(cells,totals_,absent)]
    if not all(options):
        return dict(assignments=0,lower_pp='',upper_pp='',direction='infeasible'), options
    limits = [(F(c.v-max(v),c.r),F(c.v-min(v),c.r)) for c,v in zip(cells,options)]
    a,b = gap(limits)
    return dict(assignments=math.prod(map(len,options)),lower_pp=a,upper_pp=b,
                direction=classify(a,b)), options


def scenario(cells,k,d):
    other = [k*c.n//100+d*s for c,s in zip(cells,SIGN)]
    check(min(other)>=0 and all(c.n%100==0 for c in cells),'other')
    return [c.v+o for c,o in zip(cells,other)]


def pool(cells, events):
    return 100*(F(sum(events[1::2]), sum(c.n for c in cells[1::2]))
                -F(sum(events[::2]),sum(c.n for c in cells[::2])))


def respondent_gap(cells,totals_,absent):
    return std([F(t-x,c.r) for c,t,x in zip(cells,totals_,absent)])


def worlds(cells):
    detail, overview, entire, witness, envelope = [], [], [], [], []
    voluntary_counts = [c.v for c in cells]
    vbench = std([F(c.v,c.n) for c in cells])
    raw_bounds = gap([(F(c.y,c.n), F(c.y+c.m,c.n)) for c in cells])
    for k in range(5):
        for d in range(-k,k+1):
            total = scenario(cells,k,d)
            allgap = std([F(t,c.n) for c,t in zip(cells,total)])
            for target in (F(1,2),F(1),F(2),F(3),F(10)):
                setting = dict(other_pct=k, shift_each_unit=d, target_rr=str(target))
                x = [target_count(c,t,target) for c,t in zip(cells,total)]
                cond = gap([item(c,t,b) for c,t,b in zip(cells,total,x)])
                for name,c,t,b in zip(ORDER,cells,total,x):
                    detail.append(dict(**setting,cell=name,staff=c.n,respondents=c.r,known_yes=c.y,
                        voluntary=c.v,other=t-c.v,respondent_all=t-b,nonrespondent_all=b,
                        realized_rr=F(b*c.r,(t-b)*c.m) if t>b else 'undefined'))
                for restricted in (False,True):
                    bounds, options = voluntary(cells,total,x,restricted)
                    rule = 'one_to_three' if restricted else 'free'
                    overview.append(dict(**setting,voluntary_rr=rule,voluntary_pool_pp=pool(cells,voluntary_counts),
                        voluntary_std_pp=vbench,all_pool_pp=pool(cells,total),all_std_pp=allgap,
                        all_respondent_std_pp=respondent_gap(cells,total,x),**bounds,
                        raw_item_low_pp=raw_bounds[0],raw_item_high_pp=raw_bounds[1],
                        conditional_item_low_pp=cond[0],conditional_item_high_pp=cond[1]))
                    if (k,d,target)!=(2,0,2):
                        continue
                    assignments = []
                    for u in product(*options):
                        diff = respondent_gap(cells,voluntary_counts,u)
                        entire.append(dict(voluntary_rr=rule,**dict(zip(ORDER,u)),gap_pp=diff))
                        assignments.append((diff,u))
                    for label, (diff,u) in zip(('lower','upper'),(min(assignments),max(assignments))):
                        check(diff==bounds[label+'_pp'], 'attainment')
                        for name,c,t,b,v in zip(ORDER,cells,total,x,u):
                            witness.append(dict(voluntary_rr=rule,end=label,cell=name,
                                respondents=c.r,nonrespondents=c.m,
                                respondent_voluntary=c.v-v,respondent_other=t-b-c.v+v,
                                nonrespondent_voluntary=v,nonrespondent_other=b-v,
                                voluntary_ratio=F(v*c.r,(c.v-v)*c.m) if c.v!=v else 'undefined',
                                gap_pp=diff))
    main = scenario(cells,2,0)
    admissible = [[x for x in range(t+1) if x<=c.m and t-x<=c.r and rr_allowed(c,t,x)]
                   for c,t in zip(cells,main)]
    for missing in product(*admissible):
        info, _ = voluntary(cells,main,missing,True)
        envelope.append(dict(**dict(zip(ORDER,missing)),
                        all_respondent_std_pp=respondent_gap(cells,main,missing),**info))
    return dict(scenarios=overview,margins=detail,main_assignments=entire,
                witnesses=witness,ratio_envelope=envelope)


def run(folder):
    cells = inputs()
    tables = dict(prior=prior(cells), external=external(), **worlds(cells))
    folder = Path(folder).resolve()
    check(HERE in folder.parents, 'choose a fresh local subdirectory')
    folder.mkdir()
    for name, table in tables.items():
        output(folder,name,table)


if __name__ == '__main__':
    run(sys.argv[1])
