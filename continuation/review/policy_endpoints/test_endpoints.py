from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
from calculator import settle
from independent import bills, distances, evidence
from records import HOME, PREV, FILES, inputs, replay
from run import journey, build, audit_messages


class Endpoints(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.routes,cls.messages,cls.months = inputs()
        cls.volumes = [int(r['visits']) for r in cls.months]

    def test_prior_and_labs(self):
        rows = replay(self.routes,self.messages,self.months)
        self.assertEqual([sum(r[k] for r in rows) for k in ('prior_rows','lab_rows','month_rows')],[72,72,144])

    def test_rolling_week(self):
        v2 = self.routes[1]
        for day, group, expected in [(6,'same',(200,1,1,0)),(7,'same',(100,0,0,0)),(6,'split',(100,0,0,1))]:
            row = journey(v2,day,group,0)
            self.assertEqual(tuple(row[k] for k in ('matched_km','nsw_screen','calendar_miss','pooled_extra')),expected)
            self.assertEqual(row['total_km'],200)

    def test_measure(self):
        for offset, flag in ((-1,0),(0,0),(1,1)):
            r = journey(self.routes[3],0,'same',offset)
            self.assertEqual((r['nsw_screen'],r['wa_screen']),(1,flag))
        self.assertEqual(distances(self.routes),84)

    def test_version(self):
        for rule, want in [('id',(4,4,0,1)),('version',(8,0,0,0)),('reset',(11,0,3,0))]:
            r,detail = audit_messages(self.messages,'US','replace','email',rule)
            self.assertEqual(tuple(r[k] for k in ('gaps','hidden','extra','falsely_complete')),want)
            self.assertEqual(sum(d['reference_gap'] for d in detail if d['case']=='r6'),2)
        self.assertEqual(evidence(),(36,576))

    def test_channel(self):
        for area,count in [('US',3),('UK',2)]:
            r,_ = audit_messages(self.messages,area,'none','sms','id')
            self.assertEqual((r['hidden'],r['falsely_complete']),(5,count))

    def test_fees(self):
        for n, floor, support in [(1,'undefined','2400.00'),(3,'60.00','800.00'),(6,'51.00','400.00')]:
            row, details = settle(self.volumes,100,20,0,n)
            self.assertEqual((row['floor_usd'],row['min_support_at_45_usd']),(floor,support))
            self.assertEqual(row['net_at_45_usd'],'-2400.00')
            self.assertEqual(len(details),6//n)
        self.assertEqual(bills(self.months),(108,324))

    def test_nonpayment_and_idle(self):
        row,_ = settle(self.volumes,100,100,2400,1)
        self.assertEqual((row['floor_usd'],row['impossible_periods']),('undefined',5))
        row,_ = settle(self.volumes,0,100,2400,1)
        self.assertEqual((row['floor_usd'],row['impossible_periods']),('0.00',0))
        row,_ = settle(self.volumes,100,35,2400,1)
        self.assertEqual(row['floor_usd'],'18.67')

    def test_reject(self):
        with self.assertRaises(ValueError):
            journey(self.routes[6],1,'same',0)
        with self.assertRaises(ValueError):
            audit_messages(self.messages,'UK','replace','unknown','id')
        for values in [(100,-1,0,3),(100,20,0,4),(100,101,0,1),(100,20,-1,6)]:
            with self.assertRaises(ValueError):
                settle(self.volumes,*values)

    def test_practice(self):
        with ZipFile(HOME/'results'/'practice.zip') as packet:
            self.assertEqual(packet.namelist(),[k+'/'+f for k,f in FILES.items()])
            for k,f in FILES.items():
                self.assertEqual(packet.read(k+'/'+f),(PREV/k/'inputs'/f).read_bytes())

    def test_bytes(self):
        saved = HOME/'results'
        with TemporaryDirectory(dir=HOME) as d:
            new = Path(d)/'check'
            build(new)
            self.assertEqual({p.name for p in saved.iterdir()},{p.name for p in new.iterdir()})
            for path in saved.iterdir():
                self.assertEqual(path.read_bytes(),(new/path.name).read_bytes())
