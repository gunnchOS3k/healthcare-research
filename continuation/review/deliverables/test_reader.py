import unittest,collections,hashlib
from build import D,C,products,table
class TestEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=table(D/'evidence.csv')
        cls.files=table(D/'files.csv')
    def test_regenerate(self):
        for k,v in products().items():self.assertEqual((D/k).read_bytes(),v,k)
    def test_records(self):
        self.assertEqual([int(r['order']) for r in self.rows],list(range(1,121)))
        self.assertEqual(len({r['program'] for r in self.rows}),24)
        self.assertEqual({r['human_rebuild'] for r in self.rows},{'unassessed'})
        self.assertEqual({r['id'] for r in self.rows if r['original_screen']=='partial'},{'PE-02','PE-04','HI-04','FS-04','GH-03'})
        self.assertEqual(collections.Counter(r['status'] for r in self.rows),{'present':115,'supplemented':5})
        for r in self.rows:
            self.assertEqual(bool(r['added']),r['original_screen']=='partial')
            self.assertTrue(r['observed'] and r['next'] and r['original_gap'])
            if r['added']:self.assertTrue(r['supplement'])
    def test_path_bytes(self):
        counts=collections.Counter()
        for r in self.files:
            f=(C/r['file'].split('#')[0]).resolve(strict=True)
            self.assertTrue(f.is_relative_to(C.parent))
            self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),r['sha256'])
            counts[r['role']]+=1
        self.assertEqual(counts['practice'],720)
        self.assertEqual(counts['workshop'],139)
        self.assertEqual(counts['observed'],470)
        self.assertEqual(len({r['file'] for r in self.files if r['role']=='dossier'}),50)
    def test_joins(self):
        a=table(C/'inputs/handoff/control/projects_120.csv')
        for x,y in zip(a,self.rows):
            self.assertEqual(x['planned_output'],y['deliverable'])
            self.assertEqual(x['id'],y['id'])
            self.assertEqual(x['related_paper_ids'],y['original_cases'])
        for n in ['observed','practice','workshop']:
            self.assertEqual({r['id'] for r in self.files if r['role']==n},{x['id'] for x in a})
