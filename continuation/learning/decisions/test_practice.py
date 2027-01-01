import unittest,zipfile,csv,re
from pathlib import PurePosixPath
import packets as p
class Decisions(unittest.TestCase):
    def test_case_members(self):
        for name,value in p.generate().items():self.assertEqual((p.D/name).read_bytes(),value)
        content=p.gather()
        with zipfile.ZipFile(p.D/'Ten-decisions.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),set(content))
            self.assertEqual(len(z.namelist()),len(content))
            self.assertEqual({s.split('/')[0] for s in z.namelist() if '/' in s},set(p.packages)|set(p.raw))
            for k,v in content.items():
                self.assertEqual(z.read(k),v)
                self.assertTrue(v and '..' not in PurePosixPath(k).parts and not k.startswith('/'))
                self.assertNotRegex(k,'answers|worked|keys?|scores[.]json|results|solution|[.]html|[.]py$')
                if k.endswith('.md'):
                    for target in re.findall(r'\]\(([^)]+)\)',v.decode()):
                        self.assertIn(str(PurePosixPath(k).parent/target),content)
            for k in set(p.packages)|set(p.raw):
                self.assertIn(k+('/START.md' if k=='SC-01' else '/learn.md'),content)
    def test_new_inputs(self):
        content=p.gather()
        def rows(k):return list(csv.DictReader(content[k].decode().splitlines()))
        self.assertEqual(len(rows('PH-02/tracts.csv')),206)
        self.assertEqual(len(rows('PE-02/requests.csv')),3600)
        self.assertEqual(len(rows('HI-04/forms.csv')),4)
        self.assertEqual(len(rows('GH-03/historical.csv')),4)
        self.assertEqual(rows('GH-03/indicators.csv')[1]['reported_pct'],'')
        self.assertEqual(rows('attempt.csv'),[])
