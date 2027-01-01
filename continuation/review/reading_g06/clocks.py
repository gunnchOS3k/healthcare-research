"""Local PE-02 time-resolution sensitivity. No release or patient observations."""
import csv,hashlib,io,sys,math,statistics
from collections import defaultdict
from itertools import product
from pathlib import Path
D=Path(__file__).resolve().parent
def check(ok,msg):
    if not ok:raise ValueError(msg)
def rows(p):return list(csv.DictReader(p.read_text().splitlines()))
def encode(t):
    f=io.StringIO();csv.writer(f,lineterminator='\n').writerows(t)
    return f.getvalue()
def requests():
    for entry in (D/'inputs.sha256').read_text().splitlines():
        sig,path=entry.split()
        check(hashlib.sha256((D/path).read_bytes()).hexdigest()==sig,path)
    out=defaultdict(dict)
    for r in rows(D.parents[1]/'queues/PE-02/inputs/requests.csv'):
        d,i,v,h,s,x,u=[int(n) for n in r.values()]
        check(i not in out[d],'duplicate request')
        out[d][i]=(v,h,s,x,u)
    check(sorted(out)==list(range(1,61)) and all(sorted(v)==list(range(1,61)) for v in out.values()),'incomplete')
    return out
def timeline(day,staff,space,back):
    # Sweep the sorted ready list. Register work is independent of reviewer availability.
    pending=[];traces={}
    for i,(dev,form,_,_,_) in day.items():
        a=15+dev+(6*(i-1) if space else 60*((i-1)//10))
        pending.append((a,i,False));traces[i]=[a]
    clock=0
    while pending:
        ready,i,ret=min(pending)
        pending.remove((ready,i,ret))
        dev,form,s,x,u=day[i]
        start=max(ready,clock);clock=start+(x if ret else s)
        traces[i].extend([start,clock])
        if not ret:
            due=clock+form*8
            if back and form:pending.append((due,i,True))
            else:traces[i].extend([due,due])
    busy=[0]*staff
    for due,i in sorted((v[-1],i) for i,v in traces.items()):
        at=max(due,min(busy));end=at+day[i][-1]
        busy[busy.index(min(busy))]=end
        traces[i].extend([at,end])
    return traces
def coarse(t,h,back,width):
    a,s,f,p,q,z,x=t
    # Each offset group is one uninterrupted activity with known durations.
    activities=[(s,[f-s]+([8] if h else []))]
    if h and back:activities.append((p,[q-p]))
    activities.append((z,[x-z]))
    floor=lambda val:val//width*width
    stages=[]
    for start,durations in activities:
        hits=[(floor(start),0)]
        elapsed=0
        for n in durations:
            elapsed+=n
            hits.append((floor(start+elapsed),elapsed))
        stages.append(hits)
    return floor(a),stages
def bounds(arrival,stages,width):
    # Shift each possible event time by known work already performed.
    if width<1 or arrival<0 or arrival%width or not stages:raise ValueError('invalid clock')
    work=0
    left=[arrival];right=[arrival+width-1]
    for block in stages:
        if len(block)<2 or block[0][1]!=0 or any(v%width or v<0 for v,_ in block):raise ValueError('block')
        if any(u[1]>=v[1] for u,v in zip(block,block[1:])):raise ValueError('nonpositive duration')
        low=max(v-work-d for v,d in block)
        hi=min(v+width-1-work-d for v,d in block)
        left.append(low);right.append(hi)
        if max(left)>hi:raise ValueError('inconsistent time')
        work+=block[-1][1]
    return max(0,max(left)-min(right)),right[-1]-left[0]
def assess(t,h,back,w):
    a,stages=coarse(t,h,back,w)
    lower,upper=bounds(a,stages,w)
    work=sum(v[-1][1] for v in stages)
    true=t[-1]-t[0]-work
    naive=stages[-1][-1][0]-a-work
    check(lower<=true<=upper,'missing truth')
    collide=int(h and back and t[1]//w==t[3]//w)
    return [true,t[-1]-t[0],int(true>60),int(naive>60),int(naive>60>=true),int(true>60>=naive),int(naive<0),int(lower>60),int(upper>60),int(lower<=60<upper),collide,lower,upper]
def limits(values):
    m=statistics.mean(values);r=1.96*statistics.stdev(values)/math.sqrt(len(values))
    return [round(v,6) for v in [m,m-r,m+r]]
def build():
    raw=requests()
    ref={(int(r['reviewers']),int(r['spaced']),int(r['duplicate'])):r for r in rows(D.parent/'event_order/results/pe_detail.csv') if r['tie_policy']=='ascending'}
    dayone={(r['setting'],int(r['id'])):list(map(int,[r[k] for k in ['arrival','start','finish','second_start','second_end','room_start','exit']])) for r in rows(D.parent/'trace_maps/paths.csv')}
    totals=[['staff','space','reentry','width','form_group','n']+'queue elapsed true_long naive_long false_long missed_long negative definite possible ambiguous collapsed min_queue max_queue batch_long_pct definite_pct possible_pct'.split()]
    deltas=[['staff','space','width','form_group','visits','days','count_change','lower','upper','naive_change']+[k+s for k in ('long_pp','queue','elapsed') for s in ('','_lo','_hi')]]
    daily=[['day','form_group','count','before_long','after_long','net','queue_delta','elapsed_delta']]
    cases=[['day','id','form','reentry','wait','bin_approx','lower','upper','same_bin_desk_starts','arrival','start','finish','return_start','return_finish','review_begin','exit']]
    matched=0
    for staff,space in product((2,3),(0,1)):
        paths={}
        for d,day in raw.items():
            for back in (1,0):
                for i,t in timeline(day,staff,space,back).items():
                    if d==1:
                        check(t==dayone[(f'{staff}-{space}-{back}',i)],'day one')
                        matched+=1
                    paths[d,i,back]=t
        for w in (1,5,15,30):
            stats=defaultdict(lambda:defaultdict(lambda:[0]*14))
            for (d,i,back),t in paths.items():
                h=raw[d][i][1]
                v=assess(t,h,back,w)
                for group in ['all',str(h)]:
                    s=stats[back,group][d];s[0]+=1
                    for j,value in enumerate(v):s[j+1]+=value
                if staff==2 and space==0 and w==15:
                    simple=(t[-1]//w-t[0]//w)*w-(v[1]-v[0])
                    cases.append([d,i,h,back,v[0],simple,*v[11:13],v[10],*t])
            for h in ('all','0','1'):
                sets={}
                for back in (1,0):
                    sets[back]=s=[sum(z) for z in zip(*stats[back,h].values())]
                    totals.append([staff,space,back,w,h]+s+[round(s[i]*100/s[0],6) for i in (3,8,9)])
                    if w==1 and h=='all':
                        prior=ref[staff,space,back]
                        check(s[0]==int(prior['visits']) and all(abs(s[j]/s[0]-float(prior[k]))<.00000051 for j,k in [(1,'mean_queue'),(2,'mean_elapsed')]),'aggregate')
                a,b=sets[1],sets[0]
                changes=[]
                for d in range(1,61):
                    u,v=stats[1,h][d],stats[0,h][d]
                    check(u[0]==v[0]>0,'day counts')
                    delta=[(v[j]-u[j])/u[0] for j in (3,1,2)]
                    delta[0]*=100;changes.append(delta)
                    if staff==2 and space==0 and w==1:daily.append([d,h,u[0],u[3],v[3],v[3]-u[3],v[1]-u[1],v[2]-u[2]])
                deltas.append([staff,space,w,h,a[0],60,b[3]-a[3],b[8]-a[9],b[9]-a[8],b[4]-a[4]]+sum([limits(x) for x in zip(*changes)],[]))
    check(matched==len(dayone)==480,'path scope')
    return {k+'.csv':encode(v) for k,v in [('resolution',totals),('paired',deltas),('days',daily),('visits',cases)]}
if __name__=='__main__':
    for name,body in build().items():
        if sys.argv[1:]==['--write']:
            with (D/name).open('x') as f:f.write(body)
        else:check((D/name).read_text()==body,name)
