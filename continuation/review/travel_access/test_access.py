from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
from itertools import combinations_with_replacement
from records import load,areas,flexible,fixed,HERE,PACKET
from run import build
from walkin import ready,need,analyze,INF
from household import combine,bounds
from independent import valid,search,timing,households


class Audit(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trips,cls.hours,cls.region,*cls.tracts=load()

    def summary(self,grid,choice,stress='main',limit=30):
        return analyze(self.trips,('Tue',self.hours['Tue']),limit,grid,choice,stress)[0]

    def test_controls(self):
        self.assertEqual(len(areas(self.region)),4)
        self.assertEqual(flexible(self.trips,self.hours),24)
        self.assertEqual(fixed(self.trips,self.hours),(640,258,32))

    def test_time_and_choice(self):
        for grid,mode,floor,supplement in [(0,'fixed',207,'none'),(0,'flexible',207,'none'),
                              (15,'fixed',160,765),(15,'flexible',105,780),(1,'flexible',104,778)]:
            result=self.summary(grid,mode)
            self.assertEqual((result['wait_for_two'],result['extra_for_two']),(floor,supplement))
        stops=(522,642,780,882,1002)
        for wait,count in [(104,1),(105,2)]:
            self.assertEqual(sum(valid(a,b,stops,'flexible',wait) for a,b in [(675,760),(722,862)]),count)

    def test_interior(self):
        stops=(522,642,765,882,1002)
        self.assertTrue(all(valid(t,t,stops,'flexible',90) for t in [722,765,792,862]))
        self.assertFalse(valid(765.5,765.5,stops,'flexible',90))
        self.assertFalse(valid(722,862,stops,'flexible',90))
        self.assertEqual(need(722,862,stops,'flexible'),117)

    def test_continuous(self):
        for a,b in combinations_with_replacement(range(3,12),2):
            for stops in ((3,5,10),(5,6,7,11),(10,)):
                for rule in ('fixed','flexible'):
                    val=search(a,b,stops,rule)
                    self.assertEqual(need(a,b,stops,rule),INF if val is None else val)
                    if rule=='flexible' and val is not None:
                        waits=[min(t-k/2 for t in stops if t>=k/2) for k in range(2*a,2*b+1)]
                        self.assertTrue(val-1<max(waits)<=val)

    def test_failure_states(self):
        for stress in ('outbound_link_lost','return_link_lost','no_intake','long_visit','no_early_wait'):
            r=self.summary(15,'flexible',stress)
            self.assertEqual(r['wait_for_two'],'impossible')
            self.assertEqual(r['verified_routes'],0)
        self.assertEqual(self.summary(15,'flexible','lost_return3')['wait_for_two'],165)
        self.assertEqual(self.summary(15,'flexible',limit=45)['protected_90'],0)

    def test_all_cases(self):
        self.assertEqual(timing(self.trips,self.hours),(80,68,11226))
        self.assertEqual(households(*self.tracts),(206,4))

    def test_all_tiny_tables(self):
        for n in range(8):
            for v in range(n+1):
                for d in range(n+1):
                    vv=(1<<v)-1
                    possible={(vv&i).bit_count() for i in range(1<<n) if i.bit_count()==d}
                    self.assertEqual(bounds(n,v,d),(min(possible),max(possible)))

    def test_rejections(self):
        bad=[dict(r) for r in self.tracts[1]]
        bad[0]['B28001_E001']='0'
        with self.assertRaises(ValueError):
            combine(self.region,self.tracts[0],bad,self.tracts[2])
        with self.assertRaises(ValueError):
            need(20,10,(20,),'fixed')
        with self.assertRaises(ValueError):
            ready(self.trips[0],self.hours['Thu'],4)

    def test_packet(self):
        with ZipFile(HERE/'results/practice.zip') as z:
            self.assertEqual(z.namelist(),list(PACKET))
            self.assertEqual(len(z.namelist()),6)
            for name,path in PACKET.items():
                self.assertEqual(z.read(name),path.read_bytes())

    def test_reproduction(self):
        saved=HERE/'results'
        with TemporaryDirectory(dir=HERE) as tmp:
            other=Path(tmp)/'rebuilt'
            build(other)
            self.assertEqual({p.name:p.read_bytes() for p in saved.iterdir()},
                             {p.name:p.read_bytes() for p in other.iterdir()})
