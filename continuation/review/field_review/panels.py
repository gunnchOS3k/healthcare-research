"""Compare deterministic review policies and exact random audit expectations."""
from pathlib import Path
import csv,hashlib,itertools,sys,math
from collections import defaultdict,Counter
from fractions import Fraction as F
D=Path(__file__).resolve().parent
R=D.parent/'source_match/results'
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def save(p,rows):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def get():
    for line in (D/'frozen.sha256').read_text().splitlines():
        digest,f=line.split('  ',1)
        if hashlib.sha256((D/f).read_bytes()).hexdigest()!=digest:raise ValueError(f)
    panels=defaultdict(dict);locations={};counts=[];keys=set()
    def key(r):return r['series'],r['stream'],r['trial']
    for phase,cases,fields,n in [('development','cases','fields',102),('challenge','probes','probe_fields',21)]:
        calls=read(R/(cases+'.csv'))
        assert len({key(q) for q in calls})==len(calls)==n
        flat=read(R/(fields+'.csv'));index=defaultdict(dict)
        if phase=='development':assert [q for q in flat if q['changed']=='1']==read(R/'changes.csv')
        for q in flat:
            field=(q['path'],q['row'],q['field'])
            data=index[key(q)]
            assert field not in data and q['changed'] in ('0','1')
            data[field]=q['changed']=='1'
        for q in calls:
            ident=key(q);status=q['status']
            family='visit' if q['stream']=='visits' else 'motion'
            keys.add((phase,ident))
            diff=index.pop(ident,{})
            assert len(diff)==int(q['compared_fields']) and sum(diff.values())==int(q['changed_fields'])
            if status not in ('changed','equivalent'):
                assert not diff
            else:
                assert diff and any(diff.values())==(status=='changed')
                if family not in locations:locations[family]=frozenset(diff)
                assert set(diff)==locations[family]
                panels[family,phase][ident]=frozenset(k for k,v in diff.items() if v)
            counts.append(dict(phase=phase,family=family,series=ident[0],stream=ident[1],trial=ident[2],status=status,locations=len(diff),different=sum(diff.values())))
        assert not index
    assert len(keys)==123 and {k:len(v) for k,v in locations.items()}=={'visit':14,'motion':36}
    return panels,locations,counts

def chance(n,m,k):
    if not(0<=k<=n and 0<=m<=n):raise ValueError('inventory')
    return 1-F(math.comb(n-m,k),math.comb(n,k))
def score(records,subset):
    return sum(bool(b&subset) for b in records.values())
def candidates(locations,train,bundle):
    # A field never differing in development cannot improve primary detection.
    touched=set().union(*train.values())
    names=sorted({k[2] for k in touched})
    units=[frozenset(t for t in locations if t[2]==q) for q in names] if bundle else [frozenset([q]) for q in sorted(touched)]
    result=[]
    for bits in itertools.product((0,1),repeat=len(units)):
        take=frozenset().union(*(u for u,flag in zip(units,bits) if flag))
        result.append((-score(train,take),len(take),tuple(sorted(take))))
    return sorted(result)
def choices(plans,k):
    feasible=[p for p in plans if p[1]<=k]
    best=feasible[0][:2]
    return [frozenset(p[2]) for p in feasible if p[:2]==best]
def build(out):
    out.mkdir(exist_ok=True)
    panels,locations,counts=get()
    results=[];picks=[];flags=[]
    for family in ('visit','motion'):
        train,probe=(panels[family,q] for q in ('development','challenge'))
        fields=locations[family];n=len(fields)
        for mode in ['locations','names','full']:
            plans=candidates(fields,train,mode=='names') if mode!='full' else None
            for k in ([n] if mode=='full' else range(n+1)):
                tied=choices(plans,k) if plans else [fields]
                pick=tied[0]
                hits=[score(probe,x) for x in tied]
                row=dict(family=family,budget=k,rule=mode,used=len(pick),unused=k-len(pick),tied=len(tied),
                         development_cases=len(train),development_changed=sum(map(bool,train.values())),
                         development_found=score(train,pick),challenge_cases=len(probe),challenge_changed=sum(map(bool,probe.values())),
                         challenge_found=hits[0],tied_low=min(hits),tied_high=max(hits))
                for phase,records in [('development',train),('challenge',probe)]:
                    random=sum(chance(n,len(y),k) for y in records.values())
                    row[phase+'_random']=f'{float(random):.8f}'
                    row[phase+'_exact']=str(random)
                    for (s,v,t),failed in sorted(records.items()):
                        flags.append(dict(family=family,budget=k,rule=mode,phase=phase,series=s,stream=v,trial=t,
                                          changed=int(bool(failed)),detected=int(bool(failed&pick)),random_hit=str(chance(n,len(failed),k))))
                results.append(row)
                for i,p in enumerate(tied):
                    for path,r,field in sorted(p):
                        picks.append(dict(family=family,budget=k,rule=mode,choice=i+1,selected=int(i==0),path=path,row=r,field=field))
    for name,rows in [('comparisons',results),('choices',picks),('outcomes',flags),('inventory',counts)]:save(out/(name+'.csv'),rows)
if __name__=='__main__':build(Path(sys.argv[1]))
