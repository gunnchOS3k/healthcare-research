"""Rebuild the input packet and check its segregation from instructor material."""
import csv
import io
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import audit_practice
import practice


class Practice(unittest.TestCase):
    def test_strict_blind_contents(self):
        with ZipFile(audit_practice.PACK) as z:
            names = ['START.md','design.md','cells.csv','requests_control.csv','requests_new.csv']
            self.assertEqual(z.namelist(),names)
            self.assertEqual(z.comment,b'')
            self.assertTrue(all(not entry.comment and not entry.extra for entry in z.infolist()))
            self.assertEqual(z.read('design.md'),(practice.HERE/'design.md').read_bytes())
            self.assertEqual(z.read('START.md'),(practice.HERE/'practice_start.md').read_bytes())
            for name in names[:2]:
                text = z.read(name).decode()
                self.assertNotRegex(text,r'(?i)https?://|results/|\.py\b|answer[s]?\.md|1\.0451|0\.5692|0\.8819')
            with io.TextIOWrapper(z.open('cells.csv'),encoding='utf-8') as stream:
                self.assertEqual(list(csv.reader(stream)),[['rate','shape','scale'],['1','uniform','1'],
                                  ['1','uniform','0.8'],['1.25','uniform','0.8'],['1.25','mixture','0.8']])

    def test_raw_inputs(self):
        first = []
        for name in ('requests_control.csv','requests_new.csv'):
            groups = audit_practice.requests(name)
            self.assertEqual(set(groups),{(r,d) for r in ('1','1.25') for d in range(1,901)})
            first.append(groups['1',1])
            for rows in groups.values():
                self.assertTrue(all(a[0]<=b[0] for a,b in zip(rows,rows[1:])))
                self.assertTrue(all(0<=t<480 and 12<=s<24 and 30<=u<90 and m in (40,140)
                                    for t,s,u,m in rows))
        self.assertNotEqual(first[0],first[1])

    def test_rebuild(self):
        with TemporaryDirectory(dir=practice.HERE) as d:
            target = Path(d)/'practice.zip'
            practice.assemble(target)
            self.assertEqual(target.read_bytes(),audit_practice.PACK.read_bytes())
            with self.assertRaises(FileExistsError):
                practice.assemble(target)

    def test_independent_accounting(self):
        # No use of experiment.py or either earlier queue implementation.
        result = audit_practice.verify()
        self.assertEqual(set(result),{'prior controls','daily values','levels','changes'})
        self.assertTrue(all(math.isfinite(v) and 0<=v<1e-9 for v in result.values()))

    def test_ties_and_boundaries(self):
        rows = [(0,5,20)]*3
        zero = audit_practice.measure(rows,1,1,0)
        unlimited = audit_practice.measure(rows,1,1,'open')
        self.assertEqual(zero['tail'],0)
        self.assertEqual(zero['mean'],unlimited['mean'])
        self.assertEqual(unlimited['held'],0)
        self.assertEqual(zero['between'],0)
        self.assertEqual(zero['desk_min']-unlimited['desk_min'],50)
        case = audit_practice.measure([(0,10,590)],1,1,0)
        self.assertEqual((case['out'],case['active'],case['over']),(1,0,10))


if __name__=='__main__':
    unittest.main()
