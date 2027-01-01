import csv,hashlib,io,itertools,json,re,unittest,zipfile
from pathlib import Path
from collections import Counter
import catalog,teaching
D=Path(__file__).resolve().parent
class Packets(unittest.TestCase):
    def test_bytes(self):
        self.assertEqual(teaching.build(),(D/'teaching_evidence.zip').read_bytes())
        for name,content in catalog.make().items():
            self.assertEqual(hashlib.sha256((D/name).read_bytes()).hexdigest(),hashlib.sha256(content).hexdigest(),name)
    def test_all_assets(self):
        with (D/'packets.csv').open() as f:rows=list(csv.DictReader(f))
        self.assertEqual((len(rows),len({r['exercise'] for r in rows}),len({r['project'] for r in rows}),len({r['packet'] for r in rows})),(139,139,120,71))
        with zipfile.ZipFile(D/'Independent-workshops.zip') as z:
            files=set(z.namelist())
            checks=z.read('inventory.sha256').decode().splitlines()
            self.assertEqual(len(checks)+1,len(files))
            for line in checks:
                digest,name=line.split('  ',1)
                self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),digest)
            for r in rows:
                path=catalog.C/r['packet']
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),r['packet_sha256'])
                folder='cases/'+r['folder']+'/'
                self.assertIn(folder+r['first'],files)
                self.assertIn(folder+'open.html',files)
                with zipfile.ZipFile(path) as pack:
                    for f in pack.namelist():self.assertEqual(z.read(folder+f),pack.read(f))
            self.assertEqual({n for n in files if n.endswith('.py')},{'cases/intake/start.py'})
            self.assertNotIn('cases/teaching_evidence/inputs/HE-04/responses.csv',files)
            for who in ('BoundaryCount','RotationTime','ResumeTask'):
                r,=[x for x in rows if x['exercise']==who]
                self.assertEqual('masked' in r['folder'],who=='BoundaryCount')
    def test_teaching(self):
        with zipfile.ZipFile(D/'teaching_evidence.zip') as z:
            def read(name):return list(csv.DictReader(io.StringIO(z.read('inputs/'+name+'.csv').decode())))
            base=Counter(r['visit'] for r in read('HE-02/attendance') if r['status']=='attended')
            edited=base.copy();edited['B']+=1;edited['C']-=1
            def error(check):
                x=edited.copy();x[check]=base[check]
                return sum(abs(x[k]-base[k]) for k in 'ABCD')
            self.assertEqual((error('A'),error('B')),(2,1))
            tickets=read('HE-03/queue')
            curriculum,=[v for v in read('HE-03/practice') if v['course']=='Reports']
            def unfinished(check):
                visible=Counter()
                hidden=0
                for t in tickets:
                    failed=t['ticket'] in ['01','02']
                    if failed and t['shift']!=check:hidden+=1
                    elif failed or t['topic']=='permission' or curriculum[t['topic']]=='0':visible[t['shift']]+=1
                return hidden+sum(max(0,n-2) for n in visible.values())
            self.assertEqual([unfinished(v) for v in ('night','day')],[2,1])
            scripts=[r for r in read('HE-04/stimuli') if r['first'].startswith('Try') and 'Initial evening' in r['first']]
            self.assertEqual(len(scripts),6)
            actual=[];numeric=[]
            for r in scripts:
                first,second=([int(n) for n in re.findall('[0-9]+',r[k])] for k in ['first','update'])
                actual.append(first==[6,4,5] and second==[3,5,1])
                numeric.append(sorted(first)==[4,5,6] and sorted(second)==[1,3,5])
            self.assertEqual((sum(actual),sum(numeric)),(1,3))
