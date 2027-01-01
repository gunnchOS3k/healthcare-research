"""Fictional time origins. Fixed source clock, delayed receipt, two competing obligations."""
import csv,hashlib,io,itertools
from pathlib import Path
D=Path(__file__).resolve().parent
def check(condition,why):
    if not condition:raise ValueError(why)
def verify():
    for row in (D/'inputs.sha256').read_text().splitlines():
        key,rel=row.split()
        check(hashlib.sha256((D/rel).read_bytes()).hexdigest()==key,rel)
def encode(rows):
    f=io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(rows)
    return f.getvalue()
def data(path):return list(csv.DictReader(path.read_text().splitlines()))
policies=['single','paired','lookahead']
fields='active_s restarts late_holds max_hold_s late_tasks max_task_s finish_s passed late_batch late_receipt hidden_batch hidden_receipt display_pass idle_for_review'.split()
def calendar(phase,width):
    return [tuple(i*60 for i in range(k-width+1,k+1) if (i-1-phase)%60 in (*range(6),*range(30,36))) for k in range(width,61,width)]
def score(policy,phase,delay,trace=None):
    check(policy in policies and phase in range(60) and delay in range(121),'settings')
    single=policy=='single';width=1 if single else 2
    parts=1 if single else 4
    rev=calendar(phase,width)
    i=j=0
    last=False;now=active=extra=idle=0
    done=[];runs=[]
    inf=100000
    while i<len(rev) or j<10*parts:
        end=(i+1)*60*width
        ready=end+delay if i<len(rev) else inf
        work=(j//parts+1)*360 if j<10*parts else inf
        now=max(now,min(ready,work))
        if policy=='lookahead' and now<ready<=now+5:
            idle+=ready-now;now=ready
        take=ready<work if single else ready<=now
        start=now
        if take:
            now+=15+5*width+25*len(rev[i])
            runs.extend((m,end,ready,now) for m in rev[i])
            kind='review';key=i+1;release=ready;pause=0
            i+=1
        else:
            pause=5 if last and j%parts else 0
            extra+=int(pause>0)
            now+=120//parts+pause
            kind='other';key=j//parts+1;release=work
            j+=1
            if not j%parts:done.append(now-work)
        if trace is not None:trace.append([policy,phase,delay,kind,key,release,start,pause,now])
        check(start>=release,'early')
        active+=now-start;last=take
    check(len(runs)==12 and len(done)==10,'denominators')
    true,batch,receipt=([finish-x[i] for x in runs for finish in [x[3]]] for i in range(3))
    a,b,c=[sum(t>180 for t in v) for v in (true,batch,receipt)]
    other=sum(t>360 for t in done)
    ok=not other and now<=3960 and active<=3600
    check(a>=b>=c,'clock order')
    check(active==1200+len(rev)*(15+5*width)+300+extra*5,'work')
    return [active,extra,a,max(true),other,max(done),now,int(ok and a==0),b,c,a-b,b-c,int(ok and c==0),idle]
def build():
    verify()
    cols='active_s restarts late_holds max_hold_s late_tasks max_task_s finish_s passed'.split()
    ref={}
    for r in data(D.parent/'workflow_timing/results/phases.csv'):
        if r['task_s']!='120':continue
        key=tuple(r[k] for k in ('width_min','policy','checkpoint_s','resume_s'))
        if key==('1','fifo','120','0'):p='single'
        elif key==('2','review','30','5'):p='paired'
        else:continue
        ref[p,int(r['phase'])]=[int(r[x]) for x in cols]
    check(len(ref)==120,'prior')
    out=[['policy','delay_s','pass_phases','display_pass_phases','true_late','batch_late','receipt_late','hidden_by_batch','hidden_by_receipt_after_batch','late_tasks','worst_hold','worst_task','max_active','max_idle','last_finish']]
    examples=[['policy','phase','delay_s','kind','job','ready_s','start','resume','finish']]
    checks=[['policy','phase','delay_s',*fields]]
    for p in policies:
        seen=False
        for lag in range(121):
            vals=[]
            for phase in range(60):
                v=score(p,phase,lag)
                if not lag and p!='lookahead':check(v[:8]==ref[p,phase],'prior comparison')
                if lag in (0,1,5,15,30,120):checks.append([p,phase,lag,*v])
                if not v[7] and not seen:
                    seen=True
                    score(p,phase,lag,examples)
                vals.append(v)
            totals=[sum(x) for x in zip(*vals)]
            peaks=[max(x) for x in zip(*vals)]
            out.append([p,lag]+[totals[k] for k in (7,12,2,8,9,10,11,4)]+[peaks[k] for k in (3,5,0,13,6)])
    return {k+'.csv':encode(t) for k,t in [('delays',out),('phases',checks),('examples',examples)]}
if __name__=='__main__':
    for k,v in build().items():
        p=D/k
        if p.exists():check(p.read_bytes()==v.encode(),k)
        else:p.write_text(v)
