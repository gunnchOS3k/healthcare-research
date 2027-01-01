import unittest,tempfile,copy
from pathlib import Path
from datetime import date
import check as s
import vintage as v
class Alternate(unittest.TestCase):
    def test_rebuild(self):
        for obj in (s.build(),v.original()):
            for f,data in obj.items():self.assertEqual((s.D/f).read_bytes(),s.encode(data))
    def test_records(self):
        out=s.build()
        self.assertEqual([x['candidate'] for x in out['status.csv']],['B01','B02','B04','C03','D02','D03','D04','F01','G15'])
        self.assertEqual(sum(x['earlier_versions'] for x in out['status.csv']),8)
        self.assertEqual(sum(x['technical_task_rows'] for x in out['status.csv']),96)
        self.assertTrue(all(x['decision']=='hold' and x['technical_task_rows']==x['unestablished_history'] for x in out['status.csv']))
        self.assertEqual([x['numbered_references'] for x in out['historical.csv']],[6,5,3])
        self.assertEqual([x['relative_links'] for x in out['historical.csv']],[9,8,8])
        self.assertEqual(sum(x['literal_match'] for x in out['historical.csv']),0)
    def test_bad_sequence(self):
        for t in ['[2]\n1. Entry','[1]\n1. Entry\n1. Duplicate','[3-1]\n1. Entry']:
            with self.assertRaises(ValueError):s.references(t)
        self.assertEqual(s.references('[1–2]\n1. First\n2. Second'),[(1,1,2),(1,2,3)])
    def test_authorship(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'changed.md'
            p.write_text((s.SOURCES/'D02.md').read_text().replace('Jordan A. McGee and Edmund Gunn, Jr.','Edmund Gunn, Jr. and Jordan A. McGee'))
            with self.assertRaisesRegex(ValueError,'byline'):s.inspect('D02',p,True)
    def test_geographies(self):
        a=v.compare(s.SOURCES)
        self.assertEqual([sum(x[y] for x in a[1:]) for y in ['households','without_vehicle','tracts','positive']],[307402,18435,206,201])
        self.assertEqual(a[0]['tracts'],0)
    def original_inputs(self):
        return [s.rows(s.SOURCES/f) for f in ['households.csv','sizes.csv','tracts.csv']]
    def test_missing_and_duplicate(self):
        for i in range(3):
            for duplicate in [0,1]:
                batch=self.original_inputs()
                if duplicate:batch[i][-1]=batch[i][0]
                else:batch[i].pop()
                with self.assertRaises(ValueError):v.geography(*batch)
    def test_corruption(self):
        for i,k,bad in [(0,'B08201_E001','0'),(0,'B08201_E001','100000'),(1,'no_vehicle','1'),(2,'B08201_E002','999999'),(2,'B08201_M002',''),(2,'lat','NaN'),(2,'GEO_ID','1400000US99999999999'),(2,'B08201_E001','1900')]:
            b=self.original_inputs()
            b[i][0][k]=bad
            with self.assertRaises(ValueError):v.geography(*b)
    def test_separate_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for n in ['households.csv','sizes.csv','tracts.csv']:
                (folder/n).write_bytes((s.SOURCES/n).read_bytes())
            frame=[dict(GEO_ID=r['GEO_ID']) for r in s.rows(s.C/'community/vehicles.csv')]
            (folder/'frame.csv').write_bytes(s.encode(frame))
            self.assertEqual(v.compare(folder),v.compare(s.SOURCES))
            rows=s.rows(folder/'tracts.csv')
            zero=next(i for i,x in enumerate(rows) if x['B08201_E001']=='0')
            rows.pop(zero)
            (folder/'tracts.csv').write_bytes(s.encode(rows))
            with self.assertRaisesRegex(ValueError,'tract frame'):v.compare(folder)
            (folder/'frame.csv').write_bytes(s.encode(frame+frame[:1]))
            with self.assertRaisesRegex(ValueError,'invalid control'):v.compare(folder)
    def test_anniversary(self):
        self.assertEqual([z['older_than_two_years'] for z in v.dates()],[1,0])
        self.assertFalse(v.dates(date(2026,12,31))[0]['older_than_two_years'])
        self.assertFalse(v.dates(date(2028,1,29))[1]['older_than_two_years'])
        self.assertTrue(v.dates(date(2028,1,30))[1]['older_than_two_years'])
if __name__=='__main__':unittest.main()
