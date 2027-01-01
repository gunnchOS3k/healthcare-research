"""Independent checks on scheduling and the handoff, never claims of staff capacity."""
import unittest,hashlib,csv,io
from itertools import permutations,product
from functools import lru_cache
import shared as s

def backward(jobs,setup):
    # Start with the last job. Insert each remaining job as late as possible.
    # Later suffix dominates earlier suffix when the first stream is fixed.
    @lru_cache(None)
    def latest(mask,first):
        j=jobs[first]
        rest=mask^(1<<first)
        close=j.due
        if rest:
            room=max(latest(rest,k)-(setup if jobs[k].stream!=j.stream else 0)
                     for k in range(len(jobs)) if rest>>k&1)
            close=min(close,room)
        return close-j.work if close-j.work>=j.release else -1
    ok={(0,0)}
    for mask in range(1,1<<len(jobs)):
        ids=[i for i in range(len(jobs)) if mask>>i&1]
        a=sum(jobs[i].name.startswith('R') for i in ids)
        key=a,len(ids)-a
        if key not in ok and any(latest(mask,i)>=0 for i in ids):ok.add(key)
    return ok
def brute(jobs,setup):
    found={}
    for k in range(len(jobs)+1):
        for order in permutations(jobs,k):
            t=0
            for pos,j in enumerate(order):
                if pos and order[pos-1].name[0]!=j.name[0]:t+=setup
                if t<j.release:t=j.release
                t+=j.work
                if t>j.due:break
            else:
                r=sum(a.name[0]=='R' for a in order)
                found[r,k-r]=min(t,found.get((r,k-r),t))
    return found
class QueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=s.calculate()
    def rows(self,key):return list(csv.DictReader(io.StringIO(self.data[key+'.csv'])))
    def test_rebuild(self):
        for k,v in self.data.items():self.assertEqual((s.D/'results'/k).read_bytes(),v.encode())
    def test_all_subsets(self):
        for t,c,z in product([210,230,240],[0,5],[0,5,10]):
            q,r,*_=s.original(t,c)
            self.assertEqual(set(s.solve(q+r,z)),backward(q+r,z))
    def test_every_order(self):
        jobs=[s.Job(n,a,b,w) for n,a,b,w in [('R1',2,9,4),('R2',4,13,5),('Q1',0,5,5),('Q2',18,23,5),('Q3',7,8,2),('R3',25,30,4)]]
        for k,z in product(range(4,7),range(6)):
            self.assertEqual(brute(jobs[:k],z),{key:x[0] for key,x in s.solve(jobs[:k],z).items()})
    def test_setup_before_release(self):
        jobs=[s.Job('R1',0,1,1),s.Job('Q1',4,5,1)]
        self.assertEqual(s.solve(jobs,3)[1,1][0],5)
        self.assertNotIn((1,1),s.solve(jobs,4))
    def test_empty(self):self.assertEqual(s.solve([],5),{(0,0):(0,())})
    def test_reject(self):
        j=s.Job('R',0,1,1)
        for batch,c in [([j,j],0),([j],-1),([j],True),([j._replace(name='X')],0),([j._replace(work=0)],1),([j._replace(release=-1)],1)]:
            with self.assertRaises(ValueError):s.solve(batch,c)
    def test_every_witness(self):
        plans=self.rows('plans')
        seen=0
        for entry in self.rows('counts'):
            terms={k:entry[k] for k in ('open_at','confirmation','switch','timely_R')}
            subset=s.select(plans,**terms)
            jobs={r['job']:r for r in s.select(self.rows('separate'),open_at=entry['open_at'],confirmation=entry['confirmation'])}
            last='';end=0;used=set();spent=0
            for i,x in enumerate(subset,1):
                name=x['job'];j=jobs[name];start=int(x['start'])
                change=int(x['setup'])
                self.assertEqual(i,int(x['position']))
                self.assertEqual(change,int(entry['switch']) if last and last!=name[0] else 0)
                self.assertGreaterEqual(start,max(int(j['release']),end+change))
                end=int(x['end'])
                self.assertEqual(end-start,int(j['service']))
                self.assertLessEqual(end,int(j['due']))
                self.assertNotIn(name,used)
                last=name[0];used.add(name);seen+=1;spent+=change
            for k in 'RQ':
                self.assertEqual(sum(n.startswith(k) for n in used),int(entry['timely_'+k]))
                self.assertEqual(set(entry['omitted_'+k].split()),{n for n in jobs if n.startswith(k)}-used)
            self.assertEqual((spent,end),(int(entry['setup']),int(entry['finish'])))
        self.assertEqual(seen,len(plans))
    def test_earlier_logs(self):
        for t,c in product((210,230,240),(0,5)):
            data=s.select(self.rows('separate'),open_at=t,confirmation=c)
            times={x['job']:x['on_time'] for x in data}
            h=s.select(s.load('quality_denominators/results/ownership.csv'),A_return=240,cover=1,desk_open=t,confirm_min=c,lose_first=0)
            q=s.select(s.load('voice_response/results/cases.csv'),route='central',A_start=120,transfer=0,extra_window=60,queue='fifo')
            base={x['case']:x['followup_on_time'] for x in q if x['followup_end']}
            base.update({x['ticket']:str(int(x['state']=='on time')) for x in h if x['first_owner']=='unassigned'})
            self.assertEqual(times,base)
    def test_congestion(self):
        a=self.rows('summary')
        self.assertEqual(len(a),18)
        self.assertEqual([int(x['shared_Q_at_best_R']) for x in a[:3]],[8,7,7])
        self.assertEqual([x['separate_best_R'] for x in a[::3]],list('211000'))
        self.assertTrue(all(x['separate_best_R']=='0' for x in a if x['joint_best']=='1'))
        for x in a:
            visits={'R':set(),'Q':set()}
            for j in s.select(self.rows('separate'),open_at=x['open_at'],confirmation=x['confirmation']):
                if j['separate_end']:visits[j['job'][0]].update(range(int(j['separate_start']),int(j['separate_end'])))
            self.assertEqual(int(x['overlap_minutes']),len(visits['Q']&visits['R']))
if __name__=='__main__':unittest.main()
