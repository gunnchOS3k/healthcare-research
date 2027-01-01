"""Independent run detector, balanced block construction, brute-force regret and rebuild."""
from collections import defaultdict,Counter
from itertools import combinations,product
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
import csv,importlib.util,unittest

HERE=Path(__file__).resolve().parent
def read(p):
    with (HERE/p).open(newline='') as f:
        return list(csv.DictReader(f))
def table(name):
    return read('results/'+name+'.csv')

def detect(y,step,width,offset):
    cuts=sorted({0,len(y),*range(offset,len(y),width)})
    out=[]
    for l,h in zip(cuts,cuts[1:]):
        pos=l
        prev=-step
        while pos<h:
            if y[pos]<=.5:
                pos+=1
                continue
            start=pos
            while pos<h and y[pos]>.5:
                pos+=1
            peak=y.index(max(y[start:pos]),start,pos)
            if peak-prev>=step:
                out.append(peak)
                prev=peak
    return out

def pieces(n):
    for p in combinations(range(1,14),n-1):
        cuts=(0,)+p+(14,)
        yield [b-a for a,b in zip(cuts,cuts[1:])]

def rosters(n,cost):
    work=[tuple(map(int,r.values())) for r in read('../../ergonomics/HW-05/inputs/work.csv')]
    generated=0
    rows=[]
    for even,odd in product(pieces(n//2+1),pieces((n+1)//2)):
        roles=[]
        for a,b in zip(even,odd):
            roles.extend([0]*a+[1]*b)
        if n%2==0:
            roles.extend([0]*even[-1])
        generated+=1
        job=check=longest=active=i=0
        changes=[]
        exposure=[0,0]
        for block,off,s,r in work:
            job+=s
            check+=r
            if off:
                active=0
                continue
            owner=roles[i]
            swap=i>0 and roles[i-1]!=owner
            if swap:
                changes.append(block)
                active=0
            available=15-cost*swap
            active+=available
            longest=max(longest,active)
            served=min(job,available)
            exposure[i//14]+=served*(1-2*owner)
            job-=served
            check=max(check-available,0)
            i+=1
        if longest<=90:
            rows.append((job+check,job,longest,abs(sum(exposure)),tuple(changes),*exposure))
    best=min(row[:2] for row in rows)
    possible=sorted(row[2:] for row in rows if row[:2]==best)
    return (generated,len(rows),len(possible),*best),possible

def weight_key(row):
    return int(row['swaps']),int(row['lost']),row['sequence']
def label(s):
    return '+'.join(map(str,s[2]))

class C05(unittest.TestCase):
    def test_counts(self):
        ys=defaultdict(list)
        for r in read('../../movement/WR-05/inputs/signals.csv'):
            ys[r['trace']].append(float(r['value']))
        spans=defaultdict(list)
        for r in read('../workplace_tasks/results/event_labels.csv'):
            spans[r['trace']].append((int(r['start']),int(r['stop_exclusive'])))
        saved=defaultdict(list)
        for r in read('../../movement/results/peaks.csv'):
            saved[r['setting'],r['trace']].append(int(r['accepted_sample']))
        for r in read('../workplace_tasks/results/errors.csv'):
            key=r['trace']
            step={'0.25':5,'0.55':11,'1.1':22}[r['separation_s']]
            hits=detect(ys[key],step,20*int(r['window_s']),int(r['offset_samples']))
            if r['window_s']=='60':
                self.assertEqual(saved.pop(('-'.join(list(r.values())[:3]),key)),hits)
            identified={h:i for i,(a,b) in enumerate(spans[key]) for h in range(a,b)}
            events=[identified[h] for h in hits if h in identified]
            self.assertEqual((len(hits),len(spans[key])-len(set(events)),len(events)-len(set(events)),
                              len(hits)-len(events)),tuple(int(r[k]) for k in ['counted','missed','duplicates','quiet']))
        self.assertFalse(saved)

    def test_all_rotations_and_intervals(self):
        choices=defaultdict(list)
        for r in table('comparison'):
            choices[weight_key(r)].append(r)
        bands=defaultdict(list)
        for r in table('sweep'):
            bands[weight_key(r)].append(r)
        for info in table('pools'):
            n,c=int(info['swaps']),int(info['lost'])
            counts,possible=rosters(n,c)
            self.assertEqual(counts,tuple(map(int,list(info.values())[2:])))
            # Full list sorted by assignment run, unweighted imbalance and numeric change times.
            for order in ('AB','BA'):
                key=n,c,order
                pool=possible if order=='AB' else [(l,m,b,y,x) for l,m,b,x,y in possible]
                @lru_cache(None)
                def best(a,b):
                    return min(pool,key=lambda s:abs(s[3]*a+s[4]*b))
                def delta(s,a,b):
                    return a*s[3]+b*s[4]
                robust=min(pool,key=lambda s:max(abs(delta(s,1,1)),abs(delta(s,1,2))))
                simple=min(pool,key=lambda s:s[1])
                self.assertEqual(len(choices[key]),120)
                for row in choices.pop(key):
                    a,b,x,y=[int(row[f]) for f in ['reference_a','reference_b','count_a','count_b']]
                    ideal=best(a,b)
                    selected=best(x,y)
                    self.assertEqual([row[k] for k in ['detected','guarded','minutes','benchmark']],
                                     list(map(label,[selected,robust,simple,ideal])))
                    actual=delta(selected,a,b)
                    predicted=delta(selected,x,y)
                    minimal=abs(delta(ideal,a,b))
                    rg=delta(robust,a,b)
                    test=[predicted,actual,rg,delta(simple,a,b),minimal,abs(actual)-minimal,abs(rg)-minimal,
                          int(predicted*actual<0),int(predicted==0),int(actual==0),int(selected!=ideal),counts[3]]
                    self.assertEqual(test,list(map(int,list(row.values())[16:])))
                self.assertEqual([v for r in bands[key] for v in range(int(r['from_b']),int(r['through_b'])+1)],list(range(181)))
                for r in bands.pop(key):
                    for v in range(int(r['from_b']),int(r['through_b'])+1):
                        winner=best(60,v)
                        self.assertEqual((label(winner),delta(winner,60,80),delta(winner,60,120)),
                                (r['selected'],int(r['paused_gap']),int(r['continuous_gap'])))
        self.assertFalse(choices or bands)

    def test_scope_and_boundary(self):
        rows=table('comparison')
        self.assertEqual([sum(int(r[k])>0 for r in rows) for k in ['excess','plan_change','role_reversal']],
                         [960,968,467])
        self.assertEqual(Counter((int(r['excess'])>int(r['guarded_excess']))-
                    (int(r['excess'])<int(r['guarded_excess'])) for r in rows),{1:723,0:1325,-1:112})
        self.assertEqual(len({r['detected'] for r in rows if weight_key(r)==(6,2,'AB')}),1)
        self.assertEqual([(r['reported1'],r['reference1']) for r in table('example')
                  if r['rule']=='detected' and r['spacing']=='0.55'],[('10112','13820')])
        stress={v:int(r['paused_gap']) for r in table('sweep') if weight_key(r)==(5,0,'BA')
                  for v in range(int(r['from_b']),int(r['through_b'])+1)}
        self.assertEqual([stress[k] for k in (43,44,45,79,80,81)],[1600,1360,40,40,0,40])

    def test_witnesses_and_repeated_settings(self):
        original=read('../../ergonomics/HW-05/inputs/work.csv')
        for name,cost,left,first in [('secondary',0,4,'b'),('example',2,6,'a')]:
            for r in table(name):
                # Recreate individual assignments using parity of prior exchanges.
                switches=[int(z) for z in r['swaps'].split('+')]
                self.assertEqual(len(switches),5 if cost==0 else 6)
                counts=Counter()
                pending=pos=0
                for block,values in enumerate(original,1):
                    pending+=int(values['scheduling'])
                    if int(values['break']):
                        continue
                    owner=1+sum(b<=block for b in switches)%2
                    template=first if pos<14 else ('a' if first=='b' else 'b')
                    available=15-int(block in switches)*cost
                    counts[template+str(owner)]+=min(pending,available)
                    pending=max(pending-available,0)
                    pos+=1
                self.assertEqual((pending,int(r['pending'])),(left,left))
                self.assertEqual(dict(counts),{k:int(r[k]) for k in ['a1','b1','a2','b2']})
                a,b={'0.25':(60,80),'0.55':(60,44),'1.1':(33,28)}[r['spacing']]
                for worker in ('1','2'):
                    x,y=counts['a'+worker],counts['b'+worker]
                    self.assertEqual((int(r['reported'+worker]),int(r['reference'+worker])),
                                     (a*x+b*y,60*x+80*y))
        unique=defaultdict(set)
        for r in table('comparison'):
            unique[weight_key(r),r['reference_b']].add(tuple(int(r[k]) for k in
                                    ['minutes_gap','guarded_gap','guarded_excess']))
        self.assertEqual(len(unique),36)
        self.assertTrue(all(len(x)==1 for x in unique.values()))
        pairs=[next(iter(x)) for x in unique.values()]
        self.assertEqual(sum(abs(y)<abs(x) for x,y,z in pairs),18)
        self.assertEqual(sum(abs(y)==abs(x) for x,y,z in pairs),18)
        self.assertEqual(sum(z>0 for x,y,z in pairs),11)
        self.assertEqual(sum(r['reported_tie']=='1' and r['true_tie']=='0' for r in table('comparison')),218)

    def test_rebuild(self):
        spec=importlib.util.spec_from_file_location('private_c05',HERE/'run_c05.py')
        model=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(model)
        with TemporaryDirectory(dir=HERE) as d:
            model.save(Path(d))
            snapshot=lambda root:{p.name:p.read_bytes() for p in root.glob('*.csv')}
            self.assertEqual(snapshot(HERE/'results'),snapshot(Path(d)))
        self.assertEqual([int(r['checked']) for r in table('controls')],[12,1363,640,120,240,36,1152,864])

if __name__=='__main__':
    unittest.main()
