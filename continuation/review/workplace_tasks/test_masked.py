"""Audit all anonymous readings and score their 240 settings without using the pilot detector."""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import groupby,product
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZIP_STORED
import csv
import io
import unittest
from common import FILES,ROOT,read
from make_blind import build


def independently_detect(series,minimum,width,initial):
    size = len(series) if width=='whole' else int(width)
    starts = ([0] if initial else [])+list(range(initial,len(series),size))
    hits = []
    for lo,hi in zip(starts,starts[1:]+[len(series)]):
        previous = None
        for active,indices in groupby(range(lo,hi),lambda i:series[i]>Decimal('0.5')):
            if active:
                peak = max(indices,key=series.__getitem__)
                if previous is None or peak-previous>=minimum:
                    hits.append(peak)
                    previous = peak
    return hits


class BlindAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(ROOT/'Blind.zip') as z:
            cls.matrix = list(csv.reader(io.StringIO(z.read('readings.csv').decode('ascii'))))
        cls.reference = read(ROOT/'Blind-key.csv')

    def test_allowlist_and_no_design_or_labels(self):
        with ZipFile(ROOT/'Blind.zip') as z:
            self.assertEqual(z.namelist(),['START.txt','readings.csv'])
            self.assertEqual(z.comment,b'')
            self.assertIsNone(z.testzip())
            for p in z.infolist():
                self.assertEqual((p.comment,p.extra,p.compress_type),(b'',b'',ZIP_STORED))
                self.assertEqual(p.date_time,(2027,1,1,0,0,0))
            words = z.read('START.txt').decode('ascii').lower()
            for term in ('agenda','schedule','vary','fixed','pace','pause','job','task a','task b','trace',
                         'label','truth','score','correct count','seed','source','pair','generator','event',
                         'duplicate','programmed','alternat','interval','duration','wr-05','hz','seconds','minute'):
                self.assertNotIn(term,words)
            for line in self.reference:
                self.assertNotIn(line['original'].encode(),(ROOT/'Blind.zip').read_bytes())
                self.assertNotIn(line['code'].lower(),words)
        self.assertEqual(self.matrix[0][0],'index')
        for code in self.matrix[0][1:]:
            self.assertRegex(code,r'^R[0-9]{6}$')
        self.assertEqual(len(set(self.matrix[0][1:])),8)
        self.assertEqual(len(self.matrix),1201)
        for n,row in enumerate(self.matrix[1:]):
            self.assertEqual(len(row),9)
            self.assertEqual(row[0],str(n))
            for x in row[1:]:
                self.assertRegex(x,r'^-?[0-9]+(\.[0-9]+)?(e[-+]?[0-9]+)?$')

    def test_identify_by_numeric_values_only(self):
        originals = defaultdict(list)
        for r in read(FILES['WR-05/signals.csv']):
            originals[r['trace']].append(r['value'])
        fingerprints = {tuple(y):name for name,y in originals.items()}
        self.assertEqual(len(fingerprints),8)
        mapping = {code:fingerprints[tuple(values)] for code,*values in list(zip(*self.matrix))[1:]}
        self.assertEqual(set(mapping.values()),set(originals))
        recovered = list(mapping.values())
        ordered = list(originals)
        self.assertTrue(all(a!=b for a,b in zip(ordered,recovered)))
        for left,right in zip(recovered,recovered[1:]):
            self.assertGreater(abs(ordered.index(left)-ordered.index(right)),1)
            self.assertNotEqual(left[:-1],right[:-1])
        for line in self.reference:
            self.assertEqual(mapping[line['code']],line['original'])

    def test_assessor_key_with_independent_run_and_event_matching(self):
        series = {k:list(map(Decimal,y)) for k,*y in list(zip(*self.matrix))[1:]}
        spans = defaultdict(list)
        for r in read(ROOT/'results/event_labels.csv'):
            spans[r['trace']].append((int(r['start']),int(r['stop_exclusive'])))
        expected = set(product(series,('5','11','22'),[('whole','0'),*product(('20','100','300'),('0','5','10'))]))
        seen = set()
        for line in self.reference:
            code,original,gap,width,offset = list(line.values())[:5]
            seen.add((code,gap,(width,offset)))
            peaks = independently_detect(series[code],int(gap),width,int(offset))
            counts = [sum(a<=i<b for i in peaks) for a,b in spans[original]]
            metrics = len(counts),len(peaks),counts.count(0),sum(max(0,c-1) for c in counts),len(peaks)-sum(counts)
            self.assertEqual(tuple(map(int,list(line.values())[5:])),metrics)
        self.assertEqual(len(self.reference),240)
        self.assertEqual(expected,seen)

    def test_byte_rebuild_and_original_integrity(self):
        with TemporaryDirectory(dir=ROOT) as t:
            target = Path(t)/'blind'
            build(target)
            self.assertEqual(sorted(p.name for p in target.iterdir()),['Blind-key.csv','Blind.zip'])
            for p in target.iterdir():
                self.assertEqual(p.read_bytes(),(ROOT/p.name).read_bytes())
            with self.assertRaises(FileExistsError):
                build(target)
        for line in (ROOT/'proof.sha256').read_text().splitlines():
            digest,name = line.split('  ')
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)


if __name__=='__main__':
    unittest.main()
