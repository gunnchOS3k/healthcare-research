from itertools import combinations,product
from collections import Counter
from pathlib import Path
import unittest,tempfile,csv,hashlib
from zipfile import ZipFile
import forms as f,practice,revision

def rows(name):
    return list(csv.DictReader((f.D/name).read_text().splitlines()))

def truth(g,b,c):
    # Generate allowed values directly from two schedule columns.
    out={}
    for move in (1,0):
        d=80-((35-c)+(35 if move else 40))
        n=28-(8+g)-(12 if move else 8)
        for x in product((12,13),(d,d+1),(n,n+1),(move,)):
            out[x]=x==(12,d,n,b)
    return out

class Review(unittest.TestCase):
    def test_frozen(self):
        for name in ('inputs.sha256','proof.sha256'):
            for line in (f.D/name).read_text().splitlines():
                code,file=line.split('  ')
                self.assertEqual(hashlib.sha256((f.D/file).read_bytes()).hexdigest(),code)
        for name in ('encoding','change','dependency'):
            for line in (f.D/(name+'.txt')).read_text().splitlines()[1:]:
                code,file=line.split('  ')
                self.assertEqual(hashlib.sha256((f.D/file).read_bytes()).hexdigest(),code)
    def test_reconstruction(self):
        seen=set()
        for r in rows('forms.csv'):
            key=tuple(int(r[k]) for k in f.CTX)
            visible={i:int(r[k]) for i,k in enumerate(f.FIELDS) if r[k]!=''}
            worlds={x:v for x,v in truth(*key).items() if all(x[i]==n for i,n in visible.items())}
            self.assertEqual((len(worlds),sum(worlds.values())),(int(r['appearances']),int(r['passes'])))
            self.assertEqual(r['exact'],'hold' if len(set(worlds.values()))==2 else 'pass' if any(worlds.values()) else 'fail')
            # With a unique passing row, the longest necessary branch follows
            # that row. Find the smallest distinguishing set without recursion.
            missing=sorted(set(range(4))-set(visible))
            def decides(subset):
                return all(any(x[j]!=y[j] for j in subset) for x,a in worlds.items() for y,b in worlds.items() if a!=b)
            best=next(i for i in range(len(missing)+1) if any(decides(q) for q in combinations(missing,i)))
            fixed=next(i for i in range(len(missing)+1) if decides(missing[:i]))
            self.assertEqual((best,fixed),(int(r['worst']),int(r['fixed'])))
            ident=key+tuple(visible.items())
            self.assertNotIn(ident,seen)
            seen.add(ident)
        self.assertEqual(len(seen),1260)
    def test_complete(self):
        for key in product((1,2,3,4),range(2),range(2)):
            for x,e in f.bank(*key):
                self.assertEqual(f.checks(key,x),tuple(not v for v in e))
                self.assertEqual(f.software(f.checks(key,x))[0]=='pass',truth(*key)[x])
        with self.assertRaises(ValueError):
            f.need((2,0,1),(12,6,10,1),False)
    def test_totals(self):
        case={r['rule']:r for r in rows('summary.csv') if r['shown']=='2'}
        self.assertEqual((case['strict']['held_forms'],case['exact']['held_forms']),('228','72'))
        self.assertEqual((case['observed']['wrong_pass'],case['three']['wrong_fail']),('456','72'))
        for rule in case:
            a=[r for r in rows('summary.csv') if r['rule']==rule]
            self.assertEqual(sum(int(r['views']) for r in a),3072)
            for r in a:
                self.assertEqual(int(r['views']),sum(int(r[k]) for k in ('pass_ok','wrong_pass','fail_ok','wrong_fail','open_pass','open_fail')))
        self.assertEqual(sum(int(r['fewer_requests']) for r in rows('summary.csv')),0)
        self.assertEqual(sum(int(r['unknown_error']) for r in rows('requirements.csv') if r['shown']=='2' and r['field']=='remaining'),480)
    def test_changed_record(self):
        views=rows('revision.csv')
        self.assertEqual(Counter(r['old'] for r in views),{'hold':84,'outside':72,'fail':24,'pass':12})
        self.assertEqual(sum(r['extended']=='pass' for r in views),0)
        self.assertEqual({r['mask'] for r in views if r['old']=='pass'},{'7'})
    def test_keys(self):
        with ZipFile(f.D/'Practice.zip') as z:
            self.assertEqual(z.namelist(),['first.md','practice_key.csv','challenge.csv','blank.csv'])
            scripts=list(csv.DictReader(z.read('challenge.csv').decode().splitlines()))
            self.assertEqual(len(scripts),12)
            self.assertTrue(all(x['gain']!='3' and 'label' not in x for x in scripts))
            self.assertTrue(all(not any(v for k,v in x.items() if k!='case') for x in csv.DictReader(z.read('blank.csv').decode().splitlines())))
        self.assertEqual(Counter(r['strict'] for r in rows('answer.csv')),{'hold':6,'fail':4,'pass':2})
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as name:
            out=Path(name)
            f.build(out)
            practice.build(out)
            f.save(out/'revision.csv',revision.compare())
            for p in out.iterdir():self.assertEqual(p.read_bytes(),(f.D/p.name).read_bytes())
