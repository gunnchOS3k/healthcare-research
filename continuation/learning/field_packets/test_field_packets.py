"""Instructor-side tests. All references to historical outcomes stay outside the packets."""
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from unittest import TestCase
import csv
import hashlib
import importlib.util
import re

HERE=Path(__file__).resolve().parent
REVIEW=HERE.parents[1]/'review'


def module(name):
    spec=importlib.util.spec_from_file_location('field_packets_'+name,HERE/(name+'.py'))
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


build,spot=module('build'),module('spot')


def pick(file,**keys):
    with (REVIEW/file).open(encoding='utf-8',newline='') as stream:
        hits=[r for r in csv.DictReader(stream) if all(r[k]==str(v) for k,v in keys.items())]
    if len(hits)!=1:
        raise AssertionError((file,keys,len(hits)))
    return hits[0]


class Packets(TestCase):
    def test_contract(self):
        self.assertEqual({p.stem for p in HERE.glob('*.zip')},{f.__name__ for f in spot.CASES})
        count=0
        for name,(project,title,files) in build.PACKETS.items():
            with ZipFile(HERE/(name+'.zip')) as z:
                self.assertIsNone(z.testzip())
                allowed=['START.md','lesson.md','design.md','files.sha256']+['inputs/'+k for k in files]
                self.assertEqual(sorted(allowed),sorted(z.namelist()))
                self.assertEqual(re.findall(rb'^## ([1-7])\. ',z.read('lesson.md'),re.M),[str(i).encode() for i in range(1,8)])
                self.assertIn(project.encode(),z.read('START.md'))
                self.assertIn(build.VERSION.encode(),z.read('START.md'))
                names=set()
                for line in z.read('files.sha256').decode().splitlines():
                    h,p=line.split(maxsplit=1)
                    self.assertNotIn(p,names)
                    names.add(p)
                    self.assertEqual(hashlib.sha256(z.read(p)).hexdigest(),h)
                self.assertEqual(names,set(allowed)-{'files.sha256'})
                for entry in z.infolist():
                    self.assertEqual(entry.date_time,(2027,1,1,0,0,0))
                    self.assertFalse(Path(entry.filename).is_absolute())
                    self.assertNotIn('..',Path(entry.filename).parts)
                    self.assertNotRegex(z.read(entry).decode(),r'(?i)https?:|www\.|mailto:|\.py\b|/Users/|\]\(|\.\./|answer key|solutions?/|results/')
                for file,source in files.items():
                    count+=1
                    self.assertEqual(z.read('inputs/'+file),(HERE/source).read_bytes())
                    self.assertIn(file.encode(),z.read('design.md'))
        self.assertEqual(count,11)

    def test_scope(self):
        with ZipFile(HERE/'contact_limits.zip') as z:
            doc=z.read('design.md').decode()
            for term in ['Denominator stress','County commitments','varying positive N','one through the largest N','pooled']:
                self.assertIn(term,doc)
        # Known result tokens must stay in instructor checks.
        for name in build.PACKETS:
            with ZipFile(HERE/(name+'.zip')) as z:
                for p in ('START.md','lesson.md','design.md'):
                    self.assertNotRegex(z.read(p).decode(),r'247\.56261|394\.625|361\.25|9,?703\.80|10,?191\.34|7,?045\.10|4,?707|4,?664|2,?473|1,?544')

    def test_fresh_rebuild(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            dest=Path(tmp)
            files=build.build(dest)
            self.assertEqual(len(files),8)
            for name in files:
                self.assertEqual((dest/name).read_bytes(),(HERE/name).read_bytes())
            with self.assertRaises(FileExistsError):
                build.build(dest)

    def test_robust(self):
        r=pick('access/robust/tables/decisions.csv',frame='Marion',width='1/4',model='nested',objective='X',k=10,rule='X_count')
        b=pick('access/robust/tables/bounds.csv',frame='NW',width='1/4',model='nested',GEO_ID=spot.EXAMPLE)
        self.assertEqual(spot.evaluate(spot.robust),tuple(map(int,[r['point'],b['X_min'],b['X_max']])))

    def test_limits(self):
        p=pick('access/contact_limits/stress/endpoints.csv',frame='NW',mode='vary',GEO_ID=spot.EXAMPLE)
        floors=tuple(pick('access/contact_limits/county/floors.csv',minimum=i)['expected'] for i in range(4))
        self.assertEqual(spot.evaluate(spot.contact_limits),(floors,int(p['feasible_sizes']),
                         (int(p['low_n']),int(p['low_x'])),(int(p['high_n']),int(p['high_x']))))

    def test_forecast(self):
        historical=tuple(F(pick('forecast_holdout/tables/totals.csv',path='shift',feed='lag7low',pct=100,
                                 block='all',model=m)['avoidable_per_path']) for m in ('weekday4','neighbors3'))
        self.assertEqual(spot.evaluate(spot.forecast_holdout),historical)

    def test_timing(self):
        starts,vehicle=spot.evaluate(spot.transport_bound)
        self.assertEqual(vehicle,18435)
        for drift,s in zip((0,5),starts):
            c=pick('transport_bound/tables/settings.csv',case='bounded',max_drift=drift,max_idle=90,
                   grid=15,omitted_return=0,day='both')
            self.assertEqual((len(s),str(min(s,default='')),str(max(s,default=''))),
                             (int(c['distinct_starts']),c['first'],c['last']))

    def test_sites(self):
        measured=tuple(int(pick('benefit_overlap/tables/primary.csv',plan=p)['distinct']) for p in ('B+C','A+C'))
        self.assertEqual(spot.evaluate(spot.benefit_overlap),measured)

    def test_cash(self):
        prior=[]
        for policy in ('late','early'):
            c=pick('payment_timing/tables/extremes.csv',plan='linked',lag=2,outside_pct=100,
                   settlement_month=16,settlement_day=28,policy=policy)
            prior.append((int(c['negative_days']),F(c['minimum'])*100,F(c['final'])*100))
        self.assertEqual(spot.evaluate(spot.payment_timing),tuple(prior))

    def test_calendar(self):
        totals=[]
        for window in ('annual','month'):
            c=pick('scheduling/results/comparisons.csv',uptake='0.80',delay_months=12,downtime='0.00',
                   paid_pool_h=1000,conversion='0.55',window=window)
            self.assertEqual(c['low_witness'],'M1-2-3-4')
            totals.append(c['lowest_usd'])
        self.assertEqual(spot.evaluate(spot.scheduling),tuple(totals))
