"""Private documentary comparison. Binary marks only. No real requests or records."""
from collections import defaultdict
from datetime import date
from decimal import Decimal
from itertools import product,combinations
from pathlib import Path
import csv,hashlib,sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CROSS=HERE.parent/'crosswalk'
FEE=HERE.parent/'fee_alignment'
SIDES=('VHA','Helsinki')

def read(p):
    with p.open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))
def verify(ok,key):
    if not ok:
        raise ValueError(key)
def frozen():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        value,key=line.split('  ',1)
        verify(hashlib.sha256((HERE/key).read_bytes()).hexdigest()==value,key)

def controls():
    raw=read(ROOT/'comparison/GH-01/inputs/routes.csv')
    original=read(ROOT/'comparison/results/GH-01.csv')
    verify(original==read(ROOT/'labs/GH-01/comparison.csv'),'lab copy')
    old={r['setting']:list(map(int,list(r.values())[1:])) for r in original}
    mapping={'US-B':['Medicare','practice','clinic'],'FI-county':['state','county','clinic']}
    for scope in ('base','include capital'):
        if scope=='include capital':
            mapping['FI-capital']=['state','city','clinic']
        for r in raw:
            code,kind,*given=r.values()
            bad=[int(x!=y) for x,y in zip(given,mapping.get(kind,given))]
            verify(old.pop(code+' '+scope)==[sum(bad),int(kind not in mapping),*bad],code)
    verify(not old,'old rows')
    scope=read(CROSS/'scope.csv')
    prior=read(CROSS/'results/GH-01.csv')
    support=read(CROSS/'results/support.csv')
    detail={tuple(r.values())[:3]:list(r.values())[3:] for r in support}
    for r in prior:
        gate,omit,*totals=r.values()
        levels={'strict':['direct'],'process':['direct','process'],'broad':['direct','process','context']}[gate]
        counter=[]
        for field in ['route','fallback','organizer','review','funding']:
            items=[j for j in scope if j['field']==field and j['level'] in levels and
                   omit not in [j['document'],j['site']]]
            docs=[' '.join(sorted(j['document'] for j in items if j['site']==s)) for s in ('VA','Helsinki')]
            both,one=all(docs),sum(bool(d) for d in docs)==1
            weak=both and len({j['site'] for j in items if j['level']=='direct'})<2
            score=tuple(map(int,(both,one,weak)))
            verify(detail.pop((gate,omit,field))==docs+list(map(str,score)),(gate,omit,field))
            counter.append(score)
        verify(list(map(sum,zip(*counter)))==list(map(int,totals)),gate)
    verify(not detail,'unused evidence')
    week=read(FEE/'results/week.csv')
    entries=defaultdict(list)
    for r in week:
        entries[tuple(r.values())[1:5]].append(r)
    summaries=read(FEE/'results/F03.csv')
    for r in summaries:
        k=tuple(r.values())[:4]
        group=entries.pop(k)
        verify(len(group)==5 and len({e['weekday'] for e in group})==5,k)
        def total(field):
            xs=[int(v[field]) for v in group if v[field]]
            return str(sum(xs)) if xs else ''
        verify(list(r.values())[4:]==['5']+[total(f) for f in
                   ('paired','hel_start_ok','va_start_ok','hel_after_ok','va_after_ok','discordant')],k)
    verify(not entries,'extra weeks')
    editions=read(FEE/'inputs/editions.csv')
    def price(day):
        return max((r['starts'],int(r['amount_cents'])) for r in editions if r['starts']<=day)[1]
    tags=read(FEE/'results/events.csv')
    for r in tags:
        dates=tuple(r.values())[:4]
        x=list(map(price,dates))
        expect=x+[min(x),max(x),len(set(x)),int(min(x)!=max(x))]+[int(a!=b) for a,b in zip(x,x[1:])]
        verify(expect==list(map(int,list(r.values())[4:])),dates)
    pages={r['page']:int(r['amount_cents']) for r in read(FEE/'inputs/displays.csv')}
    displays=read(FEE/'results/displays.csv')
    for r in displays:
        day,name,*values=r.values()
        y=price(day)
        x=pages.get(name,y)
        verify([x,y,x-y]==list(map(int,values)),day)
    return [dict(test=t,checked=len(s),differences=0) for t,s in [
        ('GH-01 and lab copy',original),('support summaries',prior),('support evidence',support),
        ('five-day groups',summaries),('weekdays used to reaggregate',week),
        ('edition tags',tags),('display checks',displays)]]

def marks(indices):
    return ''.join(sorted(indices))
def subsets(s):
    for n in range(len(s)+1):
        for fields in combinations(sorted(s),n):
            yield frozenset(fields)
def frame(data,level,identity):
    omit=set('HI' if identity=='shared' else 'B')
    if level=='entry':
        omit.add('G')
    return tuple(frozenset(j['code'] for j in data if j[site]=='1' and j['code'] not in omit) for site in SIDES)

def assess():
    data=read(HERE/'cues.csv')
    results=[]
    budget=[]
    collisions=[]
    single=[]
    for level,identity in product(('entry','supplement'),('shared','split')):
        prefix=dict(scope=level,identity=identity)
        va,he=frame(data,level,identity)
        allcodes=va|he
        common=va&he
        profiles=list(subsets(allcodes))
        status=[(p,va<=p,he<=p) for p in profiles]
        for p,a,b in status:
            collisions.append(dict(**prefix,marks=marks(p),vha_complete=int(a),helsinki_complete=int(b),conflict=int(a!=b)))
        discord=sum(a!=b for p,a,b in status)
        def score(qv,qh):
            passed=held=0
            for p,va_ok,he_ok in status:
                for actual,rule in [(va_ok,qv),(he_ok,qh)]:
                    passed+=(not actual and rule<=p)
                    held+=(actual and not rule<=p)
            return passed,held
        complete=sum(a+b for p,a,b in status)
        schemes={'intersection':(common,common),'union':(allcodes,allcodes),'routed':(va,he),
                 'vha_only':(va,va),'helsinki_only':(he,he),'both_swapped':(he,va)}
        for rule,(qv,qh) in schemes.items():
            unsafe,unneeded=score(qv,qh)
            results.append(dict(**prefix,rule=rule,vha_checks=marks(qv),helsinki_checks=marks(qh),
                   checklist_width=max(len(qv),len(qh)),profiles=2*len(profiles),complete=complete,
                   unsupported=unsafe,excess_holds=unneeded,errors=unsafe+unneeded,blind_lower_bound=discord))
            for site,required,applied in zip(SIDES,(va,he),(qv,qh)):
                for miss in ['none',*sorted(required)]:
                    present=required-{miss}
                    single.append(dict(**prefix,rule=rule,service=site,omission=miss,
                              marked=marks(present),complete=int(required<=present),
                              passed=int(applied<=present),error=int((required<=present)!=(applied<=present))))
        choices=[]
        for mask in profiles:
            a,b=score(mask,mask)
            choices.append((a+b,a,len(mask),marks(mask)))
        for cap in range(len(allcodes)+1):
            candidates=[j for j in choices if j[2]<=cap]
            errors,unsafe,n,selected=min(candidates)
            budget.append(dict(**prefix,max_checks=cap,cards=len(candidates),best=selected,checks=n,
                       minimum_errors=errors,unsupported=unsafe,excess_holds=errors-unsafe,
                       ties=sum(z[0]==errors for z in candidates),blind_lower_bound=discord))
        verify(min(choices)[0]==discord,'unattained conflict bound')
    return results,budget,collisions,single

def ages():
    day=date(2027,1,1)
    entries={r['site']:(day-date.fromisoformat(r['date'])).days for r in read(HERE/'authority.csv') if r['scope']=='entry'}
    verify(set(entries)==set(SIDES) and min(entries.values())>=0,'entry age')
    v,w=frame(read(HERE/'cues.csv'),'entry','shared')
    denominator=2*2**len(v|w)
    u,h=entries['VHA'],entries['Helsinki']
    bounds={30,60,90,120,180,365,u-1,u,h-1,h}
    data=[]
    for cap in sorted(bounds):
        data.append(dict(index_date=day.isoformat(),max_age_days=cap,vha_age=u,helsinki_age=h,
                 vha_admitted=int(u<=cap),helsinki_admitted=int(h<=cap),
                 pair_count=int(max(u,h)<=cap),entry_profiles=denominator if max(u,h)<=cap else ''))
    return data

def fractions():
    src={(j['study'],j['item']):int(Decimal(j['count'])) for j in read(HERE/'public_counts.csv')}
    us=lambda key:src['Lam',key]
    fi=lambda key:src['Kujala',key]
    verify(us('answered')==us('contact')+us('no_contact') and us('serious')==us('answered')+us('missing'),'branch')
    items=[('Lam','abstract',us('contact'),us('serious'),us('printed_pct'),0),
           ('Lam','item',us('contact'),us('answered'),us('printed_pct'),0),
           ('Lam','all_missing_no',us('contact'),us('serious'),None,0),
           ('Lam','all_missing_yes',us('contact')+us('missing'),us('serious'),None,0),
           ('Kujala','table_mentions',fi('correction_theme'),fi('mentions'),fi('printed_pct'),1)]
    out=[]
    for name,case,n,d,reported,places in items:
        pct=Decimal(n*100)/Decimal(d)
        out.append(dict(study=name,basis=case,numerator=n,denominator=d,percent=round(pct,4),
                  reported_percent=reported if reported is not None else '',
                  agrees_at_printed_precision=int(round(pct,places)==reported) if reported is not None else ''))
    return out

def save(folder):
    frozen()
    prior=controls()
    result,budget,collision,single=assess()
    data=dict(controls=prior,comparison=result,budgets=budget,profiles=collision,omissions=single,recency=ages(),denominators=fractions())
    folder.mkdir(parents=True,exist_ok=True)
    for name,values in data.items():
        with (folder/(name+'.csv')).open('w',newline='',encoding='utf-8') as fp:
            w=csv.DictWriter(fp,fieldnames=list(values[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(values)
    return {name:len(rows) for name,rows in data.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'))
