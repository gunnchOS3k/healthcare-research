"""C02. Read private scripted inputs, generate finite-grid diagnostics offline."""
from pathlib import Path
from functools import lru_cache
from itertools import combinations, product
from math import fsum,sqrt,cos,sin,pi
from collections import Counter
import csv, hashlib, sys

HERE=Path(__file__).resolve().parent
PILOT=HERE.parents[1]/'movement'
OLDER=HERE.parent/'movement_tasks/results'
BINS=range(1,80)
CASES=('none','drop0','drop1','drop2','drop3')
CLOCKS=(0,0.5,1,1.5)
EPS=1e-9
def read(p):
    with p.open(newline='') as fp:
        return list(csv.DictReader(fp))
def check(ok,tag):
    if not ok:
        raise ValueError(tag)
def before():
    for s in (HERE/'inputs.sha256').read_text().splitlines():
        digest,path=s.split('  ',1)
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==digest,path)

@lru_cache(None)
def unit(i):
    theta=2*pi*i/640
    if i in (0,160,320,480):
        return (1,1j,-1,-1j)[i//160]
    if i>320:
        return unit(640-i).conjugate()
    return complex(cos(theta),sin(theta))

def slots(spec,mask):
    r,s,z=spec
    ts=[]
    for j in range(32):
        if mask=='drop'+str(j%4):
            continue
        offset=1 if j%8==r else z if j%8==s else 0
        if r==-2: # historic odd-late reference
            offset=j%2
        ts.append((10*j+offset,10*j))
    return ts

def screen():
    rows=[]
    plans=list(product(combinations(range(8),2),(-1,1)))
    specs=[(r,s,z) for (r,s),z in plans]+[(-1,-1,0),(-2,-2,1)]
    for spec in specs:
        per=[]
        for mask in CASES:
            ts=slots(spec,mask)
            seq=[a for a,b in ts]
            scores=[abs(sum(unit((2*d*t)%640) for t in seq))**2/len(seq)**2 for d in range(1,159)]
            per.append((max(scores),fsum(x*x for x in scores)))
        (r,s,z)=spec
        rows.append(dict(r=r,s=s,direction=z,worst=round(max(v for v,q in per),10),
                         sum_worst=round(fsum(v for v,q in per),10),concentration=round(fsum(q for v,q in per),10),
                         **{name:round(x[0],10) for name,x in zip(CASES,per)}))
    def rank(row):
        vals=tuple(row.values())
        return vals[3:6]+vals[:3]
    trials=sorted(rows[:-2],key=rank)
    ties=sum(rank(r)[:3]==rank(trials[0])[:3] for r in trials)
    for n,r in enumerate(trials+rows[-2:]):
        r.update(rank=n+1 if n<56 else '',ties_for_first=ties if n<56 else '',selected=int(n==0))
    choices={'regular':specs[-2],'odd':specs[-1],'sparse':(2,6,1),'selected':tuple(trials[0].values())[:3]}
    return trials+rows[-2:], choices

def signals():
    data={}
    for row in read(PILOT/'WR-02/inputs/signals.csv'):
        key,t,y=row.values()
        seq=data.setdefault(key,[])
        check(int(t)==len(seq),'time order')
        seq.append(float(y))
    check(len(data)==40 and all(len(v)==320 for v in data.values()),'input length')
    return data

def mean_zero(y):
    m=fsum(y)/len(y)
    return tuple(v-m for v in y)
def dot(u,v):
    return fsum(a*b for a,b in zip(u,v))

@lru_cache(maxsize=90)
def waves(times):
    return tuple(tuple(unit(int(k*t*2)%640) for t in times) for k in BINS)

def projection(y,times,upper=79):
    v=mean_zero(y)
    powers=[round(abs(sum(a*b for a,b in zip(v,w)))**2,8) for w in waves(times)[:upper]]
    peak=max(powers)
    return tuple(i for i,x in enumerate(powers,1) if x==peak)

def candidates(peaks):
    return '|'.join(str(z/4) for z in peaks)

def previous_times(rate,pattern,gap,clock):
    indices=[]
    for j in range(rate*4):
        if (gap=='start' and j<rate) or (gap=='center' and rate<=j<3*rate) or (gap=='alternate' and j%2):
            continue
        t=80*j//rate
        shift=(pattern=='stagger' and j%2==1) or (pattern=='sparse' and j%4==2)
        indices.append((t+shift,t+shift if clock=='actual' else t))
    return tuple(zip(*indices))

def replay(data):
    predictions={}
    for rate in (8,16,40):
        for gap in ('none','start','center','alternate'):
            i,t=previous_times(rate,'regular',gap,'actual')
            predictions[f'{rate}-{gap}']={name:projection([y[j] for j in i],t,2*rate-1) for name,y in data.items()}
        for pat,gap,clock in product(('regular','stagger','sparse'),('none','center','alternate'),('actual','nominal')):
            i,t=previous_times(rate,pat,gap,clock)
            predictions[(str(rate),pat,gap,clock)]={name:projection([y[j] for j in i],t) for name,y in data.items()}
    return predictions

def controls(predictions,labels):
    old=read(PILOT/'results/WR-02.csv')
    check(old==read(HERE.parents[1]/'labs/WR-02/comparison.csv'),'pilot copy')
    detail={(r['setting'],r['trace']):list(map(float,list(r.values())[2:])) for r in read(PILOT/'results/frequency.csv')}
    for row in old:
        key,*fields=row.values()
        rate,gap=key.split('-')
        threshold=int(rate)/(4 if gap=='alternate' else 2)
        errors=[]
        for code,peaks in predictions.pop(key).items():
            y=labels[code]
            estimate=peaks[0]/4
            err=abs(estimate-y)
            errors.append(err)
            check(detail.pop((key,code))==[y,estimate,err],(key,code))
        n=sum(x<=.25 for x in errors)
        check(list(map(float,fields))==[40,n,2.5*n,sum(errors)/40,sum(f>threshold for f in labels.values())],key)
    summaries=read(OLDER/'WR-02.csv')
    cached={tuple(r.values())[:5]:list(r.values())[5:] for r in read(OLDER/'candidates.csv')}
    for row in summaries:
        key=tuple(row.values())[:4]
        nt=len(previous_times(int(key[0]),*key[1:])[0])
        count=Counter()
        for code,peaks in predictions.pop(key).items():
            y=labels[code]
            first=abs(peaks[0]/4-y)
            hit=any(abs(k/4-y)<=.25 for k in peaks)
            label='tie' if len(peaks)>1 else 'correct' if hit else 'error'
            count[label]+=1
            count['inside']+=int(label=='tie' and hit)
            count['first']+=int(first<=.25)
            count['err']+=first
            fields=cached.pop(key+(code,))
            check([float(fields[0]),int(fields[1]),int(fields[2]),fields[3],fields[4],int(fields[5]),float(fields[6])]==
                  [y,nt,len(peaks),candidates(peaks),label,int(hit),first],(key,code,fields,peaks))
        check(list(map(float,list(row.values())[4:]))==[nt,40,count['correct'],count['error'],count['tie'],
                   count['inside'],count['first'],count['err']/40],key)
    check(not predictions and not detail and not cached,'extra control rows')
    return [dict(control=key,checked=n,differences=0) for key,n in
           [('pilot plus lab',len(old)),('pilot traces',len(old)*40),('prior comparison',len(summaries)),
            ('prior candidate sets',len(summaries)*40)]]

@lru_cache(maxsize=65)
def spaces(times):
    result=[]
    for w in waves(times):
        basis=[]
        for v in (mean_zero([i.real for i in w]),mean_zero([i.imag for i in w])):
            for u in basis:
                a=dot(u,v)
                v=[x-a*b for x,b in zip(v,u)]
            size=sqrt(dot(v,v))
            if size>=1e-10:
                basis.append(tuple(x/size for x in v))
        result.append(basis)
    return result

def fit(y,times):
    v=mean_zero(y)
    total=dot(v,v)
    span=spaces(times)
    rms=[sqrt(max(0,total-sum(dot(v,b)**2 for b in basis))/len(v)) for basis in span]
    best,runner=sorted(rms)[:2]
    hits=tuple(i for i,d in enumerate(rms,1) if d<=best+EPS)
    return hits,len(span[hits[0]-1]),best,runner

def estimate(data,specs):
    raw={}
    for (name,spec),mask,scale in product(specs.items(),CASES,CLOCKS):
        indices=slots(spec,mask)
        times=tuple(t+(a-t)*scale for a,t in indices)
        batch={}
        for code,y in data.items():
            values=[y[i] for i,t in indices]
            batch[code]=(projection(values,times),*fit(values,times))
        raw[name,mask,scale]=batch
    return raw

def score(raw,labels,specs):
    summaries=[]
    traces=[]
    release=[]
    for (name,mask,scale),batch in raw.items():
        count=Counter()
        indices=slots(specs[name],mask)
        controls=dict(schedule=name,loss=mask,clock=scale)
        for code,(proj,peaks,rank,first,second) in batch.items():
            y=labels[code]
            for method,c in [('projection',proj),('fit',peaks)]:
                status='ties' if len(c)>1 else 'hits' if abs(c[0]/4-y)<=.25 else 'wrong'
                count[method+'_'+status]+=1
            count['deficient_unique']+=int(rank<2 and len(peaks)==1)
            traces.append(dict(**controls,trace=code,truth_hz=y,projected_hz=candidates(proj),fit_hz=candidates(peaks),
                      first_rank=rank,best_rms=f'{first:.10f}',second_rms=f'{second:.10f}'))
        summaries.append(dict(**controls,retained=len(indices),moved=sum(t!=a for t,a in indices),traces=len(batch),
               **{k:count[k] for k in ['projection_hits','projection_wrong','projection_ties','fit_hits',
                                     'fit_wrong','fit_ties','deficient_unique']}))
    for name,mask,clockset,noise in product(specs,CASES,('exact','three'),(0,.02,.05,.10)):
        kept=correct=0
        clocks=(1,) if clockset=='exact' else (.5,1,1.5)
        for code,y in labels.items():
            estimates=[raw[name,mask,c][code] for c in clocks]
            if not all(rank==2 and len(peaks)==1 and second-first>2*noise+EPS
                       for _,peaks,rank,first,second in estimates):
                continue
            if len({p for _,p,*rest in estimates})>1:
                continue
            kept+=1
            correct+=abs(estimates[0][1][0]/4-y)<=.25
        release.append(dict(schedule=name,loss=mask,clocks=clockset,extra_rms=noise,traces=40,
                             released=kept,correct=correct,wrong=kept-correct,held=40-kept))
    return summaries,traces,release

def explore_ties(plan,data):
    sets={}
    for row in plan:
        if row['rank'] and row['rank']<=row['ties_for_first']:
            spec=row['r'],row['s'],row['direction']
            for mask in CASES:
                times=tuple(a for a,b in slots(spec,mask))
                sets[spec,mask]={key:fit([y[t] for t in times],times) for key,y in data.items()}
    return sets

def audit_ties(sets,labels):
    rows=[]
    for ((r,s,z),mask),mapping in sets.items():
        hits=wrong=ties=released=errors=0
        for code,(peaks,rank,d1,d2) in mapping.items():
            if len(peaks)>1:
                ties+=1
                continue
            correct=abs(peaks[0]/4-labels[code])<=.25
            hits+=correct
            wrong+=not correct
            if rank==2 and d2-d1>.10+EPS:
                released+=1
                errors+=not correct
        rows.append(dict(r=r,s=s,direction=z,loss=mask,hits=hits,wrong=wrong,ties=ties,
                         released_005=released,errors_005=errors))
    return rows

def learner(spec,data):
    a,b=list(data.values())[:2]
    return [dict(slot=j,nominal_tick=t,actual_tick=u,signal_A=a[u],signal_B=b[u])
            for j,(u,t) in enumerate(slots(spec,'none'))]

def save(target):
    before()
    plan,specs=screen()
    data=signals()
    pilot=replay(data)
    raw=estimate(data,specs)
    extension=explore_ties(plan,data)
    labels={r['trace']:int(r['truth']) for r in read(PILOT/'WR-02/inputs/labels.csv')}
    check(data.keys()==labels.keys(),'label match')
    checks=controls(pilot,labels)
    summaries,detail,release=score(raw,labels,specs)
    outputs=dict(controls=checks,window=plan,comparison=summaries,traces=detail,releases=release,
                 tied_schedules=audit_ties(extension,labels),practice=learner(specs["selected"],data))
    target.mkdir(exist_ok=True,parents=True)
    for tag,rows in outputs.items():
        with (target/(tag+'.csv')).open('w',newline='') as fp:
            w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    return {k:len(v) for k,v in outputs.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'))
