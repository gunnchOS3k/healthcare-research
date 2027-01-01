"""Verify controllers and all proposed award combinations without using either optimizer."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,importlib.util,unittest

ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/name).open(newline='') as f:
        return list(csv.DictReader(f))
def result(name):
    return read('results/'+name+'.csv')
ROUTES={r['zone']:r for r in read('../../populations/SP-01/inputs/routes.csv') if r['alternate']=='0'}
N={k:int(r['requests']) for k,r in ROUTES.items()}
DAYS=defaultdict(list)
for v in read('../../populations/SP-02/inputs/schedule.csv'):
    DAYS[int(v['day'])].append(int(v['nights']))
def required(n,t):
    return next(v for v in range(n+1) if F(v,n)>=t)

@lru_cache(None)
def office(limit,delay,size,setup,target,policy):
    # Build one route per individual request under every site subset.
    # Each-zone minimum is a lower bound per zone. Cheapest route suffices for each.
    best=None
    for bits in range(1,8):
        sites=[s for i,s in enumerate(('Central','North','West')) if bits&(1<<i)]
        if len(sites)>size:
            continue
        items=[]
        for z,r in ROUTES.items():
            candidates=[]
            for s in sites:
                worst=max(int(r[s])+(d if int(r['y'])==0 else 0) for d in (0,delay))
                if worst<=limit:
                    candidates.append((worst,s))
            if candidates:
                t,s=min(candidates)
                items.extend((t,z,s,i) for i in range(N[z]))
        items.sort()
        if policy=='pooled':
            wanted=required(108,target)
            if len(items)<wanted:
                continue
            picked=items[:wanted]
        else:
            need={z:required(n,target) for z,n in N.items()}
            picked=[v for v in items if v[-1]<need[v[1]]]
            if len(picked)!=sum(need.values()):
                continue
        used=Counter(t[2] for t in picked)
        a=Counter(t[1] for t in picked)
        rank=(len(picked)+setup*(len(used)-1),len(used),sum(x[0] for x in picked),tuple(sorted(used)))
        if best is None or rank<best[0]:
            best=(rank,used,a)
    return best

def enumerate_rosters():
    yield 'base',{}
    for i in (1,2):
        yield 'spread'+str(i),{day:1+(day-i)%2 for day in range(41,81)}
    for start in range(41,72):
        for end in range(start+9,81,10):
            for count in (1,2,3):
                days=end-start+1
                code='start'+str(start) if days==20 and count==3 else f'plus{count}_{days}_{start}'
                yield code,dict.fromkeys(range(start,end+1),count)

def independently_admit(plan,closed):
    # Day indexed load, updated across entire length of stay with no release events.
    census=Counter({1:8,2:6,3:4,4:2})
    admissions=[]
    excess=0
    blocked=0
    for d in range(1,121):
        max_physical=10 if closed and d in range(51,61) else 16
        capacity=min(max_physical,12+plan.get(d,0))
        excess+=max(0,census[d]-capacity)
        blocked+=plan.get(d,0) if max_physical==10 else 0
        admitted=0
        for nights in DAYS[d]:
            if census[d]>=capacity:
                break
            for x in range(d,d+nights):
                census[x]+=1
            admitted+=1
        admissions.append(admitted)
    return dict(admissions=admissions,added_days=sum(plan.values()),peak_admitted=sum(admissions[40:80]),
        all_unplaced=sum(map(len,DAYS.values()))-sum(admissions),above_all=excess,
        later_unplaced=sum(len(DAYS[k]) for k in range(81,121))-sum(admissions[80:]),blocked_extra=blocked)

def lookup():
    return {(closed,label):independently_admit(plan,closed)
           for label,plan in enumerate_rosters() for closed in (0,6)}

class G07(unittest.TestCase):
    def test_all_clocks(self):
        menu=lookup()
        self.assertEqual(len(menu),390)
        baselines={s:menu[s,'base']['admissions'] for s in (0,6)}
        for r in result('calendars'):
            p=menu.pop((int(r['closed']),r['roster']))
            before=baselines[int(r['closed'])]
            after=p.pop('admissions')
            retained=sum(min(x,y) for x,y in zip(before,after))
            self.assertEqual(sum(after)-retained,int(r['regained']))
            self.assertEqual(sum(before)-retained,int(r['displaced']))
            for field,v in p.items():
                self.assertEqual(v,int(r[field]),(r['roster'],field))
        self.assertFalse(menu)

    def test_every_decision(self):
        grid=lookup()
        roster={}
        for stress,target in product([0,1],map(F,['2/3','7/10','3/4','4/5'])):
            possible=[]
            for label,_ in enumerate_rosters():
                states=[grid[s,label] for s in ([0,6] if stress else [0])]
                guaranteed=min(v['peak_admitted'] for v in states)
                if F(guaranteed,225)>=target:
                    possible.append((states[0]['added_days'],-guaranteed,max(v['all_unplaced'] for v in states),
                                     max(v['above_all'] for v in states),label))
            roster[stress,target]=min(possible) if possible else None
        matched=[]
        keys=set()
        for row in result('prices'):
            key=tuple(row.values())[:9]
            self.assertNotIn(key,keys)
            keys.add(key)
            limit,delay,size,mt,kind,stress,pt,setup,price=key
            m=office(int(limit),int(delay),int(size),int(setup),F(mt),kind)
            p=roster[int(stress),F(pt)]
            if setup=='4' and price=='1':
                matched.append({k:v for k,v in row.items() if k not in ('setup','price')})
            if m:
                rank,bought,quota=m
                self.assertEqual((rank[0],rank[2],'+'.join(rank[3])),
                    (int(row['maternal_cost']),int(row['travel']),row['sites']))
                self.assertEqual(row['purchased'],' '.join(k+str(bought[k]) for k in sorted(bought)))
                self.assertEqual(row['allocation'],' '.join(k+str(quota[k]) for k in N))
                self.assertEqual(F(row['minimum_share']),min(F(quota[k],N[k]) for k in N))
                self.assertEqual(int(row['maternal_slots']),sum(bought.values()))
                self.assertEqual(108-int(row['priority_gap']),sum(bought.values()))
            if p:
                a,b=(grid[s,p[-1]] for s in (0,6))
                self.assertEqual(row['roster'],p[-1])
                self.assertEqual(tuple(int(row[k]) for k in ('staffed_days','normal_peak','closure_peak',
                    'closure_blocked','normal_later_missed','closure_later_missed','worst_all_missed')),
                    (p[0],a['peak_admitted'],b['peak_admitted'],b['blocked_extra'],a['later_unplaced'],
                       b['later_unplaced'],p[2]))
            if not m or not p:
                status=('travel' if p else ('roster' if m else 'travel+roster'))
                self.assertEqual(row['status'],status)
                self.assertEqual((row['margin'],row['min_credits'],row['max_price']),('','',''))
            else:
                spent=rank[0]+p[0]*F(price)
                self.assertEqual(F(row['min_credits']),spent)
                self.assertEqual(F(row['margin'])+spent,96)
                self.assertEqual(row['status'],'fits' if spent<=96 else 'budget')
                if p[0]:
                    self.assertEqual(F(row['max_price'])*p[0]+rank[0],96)
                else:
                    self.assertEqual(row['max_price'],'unbounded')
        self.assertEqual(len(keys),7776)
        self.assertEqual(matched,result('comparison'))

    def test_boundary(self):
        self.assertEqual(N,dict(A=15,B=22,C=10,E=24,H=17,I=20))
        self.assertEqual(sum(len(DAYS[k]) for k in range(41,81)),225)
        a=office(45,20,2,4,F(1,3),'each')
        self.assertEqual(a[0],(42,2,1121,('North','West')))
        self.assertEqual(a[1],{'North':23,'West':15})
        self.assertIsNone(office(45,21,2,4,F(1,3),'each'))
        self.assertIsNone(office(45,20,1,4,F(1,3),'each'))
        self.assertEqual(office(45,20,2,4,F(1,3),'pooled')[0],(36,1,600,('West',)))
        viable=lookup()
        self.assertEqual(max(r['peak_admitted'] for (c,_),r in viable.items() if c==6 and r['added_days']<30),156)

    def test_reproduce(self):
        spec=importlib.util.spec_from_file_location('private_g07',ROOT/'run_g07.py')
        m=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        with TemporaryDirectory(dir=ROOT) as td:
            m.save(Path(td))
            dump=lambda path:{p.name:p.read_bytes() for p in path.glob('*.csv')}
            self.assertEqual(dump(Path(td)),dump(ROOT/'results'))
        self.assertEqual([int(r['rows']) for r in result('controls')],[12,144,1728,4,48,5952])

if __name__=='__main__':
    unittest.main()
