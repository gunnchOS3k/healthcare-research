"""Independent floating minute event clock and reconstruction from frozen records."""
from collections import Counter,defaultdict,deque
import csv
from heapq import heappop,heappush
from pathlib import Path
from statistics import fmean
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest
import replay

HERE=Path(__file__).resolve().parent
DATA=HERE/'results'


def records(file):
    with file.open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def clock(stream):
    # Two desks. Insert each transfer in finish order, independently of visit ID.
    server=[0.,0.]
    pending=[]
    for arrival,visit,duration,obs in sorted(stream):
        i=server.index(min(server))
        start=max(server[i],arrival)
        server[i]=start+duration
        pending.append((server[i],visit,start-arrival,obs))
    return sorted(pending)


def events(transfers,obs,bay,turn,linked):
    # Chronological processing. Do not select the next room by its departure.
    rooms=7 if bay else 6
    workers=(1 if bay else 2) if linked else len(obs)
    waiting=deque()
    queue=[]
    total=0.
    late=0
    for i,(end,visit,intake_wait,_) in enumerate(transfers):
        heappush(queue,(end,2,visit,i))
        total+=intake_wait
    cleaning=0
    while queue:
        time,event,visit,i=heappop(queue)
        if event==2:
            waiting.append(i)
        elif event==1:
            if workers:
                workers-=1
                heappush(queue,(time+turn,0,visit,i))
            else:
                cleaning+=1
        else:
            rooms+=1
            if cleaning:
                cleaning-=1
                heappush(queue,(time+turn,0,visit,i))
            else:
                workers+=1
        while waiting and rooms:
            j=waiting.popleft()
            total+=time-transfers[j][0]
            rooms-=1
            late+=time+obs[j]>600
            heappush(queue,(time+obs[j],1,transfers[j][1],j))
    if waiting or cleaning or rooms!=(7 if bay else 6):
        raise ValueError('Incomplete replay')
    return total/len(obs),late,max(0.,time-600.)


def gaps(t,values,duration,linked):
    left=events(t,values,True,duration,linked)
    right=events(t,values,False,duration,linked)
    return [a-b for a,b in zip(left,right)]


class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.visits=defaultdict(list)
        for r in records(HERE.parents[2]/'projects/EX-01/arrivals.csv'):
            cls.visits[r['demand'],int(r['day'])].append(
                (float(r['arrival']),int(r['visit']),float(r['intake']),float(r['observation'])))
        cls.inputs={}
        for k,stream in cls.visits.items():
            events=clock(stream)
            cls.inputs[k]=(events,[t[3] for t in events],[r[3] for r in sorted(stream)])

    def test_controls_and_identity(self):
        row,=records(DATA/'controls.csv')
        self.assertEqual([int(x) for x in row.values()],[260,1920,48,6])
        rows=records(DATA/'links.csv')
        self.assertEqual(len(rows),3801)
        counts=Counter()
        touched=set()
        for r in rows:
            key=r['demand'],int(r['day'])
            i=int(r['transfer_position'])-1
            true=self.inputs[key][0][i][1]
            wrong=sorted(self.visits[key])[i][1]
            self.assertEqual((true,wrong),(int(r['visit']),int(r['arrival_order_source'])))
            self.assertEqual(int(true!=wrong),int(r['wrong']))
            if true!=wrong:
                counts[key[0]]+=1
                touched.add(key)
        self.assertEqual(counts,{'usual':310,'surge':466})
        self.assertEqual(len(touched),79)
        self.assertEqual(len(set((r['demand'],r['day'],r['visit']) for r in rows)),3801)
        for t,a,b in self.inputs.values():
            self.assertEqual(sorted(a),sorted(b))
        _,days=replay.load()
        for rows in days.values():
            self.assertEqual(replay.transfer(rows,2),replay.transfer(rows[::-1],2))
        with self.assertRaises(ValueError):
            replay.transfer(rows+[rows[-1]],2)

    def test_all_comparisons_with_separate_clock(self):
        primary=records(DATA/'decisions.csv')
        fine=records(DATA/'boundary.csv')
        days={(r['demand'],r['model'],int(r['reset_min']),int(r['day'])):r for r in records(DATA/'days.csv')}
        self.assertEqual((len(primary),len(fine),len(days)),(164,32,480))
        for r in primary+fine:
            d=r['demand']
            model=r.get('model','linked')
            m=float(r['reset_min']) if 'reset_min' in r else int(r['reset_seconds'])/60.
            comparisons=[]
            for day in range(1,41):
                t,a,b=self.inputs[d,day]
                pair=(*gaps(t,a,m,model=='linked'),*gaps(t,b,m,model=='linked'))
                comparisons.append(pair)
                labels=['key_gap','key_remaining_gap','key_overrun_gap','position_gap','position_remaining_gap','position_overrun_gap']
                if 'reset_min' in r and m in (10,15,20):
                    base=days[d,model,int(m),day]
                    for label,value in zip(labels,pair):
                        self.assertAlmostEqual(value,float(base[label]),delta=0.000001)
            aggregate=list(map(fmean,zip(*comparisons)))
            for label,value in zip(labels,aggregate):
                if label in r:
                    self.assertAlmostEqual(value,float(r[label]),delta=0.000001)
            for label,value in [('key_pick',aggregate[0]),('position_pick',aggregate[3])]:
                self.assertEqual(r[label],'bay' if value<0 else 'reset')
            self.assertEqual(int(r['different']),int(r['key_pick']!=r['position_pick']))
            if 'opposite_days' in r:
                changes=sum(a[0]*a[3]<0 and min(abs(a[0]),abs(a[3]))>1e-6 for a in comparisons)
                self.assertEqual(int(r['opposite_days']),changes)
        self.assertEqual(sum(int(r['different']) for r in primary),0)
        reversals=[(r['demand'],int(r['reset_seconds'])) for r in fine if int(r['different'])]
        self.assertEqual(reversals,[('usual',730),('surge',721),('surge',722)])

    def test_all_single_pair_overtakes(self):
        expect={}
        for (d,day),stream in self.visits.items():
            t,a,_=self.inputs[d,day]
            place=[r[1] for r in t]
            for rank,(u,v) in enumerate(zip(sorted(stream),sorted(stream)[1:]),1):
                i,j=place.index(u[1]),place.index(v[1])
                if i>j:
                    swapped=a.copy()
                    swapped[i],swapped[j]=a[j],a[i]
                    expect[d,day,rank]=gaps(t,swapped,15,True)[0]
        self.assertEqual(len(expect),388)
        for r in records(DATA/'single.csv'):
            number=expect.pop((r['demand'],int(r['day']),int(r['position'])))
            self.assertAlmostEqual(number,float(r['swapped_gap']),delta=1e-6)
            self.assertEqual(r['opposite'],'0')
        self.assertFalse(expect)

    def test_pairing_example_and_horizon(self):
        trace=records(DATA/'trace.csv')
        self.assertEqual(len(trace),112)
        group=[r for r in trace if r['visit']=='6' and r['plan']=='bay']
        self.assertEqual([(r['pairing'],r['source']) for r in group],[('key','6'),('position','5')])
        self.assertEqual(group[0]['bay_start'],group[1]['bay_start'])
        self.assertNotEqual(group[0]['departure'],group[1]['departure'])
        # A last departure on the boundary still needs its reset.
        t=[(590.,1,0.,10.)]
        self.assertEqual(events(t,[10.],True,15.,True),(0.,0,15.))
        self.assertEqual(events(t,[10.1],True,15.,True)[1],1)

    def test_published_arithmetic(self):
        expected=[8-37.2,24-8,.4-.77,.48-.93,39-37.2,55-39,.26-.062,.49-.88,.88-.062,
                  775018/958057*100,958057-775018-169222,76932-69339-38782,790397+167660-775018,
                  60.5-15.1,(1-15.1/60.5)*100,284.6-239.2,(1-239.2/284.6)*100]
        rows=records(DATA/'external.csv')
        self.assertEqual(len(rows),len(expected))
        for r,x in zip(rows,expected):
            self.assertAlmostEqual(float(r['value']),x,delta=1e-6)
        self.assertEqual(69339+124952+155210+138984+250766+35767,775018)

    def test_fresh_files(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            dest=Path(tmp)/'run'
            for file,out in [('replay.py',dest),('boundary.py',dest/'boundary.csv')]:
                run([sys.executable,'-B',str(HERE/file),'--new',str(out)],check=True,capture_output=True)
            self.assertEqual({p.name:p.read_bytes() for p in dest.iterdir()},
                             {p.name:p.read_bytes() for p in DATA.iterdir()})

if __name__=='__main__':
    unittest.main()
