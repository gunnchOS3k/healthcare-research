"""Independent numerical check by annual ledgers and full vertex enumeration."""
import csv
from itertools import product
from fractions import Fraction as Q
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import run

NAMES=('manual','subscribe','purchase')


def usd(action,state,c):
    if action=='manual':
        return 0.
    first,later,lag,down=state
    if action=='subscribe':
        first,later,lag,down=.5,.8,0,0
        initial,fee=5000,30000
    else:
        initial,fee=88000,8000
    cash=-initial
    for y in range(1,6):
        months=12-lag if y==1 else 12
        rate=first if y==1 else later
        hours=150*months*rate*(1-down)
        gain=min(c*hours,1000)*50
        cash+=(gain-fee-(4000 if y==1 else 0))/1.05**y
    return cash


def all_losses(cap,annual,floor,separate):
    plans=['manual']
    if cap>=5000 and annual>=34000:
        plans.append('subscribe')
    if cap>=88000 and annual>=12000:
        plans.append('purchase')
    loss={plan:0 for plan in plans}
    edges={floor,.75}
    # Always include the possible intermediate saturation point.
    if floor<1000/1440:
        edges.add(1000/1440)
    for z in product((.2,.3,.5),(.65,.8),(0,6),(0,.1)):
        a,b,lag,d=z
        candidates=set(edges)
        for hours in (1800*a*(1-lag/12)*(1-d),1800*b*(1-d)):
            if floor<1000/hours<.75:
                candidates.add(1000/hours)
        for cs,cp in product(candidates,repeat=2):
            if not separate and cs!=cp:
                continue
            v={k:usd(k,z,cs if k=='subscribe' else cp) for k in plans}
            for k in v:
                loss[k]=max(loss[k],max(v.values())-v[k])
    return loss


def results(name):
    with (run.ROOT/'results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Regret(unittest.TestCase):
    def test_full_regions(self):
        regions=results('regions')
        for cap,annual,kind in product([70000,90000],[30000,35000],['shared','separate']):
            cells=[r for r in regions if (int(r['capital']),int(r['annual']),r['structure'])==(cap,annual,kind)]
            begin=Q(0)
            for row in cells:
                a,b=Q(row['lo']),Q(row['hi'])
                self.assertEqual(a,begin)
                self.assertLess(a,b)
                begin=b
                for fraction,column in [(0,'at_lo'),(.25,'interior'),(.5,'interior'),(.75,'interior'),(1,'at_hi')]:
                    x=float(a)+fraction*float(b-a)
                    reference=all_losses(cap,annual,x,kind=='separate')
                    best=next(k for k,r in reference.items() if r-min(reference.values())<1e-6)
                    self.assertEqual(row[column],best)
                    for k in NAMES:
                        start,end=row[k+'_lo_usd'],row[k+'_hi_usd']
                        if k in reference:
                            interpolated=(1-fraction)*float(start)+fraction*float(end)
                            self.assertAlmostEqual(interpolated,reference[k],delta=.0050001)
                            self.assertLessEqual(float(end),float(start))
                        else:
                            self.assertEqual((start,end),('barred','barred'))
            self.assertEqual(begin,Q(3,4))

    def test_witness_and_sets(self):
        shared={}
        for row in results('witnesses'):
            x=float(row['floor'])
            z=tuple(float(row[col]) for col in ('initial','steady','months','downtime'))
            a,b=float(Q(row['chosen_rate'])),float(Q(row['oracle_rate']))
            self.assertTrue(x<=a<=.75 and x<=b<=.75)
            if row['structure']=='shared':
                self.assertEqual(a,b)
            k=row['chosen']
            v=usd(k,z,a)
            w=usd(row['oracle'],z,b)
            loss=float(row['regret_usd'])
            self.assertAlmostEqual(w-v,loss,delta=.005)
            key=(int(row['capital']),int(row['annual']),x)
            truth=all_losses(*key,row['structure']=='separate')
            self.assertAlmostEqual(loss,truth[k],delta=.005)
            self.assertEqual(int(row['minimax']),int(k==min(truth,key=truth.get)))
            if row['structure']=='shared':
                shared[key,k]=loss
            else:
                self.assertGreaterEqual(loss,shared[key,k])

    def test_structural_penalty(self):
        for row in results('penalties'):
            key=(int(row['capital']),int(row['annual']),float(row['floor']))
            s=all_losses(*key,False)
            t=all_losses(*key,True)
            winner=min(s,key=s.get)
            self.assertEqual(winner,row['shared_action'])
            self.assertEqual(min(t,key=t.get),row['separate_action'])
            self.assertAlmostEqual(t[winner]-min(t.values()),float(row['excess_usd']),delta=.005)

    def test_payroll_and_tie(self):
        z=run.PATHS[-1]
        # Saturated later years leave only year-one gain.
        delta=run.value('subscribe',z,Q(3,4))-run.value('subscribe',z,Q(25,36))
        self.assertEqual(delta,50*900*(Q(3,4)-Q(25,36))/Q('1.05'))
        exact=Q(37762639,77872380)
        self.assertEqual(run.value('subscribe',z,exact),0)
        actions=run.allowed(90000,35000)
        for x,expected in [(exact,'manual'),(exact+Q(1,10**12),'subscribe')]:
            risk={k:run.worst(actions,'separate',k,x)[0] for k in actions}
            self.assertEqual(run.winner(risk),expected)
        self.assertEqual(run.allowed(0,0),('manual',))
        self.assertEqual(run.allowed(88000,34000),NAMES)
        self.assertEqual(run.allowed(87999,33999),('manual',))

    def test_invalid(self):
        for x in [Q(-1,20),Q(19,25)]:
            with self.assertRaises(ValueError):
                run.worst(NAMES,'shared','manual',x)
        with self.assertRaises(ValueError):
            run.allowed(-1,4000)
        with self.assertRaises(ValueError):
            run.worst(NAMES,'unknown','purchase',Q(1,2))

    def test_replay(self):
        run.verify_grid()
        with TemporaryDirectory() as name:
            fresh=Path(name)
            run.run(fresh)
            snapshot=lambda p:{x.name:x.read_bytes() for x in p.iterdir()}
            self.assertEqual(snapshot(fresh),snapshot(run.ROOT/'results'))
