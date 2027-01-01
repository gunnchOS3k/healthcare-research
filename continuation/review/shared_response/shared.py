"""Shared administrative resource experiment. Local, synthetic data only."""
from pathlib import Path
from typing import NamedTuple
from itertools import product
import hashlib,io,csv,sys
D=Path(__file__).resolve().parent
V=D.parent
class Job(NamedTuple):
    name:str
    release:int
    due:int
    work:int
    @property
    def stream(self):return self.name[0]
def load(f):
    return list(csv.DictReader((V/f).read_text().splitlines()))
def encode(rows):
    a=io.StringIO();w=csv.DictWriter(a,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return a.getvalue()
def select(rows,**filters):
    return [r for r in rows if all(r[k]==str(v) for k,v in filters.items())]
def verify():
    for row in (D/'inputs.sha256').read_text().splitlines():
        h,f=row.split('  ',1)
        if hashlib.sha256((D/f).read_bytes()).hexdigest()!=h:raise ValueError('input changed '+f)
def fifo(jobs,cut=None):
    res={};clock=0
    for j in sorted(jobs,key=lambda z:(z.release,z.name)):
        t=max(clock,j.release)
        if cut is not None and t+j.work>cut:continue
        clock=t+j.work
        res[j.name]=(t,clock)
    return res
def original(t,c):
    q=select(load('voice_response/results/cases.csv'),route='central',A_start=120,transfer=0,extra_window=60,queue='fifo')
    h=select(load('quality_denominators/results/ownership.csv'),A_return=240,cover=1,desk_open=t,confirm_min=c,lose_first=0)
    assert len(q)==12 and len(h)==10
    follow=[Job(x['case'],int(x['response']),int(x['first_due'])+60,20) for x in q if int(x['response'])>int(x['first_due'])]
    owned=[Job(x['ticket'],max(t,int(x['opened'])),min(int(x['due']),t+40),10+c) for x in h if x['first_owner']=='unassigned']
    assert len(follow)==10 and {j.name for j in owned}=={'R09','R10'}
    qs=fifo(follow);hs=fifo(owned,t+40)
    # Confirm both separate service ledgers including late work.
    for x in q:
        if x['case'] in qs:
            assert qs[x['case']]==tuple(int(x[k]) for k in ('followup_start','followup_end'))
            assert int(x['followup_due'])==int(x['first_due'])+60
        else:assert not x['followup_end']
    for x in h:
        if x['first_owner']=='unassigned':
            if x['ticket'] in hs:assert hs[x['ticket']]==tuple(int(x[k]) for k in ('start','accepted'))
            else:assert not x['accepted']
    return follow,owned,qs,hs
def solve(jobs,cost):
    if len(set(j.name for j in jobs))!=len(jobs) or type(cost)!=int or cost<0:raise ValueError('key or delay')
    if any(not j.name or j.stream not in 'RQ' or j.work<=0 or j.release<0 for j in jobs):raise ValueError('job')
    # Value is finish time then a tuple of (job, setup, start, finish).
    best={(0,''):(0,())}
    profiles={}
    for mask in range(1<<len(jobs)):
        for last in ('','R','Q'):
            if (mask,last) not in best:continue
            clock,path=best[mask,last]
            r=sum(step[0][0]=='R' for step in path)
            pair=(r,len(path)-r)
            if pair not in profiles or (clock,path)<profiles[pair]:profiles[pair]=(clock,path)
            for i,j in enumerate(jobs):
                if mask&(1<<i):continue
                charge=cost if last and last!=j.stream else 0
                start=max(clock+charge,j.release)
                end=start+j.work
                if end>j.due:continue
                nxt=mask|(1<<i),j.stream
                value=(end,path+((j.name,charge,start,end),))
                if nxt not in best or value<best[nxt]:best[nxt]=value
    return profiles
def frontier(states):
    return {a:max(b for r,b in states if r==a) for a in {r for r,b in states}}
def calculate():
    verify();table=[];plans=[];summary=[];overlap=[];jobs_table=[]
    for open_at,c in product((210,230,240),(0,5)):
        q,r,qs,rs=original(open_at,c)
        base=dict(open_at=open_at,confirmation=c)
        separate={**qs,**rs}
        groups=[r,q]
        for j in r+q:
            t,e=separate.get(j.name,('',''))
            jobs_table.append(dict(**base,job=j.name,release=j.release,due=j.due,service=j.work,
                    separate_start=t,separate_end=e,on_time=int(e!='' and e<=j.due)))
        counter=0
        for name,(a,b) in rs.items():
            for ticket,(u,v) in qs.items():
                n=min(b,v)-max(a,u)
                if n>0:
                    overlap.append(dict(**base,receipt=name,followup=ticket,start=max(a,u),end=min(b,v),minutes=n))
                    counter+=n
        fifo_pair=[sum(j.name in separate and separate[j.name][1]<=j.due for j in group) for group in groups]
        hq=max(a for a,b in solve(r,0));pe=max(b for a,b in solve(q,0))
        for cost in (0,5,10):
            allstates=solve(r+q,cost)
            out=frontier(allstates)
            key=dict(**base,switch=cost)
            assert out[0]==pe and max(out)==hq
            summary.append(dict(**key,overlap_minutes=counter,separate_fifo_R=fifo_pair[0],separate_fifo_Q=fifo_pair[1],
                separate_best_R=hq,separate_best_Q=pe,shared_Q_at_best_R=out[hq],lost_Q=pe-out[hq],
                joint_best=int((hq,pe) in allstates)))
            for count,highest in sorted(out.items()):
                clock,witness=allstates[count,highest]
                nondominated=not any(a>count and b>=highest for a,b in out.items())
                picked={s[0] for s in witness}
                table.append(dict(**key,timely_R=count,timely_Q=highest,nondominated=int(nondominated),
                    setup=sum(x[1] for x in witness),finish=clock,omitted_R=' '.join(j.name for j in r if j.name not in picked),
                    omitted_Q=' '.join(j.name for j in q if j.name not in picked)))
                for k,(name,delay,start,stop) in enumerate(witness,1):
                    plans.append(dict(**key,timely_R=count,position=k,job=name,setup=delay,start=start,end=stop))
    return {stem+'.csv':encode(rows) for stem,rows in [('summary',summary),('separate',jobs_table),('overlap',overlap),('counts',table),('plans',plans)]}
if __name__=='__main__':
    out=D/'results'
    for fname,s in calculate().items():
        if '--write' in sys.argv:out.mkdir(exist_ok=True);(out/fname).write_text(s)
        assert (out/fname).read_text()==s,fname
