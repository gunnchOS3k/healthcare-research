from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
from history import HERE,PACKET,load,office_controls,district_controls
from service import solve,choose,choice_map,menu,price_limits
from independent import verify
from run import build


def brute_two_weeks(calendar,params):
    """All feasible allocations and block choices, no state compression or prefix pruning."""
    budget,t,floor,relief,loss=params
    prev=[]
    for index,(_,paid,coverage,new) in enumerate(calendar):
        catalog=[]
        for a,b,c in product(range(floor,9),range(floor,7),range(floor,6)):
            cost=100*a+200*b+150*c
            h=a+2*b+2*c+int(c>0)
            if cost>budget or h>16:
                continue
            for n in range(sum(x[3] for x in calendar[:index+1])+1):
                if coverage+t+h+4*n<=paid+relief:
                    catalog.append((n,a,b,c,cost))
        prev.append(catalog)
    result={}
    for (p,q) in product(*prev):
        completed=p[0]+q[0]
        backlog=calendar[0][3]+calendar[1][3]-completed
        if backlog<0:
            continue
        rank=(sum(p[1:4])+sum(q[1:4]),-(calendar[0][3]-p[0]+backlog),-p[4]-q[4],(p[:4],q[:4]))
        if completed not in result or rank>result[completed]:
            result[completed]=rank
    return result


class Service(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs,cls.weeks=load()
        cls.choices=choice_map(cls.inputs)
        cls.focus=(1400,8,1,12,0)

    def solve(self,*args):
        return solve(self.weeks,self.choices,*args)

    def test_original(self):
        self.assertEqual(district_controls()['later'],192)
        self.assertEqual(office_controls(self.weeks)['weeks'],1404)

    def test_all(self):
        self.assertEqual(verify(self.weeks),(24960,6440,863,616,1152,288,3744))

    def test_direct_enumeration(self):
        params=(800,16,1,0,0)
        self.assertEqual(solve(self.weeks[:2],self.choices,*params)[0],brute_two_weeks(self.weeks[:2],params))
        self.assertEqual(solve(self.weeks[:2],self.choices,*self.focus)[0],brute_two_weeks(self.weeks[:2],self.focus))

    def test_capacity_proof(self):
        options=[r for r in menu(self.inputs) if min(r.vector)>=1 and r.usd<=1400]
        self.assertEqual(max(r.count for r in options),11)
        self.assertTrue(all(r.hours>=r.count+3 for r in options))
        available=sum(r[1]+12-r[2]-8 for r in self.weeks)
        self.assertEqual(available,366)
        self.assertEqual(11+available-64*4-20-12*3,65)
        dp,_,_=self.solve(*self.focus)
        self.assertEqual((dp[64][0],dp[32][0],choose(dp,32)),(65,137,39))

    def test_schedule_order(self):
        dp,_,_=self.solve(*self.focus)
        self.assertEqual(dp[64][3][0],(4,8,1,2))
        self.assertEqual(dp[64][3][3],(0,3,1,1))
        self.assertEqual(sum(step[0] for step in dp[64][3]),64)

    def test_failures(self):
        for args,week,gate in [((1400,8,1,12,8),4,'district_time'),((500,0,2,20,0),1,'district_budget'),
                               ((1400,16,0,12,8),4,'teaching'),((1400,0,0,0,8),4,'coverage')]:
            self.assertEqual(self.solve(*args),({},week,gate))
        dp,_,_=self.solve(1400,0,3,12,0)
        self.assertEqual(max(dp),59)
        self.assertIsNone(choose(dp,64))

    def test_support(self):
        dp,_,_=self.solve(*self.focus)
        values={k:v[0] for k,v in dp.items()}
        self.assertEqual(price_limits(values,60),(4,4,1))
        self.assertEqual([k for k,v in values.items() if v+4*k==321],list(range(53,65)))
        # A separate arithmetic unit test for a nonconcave sequence.
        self.assertEqual(price_limits({0:4,1:1,2:0},1),(3,1,0))

    def test_pack(self):
        with ZipFile(HERE/'results/practice.zip') as z:
            self.assertEqual(sorted(z.namelist()),['districts.csv','quarter.csv'])
            for key,path in PACKET.items():
                self.assertEqual(z.read(key),path.read_bytes())

    def test_regenerate(self):
        saved=HERE/'results'
        with TemporaryDirectory(dir=HERE) as tmp:
            new=Path(tmp)/'outputs'
            build(new)
            self.assertEqual({p.name:p.read_bytes() for p in saved.iterdir()},
                             {p.name:p.read_bytes() for p in new.iterdir()})
