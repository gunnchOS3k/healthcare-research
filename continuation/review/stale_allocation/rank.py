"""Sharp, finite-draw bounds. Only random input generation is reused."""
import csv, hashlib, math, sys, io
from pathlib import Path
from importlib import util
from statistics import stdev
D=Path(__file__).resolve().parent
Q=D.parent/'queue_implementation'
N=1024
ROLES=('vs_direct','verify','direct')
METRICS=('mean_min','over60_pp','overrun_min')
COLUMNS=[tag+'_'+m for tag in ROLES for m in METRICS]
def load(p):
    return list(csv.DictReader(p.read_text().splitlines()))
def verify():
    for row in (D/'before.sha256').read_text().splitlines():
        h,f=row.split('  ',1)
        if hashlib.sha256((D/f).read_bytes()).hexdigest()!=h:raise ValueError(f)
def fmt(rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for r in rows:w.writerow({k:f'{v:.12f}' if isinstance(v,float) else v for k,v in r.items()})
    return s.getvalue()
def inputs():
    verify()
    spec=util.spec_from_file_location('day_source',Q/'audit_queue.py')
    src=util.module_from_spec(spec);spec.loader.exec_module(src)
    return [src.requests('usual_short',i) for i in range(1,N+1)]
def queue(visits,occ,extra,delay):
    """Deterministic two-stage sweep. One list of next-free times per station."""
    if occ not in (0,3,6) or extra not in ('desk','bay') or delay<0 or not visits:raise ValueError('state')
    desks=[0.,0.]+([delay] if extra=='desk' else [])
    beds=[60.]*occ+[0.]*(6-occ)+([delay] if extra=='bay' else [])
    pending=[]
    for j,(arr,duration,stay) in enumerate(visits):
        if arr<0 or duration<=0 or stay<=0 or (j and arr<visits[j-1][0]):raise ValueError('input')
        ix=desks.index(min(desks))
        start=max(desks[ix],arr)
        desks[ix]=start+duration
        pending.append((desks[ix],j,start-arr,stay))
    waits=[]
    for end,j,front,stay in sorted(pending):
        ix=beds.index(min(beds))
        enter=max(end,beds[ix])
        beds[ix]=enter+stay+10
        waits.append(front+(enter-end))
    return (math.fsum(waits)/len(waits),100*sum(w>60 for w in waits)/len(waits),max(0.,max(beds)-600))
def differences(fixed,direct,check):
    return tuple(x-y for a,b in ((check,direct),(check,fixed),(direct,fixed)) for x,y in zip(a,b))
def keyed(rows,keys):
    x={tuple(int(r[k]) for k in keys):r for r in rows}
    if len(x)!=len(rows):raise ValueError('duplicate key')
    return x
def compute():
    days=inputs()
    paths=keyed([r for r in load(Q.parent/'reading_a02/paths.csv') if r['regime']=='usual_short' and r['rush']=='6'],['draw','occupied'])
    endpoints=keyed(load(Q/'results/primary.csv'),['draw'])
    if set(endpoints)!={(j,) for j in range(1,N+1)} or set(paths)!={(j,t) for j in range(1,N+1) for t in (0,3,6)}:raise ValueError('coverage')
    delta={};empty={};err=0.
    for j,day in enumerate(days,1):
        visits=[(0 if i<6 else t,d,b) for i,(t,d,b) in enumerate(day)]
        for occ in (0,3,6):
            ref=queue(visits,occ,'bay',0)
            earlier=paths[j,occ]
            if len(visits)!=int(earlier['visits']):raise ValueError('count')
            err=max(err,*(abs(v-float(earlier[key])) for v,key in zip(ref,('bay','bay_tail','bay_over'))))
            direct=queue(visits,occ,'desk',10)
            check=queue(visits,occ,'bay',15) if occ else queue(visits,occ,'desk',25)
            q=differences(ref,direct,check)
            if occ:delta[j,occ]=q
            else:empty[j]=q
        for i,tag in enumerate(ROLES):
            for p in (0,1):
                value=(empty[j][i*3]+p*(delta[j,3][i*3]+delta[j,6][i*3]))/6
                err=max(err,abs(value-float(endpoints[j,][tag+'_p'+str(p)])))
    if err>1e-9:raise ValueError(('endpoint mismatch',err))
    return empty,delta,err
def select(values,n,quota,scope,high):
    """Return a deterministic set of draw and occupancy pairs."""
    keys={(j,o) for j in range(1,n+1) for o in (3,6)}
    if set(values)!=keys or not 0<=quota<=n or type(quota)!=int:raise ValueError('incomplete or invalid quota')
    if not all(math.isfinite(v) for v in values.values()):raise ValueError('invalid change')
    sign=-1 if high else 1
    key=lambda k:(sign*values[k],k)
    if scope=='pooled':return set(sorted(keys,key=key)[:2*quota])
    if scope=='separate':return {k for o in (3,6) for k in sorted((a for a in keys if a[1]==o),key=key)[:quota]}
    if scope=='same':
        days=sorted(range(1,n+1),key=lambda j:(sign*(values[j,3]+values[j,6]),j))
        return {(j,o) for j in days[:quota] for o in (3,6)}
    raise ValueError('unknown scope')
def estimate(empty,delta,chosen,p=None):
    out={}
    for index,k in enumerate(COLUMNS):
        total=math.fsum(x[index] for x in empty.values())
        extra=math.fsum(delta[j][index] for j in sorted(chosen)) if p is None else p*math.fsum(x[index] for x in delta.values())
        out[k]=(total+extra)/(6*N)
    return out
def run():
    empty,delta,err=compute()
    old={int(x['stale_pct']):x for x in load(Q/'results/decisions.csv') if (x['regime'],x['handoff_min'],x['verify_min'])==('usual_short','10','15')}
    if set(old)!={0,25,50,75,100}:raise ValueError('probability grid')
    checks=[];bounds=[];patterns=[];ties=[]
    for pct in sorted(old):
        p=pct/100;quota=N*pct//100
        base=estimate(empty,delta,None,p)
        for k,v in base.items():
            ref=float(old[pct][k])
            checks.append(dict(percent=pct,field=k,replay=v,original=ref,absolute_error=abs(v-ref)))
            if abs(v-ref)>1e-9:raise ValueError(k)
        for i,metric in enumerate(COLUMNS):
            changes={k:v[i] for k,v in delta.items()}
            for high in (False,True):
                last=base[metric]
                for scope in ('same','separate','pooled'):
                    chosen=select(changes,N,quota,scope,high)
                    q=estimate(empty,delta,chosen)
                    if (q[metric]-last)*(1 if high else -1)<-1e-10:raise ValueError('nesting')
                    last=q[metric]
                    counts=[sum(t==o for j,t in chosen) for o in (3,6)]
                    label='maximum' if high else 'minimum'
                    bounds.append(dict(percent=pct,scope=scope,objective=metric,endpoint=label,at_three=counts[0],at_six=counts[1],independent=base[metric],**q))
                    if pct==50 and scope=='separate' and i==0:
                        for o in (3,6):
                            boundary=sorted(changes[j,o] for j in range(1,N+1))[N//2-1]
                            ties.append(dict(occupancy=o,endpoint=label,lower_middle=boundary,equal=sum(changes[j,o]==boundary for j in range(1,N+1))))
                        patterns.extend(dict(endpoint=label,draw=j,occupied=o,false_zero=int((j,o) in chosen),**dict(zip(COLUMNS,delta[j,o]))) for j,o in sorted(delta))
    sample=[(empty[j][0]+.5*(delta[j,3][0]+delta[j,6][0]))/6 for j in empty]
    mc=stdev(sample)/math.sqrt(N)
    if abs(mc-float(old[50]['vs_direct_mcse']))>1e-9:raise ValueError('MCSE')
    return {k+'.csv':fmt(v) for k,v in [('bounds',bounds),('patterns',patterns),('checks',checks),('ties',ties),
        ('controls',[dict(draws=N,prior_paths=3*N,endpoints=6*N,grid_cells=len(checks),maximum_error=err,paired_mcse=mc)])]}
if __name__=='__main__':
    out=D/'results'
    for fn,body in run().items():
        if '--write' in sys.argv:out.mkdir(exist_ok=True);(out/fn).write_text(body)
        else:assert (out/fn).read_text()==body,fn
