from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import run as m


def rows(k):
    return m.read(m.HERE/'results'/(k+'.csv'))


class Extensions(TestCase):
    def test_itinerary(self):
        source=m.read(m.HERE/'itinerary.csv')
        self.assertEqual(m.screen(source,1020,30,30,120),[1,2])
        self.assertEqual(m.screen(source,1020,30,0,120),[1,2,3])
        self.assertEqual(m.screen(source,840,30,0,120),[1,2])
        with self.assertRaises(ValueError):
            m.screen(source,840,-1,0,120)

    def test_dedup(self):
        old=m.read(m.PROJECTS/'CP-02/results/plans.csv')
        ref={(r['window'],int(r['cutoff_min']),r['plan']):r for r in old}
        count=0
        for r in rows('offers'):
            w,s,k=r['setting'].split()
            if (w,int(s),k) in ref:
                prev=ref[w,int(s),k]
                self.assertEqual(r['incremental'],prev['added_no_vehicle'])
                self.assertEqual(r['redundant'],prev['duplicate_no_vehicle'])
                count+=1
            if r['setting']=='day 30 B+C':
                self.assertEqual(int(r['incremental']),3055+1707-98)
                self.assertEqual(int(r['worst_retained']),1707)
        self.assertGreater(count,0)

    def test_shifts(self):
        baseline=rows('HW-01')[0]
        gap=50*(135/280+26/70-28/75-82/350)
        self.assertAlmostEqual(float(baseline['exhaustion_gap_pp']),gap,6)
        self.assertEqual({r['exit_gap_pp'] for r in rows('HW-01')},{'-1.0'})

    def test_content(self):
        for r in rows('HQ-05'):
            self.assertAlmostEqual(float(r['verified_pct']),(116-int(r['missed_errors']))*100/120,6)
            self.assertEqual(int(r['false_alerts']),8)
        self.assertEqual(sum(int(r['passes']) for r in rows('HQ-05')),4)

    def test_collections(self):
        src=m.read(m.PROJECTS/'VC-01/months.csv')
        old=m.read(m.PROJECTS/'VC-01/results/summary.csv')
        for r in old:
            if r['plan']=='linked' and r['lag']=='3' and r['share_pct']=='50' and r['outside_pct']=='100':
                old_result=[float(r[k]) for k in ('margin','low_cash','close16')]
        self.assertEqual(m.cash(src,0,100,4,50,100)[:3],old_result)
        self.assertEqual(m.cash(src,20,0,12,100,200)[0],-288000)
        self.assertEqual(m.cash(src,0,100,12,50,100)[2],37131.2)
        with self.assertRaises(ValueError):
            m.cash(src,-150,100,12,50,100)

    def test_clean(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            m.run(p)
            def files(d):
                return {f.name:f.read_bytes() for f in d.glob('*.csv')}
            self.assertEqual(files(p),files(m.HERE/'results'))
            for k in ('PH-01','CP-02','HQ-05','HW-01','VC-01'):
                self.assertEqual(len(rows(k)),len({r['setting'] for r in rows(k)}))
