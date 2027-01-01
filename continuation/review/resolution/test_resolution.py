"""Independent audit, including untouched inherited records and a one-minute staffing replay."""
import csv
import functools
import importlib.util
import io
import itertools
import json
import tempfile
import unittest
import zipfile
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'voice_response'/'results'
OLD=HERE.parent.parent/'escalation'/'results'
OUT=HERE/'results'
SPEC=importlib.util.spec_from_file_location('closure_desk',HERE/'study.py')
study=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(study)

def read(p):
    with p.open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))

def packet():
    with zipfile.ZipFile(OUT/'practice.zip') as z:
        def members(name):
            return {r['case']:r for r in csv.DictReader(io.StringIO(z.read(name).decode()))}
        return members('complaints.csv'),members('scripts.csv')

def response(plans,route,start,transfer):
    available={'A':start,'B':0}
    choices={}
    for key in sorted(plans,key=lambda k:(int(plans[k]['opened']),k)):
        row=plans[key]
        home=row['unit']
        t,minutes,budget=(int(row[f]) for f in ('opened','minutes','budget'))
        due=t+budget
        costs={u:minutes+(u!=home)*transfer for u in 'AB'}
        ends={u:max(available[u],t)+costs[u] for u in 'AB'}
        pick=min('AB',key=lambda u:(ends[u],home!=u))
        if route=='unit' or (route=='rescue' and ends[home]<=due):
            pick=home
        done=available[pick]=ends[pick]
        choices[key]=dict(unit=home,assigned=pick,redirected=int(home!=pick),start=done-costs[pick],
                          opened=t,due=due,response=done,elapsed=done-t,late_min=max(0,done-due),
                          minutes=minutes,budget=budget)
    return choices

def recover(records,window,priority):
    jobs={k:(v['response'],v['due']+window) for k,v in records.items() if v['late_min']}
    @functools.lru_cache(None)
    def max_on_time(remain,t):
        options=[0]
        for k in remain:
            end=max(t,jobs[k][0])+20
            if end<=jobs[k][1]:
                options.append(1+max_on_time(remain-{k},end))
        return max(options)
    bound=max_on_time(frozenset(jobs),0)
    t=0
    done={}
    while len(done)<len(jobs):
        seen=[k for k,(release,_) in jobs.items() if k not in done and t>=release]
        if not seen:
            t+=1
            continue
        if priority=='fifo':
            pick=min(seen,key=lambda k:(jobs[k][0],k))
        else:
            pick=min(seen,key=lambda k:(jobs[k][1]<t+20,jobs[k][1],jobs[k][0],k))
        due=jobs[pick][1]
        done[pick]=(due,t,t+20,int(t+20<=due))
        t+=20
    return done,bound

def minute_replay(calls,script,route,n,how,horizon):
    terms={'local':('unit',0,0),'local_delay':('unit',120,0),'central_delay':('central',120,0),
           'charged_delay':('central',120,30),'rescue_delay':('rescue',120,0)}
    resp=response(calls,*terms[route])
    follow,_=recover(resp,60,'fifo')
    opened={k:r['opened'] for k,r in resp.items()}
    release={k:follow.get(k,(0,0,r['response']))[2]+int(script[k]['evidence_delay']) for k,r in resp.items()}
    state={k:'pending' for k in calls}
    history={k:[] for k in calls}
    unresolved=Counter()
    landmark={}
    working={}
    ledger=[]
    for t in range(horizon+1):
        for agent,(k,end) in list(working.items()):
            if end==t:
                history[k].append(t)
                state[k]='resolved' if state[k]=='pending' else 'reclosed'
                del working[agent]
        for k in calls:
            if state[k]=='resolved' and script[k]['reopen_lag'] and t-history[k][0]==int(script[k]['reopen_lag']):
                state[k]='reopened'
                history[k].append(t)
            if t-opened[k]==240:
                landmark[k]=state[k]
            if t>=opened[k] and t<horizon and state[k] in ('pending','reopened'):
                unresolved[k]+=1
        if t==horizon:
            break
        for agent in range(1,n+1):
            if agent in working:
                continue
            tasks=[]
            for k in calls:
                if state[k] not in ('pending','reopened') or any(k==w[0] for w in working.values()):
                    continue
                order=release[k] if state[k]=='pending' else history[k][-1]
                if order<=t:
                    tasks.append((order if how=='ready' else opened[k],k,order))
            if tasks:
                _,k,when=min(tasks)
                step=1 if state[k]=='pending' else 2
                end=t+int(script[k]['first_work' if step==1 else 'return_work'])
                working[agent]=(k,end)
                ledger.append((k,step,agent,when,t,min(end,horizon),int(end<=horizon)))
    return resp,follow,release,state,history,unresolved,landmark,ledger

class ResolutionTests(unittest.TestCase):
    def test_original_and_inherited_controls(self):
        calls,_=packet()
        controls=read(OLD/'PE-04.csv')
        cases=read(OLD/'PE-04-trace.csv')
        self.assertEqual((len(controls),len(cases)),(21,252))
        for row in controls:
            key=row['setting']
            route,_,_,start,_,cost=key.split()
            assignment=response(calls,route,int(start),int(cost))
            missed=lambda d:{k for k,r in d.items() if r['late_min']}
            late=missed(assignment)
            usual=missed(response(calls,'unit',int(start),0))
            metrics=[len(late),sum(assignment[k]['unit']=='A' for k in late),len(usual-late),len(late-usual),
                     sum(r['late_min'] for r in assignment.values()),max(r['elapsed'] for r in assignment.values()),
                     sum(r['redirected'] for r in assignment.values()),sum(r['response']-r['start'] for r in assignment.values())]
            self.assertEqual(list(map(int,list(row.values())[1:])),metrics)
            obs=[x for x in cases if x['setting']==key]
            self.assertEqual({r['case'] for r in obs},set(calls))
            for detail in obs:
                k=detail['case']
                self.assertEqual(detail['change'],'saved' if k in usual-late else 'new miss' if k in late-usual else 'unchanged')
                for field,v in assignment[k].items():
                    self.assertEqual(detail[field],str(v))
        summary=read(PRIOR/'recovery.csv')
        log=read(PRIOR/'cases.csv')
        self.assertEqual((len(summary),len(log)),(84,1008))
        for r in summary:
            sig=lambda a:tuple(list(a.values())[:5])
            route,start,cost,w,q=sig(r)
            d=response(calls,route,int(start),int(cost))
            follow,bound=recover(d,int(w),q)
            actual=[row for row in log if sig(row)==sig(r)]
            self.assertEqual({row['case'] for row in actual},set(calls))
            timely=sum(v[3] for v in follow.values())
            impossible=sum(d[k]['response']+20>v[0] for k,v in follow.items())
            labor=sum(e['response']-e['start'] for e in d.values())
            self.assertEqual(list(r.values())[5:],list(map(str,[12,len(follow),timely,len(follow)-timely,
                bound,bound-timely,impossible,labor,20*len(follow),'unknown'])))
            for row in actual:
                k=row['case']
                event=d[k]
                wanted=[k,event['unit'],event['assigned'],event['due'],event['response'],event['late_min'],
                        *follow.get(k,('','','','')),'unknown']
                self.assertEqual(list(row.values())[5:],list(map(str,wanted)))

    def test_minute_replay_and_risks(self):
        calls,script=packet()
        rows=read(OUT/'cases.csv')
        decisions=read(OUT/'decisions.csv')
        jobs=read(OUT/'work.csv')
        risk=read(OUT/'risk.csv')
        grouped=lambda r:tuple(list(r.values())[:4])
        self.assertEqual(len({grouped(r) for r in decisions}),60)
        self.assertEqual(len(rows),720)
        for decision in decisions:
            route,n,t,how=grouped(decision)
            n,t=int(n),int(t)
            sub=lambda arr:[r for r in arr if grouped(r)==grouped(decision)]
            resp,follow,release,states,hist,burden,at240,ledger=minute_replay(calls,script,route,n,how,t)
            self.assertEqual([tuple(list(r.values())[4:]) for r in sub(jobs)],[tuple(map(str,j)) for j in ledger])
            ages=[]
            for row in sub(rows):
                k=row['case']
                h=hist[k]
                d=resp[k]
                age=(h[0] if h else t)-d['opened']
                ages.append((age,bool(h)))
                full=bool(h and h[0]<=t-240)
                early=len(h)>=2 and h[1]<=h[0]+240
                self.assertEqual(list(row.values())[5:],list(map(str,[d['opened'],d['due'],d['response'],d['late_min'],
                    follow[k][2] if k in follow else '','unknown',release[k] if release[k]<=t else '',
                    *(h+['']*(3-len(h))),states[k],age,int(bool(h)),burden[k],int(at240[k]!='pending'),
                    int(at240[k] in ('resolved','reclosed')),int(full),int(early),int(len(h)==1 and not full)])))
            count=Counter(states.values())
            returns=[h for h in hist.values() if len(h)>=2 and h[1]-h[0]<=240]
            mature=lambda h: h[0]<=t-240
            busy=sum(j[5]-j[4] for j in ledger)
            wanted=[12,*(count[s] for s in ('pending','resolved','reopened','reclosed')),count['resolved']+count['reclosed'],
                    12-count['pending'],sum(burden.values()),sum(s!='pending' for s in at240.values()),
                    sum(s in ('resolved','reclosed') for s in at240.values()),sum(mature(h) for h in hist.values() if h),
                    sum(mature(h) for h in returns),len(returns),len(returns)+sum(len(h)==1 and not mature(h) for h in hist.values()),
                    len(follow),sum(d['late_min'] for d in resp.values()),busy,t*n-busy]
            self.assertEqual(list(decision.values())[4:],list(map(str,wanted)))
            check=[(v,sum(a>=v for a,_ in ages),ages.count((v,True)),ages.count((v,False)),sum(a>v for a,_ in ages))
                   for v in sorted({a for a,_ in ages})]
            self.assertEqual([tuple(map(int,list(r.values())[4:])) for r in sub(risk)],check)

    def test_boundaries(self):
        c=dict(opened=0,first_due=50,response=50,late=0,follow=None,source_resolution='unknown',eligible=50)
        events=dict(first=70,back=310,second=325)
        get=lambda t:study.snapshot('X',c,events,t)
        self.assertEqual((get(309)['unknown_return'],get(309)['back']),(1,None))
        self.assertEqual((get(310)['full_window'],get(310)['early_return'],get(310)['state']),(1,1,'reopened'))
        self.assertEqual((get(325)['unresolved_min'],get(325)['state']),(85,'reclosed'))
        censored=study.snapshot('Y',c,{},300)
        tied=study.snapshot('Z',c,dict(first=300),300)
        self.assertEqual(list(study.risk_table([censored,tied])),[dict(age=300,at_risk=2,events=1,censored=1,remaining=0)])
        with self.assertRaises(ValueError):
            get(239)

    def test_no_lookahead(self):
        rows=read(OUT/'cases.csv')
        history={}
        for r in rows:
            identity=tuple(r[c] for c in ('route','reviewers','rule','case'))
            history.setdefault(identity,{})[int(r['cut'])]=r
        for cuts in history.values():
            for t in (480,960):
                early,late=cuts[t],cuts[1440]
                for field in ('eligible','first','back','second'):
                    expected=late[field] if late[field] and int(late[field])<=t else ''
                    self.assertEqual(early[field],expected)
                for field in ('first_by_240','closed_at_240','source_resolution','first_late_min'):
                    self.assertEqual(early[field],late[field])
                self.assertLessEqual(int(early['unresolved_min']),int(late['unresolved_min']))

    def test_blind_kit_dashboard_and_rebuild(self):
        with zipfile.ZipFile(OUT/'practice.zip') as z:
            self.assertEqual(set(z.namelist()),{'complaints.csv','scripts.csv','learn.md','rules.md'})
            self.assertIsNone(z.testzip())
            for name in z.namelist():
                self.assertNotIn(b'://',z.read(name))
            self.assertEqual(z.read('complaints.csv'),study.SOURCE.read_bytes())
            self.assertEqual(z.read('scripts.csv'),(HERE/'scripts.csv').read_bytes())
        html=(OUT/'index.html').read_text()
        raw=html.split('type="application/json">')[1].split('</script>')[0]
        for k,arr in json.loads(raw).items():
            self.assertEqual([{f:'' if v is None else str(v) for f,v in row.items()} for row in arr],read(OUT/(k+'.csv')))
        with tempfile.TemporaryDirectory() as d:
            study.build(Path(d))
            self.assertEqual({p.name:p.read_bytes() for p in OUT.iterdir()},{p.name:p.read_bytes() for p in Path(d).iterdir()})

if __name__=='__main__':
    unittest.main()
