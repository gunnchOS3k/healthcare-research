"""Chronological queue oracle with explicit holds, resets and waiting-area occupancy."""
from collections import deque,defaultdict
import csv,heapq,itertools,math,tempfile,unittest
from pathlib import Path
import experiment as e

def timeline(rows,desks,bays,limit):
    seats=len(rows) if limit=='open' else limit
    office=desks;rooms=bays
    arrived=deque();blocked=deque();waiting=deque()
    state={i:[t] for i,(t,u,w) in enumerate(rows)}
    agenda=[(t,0,i) for i,(t,u,w) in enumerate(rows)];heapq.heapify(agenda)
    while agenda:
        clock=agenda[0][0]
        while agenda and agenda[0][0]==clock:
            _,kind,i=heapq.heappop(agenda)
            if kind==0:arrived.append(i)
            elif kind==1:blocked.append(i)
            else:rooms+=1
        while rooms and (waiting or blocked):
            if waiting:i=waiting.popleft()
            else:
                i=blocked.popleft();office+=1
                state[i].append(clock)
            rooms-=1;depart=clock+rows[i][2]
            state[i].extend([clock,depart,depart+10])
            heapq.heappush(agenda,(depart+10,2,i))
        while len(waiting)<seats and blocked:
            i=blocked.popleft();office+=1;waiting.append(i);state[i].append(clock)
        while arrived and office:
            i=arrived.popleft();office-=1
            end=clock+rows[i][1]
            state[i].extend([clock,end]);heapq.heappush(agenda,(end,1,i))
        assert 0<=office<=desks and 0<=rooms<=bays and len(waiting)<=seats
    assert not arrived and not waiting and not blocked and office==desks and rooms==bays
    return [tuple([i]+r) for i,r in state.items()]

class TestTransfer(unittest.TestCase):
    def test_replay_all_cells(self):
        for cell,k,(a,b) in itertools.product(e.CELLS,e.LIMITS,e.ARMS.values()):
            days=e.DAYS if cell==e.CELLS[1] else range(1,901,9)
            for day in days:
                r=e.draws(day,*cell)
                actual=sorted(e.simulate(r,a,b,k))
                self.assertEqual(actual,timeline(r,a,b,k))
                self.assertEqual(len(actual),len(r))
                self.assertAlmostEqual(sum(x.free-x.start for x in actual),
                    sum(x[1] for x in r)+sum(x.free-x.finish for x in actual),places=8)
                self.assertAlmostEqual(sum(x.reset-x.enter for x in actual),sum(x[2]+10 for x in r),places=8)
    def test_extremes(self):
        for k,a,b in itertools.product(e.LIMITS,[1,2,4],[1,2,5]):
            for rows in ([],[(0,5,20)]*10,[(0,10,10),(0,10,30),(15,5,10),(30,50,10),(30,35,20)]):
                t=e.simulate(rows,a,b,k)
                self.assertEqual(sorted(t),timeline(rows,a,b,k))
                if k==0:self.assertTrue(all(q.free==q.enter for q in t))
                if k=='open':self.assertTrue(all(q.finish==q.free for q in t))
        with self.assertRaises(ValueError):e.simulate([],1,1,-1)
        with self.assertRaises(ValueError):e.simulate([(8,1,1),(2,1,1)],2,3,0)
    def test_counting(self):
        rows=[e.Trace(0,0,30,40,45,70,600,610),e.Trace(1,0,31,41,50,71,601,611)]
        z=e.summarize(rows)
        self.assertEqual((z.mean,z.tail,z.out,z.active,z.over),(60.5,50,1,1,11))
        self.assertEqual(e.history.screen((0,0,-3,3),(0,0,-3,3))[0],'within')
    def test_recompute(self):
        def data(name):
            with (e.D/'results'/name).open() as f:return list(csv.DictReader(f))
        dif=defaultdict(lambda:defaultdict(dict))
        fields='rate shape scale places'.split()
        for r in data('days.csv'):
            case=tuple(r[k] for k in fields)
            self.assertEqual(int(r['out'])+int(r['active']),int(r['visits']))
            self.assertAlmostEqual(float(r['mean']),sum(float(r[f]) for f in ['intake','held','between']))
            dif[case][r['day']][r['arm']]=r
        self.assertEqual(len(dif),20)
        for name in ['levels.csv','changes.csv']:
            for r in data(name):
                case=tuple(r[k] for k in fields)
                self.assertEqual(len(dif[case]),900)
                for col,unit in [('mean','min'),('tail','pp')]:
                    def diff(key,d):
                        q=dif[key][d]
                        return float(q['bay'][col])-float(q['desk'][col])
                    values=[diff(case,d)-(diff(case[:3]+('open',),d) if name=='changes.csv' else 0) for d in dif[case]]
                    mu=sum(values)/900
                    se=math.sqrt(sum((v-mu)**2 for v in values)/(900*899))
                    for field,value in zip(['diff','se','lo','hi'],[mu,se,mu-e.Z*se,mu+e.Z*se]):
                        self.assertAlmostEqual(float(r[field+'_'+unit]),value,places=10)
    def test_regeneration(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp);e.run(out)
            self.assertEqual({p.name:p.read_bytes() for p in out.glob('*.csv')},
                             {p.name:p.read_bytes() for p in (e.D/'results').glob('*.csv')})
